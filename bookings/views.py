from django.db import transaction
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from events.models import Event
from .models import Booking
from .serializers import BookingSerializer


class BookingCreateAPIView(generics.CreateAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        event_id = request.data.get("event")
        seats = request.data.get("seats")

        if not event_id:
            return Response(
                {"error": "Event is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not seats:
            return Response(
                {"error": "Number of seats is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            seats = int(seats)
        except (TypeError, ValueError):
            return Response(
                {"error": "Seats must be a number."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if seats <= 0:
            return Response(
                {"error": "Seats must be greater than 0."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():

            # Lock this event row while booking
            try:
                event = Event.objects.select_for_update().get(
                    id=event_id,
                    is_active=True,
                )
            except Event.DoesNotExist:
                return Response(
                    {"error": "Event not found."},
                    status=status.HTTP_404_NOT_FOUND,
                )

            # Check available seats
            if event.available_seats < seats:
                return Response(
                    {
                        "error": "Not enough seats available.",
                        "available_seats": event.available_seats,
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

            # Create booking
            booking = Booking.objects.create(
                user=request.user,
                event=event,
                seats=seats,
                status="confirmed",
            )

            # Reduce available seats
            event.available_seats -= seats
            event.save(update_fields=["available_seats"])

        return Response(
            BookingSerializer(booking).data,
            status=status.HTTP_201_CREATED,
        )


class BookingListAPIView(generics.ListAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Booking.objects.filter(
            user=self.request.user
        ).order_by("-created_at")


class BookingDetailAPIView(generics.RetrieveAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Booking.objects.filter(
            user=self.request.user
        )
    

class BookingCancelAPIView(generics.GenericAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        with transaction.atomic():
            try:
                booking = Booking.objects.select_for_update().select_related(
                    "event"
                ).get(
                    pk=pk,
                    user=request.user,
                )
            except Booking.DoesNotExist:
                return Response(
                    {"error": "Booking not found."},
                    status=status.HTTP_404_NOT_FOUND,
                )

            if booking.status == "cancelled":
                return Response(
                    {"error": "Booking is already cancelled."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            event = Event.objects.select_for_update().get(
                pk=booking.event_id
            )

            booking.status = "cancelled"
            booking.save(update_fields=["status"])

            event.available_seats += booking.seats

            if event.available_seats > event.total_seats:
                event.available_seats = event.total_seats

            event.save(update_fields=["available_seats"])

        return Response(
            BookingSerializer(booking).data,
            status=status.HTTP_200_OK,
        )