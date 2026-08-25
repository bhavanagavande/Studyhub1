import csv

from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db.models import Q, Count, Avg
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from accounts.models import StudentProfile, Branch
from .forms import (
    SubjectForm, StudyMaterialForm, MaterialSearchForm, ContactForm,
    FeedbackForm, BranchForm, StudyTaskForm, MaterialReviewForm, QuizForm, QuizQuestionForm, ExamEventForm,
)
from .models import (
    Subject, StudyMaterial, Download, Favorite, ContactMessage,
    Feedback, Notification, StudyTask, MaterialReview, Quiz, QuizQuestion, QuizAttempt, ExamEvent,
)


def is_admin(user):
    return user.is_authenticated and (user.is_staff or
        StudentProfile.objects.filter(user=user, role='admin').exists())


def get_profile(user):
    profile, _ = StudentProfile.objects.get_or_create(user=user)
    return profile


# ---------------------------------------------------------------------------
# Public pages
# ---------------------------------------------------------------------------

def home(request):
    total_students = StudentProfile.objects.filter(role='student').count()
    total_subjects = Subject.objects.count()
    total_materials = StudyMaterial.objects.count()
    total_downloads = Download.objects.count()
    recent_materials = StudyMaterial.objects.select_related('subject')[:6]
    testimonials = Feedback.objects.filter(is_published=True, rating__gte=4)[:3]
    return render(request, 'materials/home.html', {
        'total_students': total_students,
        'total_subjects': total_subjects,
        'total_materials': total_materials,
        'total_downloads': total_downloads,
        'recent_materials': recent_materials,
        'testimonials': testimonials,
    })


def about_view(request):
    return render(request, 'materials/about.html')


def faq_view(request):
    faqs = [
        ("Is this platform free to use?", "Yes, StudyHub is completely free for all MSBTE diploma students."),
        ("How do I download study material?", "Browse or search materials, open the one you need, and click the Download button. No login is required to download."),
        ("Can I save materials for later?", "Yes — login and click the heart icon on any material to add it to My Favorites."),
        ("Which branches are supported?", "Materials are organized by branch and semester; check the Branches list for what's currently available."),
        ("I found an error in a document. What do I do?", "Please use the Contact or Feedback page to report it — our admin team will review and fix it quickly."),
        ("How do I request material for a subject that's missing?", "Submit a request through the Feedback page and it'll be prioritized for upload."),
    ]
    return render(request, 'materials/faq.html', {'faqs': faqs})


def feedback_view(request):
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            if request.user.is_authenticated:
                feedback.user = request.user
            feedback.save()
            messages.success(request, "Thanks for your feedback! We really appreciate it.")
            return redirect('materials:feedback')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        initial = {}
        if request.user.is_authenticated:
            initial = {'name': request.user.get_full_name() or request.user.username, 'email': request.user.email}
        form = FeedbackForm(initial=initial)
    recent_feedback = Feedback.objects.filter(is_published=True)[:6]
    return render(request, 'materials/feedback.html', {'form': form, 'recent_feedback': recent_feedback})


def contact_view(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thank you! Your message has been sent successfully.")
            return redirect('materials:contact')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = ContactForm()
    return render(request, 'materials/contact.html', {'form': form})


# ---------------------------------------------------------------------------
# Dashboard (role-based redirect)
# ---------------------------------------------------------------------------

@login_required
def dashboard(request):
    if is_admin(request.user):
        return admin_dashboard(request)
    return student_dashboard(request)


@login_required
def student_dashboard(request):
    profile = get_profile(request.user)
    recent_materials = StudyMaterial.objects.filter(
        semester=profile.semester
    ).select_related('subject')[:6]
    popular_materials = StudyMaterial.objects.filter(
        semester=profile.semester
    ).order_by('-download_count')[:5]
    download_history = Download.objects.filter(student=request.user).select_related('material')[:8]
    favorites = Favorite.objects.filter(student=request.user).select_related('material')[:8]

    # Lightweight personalized recommendations based on the student's branch/semester
    recommended = StudyMaterial.objects.filter(semester=profile.semester).select_related('subject').order_by('-download_count', '-uploaded_on')[:6]
    if profile.branch:
        recommended = StudyMaterial.objects.filter(
            semester=profile.semester, subject__branch=profile.branch
        ).select_related('subject').order_by('-download_count', '-uploaded_on')[:6]

    tasks = StudyTask.objects.filter(student=request.user)[:5]
    pending_tasks = StudyTask.objects.filter(student=request.user).exclude(status='completed').count()
    completed_tasks = StudyTask.objects.filter(student=request.user, status='completed').count()
    quiz_attempts = QuizAttempt.objects.filter(student=request.user)[:5]
    quiz_count = Quiz.objects.filter(is_published=True, subject__branch=profile.branch).count() if profile.branch else Quiz.objects.filter(is_published=True).count()
    next_exams = ExamEvent.objects.filter(is_active=True, exam_date__gte=timezone.localdate()).select_related('subject')[:4]
    total_points = sum(max(0, int(a.percentage)) for a in QuizAttempt.objects.filter(student=request.user)) + completed_tasks * 10 + Favorite.objects.filter(student=request.user).count() * 2

    return render(request, 'materials/student_dashboard.html', {
        'profile': profile,
        'recent_materials': recent_materials,
        'popular_materials': popular_materials,
        'download_history': download_history,
        'favorites': favorites,
        'recommended_materials': recommended,
        'tasks': tasks,
        'pending_tasks': pending_tasks,
        'completed_tasks': completed_tasks,
        'quiz_attempts': quiz_attempts, 'quiz_count': quiz_count, 'next_exams': next_exams, 'total_points': total_points,
    })


@user_passes_test(is_admin, login_url='accounts:login')
def admin_dashboard(request):
    import json
    from .models import MATERIAL_TYPE_CHOICES

    total_students = StudentProfile.objects.filter(role='student').count()
    total_subjects = Subject.objects.count()
    total_materials = StudyMaterial.objects.count()
    total_downloads = Download.objects.count()
    recent_uploads = StudyMaterial.objects.select_related('subject', 'uploaded_by')[:8]
    unread_messages = ContactMessage.objects.filter(is_read=False).count()
    total_feedback = Feedback.objects.count()

    # ---- Chart 1: materials grouped by type ----
    type_counts = dict(StudyMaterial.objects.values_list('material_type').annotate(c=Count('id')))
    type_labels = [label for _, label in MATERIAL_TYPE_CHOICES]
    type_data = [type_counts.get(key, 0) for key, _ in MATERIAL_TYPE_CHOICES]

    # ---- Chart 2: materials grouped by semester (1-6) ----
    sem_counts = dict(StudyMaterial.objects.values_list('semester').annotate(c=Count('id')))
    sem_labels = [f"Sem {i}" for i in range(1, 7)]
    sem_data = [sem_counts.get(i, 0) for i in range(1, 7)]

    return render(request, 'materials/admin_dashboard.html', {
        'total_students': total_students,
        'total_subjects': total_subjects,
        'total_materials': total_materials,
        'total_downloads': total_downloads,
        'recent_uploads': recent_uploads,
        'unread_messages': unread_messages,
        'total_feedback': total_feedback,
        'chart_type_labels': json.dumps(type_labels),
        'chart_type_data': json.dumps(type_data),
        'chart_sem_labels': json.dumps(sem_labels),
        'chart_sem_data': json.dumps(sem_data),
    })


# ---------------------------------------------------------------------------
# Subject management (admin only)
# ---------------------------------------------------------------------------

@user_passes_test(is_admin, login_url='accounts:login')
def subject_list(request):
    query = request.GET.get('q', '')
    subjects = Subject.objects.annotate(num_materials=Count('materials'))
    if query:
        subjects = subjects.filter(Q(name__icontains=query) | Q(code__icontains=query))

    paginator = Paginator(subjects, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'materials/subject_list.html', {'page_obj': page_obj, 'query': query})


@user_passes_test(is_admin, login_url='accounts:login')
def subject_add(request):
    if request.method == 'POST':
        form = SubjectForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Subject added successfully.")
            return redirect('materials:subject_list')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = SubjectForm()
    return render(request, 'materials/subject_form.html', {'form': form, 'editing': False})


@user_passes_test(is_admin, login_url='accounts:login')
def subject_edit(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    if request.method == 'POST':
        form = SubjectForm(request.POST, instance=subject)
        if form.is_valid():
            form.save()
            messages.success(request, "Subject updated successfully.")
            return redirect('materials:subject_list')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = SubjectForm(instance=subject)
    return render(request, 'materials/subject_form.html', {'form': form, 'editing': True, 'subject': subject})


@user_passes_test(is_admin, login_url='accounts:login')
def subject_delete(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    if request.method == 'POST':
        subject.delete()
        messages.success(request, "Subject deleted successfully.")
        return redirect('materials:subject_list')
    return render(request, 'materials/subject_confirm_delete.html', {'subject': subject})


# ---------------------------------------------------------------------------
# Study material management
# ---------------------------------------------------------------------------

def material_list(request):
    form = MaterialSearchForm(request.GET or None)
    qs = StudyMaterial.objects.select_related('subject', 'uploaded_by')

    if form.is_valid():
        q = form.cleaned_data.get('q')
        branch = form.cleaned_data.get('branch')
        semester = form.cleaned_data.get('semester')
        subject = form.cleaned_data.get('subject')
        if q:
            qs = qs.filter(
                Q(title__icontains=q) | Q(subject__name__icontains=q) | Q(subject__code__icontains=q)
            )
        if branch:
            qs = qs.filter(subject__branch=branch)
        if semester:
            qs = qs.filter(semester=semester)
        if subject:
            qs = qs.filter(subject=subject)

    paginator = Paginator(qs, 9)
    page_obj = paginator.get_page(request.GET.get('page'))

    favorite_ids = set()
    if request.user.is_authenticated:
        favorite_ids = set(Favorite.objects.filter(student=request.user).values_list('material_id', flat=True))

    return render(request, 'materials/material_list.html', {
        'form': form, 'page_obj': page_obj, 'favorite_ids': favorite_ids,
    })


def material_detail(request, pk):
    material = get_object_or_404(StudyMaterial.objects.select_related('subject', 'uploaded_by'), pk=pk)
    is_favorite = False
    if request.user.is_authenticated:
        is_favorite = Favorite.objects.filter(student=request.user, material=material).exists()
    reviews = material.reviews.select_related('student').all()[:8]
    review_count = material.reviews.count()
    avg_rating = material.reviews.aggregate(avg=Avg('rating'))['avg']
    existing_review = None
    if request.user.is_authenticated:
        existing_review = MaterialReview.objects.filter(material=material, student=request.user).first()
    review_form = MaterialReviewForm(instance=existing_review) if request.user.is_authenticated else None
    return render(request, 'materials/material_detail.html', {
        'material': material, 'is_favorite': is_favorite,
        'reviews': reviews, 'review_count': review_count,
        'avg_rating': round(avg_rating, 1) if avg_rating else None,
        'existing_review': existing_review, 'review_form': review_form,
    })


def material_download(request, pk):
    material = get_object_or_404(StudyMaterial, pk=pk)
    material.download_count += 1
    material.save(update_fields=['download_count'])
    if request.user.is_authenticated:
        Download.objects.create(student=request.user, material=material)
    try:
        return FileResponse(material.file.open('rb'), as_attachment=True, filename=material.filename)
    except FileNotFoundError:
        raise Http404("The requested file could not be found on the server.")


@user_passes_test(is_admin, login_url='accounts:login')
def material_upload(request):
    if request.method == 'POST':
        form = StudyMaterialForm(request.POST, request.FILES)
        if form.is_valid():
            material = form.save(commit=False)
            material.uploaded_by = request.user
            material.save()

            # Notify students in the same semester about the new upload
            student_ids = StudentProfile.objects.filter(
                role='student', semester=material.semester
            ).values_list('user_id', flat=True)
            Notification.objects.bulk_create([
                Notification(
                    user_id=uid,
                    message=f"New {material.get_material_type_display()} uploaded: {material.title}",
                    link_material=material,
                ) for uid in student_ids
            ])

            messages.success(request, "Study material uploaded successfully.")
            return redirect('materials:admin_dashboard')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = StudyMaterialForm()
    return render(request, 'materials/material_form.html', {'form': form, 'editing': False})


@user_passes_test(is_admin, login_url='accounts:login')
def material_edit(request, pk):
    material = get_object_or_404(StudyMaterial, pk=pk)
    if request.method == 'POST':
        form = StudyMaterialForm(request.POST, request.FILES, instance=material)
        if form.is_valid():
            form.save()
            messages.success(request, "Study material updated successfully.")
            return redirect('materials:admin_dashboard')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = StudyMaterialForm(instance=material)
    return render(request, 'materials/material_form.html', {'form': form, 'editing': True, 'material': material})


@user_passes_test(is_admin, login_url='accounts:login')
def material_delete(request, pk):
    material = get_object_or_404(StudyMaterial, pk=pk)
    if request.method == 'POST':
        material.file.delete(save=False)
        material.delete()
        messages.success(request, "Study material deleted successfully.")
        return redirect('materials:admin_dashboard')
    return render(request, 'materials/material_confirm_delete.html', {'material': material})


# ---------------------------------------------------------------------------
# Favorites & download history (students)
# ---------------------------------------------------------------------------

@login_required
def toggle_favorite(request, pk):
    material = get_object_or_404(StudyMaterial, pk=pk)
    favorite, created = Favorite.objects.get_or_create(student=request.user, material=material)
    if not created:
        favorite.delete()
        messages.info(request, "Removed from favorites.")
    else:
        messages.success(request, "Added to favorites.")
    next_url = request.POST.get('next') or request.GET.get('next') or 'materials:material_detail'
    if next_url == 'materials:material_detail':
        return redirect('materials:material_detail', pk=pk)
    return redirect(next_url)


@login_required
def favorites_list(request):
    favorites = Favorite.objects.filter(student=request.user).select_related('material', 'material__subject')
    return render(request, 'materials/favorites_list.html', {'favorites': favorites})


@login_required
def download_history_view(request):
    downloads = Download.objects.filter(student=request.user).select_related('material', 'material__subject')
    paginator = Paginator(downloads, 10)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'materials/download_history.html', {'page_obj': page_obj})


# ---------------------------------------------------------------------------
# Notifications
# ---------------------------------------------------------------------------

@login_required
def notifications_list(request):
    notifications = Notification.objects.filter(user=request.user)
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    paginator = Paginator(notifications, 15)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'materials/notifications_list.html', {'page_obj': page_obj})


# ---------------------------------------------------------------------------
# Branch management (admin only)
# ---------------------------------------------------------------------------

@user_passes_test(is_admin, login_url='accounts:login')
def branch_list(request):
    branches = Branch.objects.annotate(num_subjects=Count('subjects', distinct=True))
    return render(request, 'materials/branch_list.html', {'branches': branches})


@user_passes_test(is_admin, login_url='accounts:login')
def branch_add(request):
    if request.method == 'POST':
        form = BranchForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Branch added successfully.")
            return redirect('materials:branch_list')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = BranchForm()
    return render(request, 'materials/branch_form.html', {'form': form, 'editing': False})


@user_passes_test(is_admin, login_url='accounts:login')
def branch_edit(request, pk):
    branch = get_object_or_404(Branch, pk=pk)
    if request.method == 'POST':
        form = BranchForm(request.POST, instance=branch)
        if form.is_valid():
            form.save()
            messages.success(request, "Branch updated successfully.")
            return redirect('materials:branch_list')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = BranchForm(instance=branch)
    return render(request, 'materials/branch_form.html', {'form': form, 'editing': True, 'branch': branch})


@user_passes_test(is_admin, login_url='accounts:login')
def branch_delete(request, pk):
    branch = get_object_or_404(Branch, pk=pk)
    if request.method == 'POST':
        if branch.subjects.exists():
            messages.error(request, "Cannot delete a branch that still has subjects linked to it.")
            return redirect('materials:branch_list')
        branch.delete()
        messages.success(request, "Branch deleted successfully.")
        return redirect('materials:branch_list')
    return render(request, 'materials/branch_confirm_delete.html', {'branch': branch})


# ---------------------------------------------------------------------------
# Data export (admin only) — CSV downloads for record-keeping / reporting
# ---------------------------------------------------------------------------

@user_passes_test(is_admin, login_url='accounts:login')
def export_subjects_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="subjects_export.csv"'
    writer = csv.writer(response)
    writer.writerow(['Code', 'Name', 'Branch', 'Semester', 'Description', 'Total Materials', 'Created On'])
    for s in Subject.objects.select_related('branch').annotate(mat_count=Count('materials')):
        writer.writerow([s.code, s.name, s.branch.name, s.semester, s.description, s.mat_count,
                          s.created_on.strftime('%Y-%m-%d %H:%M')])
    return response


@user_passes_test(is_admin, login_url='accounts:login')
def export_materials_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="materials_export.csv"'
    writer = csv.writer(response)
    writer.writerow(['Title', 'Subject', 'Branch', 'Semester', 'Type', 'Uploaded By',
                      'Uploaded On', 'Downloads'])
    qs = StudyMaterial.objects.select_related('subject', 'subject__branch', 'uploaded_by')
    for m in qs:
        writer.writerow([
            m.title, m.subject.name, m.subject.branch.name, m.semester,
            m.get_material_type_display(), m.uploaded_by.username,
            m.uploaded_on.strftime('%Y-%m-%d %H:%M'), m.download_count,
        ])
    return response


@user_passes_test(is_admin, login_url='accounts:login')
def export_students_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="students_export.csv"'
    writer = csv.writer(response)
    writer.writerow(['Username', 'Full Name', 'Email', 'Student ID', 'Branch', 'Semester', 'Phone', 'Joined On'])
    profiles = StudentProfile.objects.filter(role='student').select_related('user', 'branch')
    for p in profiles:
        writer.writerow([
            p.user.username, p.user.get_full_name(), p.user.email, p.student_id,
            p.branch.name if p.branch else '', p.semester, p.phone,
            p.created_on.strftime('%Y-%m-%d %H:%M'),
        ])
    return response


# ---------------------------------------------------------------------------
# Student planner & material reviews
# ---------------------------------------------------------------------------

@login_required
def planner(request):
    tasks = StudyTask.objects.filter(student=request.user).select_related('subject')
    status = request.GET.get('status', '')
    if status in dict(StudyTask.STATUS_CHOICES):
        tasks = tasks.filter(status=status)
    pending = tasks.exclude(status='completed').count()
    completed = tasks.filter(status='completed').count()
    overdue = sum(1 for task in tasks if task.is_overdue)
    return render(request, 'materials/planner.html', {
        'tasks': tasks, 'pending': pending, 'completed': completed, 'overdue': overdue,
        'current_status': status,
    })


@login_required
def task_add(request):
    if request.method == 'POST':
        form = StudyTaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.student = request.user
            task.save()
            messages.success(request, 'Study task added to your planner.')
            return redirect('materials:planner')
    else:
        form = StudyTaskForm()
    return render(request, 'materials/task_form.html', {'form': form, 'editing': False})


@login_required
def task_edit(request, pk):
    task = get_object_or_404(StudyTask, pk=pk, student=request.user)
    if request.method == 'POST':
        form = StudyTaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Study task updated successfully.')
            return redirect('materials:planner')
    else:
        form = StudyTaskForm(instance=task)
    return render(request, 'materials/task_form.html', {'form': form, 'editing': True, 'task': task})


@login_required
def task_delete(request, pk):
    task = get_object_or_404(StudyTask, pk=pk, student=request.user)
    if request.method == 'POST':
        task.delete()
        messages.success(request, 'Study task deleted.')
        return redirect('materials:planner')
    return render(request, 'materials/task_confirm_delete.html', {'task': task})


@login_required
def task_toggle(request, pk):
    task = get_object_or_404(StudyTask, pk=pk, student=request.user)
    task.status = 'completed' if task.status != 'completed' else 'pending'
    task.save(update_fields=['status', 'updated_on'])
    return redirect(request.POST.get('next') or 'materials:planner')


@login_required
def material_review(request, pk):
    material = get_object_or_404(StudyMaterial, pk=pk)
    review, _ = MaterialReview.objects.get_or_create(
        material=material, student=request.user,
        defaults={'rating': 5}
    )
    if request.method == 'POST':
        form = MaterialReviewForm(request.POST, instance=review)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your review has been saved.')
    return redirect('materials:material_detail', pk=pk)


# ---------------------------------------------------------------------------
# Smart learning: quizzes, exam calendar and personal analytics
# ---------------------------------------------------------------------------
@login_required
def quiz_list(request):
    profile = get_profile(request.user)
    quizzes = Quiz.objects.filter(is_published=True).select_related('subject', 'subject__branch').annotate(num_questions=Count('questions'))
    if profile.branch:
        branch_quizzes = quizzes.filter(subject__branch=profile.branch)
        if branch_quizzes.exists():
            quizzes = branch_quizzes
    query = request.GET.get('q', '').strip()
    if query:
        quizzes = quizzes.filter(Q(title__icontains=query) | Q(subject__name__icontains=query) | Q(subject__code__icontains=query))
    attempts = {a.quiz_id: a for a in QuizAttempt.objects.filter(student=request.user).order_by('-attempted_on')}
    return render(request, 'materials/quiz_list.html', {'quizzes': quizzes, 'attempts': attempts, 'query': query})


@login_required
def quiz_take(request, pk):
    quiz = get_object_or_404(Quiz.objects.prefetch_related('questions'), pk=pk, is_published=True)
    questions = list(quiz.questions.all())
    if request.method == 'POST':
        score = 0; total = sum(q.marks for q in questions)
        answers = {}
        for q in questions:
            answer = request.POST.get(f'q_{q.pk}', '')
            answers[str(q.pk)] = answer
            if answer == q.correct_option:
                score += q.marks
        percentage = round((score / total) * 100, 2) if total else 0
        attempt = QuizAttempt.objects.create(student=request.user, quiz=quiz, score=score, total_marks=total, percentage=percentage)
        return render(request, 'materials/quiz_result.html', {'quiz': quiz, 'questions': questions, 'answers': answers, 'attempt': attempt})
    return render(request, 'materials/quiz_take.html', {'quiz': quiz, 'questions': questions})


@login_required
def quiz_history(request):
    attempts = QuizAttempt.objects.filter(student=request.user).select_related('quiz', 'quiz__subject')
    average = attempts.aggregate(avg=Avg('percentage'))['avg'] or 0
    best = attempts.order_by('-percentage').first()
    return render(request, 'materials/quiz_history.html', {'attempts': attempts[:30], 'average': round(average, 1), 'best': best})


@login_required
def learning_analytics(request):
    attempts = QuizAttempt.objects.filter(student=request.user).select_related('quiz', 'quiz__subject')
    downloads = Download.objects.filter(student=request.user).count()
    favorites = Favorite.objects.filter(student=request.user).count()
    completed = StudyTask.objects.filter(student=request.user, status='completed').count()
    pending = StudyTask.objects.filter(student=request.user).exclude(status='completed').count()
    average = attempts.aggregate(avg=Avg('percentage'))['avg'] or 0
    subject_scores = list(attempts.values('quiz__subject__name').annotate(avg=Avg('percentage')).order_by('-avg')[:6])
    return render(request, 'materials/learning_analytics.html', {
        'attempts': attempts[:10], 'downloads': downloads, 'favorites': favorites,
        'completed': completed, 'pending': pending, 'average': round(average, 1),
        'subject_scores': subject_scores,
    })


@login_required
def exam_calendar(request):
    profile = get_profile(request.user)
    events = ExamEvent.objects.filter(is_active=True, exam_date__gte=timezone.localdate()).select_related('subject')
    if profile.branch:
        events = events.filter(Q(subject__branch=profile.branch) | Q(subject__isnull=True))
    return render(request, 'materials/exam_calendar.html', {'events': events[:20]})


@user_passes_test(is_admin, login_url='accounts:login')
def quiz_admin_list(request):
    quizzes = Quiz.objects.select_related('subject').annotate(num_questions=Count('questions'))
    return render(request, 'materials/quiz_admin_list.html', {'quizzes': quizzes})


@user_passes_test(is_admin, login_url='accounts:login')
def quiz_add(request):
    form = QuizForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        quiz = form.save(commit=False); quiz.created_by = request.user; quiz.save()
        messages.success(request, 'Quiz created. Add questions to publish a complete quiz.')
        return redirect('materials:quiz_question_add', quiz.pk)
    return render(request, 'materials/quiz_form.html', {'form': form, 'editing': False})


@user_passes_test(is_admin, login_url='accounts:login')
def quiz_edit(request, pk):
    quiz = get_object_or_404(Quiz, pk=pk); form = QuizForm(request.POST or None, instance=quiz)
    if request.method == 'POST' and form.is_valid():
        form.save(); messages.success(request, 'Quiz updated.'); return redirect('materials:quiz_admin_list')
    return render(request, 'materials/quiz_form.html', {'form': form, 'editing': True, 'quiz': quiz})


@user_passes_test(is_admin, login_url='accounts:login')
def quiz_question_add(request, quiz_pk):
    quiz = get_object_or_404(Quiz, pk=quiz_pk); form = QuizQuestionForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        q = form.save(commit=False); q.quiz = quiz; q.save(); messages.success(request, 'Question added.'); return redirect('materials:quiz_question_add', quiz.pk)
    questions = quiz.questions.all()
    return render(request, 'materials/quiz_question_form.html', {'form': form, 'quiz': quiz, 'questions': questions})


@user_passes_test(is_admin, login_url='accounts:login')
def exam_admin_list(request):
    events = ExamEvent.objects.select_related('subject').order_by('exam_date')
    return render(request, 'materials/exam_admin_list.html', {'events': events})


@user_passes_test(is_admin, login_url='accounts:login')
def exam_add(request):
    form = ExamEventForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        event = form.save(commit=False); event.created_by = request.user; event.save(); messages.success(request, 'Exam event added.'); return redirect('materials:exam_admin_list')
    return render(request, 'materials/exam_form.html', {'form': form})
