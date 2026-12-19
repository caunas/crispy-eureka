from datetime import datetime, timezone as datetime_timezone

from django.contrib.auth import authenticate, get_user_model
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_jwt.settings import api_settings


@api_view(["POST"])
@permission_classes([AllowAny])
def obtain_tokens(request):
    """Emite access e refresh tokens para um usuário.

    Input aceita POST JSON com username (str) e password (str); demais métodos
    retornam HTTP 405 e credenciais inválidas retornam HTTP 400.

    Output retorna HTTP 200 com access e refresh (str), ou HTTP 400 para corpo
    incompleto ou credenciais inválidas.
    """
    username = request.data.get("username")
    password = request.data.get("password")
    if not isinstance(username, str) or not isinstance(password, str):
        return Response(
            {"detail": "Informe username e password."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = authenticate(request, username=username, password=password)
    if user is None or not user.is_active:
        return Response(
            {"detail": "Credenciais inválidas."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    refresh_payload = api_settings.JWT_PAYLOAD_HANDLER(user)
    refresh_payload["token_type"] = "refresh"
    refresh_payload["exp"] = datetime.now(datetime_timezone.utc) + (
        api_settings.JWT_REFRESH_EXPIRATION_DELTA
    )
    refresh = api_settings.JWT_ENCODE_HANDLER(refresh_payload)

    access_payload = api_settings.JWT_PAYLOAD_HANDLER(user)
    access_payload["token_type"] = "access"
    access = api_settings.JWT_ENCODE_HANDLER(access_payload)
    return Response({"access": access, "refresh": refresh})


@api_view(["POST"])
@permission_classes([AllowAny])
def refresh_access_token(request):
    """Emite um novo access token a partir de um refresh token válido.

    Input aceita POST JSON contendo refresh (str); demais métodos retornam
    HTTP 405 e token inválido ou expirado retorna HTTP 400.

    Output retorna HTTP 200 com access (str), ou HTTP 400 para refresh inválido.
    """
    token = request.data.get("refresh")
    if not isinstance(token, str):
        return Response(
            {"detail": "Informe o refresh token."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        payload = api_settings.JWT_DECODE_HANDLER(token)
    except Exception:
        return Response(
            {"detail": "Refresh token inválido ou expirado."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if payload.get("token_type") != "refresh":
        return Response(
            {"detail": "Refresh token inválido ou expirado."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user_model = get_user_model()
    try:
        user = user_model.objects.get_by_natural_key(payload.get("username"))
    except (user_model.DoesNotExist, TypeError, ValueError):
        user = None
    if user is None or not user.is_active:
        return Response(
            {"detail": "Refresh token inválido ou expirado."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    access_payload = api_settings.JWT_PAYLOAD_HANDLER(user)
    access_payload["token_type"] = "access"
    access = api_settings.JWT_ENCODE_HANDLER(access_payload)
    return Response({"access": access})
