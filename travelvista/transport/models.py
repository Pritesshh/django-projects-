from django.db import models
import uuid


class Transport(models.Model):
    TRANSPORT_TYPES = [
        ('TRAIN', 'Train'),
        ('BUS', 'Bus'),
        ('FLIGHT', 'Flight'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    transport_type = models.CharField(max_length=10, choices=TRANSPORT_TYPES)
    name = models.CharField(max_length=200)
    source = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)
    departure_time = models.TimeField()
    arrival_time = models.TimeField()
    duration = models.CharField(max_length=50)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    total_seats = models.IntegerField(default=40)
    available_seats = models.IntegerField(default=40)
    date = models.DateField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # Train-specific
    train_number = models.CharField(max_length=20, blank=True, null=True)
    platform_number = models.CharField(max_length=10, blank=True, null=True)

    # Flight-specific
    airline_name = models.CharField(max_length=100, blank=True, null=True)
    flight_number = models.CharField(max_length=20, blank=True, null=True)
    terminal_number = models.CharField(max_length=10, blank=True, null=True)
    gate_number = models.CharField(max_length=10, blank=True, null=True)

    # Bus-specific
    bus_type = models.CharField(max_length=50, blank=True, null=True)
    boarding_point = models.CharField(max_length=200, blank=True, null=True)
    dropping_point = models.CharField(max_length=200, blank=True, null=True)

    class Meta:
        ordering = ['departure_time']

    def __str__(self):
        return f"{self.name} - {self.source} to {self.destination}"

    @property
    def seats_list(self):
        return self.seats.all()


class Seat(models.Model):
    SEAT_STATUS = [
        ('AVAILABLE', 'Available'),
        ('BOOKED', 'Booked'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    transport = models.ForeignKey(Transport, on_delete=models.CASCADE, related_name='seats')
    seat_number = models.CharField(max_length=10)
    seat_type = models.CharField(max_length=20, default='Economy')
    status = models.CharField(max_length=10, choices=SEAT_STATUS, default='AVAILABLE')
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        unique_together = ('transport', 'seat_number')
        ordering = ['seat_number']

    def __str__(self):
        return f"Seat {self.seat_number} - {self.transport.name}"