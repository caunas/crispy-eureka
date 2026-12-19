import hashlib

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from authentication.models import Account, APIKey


class RegisterViewTests(TestCase):
    """Testa o cadastro bem-sucedido pela rota pública."""

    def test_register_returns_bad_request_for_duplicate_email(self):
        """Confirma que emails já cadastrados são rejeitados.

        Input envia duas requisições POST JSON à rota de cadastro, com o mesmo
        email e usernames diferentes.

        Output confirma HTTP 400 na segunda requisição e apenas um usuário
        persistido.
        """
        client = APIClient()
        registration_data = {
            "username": "ana",
            "email": "ana@example.com",
            "password": "Correct-Horse-Battery-42!",
        }
        first_response = client.post(
            "/api/auth/register", registration_data, format="json"
        )
        duplicate_response = client.post(
            "/api/auth/register",
            {
                **registration_data,
                "username": "bia",
            },
            format="json",
        )

        self.assertEqual(first_response.status_code, 201)
        self.assertEqual(duplicate_response.status_code, 400)
        self.assertEqual(get_user_model().objects.count(), 1)

    def test_register_returns_bad_request_for_invalid_password(self):
        """Confirma que senhas fora dos padrões são rejeitadas.

        Input envia POST JSON à rota de cadastro com uma senha curta e simples.

        Output confirma HTTP 400 e que nenhum usuário foi persistido.
        """
        client = APIClient()
        response = client.post(
            "/api/auth/register",
            {
                "username": "ana",
                "email": "ana@example.com",
                "password": "123",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(get_user_model().objects.count(), 0)

    def test_register_creates_user_account_and_api_key(self):
        """Verifica a criação dos recursos e a resposta do cadastro.

        Input envia POST JSON para ``/api/auth/register`` com username, email
        e password válidos, sem argumentos adicionais para o teste.

        Output confirma HTTP 201, os dados públicos esperados e a persistência
        de usuário, conta e hash da API Key, sem armazenar a chave original.
        """
        client = APIClient()
        response = client.post(
            "/api/auth/register",
            {
                "username": "ana",
                "email": "ana@example.com",
                "password": "Correct-Horse-Battery-42!",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            response.data["user"],
            {
                "id": response.data["user"]["id"],
                "username": "ana",
                "email": "ana@example.com",
            },
        )
        self.assertEqual(
            response.data["api_key_prefix"], response.data["api_key"].split(".")[0]
        )
        self.assertEqual(get_user_model().objects.count(), 1)
        self.assertEqual(Account.objects.count(), 1)
        self.assertEqual(APIKey.objects.count(), 1)

        stored_key = APIKey.objects.get()
        self.assertEqual(stored_key.account.owner.username, "ana")
        self.assertEqual(stored_key.account_id, response.data["account"]["id"])
        self.assertEqual(
            stored_key.key_hash,
            hashlib.sha256(response.data["api_key"].encode("utf-8")).hexdigest(),
        )
        self.assertNotEqual(stored_key.key_hash, response.data["api_key"])
