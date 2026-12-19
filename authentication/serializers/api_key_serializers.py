from rest_framework import serializers

from authentication.models import APIKey


class APIKeyCreateSerializer(serializers.Serializer):
    """Valida os dados enviados para emitir uma API Key."""

    name = serializers.CharField(max_length=100, trim_whitespace=True)


class APIKeyMetadataSerializer(serializers.ModelSerializer):
    """Representa os metadados públicos de uma API Key."""

    class Meta:
        model = APIKey
        fields = ("id", "name", "prefix", "created_at", "revoked_at")
        read_only_fields = fields
