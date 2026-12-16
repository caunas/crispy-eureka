from django.urls import path

from authentication.views.account_views import register
from authentication.views.api_key_views import api_keys


urlpatterns = [
    path("register", register, name="auth-register"),
    path("api-keys", api_keys, name="auth-api-keys"),
]
