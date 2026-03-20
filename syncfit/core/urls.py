from django.urls import path
from . import views

urlpatterns = [
    # Landing
    path('', views.landing, name='landing'),

    # Auth
    path('auth/signup/', views.signup_view, name='signup'),
    path('auth/login/', views.login_view, name='login'),
    path('auth/logout/', views.logout_view, name='logout'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Exercises
    path('exercises/', views.exercise_list, name='exercise_list'),
    path('exercises/create/', views.exercise_create, name='exercise_create'),
    path('exercises/<int:pk>/edit/', views.exercise_edit, name='exercise_edit'),
    path('exercises/<int:pk>/delete/', views.exercise_delete, name='exercise_delete'),

    # Calendar & Workouts
    path('calendar/', views.workout_calendar, name='workout_calendar'),
    path('calendar/<int:year>-<int:month>-<int:day>/', views.day_view, name='day_view'),
    path('calendar/<int:year>-<int:month>-<int:day>/plan/', views.plan_workout, name='plan_workout'),
    path('workout/complete/<int:pk>/', views.complete_plan_item, name='complete_plan_item'),
    path('workout/uncomplete/<int:pk>/', views.uncomplete_plan_item, name='uncomplete_plan_item'),
    path('workout/delete/<int:pk>/', views.delete_plan_item, name='delete_plan_item'),

    # Sessions & Timer
    path('session/start/', views.start_session, name='start_session'),
    path('session/<int:pk>/stop/', views.stop_session, name='stop_session'),
    path('session/<int:pk>/', views.session_detail, name='session_detail'),
    path('session/quick-log/', views.log_session, name='log_session'),

    # Habits
    path('habits/', views.habit_list, name='habit_list'),
    path('habits/create/', views.habit_create, name='habit_create'),
    path('habits/<int:pk>/edit/', views.habit_edit, name='habit_edit'),
    path('habits/<int:pk>/delete/', views.habit_delete, name='habit_delete'),
    path('habits/checkin/', views.habit_checkin, name='habit_checkin'),

    # Achievements
    path('achievements/', views.achievement_list, name='achievement_list'),
]