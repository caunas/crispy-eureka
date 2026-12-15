from django.conf import settings
from django.db import models


class Account(models.Model):
    """Representa a conta consumidora associada a um usuário."""

    owner = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="account",
    )
    created_at = models.DateTimeField(auto_now_add=True)


class APIKey(models.Model):
    """Armazena metadados e hash de uma credencial de API."""

    account = models.ForeignKey(
        Account,
        on_delete=models.CASCADE,
        related_name="api_keys",
    )
    prefix = models.CharField(max_length=16, unique=True)
    key_hash = models.CharField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)
