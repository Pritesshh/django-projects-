from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("applications/", views.applications_list, name="applications_list"),
    path("applications/add/", views.add_application, name="add_application"),
    path("applications/<uuid:pk>/", views.application_detail, name="job_detail"),
    path("applications/<uuid:pk>/edit/", views.edit_application, name="edit_job"),
    path("applications/<uuid:pk>/delete/", views.delete_application, name="delete_job"),
]