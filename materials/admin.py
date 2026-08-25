from django.contrib import admin
from .models import Subject, StudyMaterial, Download, Favorite, ContactMessage, Feedback, Notification, StudyTask, MaterialReview, Quiz, QuizQuestion, QuizAttempt, ExamEvent


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'branch', 'semester', 'material_count']
    list_filter = ['branch', 'semester']
    search_fields = ['name', 'code']


@admin.register(StudyMaterial)
class StudyMaterialAdmin(admin.ModelAdmin):
    list_display = ['title', 'subject', 'semester', 'material_type', 'uploaded_by', 'uploaded_on', 'download_count']
    list_filter = ['material_type', 'semester', 'subject']
    search_fields = ['title', 'subject__name', 'subject__code']


@admin.register(Download)
class DownloadAdmin(admin.ModelAdmin):
    list_display = ['student', 'material', 'downloaded_on']
    list_filter = ['downloaded_on']
    search_fields = ['student__username', 'material__title']


@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display = ['student', 'material', 'added_on']
    search_fields = ['student__username', 'material__title']


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'submitted_on', 'is_read']
    list_filter = ['is_read', 'submitted_on']
    search_fields = ['name', 'email', 'subject']


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'rating', 'submitted_on', 'is_published']
    list_filter = ['rating', 'is_published', 'submitted_on']
    search_fields = ['name', 'email', 'message']


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'message', 'is_read', 'created_on']
    list_filter = ['is_read', 'created_on']
    search_fields = ['user__username', 'message']


@admin.register(StudyTask)
class StudyTaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'student', 'subject', 'due_date', 'priority', 'status', 'created_on']
    list_filter = ['priority', 'status', 'due_date']
    search_fields = ['title', 'student__username', 'subject__name']


@admin.register(MaterialReview)
class MaterialReviewAdmin(admin.ModelAdmin):
    list_display = ['material', 'student', 'rating', 'updated_on']
    list_filter = ['rating', 'updated_on']
    search_fields = ['material__title', 'student__username', 'comment']

admin.site.register([Quiz, QuizQuestion, QuizAttempt, ExamEvent])
