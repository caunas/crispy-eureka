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
