from datetime import timedelta

from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import User
from .models import Event


class EventTests(APITestCase):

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
            description="Test description",
            location="Kochi",
            event_date=timezone.now() + timedelta(days=7),
            total_seats=100,
            available_seats=100,
            is_active=True,
        )

    def test_event_list(self):
        response = self.client.get("/api/events/")

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

    def test_event_detail(self):
        response = self.client.get(
            f"/api/events/{self.event.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            response.data["title"],
            "Test Event",
        )