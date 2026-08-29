from django.conf import settings
from django.db import models


class Event(models.Model):
    vendor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="events",
        limit_choices_to={"is_vendor": True},
    )

    title = models.CharField(max_length=200)

    description = models.TextField(
        blank=True
    )

    location = models.CharField(
        max_length=200
    )

    event_date = models.DateTimeField()

    total_seats = models.PositiveIntegerField()

    available_seats = models.PositiveIntegerField()

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.title