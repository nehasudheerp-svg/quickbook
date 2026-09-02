from datetime import timedelta

from django.utils import timezone
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from accounts.models import User
from bookings.models import Booking
from events.models import Event


class DashboardTests(APITestCase):

    def setUp(self):
        self.vendor = User.objects.create_user(
            username="vendor",
            email="vendor@test.com",
            password="Password123",
            is_vendor=True,
        )

        self.customer = User.objects.create_user(
            username="customer",
            email="customer@test.com",
            password="Password123",
        )

        self.event = Event.objects.create(
            vendor=self.vendor,
            title="Test Event",
            description="Test",
            location="Kochi",
            event_date=timezone.now() + timedelta(days=7),
            total_seats=100,
            available_seats=98,
            is_active=True,
        )

        Booking.objects.create(
            user=self.customer,
            event=self.event,
            seats=2,
            status="confirmed",
        )

        token = Token.objects.create(
            user=self.customer
        )

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Token {token.key}"
        )

    def test_customer_dashboard(self):
        response = self.client.get(
            "/api/dashboard/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            response.data["role"],
            "customer",
        )

        self.assertEqual(
            response.data["total_bookings"],
            1,
        )

        self.assertEqual(
            response.data["confirmed_bookings"],
            1,
        )

        self.assertEqual(
            response.data["total_seats_booked"],
            2,
        )

    def test_dashboard_requires_authentication(self):
        self.client.credentials()

        response = self.client.get(
            "/api/dashboard/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )