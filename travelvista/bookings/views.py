from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from transport.models import Transport, Seat
from .models import Booking, Passenger
import json


@login_required
def seat_selection_view(request, transport_id):
    transport = get_object_or_404(Transport, pk=transport_id)
    seats = transport.seats.all()

    seat_grid = []
    rows = transport.total_seats // 4
    for row in range(1, rows + 1):
        row_seats = []
        for col in ['A', 'B', 'C', 'D']:
            seat_num = f"{row}{col}"
            try:
                seat = seats.get(seat_number=seat_num)
                row_seats.append({
                    'id': str(seat.id),
                    'number': seat.seat_number,
                    'type': seat.seat_type,
                    'status': seat.status,
                    'price': float(seat.price),
                })
            except Seat.DoesNotExist:
                row_seats.append(None)
        seat_grid.append(row_seats)

    if request.method == 'POST':
        selected_seats = request.POST.getlist('selected_seats')
        if not selected_seats:
            messages.error(request, 'Please select at least one seat.')
            return redirect('bookings:seat_selection', transport_id=transport_id)

        request.session['selected_seats'] = selected_seats
        request.session['transport_id'] = str(transport_id)
        return redirect('bookings:passenger_details', transport_id=transport_id)

    context = {
        'transport': transport,
        'seat_grid': seat_grid,
        'seat_grid_json': json.dumps(seat_grid),
        'available_count': seats.filter(status='AVAILABLE').count(),
    }
    return render(request, 'bookings/seat_selection.html', context)


@login_required
def passenger_details_view(request, transport_id):
    transport = get_object_or_404(Transport, pk=transport_id)
    selected_seat_ids = request.session.get('selected_seats', [])

    if not selected_seat_ids:
        messages.error(request, 'Please select seats first.')
        return redirect('bookings:seat_selection', transport_id=transport_id)

    selected_seats = Seat.objects.filter(id__in=selected_seat_ids)
    total_amount = sum(seat.price for seat in selected_seats)

    if request.method == 'POST':
        # Create booking
        booking = Booking.objects.create(
            user=request.user,
            transport=transport,
            total_amount=total_amount,
            status='PENDING',
        )

        # Create passengers
        for i, seat in enumerate(selected_seats):
            name = request.POST.get(f'name_{i}', '')
            age = request.POST.get(f'age_{i}', 0)
            gender = request.POST.get(f'gender_{i}', 'M')
            contact = request.POST.get(f'contact_{i}', '')
            email = request.POST.get(f'email_{i}', '')

            Passenger.objects.create(
                booking=booking,
                seat=seat,
                name=name,
                age=int(age) if age else 25,
                gender=gender,
                contact=contact,
                email=email,
            )

            # Mark seat as booked
            seat.status = 'BOOKED'
            seat.save()

        # Update available seats
        transport.available_seats = transport.seats.filter(status='AVAILABLE').count()
        transport.save()

        # Store booking ID in session for payment
        request.session['booking_id'] = str(booking.id)

        # Clear selected seats
        if 'selected_seats' in request.session:
            del request.session['selected_seats']

        return redirect('payments:payment', booking_id=booking.id)

    context = {
        'transport': transport,
        'selected_seats': selected_seats,
        'total_amount': total_amount,
        'seat_count': len(selected_seat_ids),
    }
    return render(request, 'bookings/passenger_details.html', context)


@login_required
def confirmation_view(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id, user=request.user)
    passengers = booking.passengers.all()

    context = {
        'booking': booking,
        'passengers': passengers,
    }
    return render(request, 'bookings/confirmation.html', context)