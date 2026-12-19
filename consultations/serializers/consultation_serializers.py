from rest_framework import serializers

from consultations.models import Consultation
from consultations.services.consultation_services import (
    create_consultation,
    update_consultation,
)


class ConsultationSerializer(serializers.ModelSerializer):
    """Converte consultas entre modelos Django e representações JSON."""

    class Meta:
        model = Consultation
        fields = ("id", "date", "collaborator")
        read_only_fields = ("id",)

    def create(self, validated_data):
        """Context: Cria consulta com dados validados pelo serializer.

        Input: Recebe validated_data (dict) com campos aceitos do modelo.

        Output: Retorna a instância persistida de Consultation.
        """
        return create_consultation(**validated_data)

    def update(self, instance, validated_data):
        """Context: Atualiza campos da consulta após validação.

        Input: Recebe instance (Consultation) e validated_data (dict).

        Output: Retorna a instância persistida e atualizada de Consultation.
        """
        return update_consultation(instance, **validated_data)
