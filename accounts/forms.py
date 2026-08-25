from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import (
    UserCreationForm, PasswordChangeForm, PasswordResetForm, SetPasswordForm,
)

from .models import StudentProfile, Branch, SEMESTER_CHOICES


class BootstrapFormMixin:
    """Adds Bootstrap's form-control / form-select classes to every field."""
    def style_fields(self):
        for name, field in self.fields.items():
            widget = field.widget
            if isinstance(widget, (forms.Select, forms.SelectMultiple)):
                widget.attrs.setdefault('class', 'form-select')
            elif isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault('class', 'form-check-input')
            elif isinstance(widget, forms.ClearableFileInput):
                widget.attrs.setdefault('class', 'form-control')
            else:
                widget.attrs.setdefault('class', 'form-control')


class StudentRegisterForm(BootstrapFormMixin, UserCreationForm):
    first_name = forms.CharField(max_length=100, required=True)
    last_name = forms.CharField(max_length=100, required=True)
    email = forms.EmailField(required=True)
    student_id = forms.CharField(max_length=30, required=False, label="Student ID / Roll No.")
    branch = forms.ModelChoiceField(queryset=Branch.objects.all(), label="Branch / Department")
    semester = forms.ChoiceField(choices=SEMESTER_CHOICES)
    phone = forms.CharField(max_length=15, required=False)

    class Meta:
        model = User
        fields = [
            'first_name', 'last_name', 'username', 'email',
            'password1', 'password2',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style_fields()

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("An account already exists with this email address.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
            StudentProfile.objects.update_or_create(
                user=user,
                defaults={
                    'role': 'student',
                    'student_id': self.cleaned_data.get('student_id', ''),
                    'branch': self.cleaned_data['branch'],
                    'semester': self.cleaned_data['semester'],
                    'phone': self.cleaned_data.get('phone', ''),
                }
            )
        return user


class ProfileEditForm(BootstrapFormMixin, forms.ModelForm):
    first_name = forms.CharField(max_length=100, required=True)
    last_name = forms.CharField(max_length=100, required=True)
    email = forms.EmailField(required=True)

    class Meta:
        model = StudentProfile
        fields = ['student_id', 'branch', 'semester', 'phone', 'profile_picture', 'bio']

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        self.style_fields()
        if self.user:
            self.fields['first_name'].initial = self.user.first_name
            self.fields['last_name'].initial = self.user.last_name
            self.fields['email'].initial = self.user.email

    def save(self, commit=True):
        profile = super().save(commit=False)
        if self.user:
            self.user.first_name = self.cleaned_data['first_name']
            self.user.last_name = self.cleaned_data['last_name']
            self.user.email = self.cleaned_data['email']
        if commit:
            profile.save()
            if self.user:
                self.user.save()
        return profile


class StyledPasswordChangeForm(BootstrapFormMixin, PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style_fields()


class StyledPasswordResetForm(BootstrapFormMixin, PasswordResetForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style_fields()


class StyledSetPasswordForm(BootstrapFormMixin, SetPasswordForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style_fields()
