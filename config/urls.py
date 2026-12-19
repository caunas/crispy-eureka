from django.conf import settings
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("api/", include("health.urls")),
    path("api/", include("collaborators.urls")),
    path("api/", include("consultations.urls")),
    path("api/auth/", include("authentication.urls")),
]

if settings.DEBUG:
    urlpatterns.append(path("admin/", admin.site.urls))
