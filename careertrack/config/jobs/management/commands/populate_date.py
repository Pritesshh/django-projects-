from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from jobs.models import JobApplication
from datetime import datetime, timedelta
import random

class Command(BaseCommand):
    help = 'Populate database with sample data'

    def handle(self, *args, **options):
        # Create sample user
        if not User.objects.filter(username='demo@example.com').exists():
            user = User.objects.create_user(
                username='demo@example.com',
                email='demo@example.com',
                password='demo123456',
                first_name='John'
            )
            self.stdout.write(self.style.SUCCESS('Created demo user'))
        else:
            user = User.objects.get(username='demo@example.com')

        # Sample data
        companies = [choice[0] for choice in JobApplication.COMPANY_CHOICES]
        categories = [choice[0] for choice in JobApplication.CATEGORY_CHOICES]
        statuses = [choice[0] for choice in JobApplication.STATUS_CHOICES]
        
        jobs_data = [
            ('Senior Software Engineer', 'google', 'software_development', 'San Francisco, CA'),
            ('Product Manager', 'meta', 'product_management', 'Menlo Park, CA'),
            ('Data Scientist', 'amazon', 'data_science', 'Seattle, WA'),
            ('Cloud Architect', 'microsoft', 'cloud_devops', 'Redmond, WA'),
            ('ML Engineer', 'apple', 'ml_ai', 'Cupertino, CA'),
        ]
        
        for title, company, category, location in jobs_data:
            if not JobApplication.objects.filter(
                user=user,
                job_title=title,
                company=company
            ).exists():
                JobApplication.objects.create(
                    user=user,
                    company=company,
                    job_title=title,
                    category=category,
                    location=location,
                    status=random.choice(statuses),
                    date_applied=datetime.now().date() - timedelta(days=random.randint(1, 30)),
                    salary_range='$100k - $150k',
                    recruiter_name='John Doe',
                    recruiter_email='recruiter@company.com'
                )
        
        self.stdout.write(self.style.SUCCESS('Sample data created successfully'))