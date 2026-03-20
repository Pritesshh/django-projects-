from datetime import date, timedelta
from django.utils import timezone
from django.db.models import Sum, Count
from .models import (
    WorkoutSession, WorkoutSet, WorkoutPlanItem,
    Habit, HabitLog, Achievement, UserAchievement
)


def compute_workout_streak(user):
    """Compute current consecutive-day workout streak."""
    streak = 0
    check_date = date.today()

    # Check today first
    has_today = WorkoutSession.objects.filter(
        user=user, date=check_date, ended_at__isnull=False
    ).exists()

    if not has_today:
        check_date -= timedelta(days=1)

    while True:
        has_session = WorkoutSession.objects.filter(
            user=user, date=check_date, ended_at__isnull=False
        ).exists()
        if has_session:
            streak += 1
            check_date -= timedelta(days=1)
        else:
            break
    return streak


def compute_best_workout_streak(user):
    """Compute the best consecutive-day workout streak ever."""
    sessions = WorkoutSession.objects.filter(
        user=user, ended_at__isnull=False
    ).values_list('date', flat=True).distinct().order_by('date')

    dates = sorted(set(sessions))
    if not dates:
        return 0

    best = 1
    current = 1
    for i in range(1, len(dates)):
        if dates[i] - dates[i-1] == timedelta(days=1):
            current += 1
            best = max(best, current)
        else:
            current = 1
    return best


def compute_total_volume(user):
    """Total volume (reps * weight) across all workout sets."""
    result = WorkoutSet.objects.filter(
        session__user=user
    ).aggregate(
        total=Sum('weight')  # We'll compute properly
    )
    # Actually compute reps * weight
    sets = WorkoutSet.objects.filter(session__user=user)
    total = sum(s.reps * s.weight for s in sets)
    return total


def compute_total_workouts(user):
    """Total completed workout sessions."""
    return WorkoutSession.objects.filter(
        user=user, ended_at__isnull=False
    ).count()


def compute_today_completed_habits(user):
    """Count habits completed today."""
    today = date.today()
    count = 0
    for habit in Habit.objects.filter(user=user):
        log = HabitLog.objects.filter(habit=habit, date=today).first()
        if log and log.count_completed >= habit.daily_goal_count:
            count += 1
    return count


def check_and_unlock_achievements(user):
    """Check all achievements and unlock any that are now met."""
    achievements = Achievement.objects.all()
    unlocked_keys = set(
        UserAchievement.objects.filter(user=user).values_list(
            'achievement__key', flat=True
        )
    )

    total_workouts = compute_total_workouts(user)
    current_streak = compute_workout_streak(user)
    best_streak = compute_best_workout_streak(user)
    total_volume = compute_total_volume(user)
    today_habits = compute_today_completed_habits(user)
    total_exercises = user.exercises.count()
    total_habits = user.habits.count()

    checks = {
        'first_workout': total_workouts >= 1,
        'ten_workouts': total_workouts >= 10,
        'twenty_five_workouts': total_workouts >= 25,
        'fifty_workouts': total_workouts >= 50,
        'hundred_workouts': total_workouts >= 100,
        'streak_3': best_streak >= 3,
        'streak_7': best_streak >= 7,
        'streak_14': best_streak >= 14,
        'streak_30': best_streak >= 30,
        'volume_500': total_volume >= 500,
        'volume_1000': total_volume >= 1000,
        'volume_5000': total_volume >= 5000,
        'volume_10000': total_volume >= 10000,
        'habits_5_today': today_habits >= 5,
        'habits_3_today': today_habits >= 3,
        'first_habit': total_habits >= 1,
        'five_exercises': total_exercises >= 5,
        'ten_exercises': total_exercises >= 10,
    }

    newly_unlocked = []
    for achievement in achievements:
        if achievement.key in unlocked_keys:
            continue
        if checks.get(achievement.key, False):
            UserAchievement.objects.create(user=user, achievement=achievement)
            newly_unlocked.append(achievement)

    return newly_unlocked


def get_weekly_summary(user):
    """Get summary for the current week (Mon-Sun)."""
    today = date.today()
    start_of_week = today - timedelta(days=today.weekday())
    end_of_week = start_of_week + timedelta(days=6)

    workouts_completed = WorkoutSession.objects.filter(
        user=user, date__gte=start_of_week, date__lte=end_of_week,
        ended_at__isnull=False
    ).count()

    workouts_planned = WorkoutPlanItem.objects.filter(
        user=user, date__gte=start_of_week, date__lte=end_of_week
    ).count()

    # Volume this week
    sets = WorkoutSet.objects.filter(
        session__user=user,
        session__date__gte=start_of_week,
        session__date__lte=end_of_week
    )
    weekly_volume = sum(s.reps * s.weight for s in sets)

    # Habits completed this week
    habits_completed_days = 0
    for d in range(7):
        day = start_of_week + timedelta(days=d)
        if day > today:
            break
        all_done = True
        habits = Habit.objects.filter(user=user)
        if not habits.exists():
            break
        for habit in habits:
            log = HabitLog.objects.filter(habit=habit, date=day).first()
            if not log or log.count_completed < habit.daily_goal_count:
                all_done = False
                break
        if all_done and habits.exists():
            habits_completed_days += 1

    return {
        'workouts_completed': workouts_completed,
        'workouts_planned': workouts_planned,
        'weekly_volume': weekly_volume,
        'habits_completed_days': habits_completed_days,
        'start_of_week': start_of_week,
        'end_of_week': end_of_week,
    }