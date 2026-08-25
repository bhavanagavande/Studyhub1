import os
from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from django.core.validators import FileExtensionValidator, MaxValueValidator, MinValueValidator

from accounts.models import Branch, SEMESTER_CHOICES

ALLOWED_EXTENSIONS = ['pdf', 'doc', 'docx', 'ppt', 'pptx', 'zip', 'txt']

MATERIAL_TYPE_CHOICES = [
    ('notes', 'Notes'),
    ('ppt', 'Presentation'),
    ('question_paper', 'Question Paper'),
    ('assignment', 'Assignment'),
    ('syllabus', 'Syllabus'),
    ('other', 'Other'),
]


class Subject(models.Model):
    name = models.CharField(max_length=150)
    code = models.CharField(max_length=20, unique=True)
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, related_name='subjects')
    semester = models.IntegerField(choices=SEMESTER_CHOICES, default=1)
    description = models.CharField(max_length=250, blank=True)
    created_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['semester', 'name']

    def __str__(self):
        return f"{self.code} - {self.name} (Sem {self.semester})"

    @property
    def material_count(self):
        return self.materials.count()


class StudyMaterial(models.Model):
    title = models.CharField(max_length=200)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='materials')
    semester = models.IntegerField(choices=SEMESTER_CHOICES, default=1)
    material_type = models.CharField(max_length=20, choices=MATERIAL_TYPE_CHOICES, default='notes')
    description = models.TextField(blank=True)
    file = models.FileField(
        upload_to='uploads/%Y/%m/',
        validators=[FileExtensionValidator(allowed_extensions=ALLOWED_EXTENSIONS)]
    )
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='uploaded_materials')
    uploaded_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)
    download_count = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['-uploaded_on']

    def __str__(self):
        return f"{self.title} ({self.subject.code})"

    def get_absolute_url(self):
        return reverse('materials:material_detail', kwargs={'pk': self.pk})

    @property
    def filename(self):
        return os.path.basename(self.file.name)

    @property
    def extension(self):
        return self.filename.rsplit('.', 1)[-1].lower() if '.' in self.filename else ''

    @property
    def is_previewable(self):
        return self.extension == 'pdf'

    @property
    def file_size_kb(self):
        try:
            return round(self.file.size / 1024, 1)
        except (FileNotFoundError, ValueError):
            return 0


class Download(models.Model):
    """Logs every time a student downloads a material — powers download history."""
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='downloads')
    material = models.ForeignKey(StudyMaterial, on_delete=models.CASCADE, related_name='download_logs')
    downloaded_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-downloaded_on']

    def __str__(self):
        return f"{self.student.username} downloaded {self.material.title}"


class Favorite(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favorites')
    material = models.ForeignKey(StudyMaterial, on_delete=models.CASCADE, related_name='favorited_by')
    added_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'material')
        ordering = ['-added_on']

    def __str__(self):
        return f"{self.student.username} favorited {self.material.title}"


class ContactMessage(models.Model):
    name = models.CharField(max_length=150)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    submitted_on = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['-submitted_on']

    def __str__(self):
        return f"{self.name} - {self.subject}"


class Feedback(models.Model):
    """Student feedback / testimonial. High-rated entries power the
    'What Students Say' section on the homepage."""
    RATING_CHOICES = [(i, '★' * i) for i in range(1, 6)]

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='feedbacks')
    name = models.CharField(max_length=150)
    email = models.EmailField()
    rating = models.PositiveSmallIntegerField(
        choices=RATING_CHOICES, default=5,
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    message = models.TextField()
    submitted_on = models.DateTimeField(auto_now_add=True)
    is_published = models.BooleanField(default=True, help_text="Show on the homepage testimonials section.")

    class Meta:
        ordering = ['-submitted_on']

    def __str__(self):
        return f"{self.name} ({self.rating}★)"


class Notification(models.Model):
    """In-app notification shown in a student's notification bell/page."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    message = models.CharField(max_length=255)
    link_material = models.ForeignKey(
        StudyMaterial, on_delete=models.CASCADE, null=True, blank=True, related_name='notifications'
    )
    is_read = models.BooleanField(default=False)
    created_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_on']

    def __str__(self):
        return f"{self.user.username}: {self.message[:40]}"

    def get_absolute_url(self):
        if self.link_material_id:
            return reverse('materials:material_detail', kwargs={'pk': self.link_material_id})
        return reverse('materials:notifications_list')


class StudyTask(models.Model):
    """Personal study planner task for each student."""
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]

    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='study_tasks')
    title = models.CharField(max_length=200)
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL, null=True, blank=True, related_name='study_tasks')
    due_date = models.DateField(null=True, blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField(blank=True)
    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['status', 'due_date', '-created_on']

    def __str__(self):
        return f"{self.title} - {self.student.username}"

    @property
    def is_overdue(self):
        from django.utils import timezone
        return bool(self.due_date and self.due_date < timezone.localdate() and self.status != 'completed')


class MaterialReview(models.Model):
    """One optional rating/review per student and material."""
    material = models.ForeignKey(StudyMaterial, on_delete=models.CASCADE, related_name='reviews')
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='material_reviews')
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField(blank=True)
    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_on']
        constraints = [
            models.UniqueConstraint(fields=['material', 'student'], name='unique_material_review_per_student')
        ]

    def __str__(self):
        return f"{self.material.title} - {self.rating}★"


class Quiz(models.Model):
    """A subject-wise MCQ quiz created by an administrator."""
    title = models.CharField(max_length=200)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='quizzes')
    description = models.TextField(blank=True)
    duration_minutes = models.PositiveIntegerField(default=10)
    is_published = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_quizzes')
    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_on']

    def __str__(self):
        return self.title

    @property
    def question_count(self):
        return self.questions.count()


class QuizQuestion(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    question = models.TextField()
    option_a = models.CharField(max_length=300)
    option_b = models.CharField(max_length=300)
    option_c = models.CharField(max_length=300)
    option_d = models.CharField(max_length=300)
    correct_option = models.CharField(max_length=1, choices=[('A','A'),('B','B'),('C','C'),('D','D')])
    explanation = models.TextField(blank=True)
    marks = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ['id']

    def __str__(self):
        return f"{self.quiz.title}: {self.question[:60]}"


class QuizAttempt(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='quiz_attempts')
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='attempts')
    score = models.PositiveIntegerField(default=0)
    total_marks = models.PositiveIntegerField(default=0)
    percentage = models.FloatField(default=0)
    attempted_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-attempted_on']

    def __str__(self):
        return f"{self.student.username} - {self.quiz.title} - {self.percentage:.1f}%"


class ExamEvent(models.Model):
    """Exam/academic calendar event visible to students."""
    title = models.CharField(max_length=200)
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL, null=True, blank=True, related_name='exam_events')
    exam_date = models.DateField()
    start_time = models.TimeField(null=True, blank=True)
    venue = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='exam_events')
    created_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['exam_date', 'start_time']

    def __str__(self):
        return self.title
