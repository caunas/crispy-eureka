from rest_framework import permissions, viewsets

from authentication.authentication import APIKeyAuthentication
from collaborators.models import Collaborator
from collaborators.serializers import CollaboratorSerializer


class CollaboratorViewSet(viewsets.ModelViewSet):
    """Expõe operações CRUD protegidas para profissionais da saúde.

    Input: Aceita GET, POST, PUT, PATCH e DELETE; POST/PUT/PATCH recebem JSON
    e operações de detalhe recebem o ID inteiro como parâmetro de caminho.

    Output: Retorna JSON com HTTP 200/201/204; erros possíveis incluem 400,
    401, 404 e 405, respectivamente para validação, autenticação, ausência
    do recurso e método não permitido.
    """

    queryset = Collaborator.objects.all().order_by("id")
    serializer_class = CollaboratorSerializer
    authentication_classes = (APIKeyAuthentication,)
    permission_classes = (permissions.IsAuthenticated,)
