from django.contrib import admin
from .models import StudentProfile, Branch


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'description']
    search_fields = ['name', 'code']


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'student_id', 'branch', 'semester', 'phone']
    list_filter = ['role', 'branch', 'semester']
    search_fields = ['user__username', 'user__email', 'student_id']
