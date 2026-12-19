from django.contrib.auth import get_user_model
from django.test import TestCase

from authentication.models import Account, APIKey
from authentication.serializers.api_key_serializers import (
    APIKeyCreateSerializer,
    APIKeyMetadataSerializer,
)


class APIKeyCreateSerializerTests(TestCase):
    """Testa a validação dos dados para criação de API Keys."""

    def test_valid_name_is_accepted_and_trimmed(self):
        """Aceita um nome válido e remove espaços nas extremidades.

        Input fornece o campo name como string com espaços externos.

        Output confirma validade e name normalizado em validated_data.
        """
        serializer = APIKeyCreateSerializer(data={"name": "  Integração  "})

        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data["name"], "Integração")

    def test_missing_name_is_rejected(self):
        """Rejeita a ausência do nome obrigatório.

        Input fornece um objeto vazio ao serializer de criação.

        Output confirma que a validação falha com erro no campo name.
        """
        serializer = APIKeyCreateSerializer(data={})

        self.assertFalse(serializer.is_valid())
        self.assertIn("name", serializer.errors)

    def test_blank_name_is_rejected(self):
        """Rejeita um nome vazio ou composto apenas por espaços.

        Input fornece name com espaços, normalizado pelo campo para string vazia.

        Output confirma que a validação falha com erro no campo name.
        """
        serializer = APIKeyCreateSerializer(data={"name": "   "})

        self.assertFalse(serializer.is_valid())
        self.assertIn("name", serializer.errors)

    def test_name_longer_than_maximum_is_rejected(self):
        """Rejeita nomes maiores que o limite de 100 caracteres.

        Input fornece name com 101 caracteres.

        Output confirma que a validação falha com erro no campo name.
        """
        serializer = APIKeyCreateSerializer(data={"name": "a" * 101})

        self.assertFalse(serializer.is_valid())
        self.assertIn("name", serializer.errors)


class APIKeyMetadataSerializerTests(TestCase):
    """Testa a representação pública dos metadados de API Keys."""

    def setUp(self):
        """Cria uma API Key para validar sua representação pública.

        Input não recebe argumentos além da instância do teste.

        Output define self.api_key como registro persistido para os testes.
        """
        user = get_user_model().objects.create_user(username="ana")
        account = Account.objects.create(owner=user)
        self.api_key = APIKey.objects.create(
            account=account,
            name="Integração",
            prefix="lcr_public",
            key_hash="a" * 64,
        )

    def test_represents_only_public_metadata(self):
        """Expõe metadados previstos sem revelar dados internos da chave.

        Input serializa uma instância APIKey persistida.

        Output contém metadados e revoked_at, sem segredo, hash ou conta.
        """
        data = APIKeyMetadataSerializer(self.api_key).data

        self.assertEqual(
            set(data),
            {"id", "name", "prefix", "created_at", "revoked_at"},
        )
        self.assertEqual(data["id"], self.api_key.id)
        self.assertEqual(data["name"], "Integração")
        self.assertEqual(data["prefix"], "lcr_public")
        self.assertNotIn("api_key", data)
        self.assertNotIn("key_hash", data)
        self.assertNotIn("account", data)
        self.assertIsNone(data["revoked_at"])

    def test_metadata_fields_are_read_only(self):
        """Impede alterar metadados por meio do serializer de resposta.

        Input tenta validar dados fornecidos para campos representados como saída.

        Output confirma que não há dados graváveis em validated_data.
        """
        serializer = APIKeyMetadataSerializer(
            self.api_key,
            data={"name": "Alterado", "prefix": "lcr_attacker"},
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data, {})
