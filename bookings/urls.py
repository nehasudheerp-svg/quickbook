from django.urls import path

from .views import (
    BookingCreateAPIView,
    BookingListAPIView,
    BookingDetailAPIView,
    BookingCancelAPIView,
)


urlpatterns = [
    path(
        "",
        BookingCreateAPIView.as_view(),
        name="booking-create",
    ),

    path(
        "my/",
        BookingListAPIView.as_view(),
        name="booking-list",
    ),

    path(
        "<int:pk>/",
        BookingDetailAPIView.as_view(),
        name="booking-detail",
    ),

    path(
    "<int:pk>/cancel/",
    BookingCancelAPIView.as_view(),
    name="booking-cancel",
),
]