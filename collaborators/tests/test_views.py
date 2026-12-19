import hashlib

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from authentication.models import Account, APIKey
from collaborators.models import Collaborator
from consultations.models import Consultation


class CollaboratorEndpointTests(TestCase):
    """Verifica as operações HTTP disponíveis para colaboradores."""

    def setUp(self):
        """Context: Prepara cliente, conta e API Key para os testes.

        Input: Não recebe argumentos além da instância de teste.

        Output: Define self.client e self.api_key como objetos de teste.
        """
        user = get_user_model().objects.create_user(username="ana")
        account = Account.objects.create(owner=user)
        self.api_key = "lcr_test.secret-value"
        APIKey.objects.create(
            account=account,
            name="Teste",
            prefix="lcr_test",
            key_hash=hashlib.sha256(self.api_key.encode()).hexdigest(),
        )
        self.client = APIClient()

    def authenticate(self):
        """Context: Adiciona a API Key às próximas requisições do cliente.

        Input: Não recebe argumentos além da instância de teste.

        Output: Define o cabeçalho Authorization do cliente para API Key.
        """
        self.client.credentials(HTTP_AUTHORIZATION=f"ApiKey {self.api_key}")

    def test_list_requires_valid_api_key(self):
        """Context: Protege a listagem de colaboradores por API Key.

        Input: Envia GET JSON para /api/collaborators/ sem credencial.

        Output: Retorna HTTP 401 e não lista dados sem chave válida.
        """
        response = self.client.get("/api/collaborators/")

        self.assertEqual(response.status_code, 401)

    def test_create_and_list_collaborator(self):
        """Context: Cria e lista um profissional de saúde.

        Input: Envia POST e GET JSON autenticados à coleção collaborators.

        Output: Retorna HTTP 201 ao criar e HTTP 200 com o registro na lista.
        """
        self.authenticate()
        payload = {
            "social_name": "Alex Silva",
            "profession": "Psicóloga",
            "address": "Rua Um, 10",
            "contact": "alex@example.com",
        }

        created = self.client.post("/api/collaborators/", payload, format="json")
        listed = self.client.get("/api/collaborators/")

        self.assertEqual(created.status_code, 201)
        self.assertEqual(created.data["social_name"], payload["social_name"])
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(len(listed.data), 1)

    def test_detail_supports_update_and_delete(self):
        """Context: Atualiza e remove um colaborador existente.

        Input: Envia PATCH e DELETE autenticados com o ID no caminho.

        Output: Retorna HTTP 200 na atualização e HTTP 204 sem corpo ao excluir.
        """
        self.authenticate()
        collaborator = Collaborator.objects.create(
            social_name="Alex Silva",
            profession="Psicóloga",
            address="Rua Um, 10",
            contact="alex@example.com",
        )

        updated = self.client.patch(
            f"/api/collaborators/{collaborator.id}/",
            {"contact": "novo@example.com"},
            format="json",
        )
        deleted = self.client.delete(f"/api/collaborators/{collaborator.id}/")

        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.data["contact"], "novo@example.com")
        self.assertEqual(deleted.status_code, 204)
        self.assertFalse(Collaborator.objects.exists())

    def test_invalid_api_key_is_rejected(self):
        """Context: Rejeita credencial ausente ou inválida.

        Input: Envia GET JSON com uma API Key que não existe.

        Output: Retorna HTTP 401 sem expor a coleção protegida.
        """
        self.client.credentials(HTTP_AUTHORIZATION="ApiKey inválida")

        response = self.client.get("/api/collaborators/")

        self.assertEqual(response.status_code, 401)

    def test_revoked_api_key_is_rejected(self):
        """Context: Impede uso de uma API Key revogada.

        Input: Revoga a chave cadastrada e solicita a coleção com seu segredo.

        Output: Retorna HTTP 401 e bloqueia a requisição.
        """
        from django.utils import timezone

        key = APIKey.objects.get()
        key.revoked_at = timezone.now()
        key.save(update_fields=["revoked_at"])
        self.authenticate()

        response = self.client.get("/api/collaborators/")

        self.assertEqual(response.status_code, 401)

    def test_delete_with_consultations_returns_conflict(self):
        """Context: Preserva o colaborador enquanto houver consultas vinculadas.

        Input: Envia DELETE autenticado ao colaborador associado a consulta.

        Output: Retorna HTTP 409 e mantém colaborador e consulta persistidos.
        """
        self.authenticate()
        collaborator = Collaborator.objects.create(
            social_name="Alex Silva",
            profession="Psicóloga",
            address="Rua Um, 10",
            contact="alex@example.com",
        )
        consultation = Consultation.objects.create(
            date="2026-12-20T15:30:00Z", collaborator=collaborator
        )

        response = self.client.delete(f"/api/collaborators/{collaborator.id}/")

        self.assertEqual(response.status_code, 409)
        self.assertTrue(Collaborator.objects.filter(pk=collaborator.pk).exists())
        self.assertTrue(Consultation.objects.filter(pk=consultation.pk).exists())
