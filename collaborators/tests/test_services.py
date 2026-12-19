from django.test import TestCase

from collaborators.models import Collaborator
from collaborators.services.collaborator_services import (
    create_collaborator,
    delete_collaborator,
    list_collaborators,
    update_collaborator,
)


class CollaboratorServiceTests(TestCase):
    """Testa operações de persistência dos serviços de collaborators."""

    def setUp(self):
        """Define os campos comuns usados na criação dos colaboradores.

        Input: Não recebe argumentos além da instância do teste.

        Output: Define self.collaborator_data (dict) com campos válidos.
        """
        self.collaborator_data = {
            "social_name": "Ana Souza",
            "profession": "Psicóloga",
            "address": "Rua das Flores, 123",
            "contact": "ana@example.com",
        }

    def test_list_collaborators_returns_records_in_id_order(self):
        """Lista colaboradores em ordem crescente de ID.

        Input: Persiste dois colaboradores e chama list_collaborators().

        Output: Retorna QuerySet com os dois registros na ordem de criação.
        """
        first = Collaborator.objects.create(**self.collaborator_data)
        second = Collaborator.objects.create(
            **{**self.collaborator_data, "social_name": "Bia Silva"}
        )

        collaborators = list(list_collaborators())

        self.assertEqual([item.id for item in collaborators], [first.id, second.id])

    def test_list_collaborators_returns_empty_queryset_when_no_records_exist(self):
        """Retorna uma coleção vazia quando não há colaboradores.

        Input: Chama list_collaborators() sem registros persistidos.

        Output: Retorna QuerySet vazio de Collaborator.
        """
        self.assertEqual(list(list_collaborators()), [])

    def test_create_collaborator_persists_and_returns_record(self):
        """Persiste um colaborador e retorna sua instância.

        Input: Fornece os campos válidos como argumentos nomeados ao serviço.

        Output: Retorna Collaborator persistido com todos os campos informados.
        """
        collaborator = create_collaborator(**self.collaborator_data)

        self.assertIsInstance(collaborator, Collaborator)
        self.assertTrue(Collaborator.objects.filter(pk=collaborator.pk).exists())
        self.assertEqual(collaborator.social_name, "Ana Souza")

    def test_update_collaborator_persists_only_supplied_fields(self):
        """Atualiza os campos fornecidos e mantém os demais inalterados.

        Input: Fornece colaborador salvo e novo social_name e contact.

        Output: Retorna a instância atualizada e persiste os valores no banco.
        """
        collaborator = Collaborator.objects.create(**self.collaborator_data)

        updated = update_collaborator(
            collaborator,
            social_name="Ana Silva",
            contact="ana.silva@example.com",
        )
        updated.refresh_from_db()

        self.assertIs(updated, collaborator)
        self.assertEqual(updated.social_name, "Ana Silva")
        self.assertEqual(updated.contact, "ana.silva@example.com")
        self.assertEqual(updated.profession, "Psicóloga")
        self.assertEqual(updated.address, "Rua das Flores, 123")

    def test_update_collaborator_without_fields_returns_instance_unchanged(self):
        """Mantém o colaborador inalterado quando nenhum campo é fornecido.

        Input: Fornece ao serviço uma instância persistida sem campos adicionais.

        Output: Retorna a mesma instância com os valores originais preservados.
        """
        collaborator = Collaborator.objects.create(**self.collaborator_data)

        updated = update_collaborator(collaborator)
        updated.refresh_from_db()

        self.assertIs(updated, collaborator)
        self.assertEqual(updated.social_name, "Ana Souza")
        self.assertEqual(updated.contact, "ana@example.com")

    def test_delete_collaborator_removes_record_and_returns_delete_result(self):
        """Remove o colaborador e retorna o resultado de exclusão do Django.

        Input: Fornece ao serviço uma instância de Collaborator persistida.

        Output: Retorna quantidade e detalhes da exclusão e remove o registro.
        """
        collaborator = Collaborator.objects.create(**self.collaborator_data)

        deleted_count, deleted_models = delete_collaborator(collaborator)

        self.assertEqual(deleted_count, 1)
        self.assertEqual(deleted_models, {"collaborators.Collaborator": 1})
        self.assertFalse(Collaborator.objects.filter(pk=collaborator.pk).exists())
