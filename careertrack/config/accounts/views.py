from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods


def register(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip().lower()
        password = request.POST.get("password")
        password_confirm = request.POST.get("password_confirm")

        if not name or not email or not password or not password_confirm:
            messages.error(request, "All fields are required.")
            return redirect("register")

        if password != password_confirm:
            messages.error(request, "Passwords do not match.")
            return redirect("register")

        if User.objects.filter(username=email).exists() or User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return redirect("register")

        User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=name
        )

        messages.success(request, "Registration successful! Please log in.")
        return redirect("login")

    return render(request, "accounts/register.html")


def login_view(request):
    if request.method == "POST":
        email_or_username = request.POST.get("email_or_username", "").strip().lower()
        password = request.POST.get("password", "")

        if not email_or_username or not password:
            messages.error(request, "Please enter both email/username and password.")
            return redirect("login")

        user = authenticate(request, username=email_or_username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, "Logged in successfully.")
            return redirect("dashboard")

        messages.error(request, "Invalid email/username or password.")
        return redirect("login")

    return render(request, "accounts/login.html")


@login_required
def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out.")
    return redirect("home")


@login_required
def profile(request):
    total_applications = request.user.job_applications.count()
    return render(request, "accounts/profile.html", {
        "total_applications": total_applications,
    })


@login_required
@require_http_methods(["POST"])
def change_password(request):
    old_password = request.POST.get("old_password", "")
    new_password = request.POST.get("new_password", "")
    new_password_confirm = request.POST.get("new_password_confirm", "")

    if not old_password or not new_password or not new_password_confirm:
        messages.error(request, "All password fields are required.")
        return redirect("profile")

    if not request.user.check_password(old_password):
        messages.error(request, "Current password is incorrect.")
        return redirect("profile")

    if new_password != new_password_confirm:
        messages.error(request, "New passwords do not match.")
        return redirect("profile")

    request.user.set_password(new_password)
    request.user.save()
    update_session_auth_hash(request, request.user)

    messages.success(request, "Password changed successfully.")
    return redirect("profile")