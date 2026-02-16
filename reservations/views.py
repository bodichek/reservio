from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, update_session_auth_hash
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from django.core.paginator import Paginator
from datetime import datetime, timedelta, time, date
from .models import Court, Reservation
from .forms import CustomUserCreationForm, ReservationForm
from .constants import OPENING_TIME, CLOSING_TIME, SLOT_DURATION_MINUTES




def home(request):
    courts = Court.objects.filter(is_active=True)
    return render(request, 'reservations/home_modern.html', {'courts': courts})

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('home')
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/register_modern.html', {'form': form})

@login_required
def my_reservations(request):
    today = date.today()
    now = datetime.now().time()

    # Get all user's reservations
    all_reservations = Reservation.objects.filter(user=request.user).order_by('date', 'start_time')

    # Split into upcoming and past
    upcoming_reservations = []
    past_reservations = []

    for reservation in all_reservations:
        if reservation.date > today:
            upcoming_reservations.append(reservation)
        elif reservation.date == today and reservation.start_time >= now:
            upcoming_reservations.append(reservation)
        else:
            past_reservations.append(reservation)

    # Sort past reservations in reverse chronological order
    past_reservations.reverse()

    return render(request, 'reservations/my_reservations_modern.html', {
        'upcoming_reservations': upcoming_reservations,
        'past_reservations': past_reservations,
    })

@login_required
def make_reservation(request):
    court_id = request.GET.get('court')
    date = request.GET.get('date')
    time = request.GET.get('time')

    initial_data = {}
    if court_id:
        court = get_object_or_404(Court, pk=court_id)
        initial_data['court'] = court
    if date:
        initial_data['date'] = date
    if time:
        try:
            initial_data['start_time'] = datetime.strptime(time, '%H:%M').time()
        except ValueError:
            pass

    if request.method == 'POST':
        form = ReservationForm(request.POST)
        if form.is_valid():
            reservation = form.save(commit=False)
            reservation.user = request.user
            reservation.save()
            return redirect('weekly_view')
    else:
        form = ReservationForm(initial=initial_data)

    return render(request, 'reservations/make_reservation_modern.html', {'form': form})

@login_required
def edit_reservation(request, reservation_id):
    reservation = get_object_or_404(Reservation, id=reservation_id, user=request.user)
    if request.method == 'POST':
        form = ReservationForm(request.POST, instance=reservation)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Reservation updated successfully!')
                return redirect('my_reservations')
            except ValueError as e:
                messages.error(request, str(e))
    else:
        form = ReservationForm(instance=reservation)
    return render(request, 'reservations/edit_reservation_modern.html', {'form': form, 'reservation': reservation})

@login_required
def cancel_reservation(request, reservation_id):
    reservation = get_object_or_404(Reservation, id=reservation_id, user=request.user)
    if request.method == 'POST':
        reservation.delete()
        messages.success(request, 'Reservation cancelled successfully!')
        return redirect('my_reservations')
    return render(request, 'reservations/cancel_reservation_modern.html', {'reservation': reservation})

def weekly_view(request):
    try:
        week_offset = int(request.GET.get('week_offset') or 0)
    except ValueError:
        week_offset = 0

    today = date.today()
    week_start = today - timedelta(days=today.weekday()) + timedelta(weeks=week_offset)
    week_dates = [week_start + timedelta(days=i) for i in range(7)]

    courts = Court.objects.filter(is_active=True)
    reservations = Reservation.objects.filter(date__range=[week_start, week_start + timedelta(days=6)])

    # Generate time slots based on constants
    time_slots = []
    current_hour = OPENING_TIME.hour
    current_minute = OPENING_TIME.minute

    while True:
        t = time(current_hour, current_minute)
        if t >= CLOSING_TIME:
            break
        time_slots.append(t)
        current_minute += SLOT_DURATION_MINUTES
        if current_minute >= 60:
            current_hour += 1
            current_minute = 0

    availability_grid = {}
    for court in courts:
        availability_grid[court] = {}
        for day in week_dates:
            availability_grid[court][day] = {}
            for slot in time_slots:
                availability_grid[court][day][slot] = {'is_booked': False, 'reservation': None}
            for reservation in reservations.filter(court=court, date=day):
                start_dt = datetime.combine(day, reservation.start_time)
                end_dt = start_dt + timedelta(hours=reservation.duration_hours)
                for slot in time_slots:
                    slot_dt = datetime.combine(day, slot)
                    if start_dt <= slot_dt < end_dt:
                        availability_grid[court][day][slot]['is_booked'] = True
                        availability_grid[court][day][slot]['reservation'] = reservation

    context = {
        'courts': courts,
        'week_dates': week_dates,
        'time_slots': time_slots,
        'availability_grid': availability_grid,
        'week_start': week_start,
        'previous_week_offset': week_offset - 1,
        'next_week_offset': week_offset + 1,
        'today': today,
    }

    return render(request, 'reservations/weekly_view_modern.html', context)

def is_admin(user):
    """Check if user has admin privileges."""
    return user.is_superuser or user.is_staff

@user_passes_test(is_admin)
def admin_reservations(request):
    reservations_list = Reservation.objects.all().select_related('user', 'court').order_by('-date', '-start_time')

    # Pagination
    paginator = Paginator(reservations_list, 25)
    page_number = request.GET.get('page')
    reservations = paginator.get_page(page_number)

    return render(request, 'reservations/admin_reservations_modern.html', {
        'reservations': reservations,
        'total_count': reservations_list.count(),
    })

@user_passes_test(is_admin)
def admin_cancel_reservation(request, reservation_id):
    reservation = get_object_or_404(Reservation, id=reservation_id)
    if request.method == 'POST':
        reservation.delete()
        messages.success(request, f'Reservation for {reservation.user.username} cancelled successfully!')
        return redirect('admin_reservations')
    return render(request, 'reservations/admin_cancel_reservation_modern.html', {'reservation': reservation})

def about(request):
    return render(request, 'about_modern.html')

def privacy_policy(request):
    return render(request, 'privacy_policy_modern.html')

def gdpr_info(request):
    return render(request, 'gdpr_info_modern.html')

def check_availability(request):
    court_id = request.GET.get("court")
    date_str = request.GET.get("date")
    time_str = request.GET.get("time")
    duration = request.GET.get("duration")
    exclude_id = request.GET.get("exclude")  # For editing existing reservations

    try:
        court = Court.objects.get(id=court_id)
        reservation_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        start_time_obj = datetime.strptime(time_str, "%H:%M").time()
        duration_hours = float(duration)
    except (Court.DoesNotExist, ValueError, TypeError):
        return JsonResponse({"message": "Neplatné vstupní údaje.", "available": False}, status=400)

    start_dt = datetime.combine(reservation_date, start_time_obj)
    end_dt = start_dt + timedelta(hours=duration_hours)

    # Validate closing time
    if end_dt.time() > CLOSING_TIME:
        return JsonResponse({"message": "Rezervace nesmí přesahovat 20:00.", "available": False})

    # Check for overlapping reservations on the same date and court
    reservations = Reservation.objects.filter(
        court=court,
        date=reservation_date
    )

    # Exclude current reservation when editing
    if exclude_id:
        try:
            reservations = reservations.exclude(pk=int(exclude_id))
        except ValueError:
            pass

    for reservation in reservations:
        existing_start = datetime.combine(reservation.date, reservation.start_time)
        existing_end = existing_start + timedelta(hours=reservation.duration_hours)

        # Check if time ranges overlap
        if start_dt < existing_end and end_dt > existing_start:
            return JsonResponse({"message": "Tento termín je již obsazený nebo koliduje s jinou rezervací.", "available": False})

    return JsonResponse({"message": "Termín je dostupný.", "available": True})


@login_required
def profile(request):
    user = request.user
    today = date.today()

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'update_profile':
            user.first_name = request.POST.get('first_name', '')
            user.last_name = request.POST.get('last_name', '')
            user.email = request.POST.get('email', '')
            user.save()
            messages.success(request, 'Profil byl úspěšně aktualizován.')
            return redirect('profile')

        elif action == 'change_password':
            current_password = request.POST.get('current_password')
            new_password = request.POST.get('new_password')
            confirm_password = request.POST.get('confirm_password')

            if not user.check_password(current_password):
                messages.error(request, 'Současné heslo není správné.')
            elif new_password != confirm_password:
                messages.error(request, 'Nová hesla se neshodují.')
            elif len(new_password) < 8:
                messages.error(request, 'Heslo musí mít alespoň 8 znaků.')
            else:
                user.set_password(new_password)
                user.save()
                update_session_auth_hash(request, user)
                messages.success(request, 'Heslo bylo úspěšně změněno.')
            return redirect('profile')

    # Get user's reservations with is_upcoming flag
    all_reservations = Reservation.objects.filter(user=user).order_by('-date', '-start_time')[:10]
    for reservation in all_reservations:
        reservation.is_upcoming = reservation.date >= today

    upcoming_count = Reservation.objects.filter(user=user, date__gte=today).count()
    total_reservations = Reservation.objects.filter(user=user).count()

    return render(request, 'reservations/profile_modern.html', {
        'recent_reservations': all_reservations,
        'upcoming_count': upcoming_count,
        'total_reservations': total_reservations,
    })


@user_passes_test(is_admin)
def admin_courts(request):
    courts = Court.objects.all().order_by('name')
    return render(request, 'reservations/admin_courts_modern.html', {'courts': courts})


@user_passes_test(is_admin)
def admin_court_create(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()
        is_active = request.POST.get('is_active') == 'on'

        if not name:
            messages.error(request, 'Název kurtu je povinný.')
        else:
            Court.objects.create(name=name, description=description, is_active=is_active)
            messages.success(request, f'Kurt "{name}" byl úspěšně vytvořen.')
            return redirect('admin_courts')

    return render(request, 'reservations/admin_court_form_modern.html', {
        'action': 'create',
        'title': 'Přidat nový kurt',
    })


@user_passes_test(is_admin)
def admin_court_edit(request, court_id):
    court = get_object_or_404(Court, pk=court_id)

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()
        is_active = request.POST.get('is_active') == 'on'

        if not name:
            messages.error(request, 'Název kurtu je povinný.')
        else:
            court.name = name
            court.description = description
            court.is_active = is_active
            court.save()
            messages.success(request, f'Kurt "{name}" byl úspěšně aktualizován.')
            return redirect('admin_courts')

    return render(request, 'reservations/admin_court_form_modern.html', {
        'court': court,
        'action': 'edit',
        'title': 'Upravit kurt',
    })


@user_passes_test(is_admin)
def admin_court_delete(request, court_id):
    court = get_object_or_404(Court, pk=court_id)

    if request.method == 'POST':
        name = court.name
        court.delete()
        messages.success(request, f'Kurt "{name}" byl úspěšně smazán.')
        return redirect('admin_courts')

    return render(request, 'reservations/admin_court_delete_modern.html', {'court': court})
