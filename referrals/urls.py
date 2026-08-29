from django.urls import path
from .views import (
    MyReferralView,
    ReferralTreeView,
    ReferralStatsView,
)

urlpatterns = [
    path("my/", MyReferralView.as_view(), name="my-referral"),
    path("tree/", ReferralTreeView.as_view(), name="referral-tree"),
    path("stats/", ReferralStatsView.as_view(), name="referral-stats"),
]