from django import forms

from accounts.forms import BootstrapFormMixin
from accounts.models import SEMESTER_CHOICES, Branch
from .models import Subject, StudyMaterial, ContactMessage, Feedback, StudyTask, MaterialReview, ALLOWED_EXTENSIONS, Quiz, QuizQuestion, ExamEvent


class BranchForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Branch
        fields = ['name', 'code', 'description']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style_fields()


class SubjectForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Subject
        fields = ['name', 'code', 'branch', 'semester', 'description']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style_fields()


class StudyMaterialForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = StudyMaterial
        fields = ['title', 'subject', 'semester', 'material_type', 'description', 'file']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style_fields()

    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            ext = file.name.rsplit('.', 1)[-1].lower() if '.' in file.name else ''
            if ext not in ALLOWED_EXTENSIONS:
                raise forms.ValidationError(
                    f"Unsupported file type '.{ext}'. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
                )
            max_mb = 20
            if file.size > max_mb * 1024 * 1024:
                raise forms.ValidationError(f"File too large. Maximum allowed size is {max_mb} MB.")
        return file


class SubjectChoiceField(forms.ModelChoiceField):
    """Shows 'CODE - Subject Name' in the dropdown instead of the default __str__."""
    def label_from_instance(self, subject):
        return f"{subject.code} - {subject.name}"


class MaterialSearchForm(BootstrapFormMixin, forms.Form):
    q = forms.CharField(required=False, label='', widget=forms.TextInput(
        attrs={'placeholder': 'Search by title, subject name or code...'}))
    branch = forms.ModelChoiceField(required=False, queryset=Branch.objects.all(), empty_label="All Branches")
    semester = forms.ChoiceField(required=False, choices=[('', 'All Semesters')] + SEMESTER_CHOICES)
    subject = SubjectChoiceField(required=False, queryset=Subject.objects.all(), empty_label="All Subjects")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style_fields()


class ContactForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'subject', 'message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 5}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style_fields()


class FeedbackForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['name', 'email', 'rating', 'message']
        widgets = {
            'rating': forms.Select(),
            'message': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Tell us about your experience...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style_fields()


class StudyTaskForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = StudyTask
        fields = ['title', 'subject', 'due_date', 'priority', 'status', 'notes']
        widgets = {
            'due_date': forms.DateInput(attrs={'type': 'date'}),
            'notes': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Optional study notes...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style_fields()


class MaterialReviewForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = MaterialReview
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.Select(choices=[(i, f'{i} Star' if i == 1 else f'{i} Stars') for i in range(1, 6)]),
            'comment': forms.Textarea(attrs={'rows': 3, 'placeholder': 'What did you think about this material?'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.style_fields()


class QuizForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Quiz
        fields = ['title', 'subject', 'description', 'duration_minutes', 'is_published']
        widgets = {'description': forms.Textarea(attrs={'rows': 3})}
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs); self.style_fields()


class QuizQuestionForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = QuizQuestion
        fields = ['question', 'option_a', 'option_b', 'option_c', 'option_d', 'correct_option', 'marks', 'explanation']
        widgets = {'question': forms.Textarea(attrs={'rows': 3}), 'explanation': forms.Textarea(attrs={'rows': 2})}
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs); self.style_fields()


class ExamEventForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = ExamEvent
        fields = ['title', 'subject', 'exam_date', 'start_time', 'venue', 'description', 'is_active']
        widgets = {
            'exam_date': forms.DateInput(attrs={'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs); self.style_fields()
