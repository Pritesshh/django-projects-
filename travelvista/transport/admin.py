from django.contrib import admin
from .models import Transport, Seat


class SeatInline(admin.TabularInline):
    model = Seat
    extra = 0


@admin.register(Transport)
class TransportAdmin(admin.ModelAdmin):
    list_display = ('name', 'transport_type', 'source', 'destination', 'date', 'departure_time', 'price', 'available_seats')
    list_filter = ('transport_type', 'date', 'source', 'destination')
    search_fields = ('name', 'source', 'destination')
    inlines = [SeatInline]

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        if not change:
            # Create seats for new transport
            rows = obj.total_seats // 4
            for row in range(1, rows + 1):
                for col in ['A', 'B', 'C', 'D']:
                    seat_num = f"{row}{col}"
                    Seat.objects.get_or_create(
                        transport=obj,
                        seat_number=seat_num,
                        defaults={
                            'price': obj.price,
                            'seat_type': 'Window' if col in ['A', 'D'] else 'Aisle'
                        }
                    )


@admin.register(Seat)
class SeatAdmin(admin.ModelAdmin):
    list_display = ('seat_number', 'transport', 'seat_type', 'status', 'price')
    list_filter = ('status', 'seat_type')