from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('payment/<uuid:booking_id>/', views.payment_view, name='payment'),
    path('process/<uuid:booking_id>/', views.process_payment, name='process_payment'),
]