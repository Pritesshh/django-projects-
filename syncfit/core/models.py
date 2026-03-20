from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta, date


class Profile(models.Model):
    LEVEL_CHOICES = [
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default='beginner')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} ({self.get_level_display()})"


class Exercise(models.Model):
    MUSCLE_GROUP_CHOICES = [
        ('chest', 'Chest'),
        ('back', 'Back'),
        ('shoulders', 'Shoulders'),
        ('biceps', 'Biceps'),
        ('triceps', 'Triceps'),
        ('legs', 'Legs'),
        ('glutes', 'Glutes'),
        ('core', 'Core'),
        ('cardio', 'Cardio'),
        ('full_body', 'Full Body'),
        ('other', 'Other'),
    ]
    UNIT_CHOICES = [
        ('reps', 'Reps'),
        ('seconds', 'Seconds'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='exercises')
    name = models.CharField(max_length=200)
    muscle_group = models.CharField(max_length=20, choices=MUSCLE_GROUP_CHOICES)
    equipment = models.CharField(max_length=200, blank=True, default='')
    unit = models.CharField(max_length=10, choices=UNIT_CHOICES, default='reps')
    notes = models.TextField(blank=True, default='')
    recommended_weight_beginner = models.FloatField(default=0, help_text='kg')
    recommended_weight_intermediate = models.FloatField(default=0, help_text='kg')
    recommended_weight_advanced = models.FloatField(default=0, help_text='kg')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['muscle_group', 'name']

    def __str__(self):
        return f"{self.name} ({self.get_muscle_group_display()})"

    def recommended_weight_for_level(self, level):
        mapping = {
            'beginner': self.recommended_weight_beginner,
            'intermediate': self.recommended_weight_intermediate,
            'advanced': self.recommended_weight_advanced,
        }
        return mapping.get(level, 0)

    def default_sets_for_level(self, level):
        mapping = {'beginner': 3, 'intermediate': 4, 'advanced': 5}
        return mapping.get(level, 3)

    def default_reps_for_level(self, level):
        mapping = {'beginner': 8, 'intermediate': 10, 'advanced': 12}
        return mapping.get(level, 8)


class WorkoutPlanItem(models.Model):
    STATUS_CHOICES = [
        ('planned', 'Planned'),
        ('completed', 'Completed'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='workout_plan_items')
    date = models.DateField()
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE)
    target_sets = models.PositiveIntegerField(default=3)
    target_reps = models.PositiveIntegerField(default=10)
    target_weight = models.FloatField(default=0, help_text='kg')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='planned')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['date', 'created_at']

    def __str__(self):
        return f"{self.exercise.name} on {self.date} ({self.status})"


class WorkoutSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='workout_sessions')
    date = models.DateField(default=date.today)
    started_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    duration_seconds = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"Session on {self.date} ({self.duration_display})"

    @property
    def duration_display(self):
        if self.duration_seconds == 0:
            return "In progress"
        mins, secs = divmod(self.duration_seconds, 60)
        hrs, mins = divmod(mins, 60)
        if hrs:
            return f"{hrs}h {mins}m {secs}s"
        if mins:
            return f"{mins}m {secs}s"
        return f"{secs}s"

    @property
    def is_active(self):
        return self.started_at is not None and self.ended_at is None

    @property
    def total_volume(self):
        total = 0
        for ws in self.sets.all():
            total += ws.reps * ws.weight
        return total


class WorkoutSet(models.Model):
    session = models.ForeignKey(WorkoutSession, on_delete=models.CASCADE, related_name='sets')
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE)
    set_no = models.PositiveIntegerField(default=1)
    reps = models.PositiveIntegerField(default=0)
    weight = models.FloatField(default=0, help_text='kg')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['session', 'exercise', 'set_no']

    def __str__(self):
        return f"Set {self.set_no}: {self.exercise.name} {self.reps}x{self.weight}kg"


class Habit(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='habits')
    name = models.CharField(max_length=200)
    daily_goal_count = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def is_completed_today(self):
        today = date.today()
        log = self.logs.filter(date=today).first()
        return log is not None and log.count_completed >= self.daily_goal_count

    def today_count(self):
        today = date.today()
        log = self.logs.filter(date=today).first()
        return log.count_completed if log else 0

    def current_streak(self):
        streak = 0
        check_date = date.today()
        log = self.logs.filter(date=check_date).first()
        if not log or log.count_completed < self.daily_goal_count:
            check_date -= timedelta(days=1)

        while True:
            log = self.logs.filter(date=check_date).first()
            if log and log.count_completed >= self.daily_goal_count:
                streak += 1
                check_date -= timedelta(days=1)
            else:
                break
        return streak


class HabitLog(models.Model):
    habit = models.ForeignKey(Habit, on_delete=models.CASCADE, related_name='logs')
    date = models.DateField()
    count_completed = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ['habit', 'date']
        ordering = ['-date']

    def __str__(self):
        return f"{self.habit.name} on {self.date}: {self.count_completed}"


class Achievement(models.Model):
    key = models.CharField(max_length=100, unique=True)
    title = models.CharField(max_length=200)
    description = models.TextField()
    icon = models.CharField(max_length=10, default='🏆')
    threshold = models.PositiveIntegerField(default=1, help_text='Value needed to unlock')

    class Meta:
        ordering = ['title']

    def __str__(self):
        return self.title


class UserAchievement(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='achievements')
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE)
    unlocked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'achievement']

    def __str__(self):
        return f"{self.user.username}: {self.achievement.title}"