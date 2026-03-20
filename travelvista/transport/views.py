from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.db.models import Q
from .models import Transport, Seat
from datetime import date, datetime, timedelta
import json
import random


def create_sample_data():
    """Create sample transport data if none exists."""
    if Transport.objects.count() > 0:
        return

    cities = [
        'Mumbai', 'Delhi', 'Bangalore', 'Chennai', 'Kolkata',
        'Hyderabad', 'Pune', 'Ahmedabad', 'Jaipur', 'Goa'
    ]

    train_names = [
        'Rajdhani Express', 'Shatabdi Express', 'Duronto Express',
        'Garib Rath', 'Tejas Express', 'Vande Bharat Express',
        'Humsafar Express', 'Gatimaan Express'
    ]

    airlines = [
        'Air India', 'IndiGo', 'SpiceJet', 'Vistara',
        'Go First', 'AirAsia India'
    ]

    bus_operators = [
        'RedBus Premium', 'VRL Travels', 'SRS Travels',
        'Neeta Tours', 'Paulo Travels', 'Orange Travels',
        'KPN Travels', 'Greenline Travels'
    ]

    bus_types = ['AC Sleeper', 'AC Seater', 'Non-AC Sleeper', 'Volvo Multi-Axle', 'Mercedes Benz']

    today = date.today()

    for i in range(30):
        travel_date = today + timedelta(days=random.randint(0, 14))

        # Create Trains
        src, dst = random.sample(cities, 2)
        dep_hour = random.randint(5, 22)
        duration_hours = random.randint(4, 18)
        arr_hour = (dep_hour + duration_hours) % 24
        train = Transport.objects.create(
            transport_type='TRAIN',
            name=random.choice(train_names),
            source=src,
            destination=dst,
            departure_time=f"{dep_hour:02d}:{random.choice(['00','15','30','45'])}",
            arrival_time=f"{arr_hour:02d}:{random.choice(['00','15','30','45'])}",
            duration=f"{duration_hours}h {random.randint(0,59)}m",
            price=random.randint(500, 4500),
            total_seats=48,
            available_seats=random.randint(10, 48),
            date=travel_date,
            train_number=f"{random.randint(10000, 99999)}",
            platform_number=str(random.randint(1, 12)),
        )
        # Create seats
        for row in range(1, 13):
            for col in ['A', 'B', 'C', 'D']:
                booked = random.random() < 0.3
                Seat.objects.create(
                    transport=train,
                    seat_number=f"{row}{col}",
                    seat_type='Window' if col in ['A', 'D'] else 'Aisle',
                    status='BOOKED' if booked else 'AVAILABLE',
                    price=train.price,
                )

        # Create Flights
        src, dst = random.sample(cities, 2)
        dep_hour = random.randint(5, 22)
        duration_hours = random.randint(1, 4)
        arr_hour = (dep_hour + duration_hours) % 24
        airline = random.choice(airlines)
        flight = Transport.objects.create(
            transport_type='FLIGHT',
            name=f"{airline} {random.randint(100, 999)}",
            source=src,
            destination=dst,
            departure_time=f"{dep_hour:02d}:{random.choice(['00','15','30','45'])}",
            arrival_time=f"{arr_hour:02d}:{random.choice(['00','15','30','45'])}",
            duration=f"{duration_hours}h {random.randint(0,45)}m",
            price=random.randint(2500, 15000),
            total_seats=36,
            available_seats=random.randint(5, 36),
            date=travel_date,
            airline_name=airline,
            flight_number=f"{airline[:2].upper()}{random.randint(100, 999)}",
            terminal_number=str(random.randint(1, 4)),
            gate_number=f"{random.choice(['A','B','C','D'])}{random.randint(1,20)}",
        )
        for row in range(1, 10):
            for col in ['A', 'B', 'C', 'D']:
                booked = random.random() < 0.35
                Seat.objects.create(
                    transport=flight,
                    seat_number=f"{row}{col}",
                    seat_type='Window' if col in ['A', 'D'] else 'Middle',
                    status='BOOKED' if booked else 'AVAILABLE',
                    price=flight.price,
                )

        # Create Buses
        src, dst = random.sample(cities, 2)
        dep_hour = random.randint(18, 23)
        duration_hours = random.randint(6, 14)
        arr_hour = (dep_hour + duration_hours) % 24
        bus_name = random.choice(bus_operators)
        bus = Transport.objects.create(
            transport_type='BUS',
            name=bus_name,
            source=src,
            destination=dst,
            departure_time=f"{dep_hour:02d}:{random.choice(['00','15','30','45'])}",
            arrival_time=f"{arr_hour:02d}:{random.choice(['00','15','30','45'])}",
            duration=f"{duration_hours}h {random.randint(0,59)}m",
            price=random.randint(400, 3000),
            total_seats=40,
            available_seats=random.randint(8, 40),
            date=travel_date,
            bus_type=random.choice(bus_types),
            boarding_point=f"{src} Central Bus Stand",
            dropping_point=f"{dst} Main Bus Terminal",
        )
        for row in range(1, 11):
            for col in ['A', 'B', 'C', 'D']:
                booked = random.random() < 0.25
                Seat.objects.create(
                    transport=bus,
                    seat_number=f"{row}{col}",
                    seat_type='Window' if col in ['A', 'D'] else 'Aisle',
                    status='BOOKED' if booked else 'AVAILABLE',
                    price=bus.price,
                )


def landing_view(request):
    create_sample_data()

    cities = Transport.objects.values_list('source', flat=True).distinct()[:10]
    popular_destinations = list(set(
        Transport.objects.values_list('destination', flat=True).distinct()[:8]
    ))

    context = {
        'cities': cities,
        'popular_destinations': popular_destinations,
    }
    return render(request, 'transport/landing.html', context)


def search_results_view(request):
    source = request.GET.get('source', '').strip()
    destination = request.GET.get('destination', '').strip()
    travel_date = request.GET.get('date', '')
    transport_type = request.GET.get('type', 'ALL')
    sort_by = request.GET.get('sort', 'price')
    max_price = request.GET.get('max_price', '')
    time_filter = request.GET.get('time_filter', '')

    results = Transport.objects.filter(is_active=True)

    if source:
        results = results.filter(source__icontains=source)
    if destination:
        results = results.filter(destination__icontains=destination)
    if travel_date:
        try:
            parsed_date = datetime.strptime(travel_date, '%Y-%m-%d').date()
            results = results.filter(date=parsed_date)
        except ValueError:
            pass
    if transport_type and transport_type != 'ALL':
        results = results.filter(transport_type=transport_type)
    if max_price:
        try:
            results = results.filter(price__lte=float(max_price))
        except ValueError:
            pass
    if time_filter:
        if time_filter == 'morning':
            results = results.filter(departure_time__hour__gte=6, departure_time__hour__lt=12)
        elif time_filter == 'afternoon':
            results = results.filter(departure_time__hour__gte=12, departure_time__hour__lt=18)
        elif time_filter == 'evening':
            results = results.filter(departure_time__hour__gte=18)

    if sort_by == 'price':
        results = results.order_by('price')
    elif sort_by == 'departure':
        results = results.order_by('departure_time')
    elif sort_by == 'duration':
        results = results.order_by('duration')

    context = {
        'results': results,
        'source': source,
        'destination': destination,
        'travel_date': travel_date,
        'transport_type': transport_type,
        'sort_by': sort_by,
        'result_count': results.count(),
    }
    return render(request, 'transport/search_results.html', context)


def transport_detail_view(request, pk):
    transport = get_object_or_404(Transport, pk=pk)
    seats = transport.seats.all()

    seat_grid = []
    rows = transport.total_seats // 4
    for row in range(1, rows + 1):
        row_seats = []
        for col in ['A', 'B', 'C', 'D']:
            seat_num = f"{row}{col}"
            try:
                seat = seats.get(seat_number=seat_num)
                row_seats.append(seat)
            except Seat.DoesNotExist:
                row_seats.append(None)
        seat_grid.append(row_seats)

    context = {
        'transport': transport,
        'seats': seats,
        'seat_grid': seat_grid,
        'available_count': seats.filter(status='AVAILABLE').count(),
    }
    return render(request, 'transport/detail.html', context)


def api_search(request):
    """API endpoint for dynamic search suggestions."""
    query = request.GET.get('q', '').strip()
    if len(query) < 2:
        return JsonResponse({'results': []})

    cities = set()
    sources = Transport.objects.filter(source__icontains=query).values_list('source', flat=True).distinct()[:5]
    destinations = Transport.objects.filter(destination__icontains=query).values_list('destination', flat=True).distinct()[:5]

    cities.update(sources)
    cities.update(destinations)

    return JsonResponse({'results': list(cities)[:8]})