from django.db.models import Sum
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from bookings.models import Booking
from events.models import Event


class DashboardAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        # Vendor dashboard
        if user.is_vendor:
            events = Event.objects.filter(vendor=user)
            bookings = Booking.objects.filter(
                event__vendor=user
            )

            confirmed_bookings = bookings.filter(
                status="confirmed"
            )

            cancelled_bookings = bookings.filter(
                status="cancelled"
            )

            total_seats_booked = (
                confirmed_bookings.aggregate(
                    total=Sum("seats")
                )["total"] or 0
            )

            return Response({
                "role": "vendor",
                "username": user.username,
                "total_events": events.count(),
                "active_events": events.filter(
                    is_active=True
                ).count(),
                "total_bookings": bookings.count(),
                "confirmed_bookings": confirmed_bookings.count(),
                "cancelled_bookings": cancelled_bookings.count(),
                "total_seats_booked": total_seats_booked,
            })

        # Customer dashboard
        bookings = Booking.objects.filter(user=user)

        confirmed_bookings = bookings.filter(
            status="confirmed"
        )

        cancelled_bookings = bookings.filter(
            status="cancelled"
        )

        total_seats_booked = (
            confirmed_bookings.aggregate(
                total=Sum("seats")
            )["total"] or 0
        )

        return Response({
            "role": "customer",
            "username": user.username,
            "total_bookings": bookings.count(),
            "confirmed_bookings": confirmed_bookings.count(),
            "cancelled_bookings": cancelled_bookings.count(),
            "total_seats_booked": total_seats_booked,
        })