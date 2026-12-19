from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from rest_framework_jwt.settings import api_settings


class JWTViewTests(TestCase):
    """Testa emissão e renovação de JWT pela API."""

    def setUp(self):
        """Cria usuário e cliente HTTP para os cenários da API.

        Input não recebe argumentos além da instância do teste.

        Output guarda o usuário de teste e um cliente APIClient sem autenticação.
        """
        self.password = "Correct-Horse-Battery-42!"
        self.user = get_user_model().objects.create_user(
            username="jwt-user", password=self.password
        )
        self.client = APIClient()

    def test_obtain_returns_access_and_refresh_tokens(self):
        """Emite access e refresh tokens para credenciais válidas.

        Input envia POST JSON com username e password para /api/auth/token/.

        Output retorna HTTP 200 com access e refresh distintos.
        """
        response = self.client.post(
            "/api/auth/token/",
            {"username": self.user.username, "password": self.password},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertNotEqual(response.data["access"], response.data["refresh"])

    def test_obtain_rejects_invalid_credentials(self):
        """Rejeita credenciais inválidas.

        Input envia POST JSON com senha incorreta para /api/auth/token/.

        Output retorna HTTP 400 sem emitir tokens.
        """
        response = self.client.post(
            "/api/auth/token/",
            {"username": self.user.username, "password": "wrong"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_access_token_authenticates_api_key_administration_route(self):
        """Usa o access token emitido para acessar uma rota protegida.

        Input obtém um token por POST JSON e envia GET com Bearer para
        /api/auth/api-keys.

        Output confirma HTTP 200 e lista vazia para a conta do usuário.
        """
        from authentication.models import Account

        Account.objects.create(owner=self.user)
        token_response = self.client.post(
            "/api/auth/token/",
            {"username": self.user.username, "password": self.password},
            format="json",
        )
        self.assertEqual(token_response.status_code, 200)

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token_response.data['access']}"
        )
        response = self.client.get("/api/auth/api-keys")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, [])

    def test_refresh_returns_new_access_token(self):
        """Renova access token usando um refresh válido.

        Input envia POST JSON com refresh para /api/auth/token/refresh.

        Output retorna HTTP 200 com novo access token.
        """
        payload = api_settings.JWT_PAYLOAD_HANDLER(self.user)
        payload["token_type"] = "refresh"
        payload["exp"] = timezone.now() + timedelta(days=7)
        refresh = api_settings.JWT_ENCODE_HANDLER(payload)

        response = self.client.post(
            "/api/auth/token/refresh", {"refresh": refresh}, format="json"
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)

    def test_refresh_rejects_access_token(self):
        """Não aceita access token no endpoint de renovação.

        Input envia POST JSON com access token para /api/auth/token/refresh.

        Output retorna HTTP 400 sem emitir outro token.
        """
        access = api_settings.JWT_ENCODE_HANDLER(
            api_settings.JWT_PAYLOAD_HANDLER(self.user)
        )

        response = self.client.post(
            "/api/auth/token/refresh", {"refresh": access}, format="json"
        )

        self.assertEqual(response.status_code, 400)
