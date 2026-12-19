import hashlib

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from authentication.models import Account, APIKey
from collaborators.models import Collaborator
from consultations.models import Consultation


class ConsultationEndpointTests(TestCase):
    """Verifica as operações HTTP disponíveis para consultas."""

    def setUp(self):
        """Context: Prepara credenciais e colaborador para requisições.

        Input: Não recebe argumentos além da instância de teste.

        Output: Define cliente, API Key e colaborador para os testes.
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
        self.collaborator = Collaborator.objects.create(
            social_name="Alex Silva",
            profession="Psicóloga",
            address="Rua Um, 10",
            contact="alex@example.com",
        )

    def authenticate(self):
        """Context: Adiciona a API Key às próximas requisições.

        Input: Não recebe argumentos além da instância de teste.

        Output: Define o cabeçalho Authorization com a chave válida.
        """
        self.client.credentials(HTTP_AUTHORIZATION=f"ApiKey {self.api_key}")

    def test_list_requires_valid_api_key(self):
        """Context: Protege consultas com autenticação por API Key.

        Input: Envia GET JSON para /api/consultations/ sem credencial.

        Output: Retorna HTTP 401 sem listar consultas.
        """
        response = self.client.get("/api/consultations/")

        self.assertEqual(response.status_code, 401)

    def test_create_list_and_filter_consultations(self):
        """Context: Cria consultas e filtra a coleção por colaborador.

        Input: Envia POST e GET JSON à coleção autenticada.

        Output: Retorna HTTP 201 para criação e HTTP 200 para listagens.
        """
        self.authenticate()
        payload = {
            "date": "2026-12-20T15:30:00-03:00",
            "collaborator": self.collaborator.id,
        }

        created = self.client.post("/api/consultations/", payload, format="json")
        listed = self.client.get("/api/consultations/")
        filtered = self.client.get(
            "/api/consultations/", {"collaborator_id": self.collaborator.id}
        )
        empty_filter = self.client.get("/api/consultations/?collaborator_id=99999")

        self.assertEqual(created.status_code, 201)
        self.assertEqual(created.data["collaborator"], self.collaborator.id)
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(len(listed.data), 1)
        self.assertEqual(len(filtered.data), 1)
        self.assertEqual(empty_filter.data, [])

    def test_invalid_filter_and_missing_collaborator_are_rejected(self):
        """Context: Valida parâmetro de filtro e colaborador obrigatório.

        Input: Envia GET com filtro inválido e POST sem colaborador.

        Output: Retorna HTTP 400 para ambos os payloads inválidos.
        """
        self.authenticate()

        invalid_filter = self.client.get("/api/consultations/?collaborator_id=abc")
        missing_collaborator = self.client.post(
            "/api/consultations/", {"date": "2026-12-20T15:30:00Z"}, format="json"
        )

        self.assertEqual(invalid_filter.status_code, 400)
        self.assertEqual(missing_collaborator.status_code, 400)

    def test_detail_supports_update_delete_and_missing_resource(self):
        """Context: Atualiza, remove e trata consulta inexistente.

        Input: Envia PATCH e DELETE JSON usando ID de caminho.

        Output: Retorna HTTP 200, 204 sem corpo e 404 para ID inexistente.
        """
        self.authenticate()
        consultation = Consultation.objects.create(
            date="2026-12-20T15:30:00Z", collaborator=self.collaborator
        )
        url = f"/api/consultations/{consultation.id}/"

        updated = self.client.patch(
            url, {"date": "2026-12-21T16:30:00Z"}, format="json"
        )
        deleted = self.client.delete(url)
        missing = self.client.get(url)

        self.assertEqual(updated.status_code, 200)
        self.assertEqual(deleted.status_code, 204)
        self.assertEqual(deleted.content, b"")
        self.assertEqual(missing.status_code, 404)
