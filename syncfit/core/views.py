from datetime import date, timedelta, datetime
import calendar as cal_module
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Sum, Count, Q

from .models import (
    Profile, Exercise, WorkoutPlanItem, WorkoutSession, WorkoutSet,
    Habit, HabitLog, Achievement, UserAchievement
)
from .forms import (
    SignUpForm, LoginForm, ProfileForm, ExerciseForm,
    WorkoutPlanItemForm, WorkoutSetForm, HabitForm
)
from .services import (
    compute_workout_streak, compute_best_workout_streak,
    check_and_unlock_achievements, get_weekly_summary,
    compute_total_volume, compute_total_workouts
)


# ── Landing ──────────────────────────────────────────

def landing(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'landing.html')


# ── Auth ─────────────────────────────────────────────

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.create(user=user, level=form.cleaned_data['level'])
            login(request, user)
            messages.success(request, f'Welcome to SyncFit, {user.username}! 🎉')

            # Check achievements on signup
            check_and_unlock_achievements(user)
            return redirect('dashboard')
    else:
        form = SignUpForm()
    return render(request, 'auth/signup.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            messages.success(request, 'Welcome back! 💪')
            return redirect('dashboard')
    else:
        form = LoginForm()
    return render(request, 'auth/login.html', {'form': form})


def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.info(request, 'Logged out successfully.')
    return redirect('landing')


# ── Dashboard ────────────────────────────────────────

@login_required
def dashboard(request):
    user = request.user
    today = date.today()

    # Ensure profile exists
    profile, _ = Profile.objects.get_or_create(user=user, defaults={'level': 'beginner'})

    # Profile update
    if request.method == 'POST' and 'update_level' in request.POST:
        profile_form = ProfileForm(request.POST, instance=profile)
        if profile_form.is_valid():
            profile_form.save()
            messages.success(request, 'Level updated!')
            return redirect('dashboard')
    else:
        profile_form = ProfileForm(instance=profile)

    # Today's data
    today_planned = WorkoutPlanItem.objects.filter(user=user, date=today)
    today_planned_count = today_planned.count()
    today_completed_workouts = today_planned.filter(status='completed').count()
    today_pending_workouts = today_planned_count - today_completed_workouts

    today_sessions = WorkoutSession.objects.filter(user=user, date=today, ended_at__isnull=False)
    today_sessions_count = today_sessions.count()

    # Habits today
    habits = Habit.objects.filter(user=user)
    habits_total = habits.count()
    habits_completed = sum(1 for h in habits if h.is_completed_today())
    habits_pending = habits_total - habits_completed

    # Streaks
    current_streak = compute_workout_streak(user)
    best_streak = compute_best_workout_streak(user)

    # Weekly summary
    weekly = get_weekly_summary(user)

    # Recent activity
    recent_sessions = WorkoutSession.objects.filter(
        user=user, ended_at__isnull=False
    )[:5]

    # Achievements
    total_achievements = Achievement.objects.count()
    unlocked_achievements = UserAchievement.objects.filter(user=user).count()

    # Active session
    active_session = WorkoutSession.objects.filter(
        user=user, started_at__isnull=False, ended_at__isnull=True
    ).first()

    context = {
        'profile': profile,
        'profile_form': profile_form,
        'today_planned_count': today_planned_count,
        'today_completed_workouts': today_completed_workouts,
        'today_pending_workouts': today_pending_workouts,
        'today_sessions_count': today_sessions_count,
        'habits_total': habits_total,
        'habits_completed': habits_completed,
        'habits_pending': habits_pending,
        'current_streak': current_streak,
        'best_streak': best_streak,
        'weekly': weekly,
        'recent_sessions': recent_sessions,
        'total_achievements': total_achievements,
        'unlocked_achievements': unlocked_achievements,
        'active_session': active_session,
    }
    return render(request, 'dashboard/index.html', context)


# ── Exercises ────────────────────────────────────────

@login_required
def exercise_list(request):
    exercises = Exercise.objects.filter(user=request.user)
    muscle_groups = Exercise.MUSCLE_GROUP_CHOICES
    selected_group = request.GET.get('group', '')
    if selected_group:
        exercises = exercises.filter(muscle_group=selected_group)

    profile, _ = Profile.objects.get_or_create(user=request.user, defaults={'level': 'beginner'})

    context = {
        'exercises': exercises,
        'muscle_groups': muscle_groups,
        'selected_group': selected_group,
        'profile': profile,
    }
    return render(request, 'exercises/list.html', context)


@login_required
def exercise_create(request):
    profile, _ = Profile.objects.get_or_create(user=request.user, defaults={'level': 'beginner'})
    if request.method == 'POST':
        form = ExerciseForm(request.POST)
        if form.is_valid():
            exercise = form.save(commit=False)
            exercise.user = request.user
            exercise.save()
            messages.success(request, f'Exercise "{exercise.name}" created!')
            check_and_unlock_achievements(request.user)
            return redirect('exercise_list')
    else:
        form = ExerciseForm()
    return render(request, 'exercises/form.html', {'form': form, 'editing': False})


@login_required
def exercise_edit(request, pk):
    exercise = get_object_or_404(Exercise, pk=pk, user=request.user)
    if request.method == 'POST':
        form = ExerciseForm(request.POST, instance=exercise)
        if form.is_valid():
            form.save()
            messages.success(request, f'Exercise "{exercise.name}" updated!')
            return redirect('exercise_list')
    else:
        form = ExerciseForm(instance=exercise)
    return render(request, 'exercises/form.html', {'form': form, 'editing': True, 'exercise': exercise})


@login_required
def exercise_delete(request, pk):
    exercise = get_object_or_404(Exercise, pk=pk, user=request.user)
    if request.method == 'POST':
        name = exercise.name
        exercise.delete()
        messages.success(request, f'Exercise "{name}" deleted.')
        return redirect('exercise_list')
    return render(request, 'exercises/confirm_delete.html', {'exercise': exercise})


# ── Calendar / Workouts ──────────────────────────────

@login_required
def workout_calendar(request):
    today = date.today()
    year = int(request.GET.get('year', today.year))
    month = int(request.GET.get('month', today.month))

    # Build calendar weeks
    cal = cal_module.Calendar(firstweekday=0)
    weeks = cal.monthdayscalendar(year, month)

    # Get plan items and sessions for this month
    first_day = date(year, month, 1)
    if month == 12:
        last_day = date(year + 1, 1, 1) - timedelta(days=1)
    else:
        last_day = date(year, month + 1, 1) - timedelta(days=1)

    plan_items = WorkoutPlanItem.objects.filter(
        user=request.user, date__gte=first_day, date__lte=last_day
    )
    sessions = WorkoutSession.objects.filter(
        user=request.user, date__gte=first_day, date__lte=last_day,
        ended_at__isnull=False
    )
    habit_logs = HabitLog.objects.filter(
        habit__user=request.user, date__gte=first_day, date__lte=last_day
    )

    # Build day data
    day_data = {}
    for item in plan_items:
        d = item.date.day
        if d not in day_data:
            day_data[d] = {'planned': 0, 'completed': 0, 'sessions': 0, 'habits': False}
        day_data[d]['planned'] += 1
        if item.status == 'completed':
            day_data[d]['completed'] += 1

    for session in sessions:
        d = session.date.day
        if d not in day_data:
            day_data[d] = {'planned': 0, 'completed': 0, 'sessions': 0, 'habits': False}
        day_data[d]['sessions'] += 1

    for log in habit_logs:
        d = log.date.day
        if d not in day_data:
            day_data[d] = {'planned': 0, 'completed': 0, 'sessions': 0, 'habits': False}
        if log.count_completed > 0:
            day_data[d]['habits'] = True

    # Navigation
    prev_month = month - 1
    prev_year = year
    if prev_month < 1:
        prev_month = 12
        prev_year -= 1

    next_month = month + 1
    next_year = year
    if next_month > 12:
        next_month = 1
        next_year += 1

    month_name = cal_module.month_name[month]

    context = {
        'weeks': weeks,
        'year': year,
        'month': month,
        'month_name': month_name,
        'day_data': day_data,
        'prev_year': prev_year,
        'prev_month': prev_month,
        'next_year': next_year,
        'next_month': next_month,
        'today_day': today.day if today.year == year and today.month == month else None,
    }
    return render(request, 'workouts/calendar.html', context)


@login_required
def day_view(request, year, month, day):
    view_date = date(year, month, day)
    user = request.user

    plan_items = WorkoutPlanItem.objects.filter(user=user, date=view_date).select_related('exercise')
    sessions = WorkoutSession.objects.filter(user=user, date=view_date).prefetch_related('sets__exercise')

    # Habits for this day
    habits = Habit.objects.filter(user=user)
    habit_data = []
    for habit in habits:
        log = HabitLog.objects.filter(habit=habit, date=view_date).first()
        habit_data.append({
            'habit': habit,
            'log': log,
            'completed': log.count_completed >= habit.daily_goal_count if log else False,
            'count': log.count_completed if log else 0,
        })

    planned_count = plan_items.count()
    completed_count = plan_items.filter(status='completed').count()
    pending_count = planned_count - completed_count

    # Active session check
    active_session = WorkoutSession.objects.filter(
        user=user, started_at__isnull=False, ended_at__isnull=True
    ).first()

    context = {
        'view_date': view_date,
        'plan_items': plan_items,
        'sessions': sessions,
        'habit_data': habit_data,
        'planned_count': planned_count,
        'completed_count': completed_count,
        'pending_count': pending_count,
        'active_session': active_session,
    }
    return render(request, 'workouts/day_view.html', context)


@login_required
def plan_workout(request, year, month, day):
    plan_date = date(year, month, day)
    user = request.user
    profile, _ = Profile.objects.get_or_create(user=user, defaults={'level': 'beginner'})

    if request.method == 'POST':
        form = WorkoutPlanItemForm(user=user, data=request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.user = user
            item.date = plan_date
            item.save()
            messages.success(request, f'Workout planned for {plan_date}!')
            return redirect('day_view', year=year, month=month, day=day)
    else:
        form = WorkoutPlanItemForm(user=user)

    # Provide defaults based on level
    exercises = Exercise.objects.filter(user=user)

    context = {
        'form': form,
        'plan_date': plan_date,
        'exercises': exercises,
        'profile': profile,
    }
    return render(request, 'workouts/plan_form.html', context)


@login_required
def complete_plan_item(request, pk):
    item = get_object_or_404(WorkoutPlanItem, pk=pk, user=request.user)
    if request.method == 'POST':
        item.status = 'completed'
        item.save()
        messages.success(request, f'"{item.exercise.name}" marked as completed! ✅')
        check_and_unlock_achievements(request.user)
        return redirect('day_view', year=item.date.year, month=item.date.month, day=item.date.day)
    return redirect('day_view', year=item.date.year, month=item.date.month, day=item.date.day)


@login_required
def uncomplete_plan_item(request, pk):
    item = get_object_or_404(WorkoutPlanItem, pk=pk, user=request.user)
    if request.method == 'POST':
        item.status = 'planned'
        item.save()
        messages.info(request, f'"{item.exercise.name}" marked as planned.')
    return redirect('day_view', year=item.date.year, month=item.date.month, day=item.date.day)


@login_required
def delete_plan_item(request, pk):
    item = get_object_or_404(WorkoutPlanItem, pk=pk, user=request.user)
    if request.method == 'POST':
        d = item.date
        item.delete()
        messages.success(request, 'Plan item deleted.')
        return redirect('day_view', year=d.year, month=d.month, day=d.day)
    return redirect('day_view', year=item.date.year, month=item.date.month, day=item.date.day)


# ── Session Timer ────────────────────────────────────

@login_required
def start_session(request):
    if request.method == 'POST':
        user = request.user
        today = date.today()
        # Check for already active session
        active = WorkoutSession.objects.filter(
            user=user, started_at__isnull=False, ended_at__isnull=True
        ).first()
        if active:
            messages.warning(request, 'You already have an active session!')
            return redirect('session_detail', pk=active.pk)

        session = WorkoutSession.objects.create(
            user=user, date=today, started_at=timezone.now()
        )
        messages.success(request, 'Session timer started! ⏱️')
        return redirect('session_detail', pk=session.pk)
    return redirect('dashboard')


@login_required
def stop_session(request, pk):
    session = get_object_or_404(WorkoutSession, pk=pk, user=request.user)
    if request.method == 'POST' and session.is_active:
        session.ended_at = timezone.now()
        delta = session.ended_at - session.started_at
        session.duration_seconds = int(delta.total_seconds())
        session.save()
        messages.success(request, f'Session completed! Duration: {session.duration_display} 🎉')
        check_and_unlock_achievements(request.user)
        return redirect('session_detail', pk=session.pk)
    return redirect('session_detail', pk=session.pk)


@login_required
def session_detail(request, pk):
    session = get_object_or_404(WorkoutSession, pk=pk, user=request.user)
    sets = session.sets.all().select_related('exercise')
    user = request.user

    # Add set form
    if request.method == 'POST' and 'add_set' in request.POST:
        form = WorkoutSetForm(user=user, data=request.POST)
        if form.is_valid():
            ws = form.save(commit=False)
            ws.session = session
            ws.save()
            messages.success(request, 'Set logged!')
            check_and_unlock_achievements(user)
            return redirect('session_detail', pk=session.pk)
    else:
        # Default set_no
        last_set = sets.last()
        initial_set_no = (last_set.set_no + 1) if last_set else 1
        form = WorkoutSetForm(user=user, initial={'set_no': initial_set_no})

    total_volume = session.total_volume

    context = {
        'session': session,
        'sets': sets,
        'form': form,
        'total_volume': total_volume,
    }
    return render(request, 'workouts/session_detail.html', context)


@login_required
def log_session(request):
    """Quick log a completed session (non-timed)."""
    if request.method == 'POST':
        user = request.user
        today = date.today()
        session = WorkoutSession.objects.create(
            user=user, date=today,
            started_at=timezone.now(),
            ended_at=timezone.now(),
            duration_seconds=0,
            notes='Quick log'
        )
        messages.success(request, 'Quick session logged!')
        check_and_unlock_achievements(user)
        return redirect('session_detail', pk=session.pk)
    return redirect('dashboard')


# ── Habits ───────────────────────────────────────────

@login_required
def habit_list(request):
    habits = Habit.objects.filter(user=request.user)
    habit_data = []
    for habit in habits:
        habit_data.append({
            'habit': habit,
            'completed_today': habit.is_completed_today(),
            'today_count': habit.today_count(),
            'streak': habit.current_streak(),
        })
    return render(request, 'habits/list.html', {'habit_data': habit_data})


@login_required
def habit_create(request):
    if request.method == 'POST':
        form = HabitForm(request.POST)
        if form.is_valid():
            habit = form.save(commit=False)
            habit.user = request.user
            habit.save()
            messages.success(request, f'Habit "{habit.name}" created!')
            check_and_unlock_achievements(request.user)
            return redirect('habit_list')
    else:
        form = HabitForm()
    return render(request, 'habits/form.html', {'form': form, 'editing': False})


@login_required
def habit_edit(request, pk):
    habit = get_object_or_404(Habit, pk=pk, user=request.user)
    if request.method == 'POST':
        form = HabitForm(request.POST, instance=habit)
        if form.is_valid():
            form.save()
            messages.success(request, f'Habit "{habit.name}" updated!')
            return redirect('habit_list')
    else:
        form = HabitForm(instance=habit)
    return render(request, 'habits/form.html', {'form': form, 'editing': True, 'habit': habit})


@login_required
def habit_delete(request, pk):
    habit = get_object_or_404(Habit, pk=pk, user=request.user)
    if request.method == 'POST':
        name = habit.name
        habit.delete()
        messages.success(request, f'Habit "{name}" deleted.')
        return redirect('habit_list')
    return render(request, 'habits/confirm_delete.html', {'habit': habit})


@login_required
def habit_checkin(request):
    user = request.user
    today = date.today()
    habits = Habit.objects.filter(user=user)

    if request.method == 'POST':
        for habit in habits:
            field_name = f'habit_{habit.pk}'
            if field_name in request.POST:
                try:
                    count = int(request.POST[field_name])
                except (ValueError, TypeError):
                    count = 0
                log, created = HabitLog.objects.get_or_create(
                    habit=habit, date=today,
                    defaults={'count_completed': count}
                )
                if not created:
                    log.count_completed = count
                    log.save()
        messages.success(request, 'Habits updated for today! ✅')
        check_and_unlock_achievements(user)
        return redirect('habit_checkin')

    habit_data = []
    for habit in habits:
        log = HabitLog.objects.filter(habit=habit, date=today).first()
        habit_data.append({
            'habit': habit,
            'current_count': log.count_completed if log else 0,
            'completed': (log.count_completed >= habit.daily_goal_count) if log else False,
            'streak': habit.current_streak(),
        })

    return render(request, 'habits/checkin.html', {'habit_data': habit_data, 'today': today})


# ── Achievements ─────────────────────────────────────

@login_required
def achievement_list(request):
    user = request.user
    # Trigger check
    newly_unlocked = check_and_unlock_achievements(user)
    for a in newly_unlocked:
        messages.success(request, f'🏆 Achievement Unlocked: {a.title}!')

    achievements = Achievement.objects.all()
    unlocked_ids = set(
        UserAchievement.objects.filter(user=user).values_list('achievement_id', flat=True)
    )

    achievement_data = []
    for a in achievements:
        ua = UserAchievement.objects.filter(user=user, achievement=a).first()
        achievement_data.append({
            'achievement': a,
            'unlocked': a.pk in unlocked_ids,
            'unlocked_at': ua.unlocked_at if ua else None,
        })

    unlocked_count = len(unlocked_ids)
    total_count = achievements.count()

    return render(request, 'achievements/list.html', {
        'achievement_data': achievement_data,
        'unlocked_count': unlocked_count,
        'total_count': total_count,
    })