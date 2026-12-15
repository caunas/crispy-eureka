from django.urls import path

from authentication.views.account_views import register


urlpatterns = [
    path("register", register, name="auth-register"),
]
