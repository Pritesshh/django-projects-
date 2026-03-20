from django.db import models
from django.contrib.auth.models import User
from django.core.validators import FileExtensionValidator
import uuid


class JobApplication(models.Model):
    STATUS_CHOICES = [
        ('applied', 'Applied'),
        ('viewed', 'Application Viewed'),
        ('interview_scheduled', 'Interview Scheduled'),
        ('technical_interview', 'Technical Interview'),
        ('hr_interview', 'HR Interview'),
        ('offer_received', 'Offer Received'),
        ('rejected', 'Rejected'),
        ('accepted', 'Accepted'),
    ]

    CATEGORY_CHOICES = [
        ('software_development', 'Software Development'),
        ('data_science', 'Data Science'),
        ('ml_ai', 'Machine Learning / AI'),
        ('cybersecurity', 'Cybersecurity'),
        ('cloud_devops', 'Cloud / DevOps'),
        ('web_development', 'Web Development'),
        ('mobile_app', 'Mobile App Development'),
        ('ui_ux', 'UI / UX Design'),
        ('product_management', 'Product Management'),
        ('digital_marketing', 'Digital Marketing'),
        ('business_analyst', 'Business Analyst'),
        ('it_support', 'IT Support'),
        ('qa_testing', 'QA / Testing'),
        ('game_development', 'Game Development'),
        ('embedded_systems', 'Embedded Systems'),
    ]

    COMPANY_CHOICES = [
        ('google', 'Google'),
        ('microsoft', 'Microsoft'),
        ('amazon', 'Amazon'),
        ('meta', 'Meta'),
        ('apple', 'Apple'),
        ('netflix', 'Netflix'),
        ('tesla', 'Tesla'),
        ('adobe', 'Adobe'),
        ('ibm', 'IBM'),
        ('intel', 'Intel'),
        ('infosys', 'Infosys'),
        ('tcs', 'Tata Consultancy Services'),
        ('wipro', 'Wipro'),
        ('accenture', 'Accenture'),
        ('capgemini', 'Capgemini'),
        ('oracle', 'Oracle'),
        ('salesforce', 'Salesforce'),
        ('paypal', 'PayPal'),
        ('uber', 'Uber'),
        ('airbnb', 'Airbnb'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='job_applications')
    company = models.CharField(max_length=100, choices=COMPANY_CHOICES)
    job_title = models.CharField(max_length=150)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    location = models.CharField(max_length=150)
    job_link = models.URLField(blank=True, null=True)
    salary_range = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='applied')
    date_applied = models.DateField()
    next_interview_date = models.DateField(blank=True, null=True)
    recruiter_name = models.CharField(max_length=150, blank=True, null=True)
    recruiter_email = models.EmailField(blank=True, null=True)
    resume = models.FileField(
        upload_to='resumes/%Y/%m/',
        blank=True,
        null=True,
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'doc', 'docx'])]
    )
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date_applied', '-created_at']

    def __str__(self):
        return f"{self.job_title} at {self.get_company_display()}"

    @property
    def company_name(self):
        return self.get_company_display()

    def get_status_color(self):
        colors = {
            'applied': '#6366F1',
            'viewed': '#3B82F6',
            'interview_scheduled': '#F59E0B',
            'technical_interview': '#EC4899',
            'hr_interview': '#8B5CF6',
            'offer_received': '#10B981',
            'rejected': '#EF4444',
            'accepted': '#06B6D4',
        }
        return colors.get(self.status, '#6B7280')