from django.test import TestCase

from collaborators.models import Collaborator
from collaborators.serializers import CollaboratorSerializer


class CollaboratorSerializerTests(TestCase):
    """Testa validação e persistência dos dados de colaboradores."""

    def setUp(self):
        """Prepara os dados válidos reutilizados nos testes.

        Input: Não recebe argumentos além da instância do teste.

        Output: Define self.valid_data (dict) com os campos do colaborador.
        """
        self.valid_data = {
            "social_name": "Ana Souza",
            "profession": "Psicóloga",
            "address": "Rua das Flores, 123",
            "contact": "ana@example.com",
        }

    def test_valid_data_is_accepted(self):
        """Aceita os campos válidos de um colaborador.

        Input: Fornece self.valid_data (dict) como entrada do serializer.

        Output: Confirma que o serializer é válido e preserva os dados.
        """
        serializer = CollaboratorSerializer(data=self.valid_data)

        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(serializer.validated_data, self.valid_data)

    def test_missing_required_fields_are_rejected(self):
        """Rejeita a ausência de qualquer campo obrigatório.

        Input: Fornece um objeto vazio ao serializer de colaborador.

        Output: Confirma erros para social_name, profession, address e contact.
        """
        serializer = CollaboratorSerializer(data={})

        self.assertFalse(serializer.is_valid())
        self.assertEqual(
            set(serializer.errors),
            {"social_name", "profession", "address", "contact"},
        )

    def test_fields_longer_than_model_limits_are_rejected(self):
        """Rejeita valores que excedem o limite definido no modelo.

        Input: Fornece social_name acima de 255 e address acima de 500 caracteres.

        Output: Confirma erros de validação nos dois campos excedidos.
        """
        invalid_data = {
            **self.valid_data,
            "social_name": "a" * 256,
            "address": "a" * 501,
        }
        serializer = CollaboratorSerializer(data=invalid_data)

        self.assertFalse(serializer.is_valid())
        self.assertIn("social_name", serializer.errors)
        self.assertIn("address", serializer.errors)

    def test_id_is_read_only(self):
        """Ignora o ID informado pelo cliente durante a validação.

        Input: Fornece os campos válidos e um id arbitrário ao serializer.

        Output: Confirma validade e ausência de id em validated_data.
        """
        serializer = CollaboratorSerializer(data={**self.valid_data, "id": 99})

        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertNotIn("id", serializer.validated_data)

    def test_create_persists_a_collaborator(self):
        """Cria um colaborador persistido a partir dos dados validados.

        Input: Fornece self.valid_data (dict) ao serializer e chama save.

        Output: Retorna instância Collaborator salva com os campos informados.
        """
        serializer = CollaboratorSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid(), serializer.errors)

        collaborator = serializer.save()

        self.assertIsInstance(collaborator, Collaborator)
        self.assertTrue(Collaborator.objects.filter(pk=collaborator.pk).exists())
        self.assertEqual(serializer.data["social_name"], "Ana Souza")

    def test_partial_update_persists_only_provided_fields(self):
        """Atualiza parcialmente um colaborador sem alterar outros campos.

        Input: Fornece instância persistida, novo social_name e partial=True.

        Output: Retorna Collaborator atualizado e mantém os campos omitidos.
        """
        collaborator = Collaborator.objects.create(**self.valid_data)
        serializer = CollaboratorSerializer(
            collaborator,
            data={"social_name": "Ana Silva"},
            partial=True,
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)

        updated_collaborator = serializer.save()
        updated_collaborator.refresh_from_db()

        self.assertEqual(updated_collaborator.social_name, "Ana Silva")
        self.assertEqual(updated_collaborator.profession, "Psicóloga")
        self.assertEqual(updated_collaborator.address, "Rua das Flores, 123")
        self.assertEqual(updated_collaborator.contact, "ana@example.com")
