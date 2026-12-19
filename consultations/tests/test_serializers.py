from datetime import UTC, datetime

from django.test import TestCase

from collaborators.models import Collaborator
from consultations.models import Consultation
from consultations.serializers import ConsultationSerializer


class ConsultationSerializerTests(TestCase):
    """Testa validação, representação e persistência de consultas."""

    def setUp(self):
        """Context: Prepara colaborador e dados válidos para os testes.

        Input: Não recebe argumentos além da instância de teste.

        Output: Define colaborador e dados de consulta reutilizáveis.
        """
        self.collaborator = Collaborator.objects.create(
            social_name="Ana Souza",
            profession="Psicóloga",
            address="Rua das Flores, 123",
            contact="ana@example.com",
        )
        self.valid_data = {
            "date": "2026-12-20T15:30:00Z",
            "collaborator": self.collaborator.pk,
        }

    def test_valid_data_is_accepted(self):
        """Aceita data e colaborador válidos.

        Input: Fornece self.valid_data (dict) ao serializer.

        Output: Confirma validade e valores normalizados dos campos.
        """
        serializer = ConsultationSerializer(data=self.valid_data)

        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertEqual(
            serializer.validated_data["date"],
            datetime(2026, 12, 20, 15, 30, tzinfo=UTC),
        )
        self.assertEqual(serializer.validated_data["collaborator"], self.collaborator)

    def test_missing_required_fields_are_rejected(self):
        """Rejeita a ausência de data e colaborador.

        Input: Fornece um objeto vazio ao serializer.

        Output: Confirma erros nos dois campos obrigatórios.
        """
        serializer = ConsultationSerializer(data={})

        self.assertFalse(serializer.is_valid())
        self.assertEqual(set(serializer.errors), {"date", "collaborator"})

    def test_invalid_date_and_unknown_collaborator_are_rejected(self):
        """Rejeita data malformada e referência inexistente.

        Input: Fornece data inválida e ID de colaborador não cadastrado.

        Output: Confirma erros de validação para os dois campos.
        """
        serializer = ConsultationSerializer(
            data={"date": "amanhã", "collaborator": 99999}
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn("date", serializer.errors)
        self.assertIn("collaborator", serializer.errors)

    def test_id_is_read_only(self):
        """Ignora ID enviado pelo cliente.

        Input: Fornece os campos válidos e um ID arbitrário.

        Output: Confirma validade e ausência do ID em validated_data.
        """
        serializer = ConsultationSerializer(data={**self.valid_data, "id": 99})

        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertNotIn("id", serializer.validated_data)

    def test_represents_consultation_fields(self):
        """Representa consulta persistida com os campos públicos.

        Input: Fornece uma instância Consultation salva.

        Output: Retorna ID, data ISO e ID do colaborador na representação.
        """
        consultation = Consultation.objects.create(
            date="2026-12-20T15:30:00Z", collaborator=self.collaborator
        )

        self.assertEqual(
            ConsultationSerializer(consultation).data,
            {
                "id": consultation.pk,
                "date": "2026-12-20T15:30:00Z",
                "collaborator": self.collaborator.pk,
            },
        )

    def test_create_persists_consultation(self):
        """Cria consulta persistida a partir dos dados validados.

        Input: Fornece self.valid_data (dict) e chama save.

        Output: Retorna Consultation salva com data e colaborador informados.
        """
        serializer = ConsultationSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid(), serializer.errors)

        consultation = serializer.save()

        self.assertIsInstance(consultation, Consultation)
        self.assertTrue(Consultation.objects.filter(pk=consultation.pk).exists())
        self.assertEqual(consultation.collaborator, self.collaborator)
        self.assertEqual(serializer.data["collaborator"], self.collaborator.pk)

    def test_partial_update_persists_only_provided_fields(self):
        """Atualiza somente a data informada na alteração parcial.

        Input: Fornece consulta persistida, nova data e partial=True.

        Output: Retorna consulta atualizada e preserva o colaborador original.
        """
        consultation = Consultation.objects.create(
            date="2026-12-20T15:30:00Z", collaborator=self.collaborator
        )
        serializer = ConsultationSerializer(
            consultation,
            data={"date": "2026-12-21T16:30:00Z"},
            partial=True,
        )
        self.assertTrue(serializer.is_valid(), serializer.errors)

        updated_consultation = serializer.save()
        updated_consultation.refresh_from_db()

        self.assertEqual(
            updated_consultation.date,
            datetime(2026, 12, 21, 16, 30, tzinfo=UTC),
        )
        self.assertEqual(updated_consultation.collaborator, self.collaborator)
