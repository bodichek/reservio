# Create your models here.
from django.db import models
from django.contrib.auth.models import User
from datetime import datetime, time, timedelta
from django.core.exceptions import ValidationError
from .constants import DURATION_CHOICES, CLOSING_TIME


class Court(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']
        verbose_name = 'Kurt'
        verbose_name_plural = 'Kurty'


class Reservation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    court = models.ForeignKey(Court, on_delete=models.CASCADE)
    date = models.DateField()
    start_time = models.TimeField()
    duration_hours = models.FloatField(choices=DURATION_CHOICES, default=1.0)
    created_at = models.DateTimeField(auto_now_add=True)


    @property
    def end_time_as_datetime(self):
        start_datetime = datetime.combine(self.date, self.start_time)
        return start_datetime + timedelta(hours=self.duration_hours)

    def clean(self):
        start_dt = datetime.combine(self.date, self.start_time)
        end_dt = start_dt + timedelta(hours=self.duration_hours)

        if end_dt.time() > CLOSING_TIME:
            raise ValidationError("Rezervace nesmí končit po 20:00.")

        overlaps = Reservation.objects.filter(
            court=self.court,
            date=self.date
        ).exclude(pk=self.pk)

        for r in overlaps:
            r_start = datetime.combine(r.date, r.start_time)
            r_end = r_start + timedelta(hours=r.duration_hours)
            if start_dt < r_end and end_dt > r_start:
                raise ValidationError("Tento čas se překrývá s jinou rezervací.")

    def save(self, *args, **kwargs):
        self.clean()  # Spustí validaci
        super().save(*args, **kwargs)

    class Meta:
        ordering = ['date', 'start_time']
        unique_together = ['court', 'date', 'start_time']
        verbose_name = 'Rezervace'
        verbose_name_plural = 'Rezervace'

def create_default_courts():
    """Function to create default courts"""
    courts_data = [
        {'name': 'Court 1', 'description': 'Main court with excellent lighting'},
        {'name': 'Court 2', 'description': 'Professional court with premium surface'},
        {'name': 'Court 3', 'description': 'Training court suitable for beginners'},
        {'name': 'Court 4', 'description': 'Tournament court with spectator seating'},
    ]
    
    for court_data in courts_data:
        Court.objects.get_or_create(
            name=court_data['name'],
            defaults={'description': court_data['description']}
        )