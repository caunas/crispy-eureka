from rest_framework import permissions, serializers, viewsets

from authentication.authentication import APIKeyAuthentication
from consultations.serializers import ConsultationSerializer
from consultations.services.consultation_services import (
    delete_consultation,
    list_consultations,
)


class ConsultationViewSet(viewsets.ModelViewSet):
    """Expõe operações CRUD de consultas protegidas por API Key.

    Input: Aceita GET, POST, PUT, PATCH e DELETE; escrita recebe JSON e
    operações de detalhe recebem ID inteiro no caminho. GET de coleção aceita
    collaborator_id inteiro como parâmetro de consulta.

    Output: Retorna JSON com HTTP 200/201/204; erros possíveis incluem 400,
    401, 404 e 405 por validação, autenticação, ausência e método inválido.
    """

    serializer_class = ConsultationSerializer
    authentication_classes = (APIKeyAuthentication,)
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        """Context: Fornece consultas ordenadas e filtradas ao ViewSet.

        Input: Recebe a requisição DRF com collaborator_id opcional na query.

        Output: Retorna QuerySet de Consultation; filtro inválido gera erro 400.
        """
        collaborator_id = self.request.query_params.get("collaborator_id")
        if collaborator_id is not None:
            try:
                collaborator_id = int(collaborator_id)
                if collaborator_id < 1:
                    raise ValueError
            except ValueError:
                raise serializers.ValidationError(
                    {"collaborator_id": "Informe um ID inteiro positivo."}
                ) from None
        return list_consultations(collaborator_id=collaborator_id)

    def perform_destroy(self, instance):
        """Context: Delega a exclusão da consulta à camada de serviços.

        Input: Recebe instance (Consultation) resolvida pelo ViewSet.

        Output: Remove a consulta; o DRF responde HTTP 204 sem corpo.
        """
        return delete_consultation(instance)
