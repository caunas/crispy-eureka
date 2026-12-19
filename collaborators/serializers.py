from rest_framework import serializers

from collaborators.models import Collaborator


class CollaboratorSerializer(serializers.ModelSerializer):
    """Converte colaboradores entre modelos Django e representações JSON."""

    class Meta:
        model = Collaborator
        fields = ("id", "social_name", "profession", "address", "contact")
        read_only_fields = ("id",)
