from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.core.exceptions import ValidationError
from datetime import date, time, timedelta, datetime
from .models import Court, Reservation
from .constants import OPENING_TIME, CLOSING_TIME


class CourtModelTests(TestCase):
    """Tests for the Court model."""

    def test_court_creation(self):
        """Test that a court can be created with valid data."""
        court = Court.objects.create(
            name="Test Court",
            description="A test court",
            is_active=True
        )
        self.assertEqual(court.name, "Test Court")
        self.assertEqual(str(court), "Test Court")
        self.assertTrue(court.is_active)

    def test_court_ordering(self):
        """Test that courts are ordered by name."""
        Court.objects.create(name="Court B")
        Court.objects.create(name="Court A")
        Court.objects.create(name="Court C")

        courts = list(Court.objects.all())
        self.assertEqual(courts[0].name, "Court A")
        self.assertEqual(courts[1].name, "Court B")
        self.assertEqual(courts[2].name, "Court C")


class ReservationModelTests(TestCase):
    """Tests for the Reservation model."""

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="testpass123"
        )
        self.court = Court.objects.create(
            name="Test Court",
            is_active=True
        )

    def test_reservation_creation(self):
        """Test that a reservation can be created with valid data."""
        reservation = Reservation.objects.create(
            user=self.user,
            court=self.court,
            date=date.today() + timedelta(days=1),
            start_time=time(10, 0),
            duration_hours=1.0
        )
        self.assertEqual(reservation.user, self.user)
        self.assertEqual(reservation.court, self.court)

    def test_end_time_as_datetime_property(self):
        """Test that end_time_as_datetime calculates correctly."""
        reservation = Reservation.objects.create(
            user=self.user,
            court=self.court,
            date=date.today() + timedelta(days=1),
            start_time=time(10, 0),
            duration_hours=1.5
        )
        expected_end = datetime.combine(
            reservation.date,
            time(11, 30)
        )
        self.assertEqual(reservation.end_time_as_datetime, expected_end)

    def test_overlapping_reservation_validation(self):
        """Test that overlapping reservations are rejected."""
        tomorrow = date.today() + timedelta(days=1)

        # Create first reservation
        Reservation.objects.create(
            user=self.user,
            court=self.court,
            date=tomorrow,
            start_time=time(10, 0),
            duration_hours=1.0
        )

        # Try to create overlapping reservation
        overlapping = Reservation(
            user=self.user,
            court=self.court,
            date=tomorrow,
            start_time=time(10, 30),
            duration_hours=1.0
        )

        with self.assertRaises(ValidationError):
            overlapping.full_clean()

    def test_reservation_past_closing_time(self):
        """Test that reservations cannot extend past closing time."""
        reservation = Reservation(
            user=self.user,
            court=self.court,
            date=date.today() + timedelta(days=1),
            start_time=time(19, 30),
            duration_hours=1.0  # Would end at 20:30
        )

        with self.assertRaises(ValidationError):
            reservation.full_clean()

    def test_non_overlapping_reservations_allowed(self):
        """Test that non-overlapping reservations are allowed."""
        tomorrow = date.today() + timedelta(days=1)

        Reservation.objects.create(
            user=self.user,
            court=self.court,
            date=tomorrow,
            start_time=time(10, 0),
            duration_hours=1.0
        )

        # Create non-overlapping reservation (starts after first one ends)
        non_overlapping = Reservation(
            user=self.user,
            court=self.court,
            date=tomorrow,
            start_time=time(11, 0),
            duration_hours=1.0
        )

        # Should not raise
        non_overlapping.full_clean()
        non_overlapping.save()
        self.assertEqual(Reservation.objects.count(), 2)


class ViewTests(TestCase):
    """Integration tests for views."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="testpass123"
        )
        self.admin_user = User.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="adminpass123"
        )
        self.court = Court.objects.create(
            name="Test Court",
            description="Test description",
            is_active=True
        )

    def test_home_page_loads(self):
        """Test that the home page loads successfully."""
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Court")

    def test_weekly_view_loads(self):
        """Test that the weekly view loads successfully."""
        response = self.client.get(reverse('weekly_view'))
        self.assertEqual(response.status_code, 200)

    def test_login_required_for_reservations(self):
        """Test that login is required to make reservations."""
        response = self.client.get(reverse('make_reservation'))
        self.assertEqual(response.status_code, 302)  # Redirect to login

    def test_authenticated_user_can_make_reservation(self):
        """Test that authenticated users can access the reservation form."""
        self.client.login(username="testuser", password="testpass123")
        response = self.client.get(reverse('make_reservation'))
        self.assertEqual(response.status_code, 200)

    def test_user_can_create_reservation(self):
        """Test that a user can create a reservation via POST."""
        self.client.login(username="testuser", password="testpass123")
        tomorrow = date.today() + timedelta(days=1)

        response = self.client.post(reverse('make_reservation'), {
            'court': self.court.id,
            'date': tomorrow.strftime('%Y-%m-%d'),
            'start_time': '10:00',
            'duration_hours': '1.0',
        })

        self.assertEqual(response.status_code, 302)  # Redirect after success
        self.assertEqual(Reservation.objects.count(), 1)

    def test_my_reservations_requires_login(self):
        """Test that my_reservations requires login."""
        response = self.client.get(reverse('my_reservations'))
        self.assertEqual(response.status_code, 302)

    def test_my_reservations_shows_user_reservations(self):
        """Test that my_reservations shows only the user's reservations."""
        self.client.login(username="testuser", password="testpass123")

        # Create a reservation for the user
        Reservation.objects.create(
            user=self.user,
            court=self.court,
            date=date.today() + timedelta(days=1),
            start_time=time(10, 0),
            duration_hours=1.0
        )

        response = self.client.get(reverse('my_reservations'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['upcoming_reservations']), 1)

    def test_admin_reservations_requires_admin(self):
        """Test that admin_reservations requires admin privileges."""
        self.client.login(username="testuser", password="testpass123")
        response = self.client.get(reverse('admin_reservations'))
        self.assertEqual(response.status_code, 302)  # Redirect to login

    def test_admin_can_access_admin_reservations(self):
        """Test that admin can access admin_reservations."""
        self.client.login(username="admin", password="adminpass123")
        response = self.client.get(reverse('admin_reservations'))
        self.assertEqual(response.status_code, 200)

    def test_user_can_cancel_own_reservation(self):
        """Test that a user can cancel their own reservation."""
        self.client.login(username="testuser", password="testpass123")

        reservation = Reservation.objects.create(
            user=self.user,
            court=self.court,
            date=date.today() + timedelta(days=1),
            start_time=time(10, 0),
            duration_hours=1.0
        )

        response = self.client.post(
            reverse('cancel_reservation', args=[reservation.id])
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Reservation.objects.count(), 0)

    def test_user_cannot_cancel_others_reservation(self):
        """Test that a user cannot cancel another user's reservation."""
        other_user = User.objects.create_user(
            username="other",
            password="otherpass123"
        )
        reservation = Reservation.objects.create(
            user=other_user,
            court=self.court,
            date=date.today() + timedelta(days=1),
            start_time=time(10, 0),
            duration_hours=1.0
        )

        self.client.login(username="testuser", password="testpass123")
        response = self.client.post(
            reverse('cancel_reservation', args=[reservation.id])
        )
        self.assertEqual(response.status_code, 404)
        self.assertEqual(Reservation.objects.count(), 1)


class CheckAvailabilityTests(TestCase):
    """Tests for the check_availability endpoint."""

    def setUp(self):
        self.client = Client()
        self.court = Court.objects.create(name="Test Court", is_active=True)
        self.user = User.objects.create_user(
            username="testuser",
            password="testpass123"
        )

    def test_check_availability_returns_available(self):
        """Test that check_availability returns available for free slots."""
        tomorrow = date.today() + timedelta(days=1)

        response = self.client.get(reverse('check_availability'), {
            'court': self.court.id,
            'date': tomorrow.strftime('%Y-%m-%d'),
            'time': '10:00',
            'duration': '1.0',
        })

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['available'])

    def test_check_availability_returns_unavailable(self):
        """Test that check_availability returns unavailable for booked slots."""
        tomorrow = date.today() + timedelta(days=1)

        Reservation.objects.create(
            user=self.user,
            court=self.court,
            date=tomorrow,
            start_time=time(10, 0),
            duration_hours=1.0
        )

        response = self.client.get(reverse('check_availability'), {
            'court': self.court.id,
            'date': tomorrow.strftime('%Y-%m-%d'),
            'time': '10:30',
            'duration': '1.0',
        })

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertFalse(data['available'])

    def test_check_availability_invalid_data(self):
        """Test that check_availability handles invalid data."""
        response = self.client.get(reverse('check_availability'), {
            'court': 'invalid',
            'date': 'invalid',
            'time': 'invalid',
            'duration': 'invalid',
        })

        self.assertEqual(response.status_code, 400)


class ProfileViewTests(TestCase):
    """Tests for the profile view."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="testpass123",
            first_name="Test",
            last_name="User"
        )

    def test_profile_requires_login(self):
        """Test that profile requires login."""
        response = self.client.get(reverse('profile'))
        self.assertEqual(response.status_code, 302)

    def test_profile_displays_user_info(self):
        """Test that profile displays user information."""
        self.client.login(username="testuser", password="testpass123")
        response = self.client.get(reverse('profile'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test")
        self.assertContains(response, "User")
        self.assertContains(response, "test@example.com")

    def test_profile_update(self):
        """Test that profile can be updated."""
        self.client.login(username="testuser", password="testpass123")

        response = self.client.post(reverse('profile'), {
            'action': 'update_profile',
            'first_name': 'Updated',
            'last_name': 'Name',
            'email': 'updated@example.com',
        })

        self.assertEqual(response.status_code, 302)

        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, 'Updated')
        self.assertEqual(self.user.last_name, 'Name')
        self.assertEqual(self.user.email, 'updated@example.com')

    def test_password_change(self):
        """Test that password can be changed."""
        self.client.login(username="testuser", password="testpass123")

        response = self.client.post(reverse('profile'), {
            'action': 'change_password',
            'current_password': 'testpass123',
            'new_password': 'newpassword123',
            'confirm_password': 'newpassword123',
        })

        self.assertEqual(response.status_code, 302)

        # Verify new password works
        self.client.logout()
        login_success = self.client.login(
            username="testuser",
            password="newpassword123"
        )
        self.assertTrue(login_success)
