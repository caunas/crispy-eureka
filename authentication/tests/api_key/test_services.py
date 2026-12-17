import hashlib
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase

from authentication.models import APIKey, Account
from authentication.services.api_key_services import create_api_key


class CreateAPIKeyTests(TestCase):
    """Testa a geração e persistência de API Keys."""

    def setUp(self):
        """Prepara a conta proprietária das chaves de teste.

        Input não recebe argumentos além da instância do teste.

        Output define self.account como uma conta persistida.
        """
        user = get_user_model().objects.create_user(username="ana")
        self.account = Account.objects.create(owner=user)

    def test_creates_key_and_returns_record_prefix_and_secret(self):
        """Cria uma chave associada à conta e retorna seus dados de emissão.

        Input recebe uma conta persistida e um nome de reconhecimento (str).

        Output retorna o registro, o prefixo público e a chave original (dict).
        """
        result = create_api_key(account=self.account, name="Integração")

        stored_key = APIKey.objects.get()
        self.assertEqual(
            set(result),
            {"api_key_record", "prefix", "api_key"},
        )
        self.assertEqual(result["api_key_record"], stored_key)
        self.assertEqual(stored_key.account, self.account)
        self.assertEqual(stored_key.name, "Integração")
        self.assertEqual(result["prefix"], stored_key.prefix)
        self.assertRegex(stored_key.prefix, r"^lcr_[0-9a-f]{8}$")
        self.assertTrue(result["api_key"].startswith(f"{stored_key.prefix}."))

    def test_persists_only_the_sha256_hash_of_the_key(self):
        """Persiste o hash da chave, sem guardar seu segredo em texto puro.

        Input recebe uma conta persistida e um nome (str), gerando uma chave.

        Output confirma que key_hash contém SHA-256 da chave retornada (str).
        """
        result = create_api_key(account=self.account, name="Produção")

        stored_key = result["api_key_record"]
        expected_hash = hashlib.sha256(
            result["api_key"].encode("utf-8")
        ).hexdigest()
        self.assertEqual(stored_key.key_hash, expected_hash)
        self.assertEqual(len(stored_key.key_hash), 64)
        self.assertNotEqual(stored_key.key_hash, result["api_key"])
        self.assertNotIn(result["api_key"], stored_key.key_hash)

    def test_each_call_generates_a_distinct_key(self):
        """Gera credenciais distintas em emissões consecutivas.

        Input chama o serviço duas vezes para a mesma conta e nome (str).

        Output confirma que prefixos e segredos são distintos.
        """
        first = create_api_key(account=self.account, name="Integração")
        second = create_api_key(account=self.account, name="Integração")

        self.assertNotEqual(first["prefix"], second["prefix"])
        self.assertNotEqual(first["api_key"], second["api_key"])
        self.assertEqual(APIKey.objects.count(), 2)

    def test_persistence_error_is_propagated(self):
        """Propaga falhas ocorridas ao persistir a credencial.

        Input simula erro de banco durante a criação de uma API Key.

        Output confirma que o serviço propaga a exceção e não cria registro.
        """
        with patch.object(APIKey.objects, "create", side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                create_api_key(account=self.account, name="Integração")

        self.assertEqual(APIKey.objects.count(), 0)
