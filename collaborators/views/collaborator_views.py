from django.db.models import ProtectedError
from rest_framework import exceptions, permissions, status, viewsets

from authentication.authentication import APIKeyAuthentication
from collaborators.serializers import CollaboratorSerializer
from collaborators.services.collaborator_services import (
    delete_collaborator,
    list_collaborators,
)


class CollaboratorHasConsultations(exceptions.APIException):
    """Indica que consultas vinculadas impedem a exclusão do colaborador."""

    status_code = status.HTTP_409_CONFLICT
    default_detail = "Não é possível excluir um colaborador com consultas vinculadas."
    default_code = "collaborator_has_consultations"


class CollaboratorViewSet(viewsets.ModelViewSet):
    """Expõe operações CRUD protegidas para profissionais da saúde.

    Input: Aceita GET, POST, PUT, PATCH e DELETE; POST/PUT/PATCH recebem JSON
    e operações de detalhe recebem o ID inteiro como parâmetro de caminho.

    Output: Retorna JSON com HTTP 200/201/204; erros possíveis incluem 400,
    401, 404 e 405, respectivamente para validação, autenticação, ausência
    do recurso e método não permitido.
    """

    serializer_class = CollaboratorSerializer
    authentication_classes = (APIKeyAuthentication,)
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        """Context: Fornece colaboradores disponíveis às ações do ViewSet.

        Input: Recebe a requisição DRF associada à ação atual.

        Output: Retorna QuerySet de Collaborator ordenado por ID.
        """
        return list_collaborators()

    def perform_destroy(self, instance):
        """Context: Delega a exclusão do recurso à camada de serviços.

        Input: Recebe instance (Collaborator) resolvida pelo ViewSet.

        Output: Retorna o resultado da exclusão (int, dict), mapeado pelo DRF
        para HTTP 204 sem corpo; recurso inexistente resulta em HTTP 404.
        """
        try:
            return delete_collaborator(instance)
        except ProtectedError as error:
            raise CollaboratorHasConsultations() from error
