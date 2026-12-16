import hashlib
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase

from authentication.models import APIKey, Account
from authentication.services.account_services import create_registration


class CreateRegistrationTests(TestCase):
    """Testa a criação transacional de uma nova conta."""

    def test_creates_user_account_and_api_key(self):
        """Context: verifica o resultado do cadastro concluído.

        Input: recebe os dados válidos username, email e password (str).

        Output: confirma que usuário, conta e chave foram criados e relacionados.
        """
        result = create_registration(
            username="ana",
            email="ana@example.com",
            password="a-strong-registration-password",
        )

        user_model = get_user_model()
        user = user_model.objects.get(username="ana")
        account = Account.objects.get(owner=user)
        api_key_record = APIKey.objects.get(account=account)

        self.assertEqual(result["user"], user)
        self.assertEqual(result["account"], account)
        self.assertTrue(user.check_password("a-strong-registration-password"))
        self.assertEqual(result["api_key_prefix"], api_key_record.prefix)
        self.assertTrue(result["api_key"].startswith(f"{api_key_record.prefix}."))
        self.assertEqual(len(result["api_key_prefix"]), 12)

    def test_stores_only_the_api_key_hash(self):
        """Context: verifica que a chave original não é persistida.

        Input: recebe dados válidos de cadastro (str).

        Output: confirma que apenas o SHA-256 da chave é armazenado (str).
        """
        result = create_registration(
            username="bruna",
            email="bruna@example.com",
            password="another-strong-registration-password",
        )
        api_key_record = APIKey.objects.get(account=result["account"])
        expected_hash = hashlib.sha256(
            result["api_key"].encode("utf-8")
        ).hexdigest()

        self.assertEqual(api_key_record.key_hash, expected_hash)
        self.assertNotEqual(api_key_record.key_hash, result["api_key"])
        self.assertNotIn(result["api_key"], api_key_record.key_hash)

    def test_rolls_back_user_and_account_when_api_key_creation_fails(self):
        """Context: verifica a atomicidade do fluxo de cadastro.

        Input: recebe dados válidos e simula falha ao persistir a API key.

        Output: propaga a falha e deixa usuário e conta sem persistência.
        """
        user_model = get_user_model()
        with patch.object(APIKey.objects, "create", side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                create_registration(
                    username="caio",
                    email="caio@example.com",
                    password="a-third-strong-registration-password",
                )

        self.assertFalse(user_model.objects.filter(username="caio").exists())
        self.assertFalse(Account.objects.filter(owner__username="caio").exists())
