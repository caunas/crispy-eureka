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

    @property
    def is_authenticated(self):
        """Context: Marca a conta como identidade autenticada por API Key.

        Input: Não recebe argumentos além da instância Account.

        Output: Retorna True (bool), conforme o contrato de autenticação do DRF.
        """
        return True

    @property
    def is_anonymous(self):
        """Context: Marca a conta como identidade não anônima para o DRF.

        Input: Não recebe argumentos além da instância Account.

        Output: Retorna False (bool), conforme o contrato de autenticação do DRF.
        """
        return False
