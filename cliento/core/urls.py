from django.urls import path
from . import views

urlpatterns = [
    # Landing
    path('', views.landing_view, name='landing'),

    # Dashboard
    path('dashboard/', views.dashboard_view, name='dashboard'),

    # Auth
    path('auth/login/', views.login_view, name='login'),
    path('auth/signup/', views.signup_view, name='signup'),
    path('auth/forgot-password/', views.forgot_password_view, name='forgot_password'),
    path('auth/logout/', views.logout_view, name='logout'),

    # Clients
    path('clients/', views.client_list_view, name='client_list'),
    path('clients/add/', views.client_create_view, name='client_create'),
    path('clients/<int:pk>/', views.client_detail_view, name='client_detail'),
    path('clients/<int:pk>/edit/', views.client_edit_view, name='client_edit'),
    path('clients/<int:pk>/delete/', views.client_delete_view, name='client_delete'),

    # Projects
    path('projects/', views.project_list_view, name='project_list'),
    path('projects/create/', views.project_create_view, name='project_create'),
    path('projects/<int:pk>/', views.project_detail_view, name='project_detail'),
    path('projects/<int:pk>/edit/', views.project_edit_view, name='project_edit'),
    path('projects/<int:pk>/delete/', views.project_delete_view, name='project_delete'),

    # Payments
    path('payments/', views.payment_list_view, name='payment_list'),

    # Messages
    path('messages/', views.message_list_view, name='message_list'),

    # Settings
    path('settings/', views.profile_view, name='profile'),
]