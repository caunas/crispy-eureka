from django.contrib.auth import get_user_model
from django.test import TestCase

from authentication.serializers.account_serializers import RegistrationSerializer


class RegistrationSerializerTests(TestCase):
    """Testa a validação isolada dos dados de cadastro de uma conta."""

    def test_valid_data_is_accepted_and_email_is_normalized(self):
        """Confirma a aceitação de dados válidos e a normalização do email.

        Input fornece username, email com espaços e letras maiúsculas e uma
        senha forte no formato de dados esperado pelo serializer.

        Output confirma que os dados são válidos e que o email validado está
        sem espaços e em letras minúsculas.
        """
        serializer = RegistrationSerializer(
            data={
                "username": "ana",
                "email": "  ANA@EXAMPLE.COM ",
                "password": "Correct-Horse-Battery-42!",
            }
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data["email"], "ana@example.com")
        self.assertEqual(
            serializer.validated_data["password"], "Correct-Horse-Battery-42!"
        )

    def test_duplicate_username_is_rejected_case_insensitively(self):
        """Confirma que usernames existentes não podem ser reutilizados.

        Input cria um usuário e valida outro cadastro com o mesmo username,
        alterando apenas a capitalização.

        Output confirma que o serializer é inválido e associa o erro ao campo
        username.
        """
        get_user_model().objects.create_user(
            username="Ana",
            email="ana@example.com",
            password="Correct-Horse-Battery-42!",
        )
        serializer = RegistrationSerializer(
            data={
                "username": "ANA",
                "email": "bia@example.com",
                "password": "Correct-Horse-Battery-42!",
            }
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn("username", serializer.errors)

    def test_duplicate_email_is_rejected_case_insensitively(self):
        """Confirma que emails existentes não podem ser reutilizados.

        Input cria um usuário e valida outro cadastro com o mesmo email,
        alterando apenas a capitalização.

        Output confirma que o serializer é inválido e associa o erro ao campo
        email.
        """
        get_user_model().objects.create_user(
            username="ana",
            email="Ana@Example.com",
            password="Correct-Horse-Battery-42!",
        )
        serializer = RegistrationSerializer(
            data={
                "username": "bia",
                "email": "ANA@EXAMPLE.COM",
                "password": "Correct-Horse-Battery-42!",
            }
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn("email", serializer.errors)

    def test_invalid_email_is_rejected(self):
        """Confirma que valores que não representam emails são rejeitados.

        Input fornece username e senha válidos, mas um email sem formato
        válido para o campo EmailField.

        Output confirma que o serializer é inválido e associa o erro ao campo
        email.
        """
        serializer = RegistrationSerializer(
            data={
                "username": "ana",
                "email": "nao-e-email",
                "password": "Correct-Horse-Battery-42!",
            }
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn("email", serializer.errors)

    def test_weak_password_is_rejected(self):
        """Confirma que as regras de senha do Django são aplicadas.

        Input fornece username e email válidos, mas uma senha curta e comum.

        Output confirma que o serializer é inválido e associa o erro ao campo
        password.
        """
        serializer = RegistrationSerializer(
            data={
                "username": "ana",
                "email": "ana@example.com",
                "password": "123",
            }
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn("password", serializer.errors)

    def test_missing_required_fields_are_rejected(self):
        """Confirma que todos os campos obrigatórios precisam ser enviados.

        Input fornece um dicionário vazio como dados de entrada do serializer.

        Output confirma que username, email e password aparecem nos erros de
        validação.
        """
        serializer = RegistrationSerializer(data={})

        self.assertFalse(serializer.is_valid())
        self.assertEqual(set(serializer.errors), {"username", "email", "password"})
