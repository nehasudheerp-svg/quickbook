from datetime import timedelta

from django.utils import timezone
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from accounts.models import User
from events.models import Event
from .models import Booking


class BookingTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="customer",
            email="customer@test.com",
            password="Password123",
        )

        self.event = Event.objects.create(
            vendor=User.objects.create_user(
                username="vendor",
                email="vendor@test.com",
                password="Password123",
                is_vendor=True,
            ),
            title="Test Event",
            description="Test",
            location="Kochi",
            event_date=timezone.now() + timedelta(days=7),
            total_seats=100,
            available_seats=100,
            is_active=True,
        )

        token = Token.objects.create(
            user=self.user
        )

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {token.key}"
        )

    def test_create_booking(self):
        response = self.client.post(
            "/api/bookings/",
            {
                "event": self.event.id,
                "seats": 2,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        self.event.refresh_from_db()

        self.assertEqual(
            self.event.available_seats,
            98,
        )

    def test_booking_requires_authentication(self):
        self.client.credentials()

        response = self.client.get(
            "/api/bookings/my/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_booking_rejects_excess_seats(self):
        response = self.client.post(
            "/api/bookings/",
            {
                "event": self.event.id,
                "seats": 101,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )