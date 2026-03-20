from django.urls import path
from . import views

app_name = 'transport'

urlpatterns = [
    path('', views.landing_view, name='landing'),
    path('search/', views.search_results_view, name='search_results'),
    path('transport/<uuid:pk>/', views.transport_detail_view, name='detail'),
    path('api/search/', views.api_search, name='api_search'),
]