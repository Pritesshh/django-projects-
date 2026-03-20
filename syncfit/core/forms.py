from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import (
    Profile, Exercise, WorkoutPlanItem, WorkoutSession, WorkoutSet,
    Habit, HabitLog
)


class SignUpForm(UserCreationForm):
    LEVEL_CHOICES = Profile.LEVEL_CHOICES

    level = forms.ChoiceField(choices=LEVEL_CHOICES, initial='beginner')

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-input'
            field.widget.attrs['autocomplete'] = 'off'


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-input'


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['level']
        widgets = {
            'level': forms.Select(attrs={'class': 'form-input'}),
        }


class ExerciseForm(forms.ModelForm):
    class Meta:
        model = Exercise
        fields = [
            'name', 'muscle_group', 'equipment', 'unit', 'notes',
            'recommended_weight_beginner', 'recommended_weight_intermediate',
            'recommended_weight_advanced',
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Exercise name'}),
            'muscle_group': forms.Select(attrs={'class': 'form-input'}),
            'equipment': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Barbell, Dumbbell'}),
            'unit': forms.Select(attrs={'class': 'form-input'}),
            'notes': forms.Textarea(attrs={'class': 'form-input', 'rows': 3, 'placeholder': 'Optional notes...'}),
            'recommended_weight_beginner': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.5'}),
            'recommended_weight_intermediate': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.5'}),
            'recommended_weight_advanced': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.5'}),
        }


class WorkoutPlanItemForm(forms.ModelForm):
    class Meta:
        model = WorkoutPlanItem
        fields = ['exercise', 'target_sets', 'target_reps', 'target_weight']
        widgets = {
            'exercise': forms.Select(attrs={'class': 'form-input'}),
            'target_sets': forms.NumberInput(attrs={'class': 'form-input', 'min': '1'}),
            'target_reps': forms.NumberInput(attrs={'class': 'form-input', 'min': '1'}),
            'target_weight': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.5', 'min': '0'}),
        }

    def __init__(self, user=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            self.fields['exercise'].queryset = Exercise.objects.filter(user=user)


class WorkoutSetForm(forms.ModelForm):
    class Meta:
        model = WorkoutSet
        fields = ['exercise', 'set_no', 'reps', 'weight']
        widgets = {
            'exercise': forms.Select(attrs={'class': 'form-input'}),
            'set_no': forms.NumberInput(attrs={'class': 'form-input', 'min': '1'}),
            'reps': forms.NumberInput(attrs={'class': 'form-input', 'min': '0'}),
            'weight': forms.NumberInput(attrs={'class': 'form-input', 'step': '0.5', 'min': '0'}),
        }

    def __init__(self, user=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            self.fields['exercise'].queryset = Exercise.objects.filter(user=user)


class HabitForm(forms.ModelForm):
    class Meta:
        model = Habit
        fields = ['name', 'daily_goal_count']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Habit name'}),
            'daily_goal_count': forms.NumberInput(attrs={'class': 'form-input', 'min': '1'}),
        }