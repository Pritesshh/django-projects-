from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404

from .models import JobApplication
from .forms import JobApplicationForm


def home(request):
    companies = [
        {"slug": "google", "name": "Google"},
        {"slug": "microsoft", "name": "Microsoft"},
        {"slug": "amazon", "name": "Amazon"},
        {"slug": "meta", "name": "Meta"},
        {"slug": "apple", "name": "Apple"},
        {"slug": "netflix", "name": "Netflix"},
        {"slug": "tesla", "name": "Tesla"},
        {"slug": "adobe", "name": "Adobe"},
        {"slug": "ibm", "name": "IBM"},
        {"slug": "intel", "name": "Intel"},
        {"slug": "infosys", "name": "Infosys"},
        {"slug": "tcs", "name": "Tata Consultancy Services"},
        {"slug": "wipro", "name": "Wipro"},
        {"slug": "accenture", "name": "Accenture"},
        {"slug": "capgemini", "name": "Capgemini"},
        {"slug": "oracle", "name": "Oracle"},
        {"slug": "salesforce", "name": "Salesforce"},
        {"slug": "paypal", "name": "PayPal"},
        {"slug": "uber", "name": "Uber"},
        {"slug": "airbnb", "name": "Airbnb"},
    ]
    return render(request, "jobs/home.html", {"companies": companies})


@login_required
def dashboard(request):
    applications = JobApplication.objects.filter(user=request.user).order_by("-date_applied", "-created_at")

    total_applications = applications.count()
    interviews = applications.filter(
        Q(status="interview_scheduled") |
        Q(status="technical_interview") |
        Q(status="hr_interview")
    ).count()
    offers = applications.filter(status="offer_received").count()
    rejected = applications.filter(status="rejected").count()

    jobs = applications[:5]

    return render(request, "jobs/dashboard.html", {
        "total_applications": total_applications,
        "interviews": interviews,
        "offers": offers,
        "rejected": rejected,
        "jobs": jobs,
    })


@login_required
def applications_list(request):
    qs = JobApplication.objects.filter(user=request.user).order_by("-date_applied", "-created_at")

    company = request.GET.get("company") or ""
    category = request.GET.get("category") or ""
    status = request.GET.get("status") or ""
    date_from = request.GET.get("date_from") or ""
    date_to = request.GET.get("date_to") or ""

    if company:
        qs = qs.filter(company=company)
    if category:
        qs = qs.filter(category=category)
    if status:
        qs = qs.filter(status=status)
    if date_from:
        qs = qs.filter(date_applied__gte=date_from)
    if date_to:
        qs = qs.filter(date_applied__lte=date_to)

    return render(request, "jobs/applications_list.html", {
        "applications": qs,
        "companies": JobApplication.COMPANY_CHOICES,
        "categories": JobApplication.CATEGORY_CHOICES,
        "statuses": JobApplication.STATUS_CHOICES,
    })


@login_required
def add_application(request):
    if request.method == "POST":
        form = JobApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.user = request.user
            obj.save()
            messages.success(request, "Application added successfully.")
            return redirect("applications_list")
        messages.error(request, "Please fix the errors below.")
    else:
        form = JobApplicationForm()

    return render(request, "jobs/add_application.html", {"form": form})


@login_required
def application_detail(request, pk):
    application = get_object_or_404(JobApplication, pk=pk, user=request.user)
    return render(request, "jobs/application_detail.html", {"application": application})


@login_required
def edit_application(request, pk):
    application = get_object_or_404(JobApplication, pk=pk, user=request.user)

    if request.method == "POST":
        form = JobApplicationForm(request.POST, request.FILES, instance=application)
        if form.is_valid():
            form.save()
            messages.success(request, "Application updated successfully.")
            return redirect("job_detail", pk=application.pk)
        messages.error(request, "Please fix the errors below.")
    else:
        form = JobApplicationForm(instance=application)

    return render(request, "jobs/edit_application.html", {
        "form": form,
        "application": application,
    })


@login_required
def delete_application(request, pk):
    application = get_object_or_404(JobApplication, pk=pk, user=request.user)

    if request.method == "POST":
        application.delete()
        messages.success(request, "Application deleted.")
        return redirect("applications_list")

    return render(request, "jobs/confirm_delete.html", {"application": application})