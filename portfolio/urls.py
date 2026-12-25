from django.urls import path

from .views import LandingDataView, LeadCreateView

urlpatterns = [
    path("landing/", LandingDataView.as_view(), name="landing-data"),
    path("leads/", LeadCreateView.as_view(), name="lead-create"),
]