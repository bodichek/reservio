from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils import timezone
from .models import Reservation, Court
from .constants import OPENING_TIME, CLOSING_TIME, SLOT_DURATION_MINUTES
from datetime import time, datetime, timedelta




class CustomUserCreationForm(UserCreationForm):
    """Custom user registration form"""
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    
    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "password1", "password2")
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        if commit:
            user.save()
        return user


class ReservationForm(forms.ModelForm):
    """Form for creating and editing reservations"""

    class Meta:
        model = Reservation
        fields = ['court', 'date', 'start_time', 'duration_hours']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'start_time': forms.Select(attrs={'class': 'form-control'}),
            'court': forms.Select(attrs={'class': 'form-control'}),
            'duration_hours': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Generate time choices based on constants
        time_choices = []
        current_hour = OPENING_TIME.hour
        current_minute = OPENING_TIME.minute

        while True:
            t = time(current_hour, current_minute)
            if t >= CLOSING_TIME:
                break
            time_choices.append((t, t.strftime('%H:%M')))
            current_minute += SLOT_DURATION_MINUTES
            if current_minute >= 60:
                current_hour += 1
                current_minute = 0

        self.fields['start_time'].widget.choices = time_choices
        self.fields['court'].queryset = Court.objects.filter(is_active=True)

    def clean(self):
        cleaned_data = super().clean()
        court = cleaned_data.get('court')
        date = cleaned_data.get('date')
        start_time = cleaned_data.get('start_time')
        duration_hours = cleaned_data.get('duration_hours')

        if court and date and start_time and duration_hours:
            start_dt = datetime.combine(date, start_time)
            end_dt = start_dt + timedelta(hours=duration_hours)

            # Validate that reservation doesn't extend past closing time
            if end_dt.time() > CLOSING_TIME:
                raise forms.ValidationError("Rezervace nesmí přesahovat 20:00.")

            # Disallow reservations in the past
            now = timezone.localtime(timezone.now())
            if start_dt < now.replace(tzinfo=None):
                raise forms.ValidationError("Nelze vytvořit rezervaci v minulosti.")

            # Check for overlaps (exclude current reservation when editing)
            overlapping = Reservation.objects.filter(
                court=court,
                date=date
            )

            # Exclude current instance when editing
            if self.instance and self.instance.pk:
                overlapping = overlapping.exclude(pk=self.instance.pk)

            for reservation in overlapping:
                existing_start = datetime.combine(reservation.date, reservation.start_time)
                existing_end = existing_start + timedelta(hours=reservation.duration_hours)

                # Check if time ranges overlap
                if start_dt < existing_end and end_dt > existing_start:
                    raise forms.ValidationError("Tento časový úsek je již rezervován.")

        return cleaned_data
