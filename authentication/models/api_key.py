from django.db import models

from authentication.models.account import Account


class APIKey(models.Model):
    """Armazena metadados e hash de uma credencial de API."""

    account = models.ForeignKey(
        Account,
        on_delete=models.CASCADE,
        related_name="api_keys",
    )
    name = models.CharField(max_length=100)
    prefix = models.CharField(max_length=16, unique=True)
    key_hash = models.CharField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
