from django import forms
from .models import JobApplication


class JobApplicationForm(forms.ModelForm):
    class Meta:
        model = JobApplication
        fields = [
            'company',
            'job_title',
            'category',
            'location',
            'job_link',
            'salary_range',
            'status',
            'date_applied',
            'next_interview_date',
            'recruiter_name',
            'recruiter_email',
            'resume',
            'notes',
        ]
        widgets = {
            'company': forms.Select(attrs={'class': 'form-control'}),
            'job_title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'E.g., Senior Software Engineer'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'E.g., San Francisco, CA'}),
            'job_link': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://...'}),
            'salary_range': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'E.g., $120k - $150k'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'date_applied': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'next_interview_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'recruiter_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Recruiter name'}),
            'recruiter_email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'recruiter@company.com'}),
            'resume': forms.ClearableFileInput(attrs={'class': 'form-control', 'accept': '.pdf,.doc,.docx'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Add any notes...'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        status = cleaned_data.get("status")
        next_interview_date = cleaned_data.get("next_interview_date")
        recruiter_email = cleaned_data.get("recruiter_email")

        interview_statuses = ["interview_scheduled", "technical_interview", "hr_interview"]

        if status in interview_statuses and not next_interview_date:
            self.add_error("next_interview_date", "Please provide the next interview date for interview stages.")

        if recruiter_email and "@" not in recruiter_email:
            self.add_error("recruiter_email", "Enter a valid recruiter email address.")

        return cleaned_data