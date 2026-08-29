from rest_framework import generics
from rest_framework.permissions import AllowAny

from .models import Event
from .serializers import EventSerializer


class EventListAPIView(generics.ListAPIView):
    serializer_class = EventSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = Event.objects.filter(
            is_active=True
        ).order_by("event_date")

        search = self.request.query_params.get("search")
        location = self.request.query_params.get("location")

        if search:
            queryset = queryset.filter(
                title__icontains=search
            )

        if location:
            queryset = queryset.filter(
                location__icontains=location
            )

        return queryset


class EventDetailAPIView(generics.RetrieveAPIView):
    queryset = Event.objects.filter(
        is_active=True
    )

    serializer_class = EventSerializer
    permission_classes = [AllowAny]