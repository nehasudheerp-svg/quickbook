from rest_framework import serializers

from .models import Event


class EventSerializer(serializers.ModelSerializer):

    vendor_name = serializers.CharField(
        source="vendor.username",
        read_only=True
    )

    class Meta:
        model = Event

        fields = [
            "id",
            "vendor",
            "vendor_name",
            "title",
            "description",
            "location",
            "event_date",
            "total_seats",
            "available_seats",
            "is_active",
            "created_at",
        ]

        read_only_fields = [
            "available_seats",
            "created_at",
        ]