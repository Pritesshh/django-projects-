from django.contrib import admin
from .models import (
    Profile, Exercise, WorkoutPlanItem, WorkoutSession, WorkoutSet,
    Habit, HabitLog, Achievement, UserAchievement
)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'level', 'created_at']


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'muscle_group', 'unit']
    list_filter = ['muscle_group', 'unit']


@admin.register(WorkoutPlanItem)
class WorkoutPlanItemAdmin(admin.ModelAdmin):
    list_display = ['user', 'date', 'exercise', 'status']
    list_filter = ['status', 'date']


@admin.register(WorkoutSession)
class WorkoutSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'date', 'duration_seconds', 'started_at', 'ended_at']
    list_filter = ['date']


@admin.register(WorkoutSet)
class WorkoutSetAdmin(admin.ModelAdmin):
    list_display = ['session', 'exercise', 'set_no', 'reps', 'weight']


@admin.register(Habit)
class HabitAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'daily_goal_count']


@admin.register(HabitLog)
class HabitLogAdmin(admin.ModelAdmin):
    list_display = ['habit', 'date', 'count_completed']
    list_filter = ['date']


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ['key', 'title', 'icon']


@admin.register(UserAchievement)
class UserAchievementAdmin(admin.ModelAdmin):
    list_display = ['user', 'achievement', 'unlocked_at']