from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class Branch(models.Model):
    """A department/branch, managed by admins (e.g. Computer Engineering, IT).

    Replaces a hardcoded CO/IT choice list so admins can add or rename
    branches from the Manage Branches screen without touching code.
    """
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=10, unique=True)
    description = models.CharField(max_length=250, blank=True)
    created_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Branches'

    def __str__(self):
        return f"{self.name} ({self.code})"


SEMESTER_CHOICES = [(i, f'Semester {i}') for i in range(1, 7)]

ROLE_CHOICES = [
    ('student', 'Student'),
    ('admin', 'Admin'),
]


class StudentProfile(models.Model):
    """Extra profile info attached to every registered user (student or admin)."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    student_id = models.CharField(max_length=30, blank=True)
    branch = models.ForeignKey(
        Branch, on_delete=models.SET_NULL, null=True, blank=True, related_name='profiles'
    )
    semester = models.IntegerField(choices=SEMESTER_CHOICES, default=1)
    phone = models.CharField(max_length=15, blank=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    bio = models.CharField(max_length=250, blank=True)
    created_on = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_on']

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"

    @property
    def is_admin_role(self):
        return self.role == 'admin' or self.user.is_staff


@receiver(post_save, sender=User)
def ensure_profile_exists(sender, instance, created, **kwargs):
    """Safety net: guarantees every User always has a StudentProfile,
    even users created directly via createsuperuser."""
    if created:
        StudentProfile.objects.get_or_create(
            user=instance,
            defaults={'role': 'admin' if instance.is_superuser else 'student'}
        )
