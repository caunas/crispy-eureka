from datetime import datetime, timezone

from django.test import TestCase

from collaborators.models import Collaborator
from consultations.models import Consultation
from consultations.services.consultation_services import (
    create_consultation,
    delete_consultation,
    list_consultations,
    update_consultation,
)


class ConsultationServiceTests(TestCase):
    """Testa operações de persistência dos serviços de consultations."""

    def setUp(self):
        """Context: Prepara dois colaboradores para os cenários de consulta.

        Input: Não recebe argumentos além da instância de teste.

        Output: Define colaboradores e dados válidos para criar consultas.
        """
        self.first_collaborator = Collaborator.objects.create(
            social_name="Ana Souza",
            profession="Psicóloga",
            address="Rua das Flores, 123",
            contact="ana@example.com",
        )
        self.second_collaborator = Collaborator.objects.create(
            social_name="Bia Silva",
            profession="Médica",
            address="Rua das Acácias, 45",
            contact="bia@example.com",
        )
        self.first_data = {
            "date": datetime(2026, 12, 20, 15, 30, tzinfo=timezone.utc),
            "collaborator": self.first_collaborator,
        }

    def test_list_consultations_returns_records_in_id_order(self):
        """Lista todas as consultas em ordem crescente de ID.

        Input: Persiste duas consultas e chama list_consultations().

        Output: Retorna QuerySet com as consultas na ordem de criação.
        """
        first = Consultation.objects.create(**self.first_data)
        second = Consultation.objects.create(
            date=datetime(2026, 12, 21, 15, 30, tzinfo=timezone.utc),
            collaborator=self.second_collaborator,
        )

        consultations = list(list_consultations())

        self.assertEqual([item.pk for item in consultations], [first.pk, second.pk])

    def test_list_consultations_returns_empty_queryset_when_no_records_exist(self):
        """Retorna coleção vazia quando não há consultas persistidas.

        Input: Chama list_consultations() sem registros de consulta.

        Output: Retorna QuerySet vazio de Consultation.
        """
        self.assertEqual(list(list_consultations()), [])

    def test_list_consultations_filters_by_collaborator_id(self):
        """Filtra consultas pelo ID do colaborador informado.

        Input: Persiste consultas de dois colaboradores e fornece um ID.

        Output: Retorna somente consultas vinculadas ao colaborador indicado.
        """
        matching = Consultation.objects.create(**self.first_data)
        Consultation.objects.create(
            date=datetime(2026, 12, 21, 15, 30, tzinfo=timezone.utc),
            collaborator=self.second_collaborator,
        )

        consultations = list(
            list_consultations(collaborator_id=self.first_collaborator.pk)
        )

        self.assertEqual([item.pk for item in consultations], [matching.pk])

    def test_list_consultations_prefetches_collaborator_with_join(self):
        """Carrega colaborador junto à consulta para evitar consulta extra.

        Input: Persiste uma consulta e acessa seu colaborador após listagem.

        Output: Executa uma consulta ao banco para listar e acessar a relação.
        """
        Consultation.objects.create(**self.first_data)

        with self.assertNumQueries(1):
            consultation = list(list_consultations())[0]
            self.assertEqual(consultation.collaborator, self.first_collaborator)

    def test_create_consultation_persists_and_returns_record(self):
        """Persiste uma consulta e retorna sua instância.

        Input: Fornece os campos válidos como argumentos nomeados ao serviço.

        Output: Retorna Consultation persistida com os valores informados.
        """
        consultation = create_consultation(**self.first_data)

        self.assertIsInstance(consultation, Consultation)
        self.assertTrue(Consultation.objects.filter(pk=consultation.pk).exists())
        self.assertEqual(consultation.collaborator, self.first_collaborator)
        self.assertEqual(consultation.date, self.first_data["date"])

    def test_update_consultation_persists_only_supplied_fields(self):
        """Atualiza os campos fornecidos e preserva os demais valores.

        Input: Fornece consulta salva e uma nova data e colaborador.

        Output: Retorna a mesma instância com os campos atualizados no banco.
        """
        consultation = Consultation.objects.create(**self.first_data)
        new_date = datetime(2026, 12, 22, 16, 30, tzinfo=timezone.utc)

        updated = update_consultation(
            consultation,
            date=new_date,
            collaborator=self.second_collaborator,
        )
        updated.refresh_from_db()

        self.assertIs(updated, consultation)
        self.assertEqual(updated.date, new_date)
        self.assertEqual(updated.collaborator, self.second_collaborator)

    def test_update_consultation_without_fields_returns_instance_unchanged(self):
        """Mantém a consulta inalterada quando nenhum campo é fornecido.

        Input: Fornece ao serviço consulta persistida sem campos adicionais.

        Output: Retorna a mesma instância com os valores originais preservados.
        """
        consultation = Consultation.objects.create(**self.first_data)

        with self.assertNumQueries(0):
            updated = update_consultation(consultation)

        self.assertIs(updated, consultation)
        self.assertEqual(updated.date, self.first_data["date"])
        self.assertEqual(updated.collaborator, self.first_collaborator)

    def test_delete_consultation_removes_record_and_returns_delete_result(self):
        """Remove a consulta e retorna o resultado de exclusão do Django.

        Input: Fornece ao serviço uma instância Consultation persistida.

        Output: Retorna quantidade e detalhes da exclusão e remove o registro.
        """
        consultation = Consultation.objects.create(**self.first_data)

        deleted_count, deleted_models = delete_consultation(consultation)

        self.assertEqual(deleted_count, 1)
        self.assertEqual(deleted_models, {"consultations.Consultation": 1})
        self.assertFalse(Consultation.objects.filter(pk=consultation.pk).exists())
