from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from bookings.models import Booking
from .models import Payment
import uuid
import random
import string


@login_required
def payment_view(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id, user=request.user)
    passengers = booking.passengers.all()

    # Calculate fare breakdown
    base_fare = float(booking.total_amount) * 0.85
    taxes = float(booking.total_amount) * 0.12
    service_fee = float(booking.total_amount) * 0.03

    context = {
        'booking': booking,
        'passengers': passengers,
        'base_fare': round(base_fare, 2),
        'taxes': round(taxes, 2),
        'service_fee': round(service_fee, 2),
        'total': float(booking.total_amount),
    }
    return render(request, 'payments/payment.html', context)


@login_required
def process_payment(request, booking_id):
    if request.method != 'POST':
        return redirect('payments:payment', booking_id=booking_id)

    booking = get_object_or_404(Booking, pk=booking_id, user=request.user)
    payment_method = request.POST.get('payment_method', 'UPI')

    # Generate transaction ID
    txn_id = 'TXN' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=12))

    # Create payment (simulated success)
    payment = Payment.objects.create(
        booking=booking,
        user=request.user,
        amount=booking.total_amount,
        payment_method=payment_method,
        status='SUCCESS',
        transaction_id=txn_id,
    )

    # Update booking status
    booking.status = 'CONFIRMED'
    booking.save()

    messages.success(request, 'Payment successful! Your booking is confirmed.')
    return redirect('bookings:confirmation', booking_id=booking.id)