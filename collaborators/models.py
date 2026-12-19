from django.db import models


class Collaborator(models.Model):
    """Representa uma pessoa profissional da saúde."""

    social_name = models.CharField(max_length=255)
    profession = models.CharField(max_length=255)
    address = models.CharField(max_length=500)
    contact = models.CharField(max_length=255)

    def __str__(self):
        """Context: Fornece uma identificação legível do colaborador.

        Input: Não recebe argumentos além da instância do modelo.

        Output: Retorna o nome social (str) do colaborador.
        """
        return self.social_name
