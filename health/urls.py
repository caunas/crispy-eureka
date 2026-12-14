from django.urls import path

from health.views import live, ready


urlpatterns = [
    path("health/ready/", ready, name="health-ready"),
    path("health/live/", live, name="health-live"),
]
