import hashlib

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from authentication.models import APIKey, Account


class APIKeyViewTests(TestCase):
    """Testa a emissão e listagem de API Keys via HTTP."""

    def setUp(self):
        """Prepara a conta autenticada para as requisições de teste.

        Input não recebe argumentos adicionais além da instância do teste.

        Output define self.client como cliente autenticado e self.account como
        a conta proprietária das chaves usadas nos testes.
        """
        self.user = get_user_model().objects.create_user(
            username="ana",
            email="ana@example.com",
            password="Correct-Horse-Battery-42!",
        )
        self.account = Account.objects.create(owner=self.user)
        self.client = APIClient()

    def test_post_requires_authenticated_user(self):
        """Rejeita emissão de chave por usuário anônimo.

        Input envia POST JSON sem autenticação para /api/auth/api-keys.

        Output confirma HTTP 403 e que nenhuma API Key foi criada.
        """
        response = self.client.post(
            "/api/auth/api-keys", {"name": "Integração"}, format="json"
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(APIKey.objects.count(), 0)

    def test_post_creates_key_and_returns_secret_once(self):
        """Emite uma credencial e persiste somente seu hash.

        Input autentica o usuário e envia POST JSON com o nome da credencial.

        Output confirma HTTP 201, retorno do segredo original e persistência
        do hash associado à conta do usuário.
        """
        self.client.force_authenticate(self.user)
        response = self.client.post(
            "/api/auth/api-keys", {"name": "Integração"}, format="json"
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["name"], "Integração")
        api_key = response.data["api_key"]
        stored_key = APIKey.objects.get()
        self.assertEqual(stored_key.account, self.account)
        self.assertEqual(stored_key.prefix, response.data["prefix"])
        self.assertEqual(
            stored_key.key_hash,
            hashlib.sha256(api_key.encode("utf-8")).hexdigest(),
        )

    def test_get_lists_metadata_without_key_secret(self):
        """Lista metadados da conta sem revelar segredos.

        Input autentica o usuário, cria uma chave e envia GET à rota.

        Output confirma HTTP 200 com nome e prefixo, sem chave original ou hash.
        """
        self.client.force_authenticate(self.user)
        APIKey.objects.create(
            account=self.account,
            name="Integração",
            prefix="lcr_public",
            key_hash="a" * 64,
        )

        response = self.client.get("/api/auth/api-keys")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["name"], "Integração")
        self.assertEqual(response.data[0]["prefix"], "lcr_public")
        self.assertNotIn("api_key", response.data[0])
        self.assertNotIn("key_hash", response.data[0])

    def test_get_lists_only_authenticated_users_account(self):
        """Restringe a listagem à conta do usuário autenticado.

        Input autentica o usuário e cria uma chave para outra conta.

        Output confirma HTTP 200 com lista vazia para a conta autenticada.
        """
        other_user = get_user_model().objects.create_user(username="bia")
        other_account = Account.objects.create(owner=other_user)
        APIKey.objects.create(
            account=other_account,
            name="Outra",
            prefix="lcr_other",
            key_hash="b" * 64,
        )
        self.client.force_authenticate(self.user)

        response = self.client.get("/api/auth/api-keys")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, [])
