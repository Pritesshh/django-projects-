from django.urls import path
from . import views

urlpatterns = [
    # Public
    path('', views.landing_page, name='landing'),
    path('about/', views.about_page, name='about'),
    path('features/', views.features_page, name='features'),
    path('contact/', views.contact_page, name='contact'),

    # Auth
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard
    path('dashboard/', views.dashboard_view, name='dashboard'),

    # Papers
    path('upload/', views.upload_paper, name='upload'),
    path('library/', views.paper_library, name='library'),
    path('paper/<int:pk>/', views.paper_detail, name='paper_detail'),
    path('paper/<int:pk>/edit/', views.paper_edit, name='paper_edit'),
    path('paper/<int:pk>/delete/', views.paper_delete, name='paper_delete'),

    # Notes
    path('note/<int:pk>/delete/', views.delete_note, name='delete_note'),

    # Tags
    path('tags/', views.tags_page, name='tags'),

    # Profile
    path('profile/', views.profile_view, name='profile'),
]