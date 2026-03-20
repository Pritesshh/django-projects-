from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import SignUpForm, LoginForm
from bookings.models import Booking


def login_view(request):
    if request.user.is_authenticated:
        return redirect('transport:landing')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.first_name or user.username}!')
                next_url = request.GET.get('next', '/')
                return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('transport:landing')
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('transport:landing')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = SignUpForm()
    return render(request, 'accounts/signup.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('transport:landing')


@login_required
def dashboard_view(request):
    upcoming_bookings = Booking.objects.filter(
        user=request.user,
        status__in=['CONFIRMED', 'PENDING']
    ).order_by('created_at')[:5]

    total_bookings = Booking.objects.filter(user=request.user).count()
    confirmed_bookings = Booking.objects.filter(user=request.user, status='CONFIRMED').count()
    total_spent = sum(
        b.total_amount for b in Booking.objects.filter(user=request.user, status='CONFIRMED')
    )

    context = {
        'upcoming_bookings': upcoming_bookings,
        'total_bookings': total_bookings,
        'confirmed_bookings': confirmed_bookings,
        'total_spent': total_spent,
    }
    return render(request, 'accounts/dashboard.html', context)


@login_required
def booking_history_view(request):
    bookings = Booking.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'accounts/booking_history.html', {'bookings': bookings})