from rest_framework import serializers

from collaborators.models import Collaborator
from collaborators.services.collaborator_services import (
    create_collaborator,
    update_collaborator,
)


class CollaboratorSerializer(serializers.ModelSerializer):
    """Converte colaboradores entre modelos Django e representações JSON."""

    class Meta:
        model = Collaborator
        fields = ("id", "social_name", "profession", "address", "contact")
        read_only_fields = ("id",)

    def create(self, validated_data):
        """Context: Cria colaborador com os dados validados pelo serializer.

        Input: Recebe validated_data (dict) com os campos aceitos do modelo.

        Output: Retorna a instância persistida de Collaborator.
        """
        return create_collaborator(**validated_data)

    def update(self, instance, validated_data):
        """Context: Atualiza campos do colaborador após validação.

        Input: Recebe instance (Collaborator) e validated_data (dict) validado.

        Output: Retorna a instância persistida e atualizada de Collaborator.
        """
        return update_collaborator(instance, **validated_data)
