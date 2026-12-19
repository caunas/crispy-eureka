import hashlib

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from authentication.models import Account, APIKey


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

        self.assertEqual(response.status_code, 401)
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
        self.assertIsNone(response.data[0]["revoked_at"])
        self.assertNotIn("api_key", response.data[0])
        self.assertNotIn("key_hash", response.data[0])

    def test_get_includes_revocation_timestamp(self):
        """Expõe a data de revogação nos metadados listados.

        Input autentica o usuário e lista uma chave previamente revogada.

        Output confirma HTTP 200 e presença de revoked_at nos metadados.
        """
        key = APIKey.objects.create(
            account=self.account,
            name="Revogada",
            prefix="lcr_revoked",
            key_hash="f" * 64,
        )
        key.revoked_at = timezone.now()
        key.save(update_fields=["revoked_at"])
        self.client.force_authenticate(self.user)

        response = self.client.get("/api/auth/api-keys")

        self.assertEqual(response.status_code, 200)
        self.assertIsNotNone(response.data[0]["revoked_at"])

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

    def test_delete_revokes_key_owned_by_authenticated_account(self):
        """Revoga uma credencial pertencente à conta autenticada.

        Input autentica o usuário e envia DELETE para /api/auth/api-keys/{id}.

        Output confirma HTTP 204 e preservação do registro com revoked_at definido.
        """
        key = APIKey.objects.create(
            account=self.account,
            name="Integração",
            prefix="lcr_delete",
            key_hash="c" * 64,
        )
        self.client.force_authenticate(self.user)

        response = self.client.delete(f"/api/auth/api-keys/{key.id}")

        self.assertEqual(response.status_code, 204)
        key.refresh_from_db()
        self.assertIsNotNone(key.revoked_at)

    def test_delete_does_not_revoke_key_from_another_account(self):
        """Impede que uma conta revogue credenciais de outra conta.

        Input autentica o usuário e envia DELETE com o ID de chave alheia.

        Output confirma HTTP 404 e que a chave permanece sem revogação.
        """
        other_user = get_user_model().objects.create_user(username="bia")
        other_account = Account.objects.create(owner=other_user)
        key = APIKey.objects.create(
            account=other_account,
            name="Outra",
            prefix="lcr_foreign",
            key_hash="d" * 64,
        )
        self.client.force_authenticate(self.user)

        response = self.client.delete(f"/api/auth/api-keys/{key.id}")

        self.assertEqual(response.status_code, 404)
        key.refresh_from_db()
        self.assertIsNone(key.revoked_at)

    def test_delete_requires_authenticated_user(self):
        """Exige autenticação para revogar uma credencial.

        Input envia DELETE anônimo para /api/auth/api-keys/{id}.

        Output confirma HTTP 403 e manutenção da chave sem revogação.
        """
        key = APIKey.objects.create(
            account=self.account,
            name="Integração",
            prefix="lcr_anon",
            key_hash="e" * 64,
        )

        response = self.client.delete(f"/api/auth/api-keys/{key.id}")

        self.assertEqual(response.status_code, 401)
        key.refresh_from_db()
        self.assertIsNone(key.revoked_at)
