from django.contrib import admin
from .models import Court, Reservation

@admin.register(Court)
class CourtAdmin(admin.ModelAdmin):
    list_display = ('name', 'description', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'description')
    ordering = ('name',)

@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('user', 'court', 'date', 'start_time', 'end_time_display', 'created_at')
    list_filter = ('court', 'date')
    search_fields = ('user__username', 'court__name')
    ordering = ('-date', 'start_time')

    def end_time_display(self, obj):
        return obj.end_time_as_datetime.strftime('%H:%M')
    end_time_display.short_description = 'Konec'