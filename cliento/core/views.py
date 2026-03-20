from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import timedelta
from .models import Client, Project, Task, ProjectFile, Payment, Message, UserProfile
from .forms import (
    LoginForm, SignupForm, ForgotPasswordForm, ClientForm, ProjectForm,
    TaskForm, FileUploadForm, PaymentForm, MessageForm, UserProfileForm, ChangePasswordForm
)


# ── AUTH VIEWS ──────────────────────────────────────────
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = LoginForm()
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password']
            )
            if user:
                login(request, user)
                return redirect('dashboard')
            else:
                messages.error(request, 'Invalid credentials.')
    return render(request, 'auth/login.html', {'form': form})


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = SignupForm()
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user)
            login(request, user)
            return redirect('dashboard')
    return render(request, 'auth/signup.html', {'form': form})


def forgot_password_view(request):
    form = ForgotPasswordForm()
    sent = False
    if request.method == 'POST':
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():
            sent = True
            messages.success(request, 'Password reset link sent to your email.')
    return render(request, 'auth/forgot_password.html', {'form': form, 'sent': sent})


def logout_view(request):
    logout(request)
    return redirect('login')

def landing_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'landing.html')


# ── DASHBOARD ───────────────────────────────────────────
@login_required
def dashboard_view(request):
    user = request.user
    total_earnings = Payment.objects.filter(user=user, status='paid').aggregate(Sum('amount'))['amount__sum'] or 0
    pending_payments = Payment.objects.filter(user=user, status='pending').aggregate(Sum('amount'))['amount__sum'] or 0
    active_projects = Project.objects.filter(user=user).exclude(status='completed').count()
    total_clients = Client.objects.filter(user=user).count()
    completed_projects = Project.objects.filter(user=user, status='completed').count()
    total_tasks = Task.objects.filter(project__user=user).count()
    completed_tasks = Task.objects.filter(project__user=user, is_completed=True).count()

    upcoming_deadlines = Project.objects.filter(
        user=user,
        deadline__gte=timezone.now().date(),
        deadline__lte=timezone.now().date() + timedelta(days=14)
    ).exclude(status='completed').order_by('deadline')[:5]

    recent_projects = Project.objects.filter(user=user).order_by('-updated_at')[:5]
    recent_payments = Payment.objects.filter(user=user).order_by('-date')[:5]
    recent_messages = Message.objects.filter(user=user).order_by('-created_at')[:5]

    context = {
        'total_earnings': total_earnings,
        'pending_payments': pending_payments,
        'active_projects': active_projects,
        'total_clients': total_clients,
        'completed_projects': completed_projects,
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'upcoming_deadlines': upcoming_deadlines,
        'recent_projects': recent_projects,
        'recent_payments': recent_payments,
        'recent_messages': recent_messages,
    }
    return render(request, 'dashboard.html', context)


# ── CLIENT VIEWS ───────────
# 
# ─────────────────────────────
@login_required
def client_list_view(request):
    clients = Client.objects.filter(user=request.user)
    search = request.GET.get('search', '')
    if search:
        clients = clients.filter(
            Q(company_name__icontains=search) | Q(contact_person__icontains=search)
        )
    return render(request, 'clients/client_list.html', {'clients': clients, 'search': search})


@login_required
def client_create_view(request):
    form = ClientForm()
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            client = form.save(commit=False)
            client.user = request.user
            client.save()
            messages.success(request, 'Client added successfully!')
            return redirect('client_list')
    return render(request, 'clients/client_form.html', {'form': form, 'title': 'Add Client'})


@login_required
def client_edit_view(request, pk):
    client = get_object_or_404(Client, pk=pk, user=request.user)
    form = ClientForm(instance=client)
    if request.method == 'POST':
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            form.save()
            messages.success(request, 'Client updated successfully!')
            return redirect('client_detail', pk=pk)
    return render(request, 'clients/client_form.html', {'form': form, 'title': 'Edit Client'})


@login_required
def client_delete_view(request, pk):
    client = get_object_or_404(Client, pk=pk, user=request.user)
    if request.method == 'POST':
        client.delete()
        messages.success(request, 'Client deleted successfully!')
        return redirect('client_list')
    return redirect('client_list')


@login_required
def client_detail_view(request, pk):
    client = get_object_or_404(Client, pk=pk, user=request.user)
    projects = client.projects.all()
    payments = client.payments.all()
    return render(request, 'clients/client_detail.html', {
        'client': client, 'projects': projects, 'payments': payments
    })


# ── PROJECT VIEWS ───────────────────────────────────────
@login_required
def project_list_view(request):
    projects = Project.objects.filter(user=request.user)
    status_filter = request.GET.get('status', '')
    search = request.GET.get('search', '')
    if status_filter:
        projects = projects.filter(status=status_filter)
    if search:
        projects = projects.filter(name__icontains=search)
    return render(request, 'projects/project_list.html', {
        'projects': projects, 'status_filter': status_filter, 'search': search
    })


@login_required
def project_create_view(request):
    form = ProjectForm(user=request.user)
    if request.method == 'POST':
        form = ProjectForm(request.user, request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.user = request.user
            project.save()
            messages.success(request, 'Project created successfully!')
            return redirect('project_detail', pk=project.pk)
    return render(request, 'projects/project_form.html', {'form': form, 'title': 'Create Project'})


@login_required
def project_edit_view(request, pk):
    project = get_object_or_404(Project, pk=pk, user=request.user)
    form = ProjectForm(request.user, instance=project)
    if request.method == 'POST':
        form = ProjectForm(request.user, request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, 'Project updated successfully!')
            return redirect('project_detail', pk=pk)
    return render(request, 'projects/project_form.html', {'form': form, 'title': 'Edit Project'})


@login_required
def project_delete_view(request, pk):
    project = get_object_or_404(Project, pk=pk, user=request.user)
    if request.method == 'POST':
        project.delete()
        messages.success(request, 'Project deleted successfully!')
        return redirect('project_list')
    return redirect('project_list')


@login_required
def project_detail_view(request, pk):
    project = get_object_or_404(Project, pk=pk, user=request.user)
    tasks = project.tasks.all()
    files = project.files.all()
    task_form = TaskForm()
    file_form = FileUploadForm()

    if request.method == 'POST':
        if 'add_task' in request.POST:
            task_form = TaskForm(request.POST)
            if task_form.is_valid():
                task = task_form.save(commit=False)
                task.project = project
                task.save()
                # Update progress
                total = project.tasks.count()
                done = project.tasks.filter(is_completed=True).count()
                project.progress = int((done / total) * 100) if total > 0 else 0
                project.save()
                return redirect('project_detail', pk=pk)
        elif 'upload_file' in request.POST:
            file_form = FileUploadForm(request.POST, request.FILES)
            if file_form.is_valid():
                f = file_form.save(commit=False)
                f.project = project
                f.save()
                return redirect('project_detail', pk=pk)
        elif 'toggle_task' in request.POST:
            task_id = request.POST.get('task_id')
            task = get_object_or_404(Task, pk=task_id, project=project)
            task.is_completed = not task.is_completed
            task.save()
            total = project.tasks.count()
            done = project.tasks.filter(is_completed=True).count()
            project.progress = int((done / total) * 100) if total > 0 else 0
            project.save()
            return redirect('project_detail', pk=pk)
        elif 'delete_task' in request.POST:
            task_id = request.POST.get('task_id')
            task = get_object_or_404(Task, pk=task_id, project=project)
            task.delete()
            total = project.tasks.count()
            done = project.tasks.filter(is_completed=True).count()
            project.progress = int((done / total) * 100) if total > 0 else 0
            project.save()
            return redirect('project_detail', pk=pk)

    return render(request, 'projects/project_detail.html', {
        'project': project, 'tasks': tasks, 'files': files,
        'task_form': task_form, 'file_form': file_form,
    })


# ── PAYMENT VIEWS ───────────────────────────────────────
@login_required
def payment_list_view(request):
    payments = Payment.objects.filter(user=request.user)
    client_filter = request.GET.get('client', '')
    status_filter = request.GET.get('status', '')
    if client_filter:
        payments = payments.filter(client_id=client_filter)
    if status_filter:
        payments = payments.filter(status=status_filter)

    clients = Client.objects.filter(user=request.user)
    form = PaymentForm(user=request.user)

    if request.method == 'POST':
        form = PaymentForm(request.user, request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.user = request.user
            payment.save()
            messages.success(request, 'Payment recorded successfully!')
            return redirect('payment_list')

    total_paid = payments.filter(status='paid').aggregate(Sum('amount'))['amount__sum'] or 0
    total_pending = payments.filter(status='pending').aggregate(Sum('amount'))['amount__sum'] or 0

    return render(request, 'payments/payment_list.html', {
        'payments': payments, 'clients': clients, 'form': form,
        'client_filter': client_filter, 'status_filter': status_filter,
        'total_paid': total_paid, 'total_pending': total_pending,
    })


# ── MESSAGE VIEWS ───────────────────────────────────────
@login_required
def message_list_view(request):
    clients = Client.objects.filter(user=request.user)
    selected_client_id = request.GET.get('client', '')
    selected_client = None
    chat_messages = []
    form = MessageForm()

    if selected_client_id:
        selected_client = get_object_or_404(Client, pk=selected_client_id, user=request.user)
        chat_messages = Message.objects.filter(user=request.user, client=selected_client)

        if request.method == 'POST':
            form = MessageForm(request.POST)
            if form.is_valid():
                msg = form.save(commit=False)
                msg.user = request.user
                msg.client = selected_client
                msg.save()
                return redirect(f'/messages/?client={selected_client_id}')

    return render(request, 'messages/message_list.html', {
        'clients': clients, 'selected_client': selected_client,
        'chat_messages': chat_messages, 'form': form,
        'selected_client_id': selected_client_id,
    })


# ── SETTINGS / PROFILE ─────────────────────────────────
@login_required
def profile_view(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    profile_form = UserProfileForm(instance=profile, initial={
        'first_name': request.user.first_name,
        'last_name': request.user.last_name,
        'email': request.user.email,
    })
    password_form = ChangePasswordForm()

    if request.method == 'POST':
        if 'update_profile' in request.POST:
            profile_form = UserProfileForm(request.POST, request.FILES, instance=profile)
            if profile_form.is_valid():
                profile_form.save()
                request.user.first_name = profile_form.cleaned_data['first_name']
                request.user.last_name = profile_form.cleaned_data['last_name']
                request.user.email = profile_form.cleaned_data['email']
                request.user.save()
                messages.success(request, 'Profile updated successfully!')
                return redirect('profile')
        elif 'change_password' in request.POST:
            password_form = ChangePasswordForm(request.POST)
            if password_form.is_valid():
                if request.user.check_password(password_form.cleaned_data['current_password']):
                    request.user.set_password(password_form.cleaned_data['new_password'])
                    request.user.save()
                    login(request, request.user)
                    messages.success(request, 'Password changed successfully!')
                    return redirect('profile')
                else:
                    messages.error(request, 'Current password is incorrect.')

    return render(request, 'settings/profile.html', {
        'profile_form': profile_form, 'password_form': password_form, 'profile': profile,
    })