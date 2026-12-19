from django.db import models

from collaborators.models import Collaborator


class Consultation(models.Model):
    """Representa uma consulta vinculada a um profissional da saúde."""

    date = models.DateTimeField()
    collaborator = models.ForeignKey(
        Collaborator,
        on_delete=models.PROTECT,
        related_name="consultations",
    )

    def __str__(self):
        """Context: Fornece uma identificação legível da consulta.

        Input: Não recebe argumentos além da instância do modelo.

        Output: Retorna a data e o colaborador da consulta (str).
        """
        return f"Consulta de {self.collaborator} em {self.date}"
