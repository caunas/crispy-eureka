from django.urls import path

from authentication.views.account_views import register
from authentication.views.api_key_views import api_key_detail, api_keys
from authentication.views.jwt_views import obtain_tokens, refresh_access_token


urlpatterns = [
    path("register", register, name="auth-register"),
    path("token/", obtain_tokens, name="auth-token-obtain"),
    path("token/refresh", refresh_access_token, name="auth-token-refresh"),
    path("api-keys", api_keys, name="auth-api-keys"),
    path("api-keys/<int:api_key_id>", api_key_detail, name="auth-api-key-detail"),
]
