from django.urls import path
from . import views

app_name = 'bookings'

urlpatterns = [
    path('seat-selection/<uuid:transport_id>/', views.seat_selection_view, name='seat_selection'),
    path('passenger-details/<uuid:transport_id>/', views.passenger_details_view, name='passenger_details'),
    path('confirmation/<uuid:booking_id>/', views.confirmation_view, name='confirmation'),
]