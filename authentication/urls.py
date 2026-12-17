from django.urls import path

from authentication.views.account_views import register
from authentication.views.api_key_views import api_key_detail, api_keys


urlpatterns = [
    path("register", register, name="auth-register"),
    path("api-keys", api_keys, name="auth-api-keys"),
    path("api-keys/<int:api_key_id>", api_key_detail, name="auth-api-key-detail"),
]
