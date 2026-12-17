from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from authentication.serializers.api_key_serializers import (
    APIKeyCreateSerializer,
    APIKeyMetadataSerializer,
)
from authentication.services.api_key_services import create_api_key


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def api_keys(request):
    """Lista ou emite credenciais para a conta do usuário autenticado.

    Input aceita GET sem corpo ou POST com JSON contendo name (str); outros
    métodos retornam HTTP 405 e solicitações anônimas retornam HTTP 403.

    Output retorna HTTP 200 com metadados em GET ou HTTP 201 com metadados e
    segredo recém-criado em POST; dados inválidos retornam HTTP 400.
    """
    account = request.user.account
    if request.method == "GET":
        keys = account.api_keys.order_by("-created_at")
        serializer = APIKeyMetadataSerializer(keys, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    serializer = APIKeyCreateSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    issued_key = create_api_key(
        account=account,
        name=serializer.validated_data["name"],
    )
    response_data = APIKeyMetadataSerializer(issued_key["api_key_record"]).data
    response_data["api_key"] = issued_key["api_key"]
    return Response(response_data, status=status.HTTP_201_CREATED)


@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def api_key_detail(request, api_key_id):
    """Context: Revoga uma API Key da conta do usuário autenticado.

    Input: aceita DELETE sem corpo e recebe o ID inteiro da chave pelo caminho;
    solicitações anônimas retornam HTTP 403 e IDs alheios ou inexistentes HTTP 404.

    Output: define revoked_at e retorna HTTP 204 sem corpo, preservando o registro
    para auditoria e tornando a repetição da operação idempotente.
    """
    api_key = get_object_or_404(
        request.user.account.api_keys,
        id=api_key_id,
    )
    if api_key.revoked_at is None:
        api_key.revoked_at = timezone.now()
        api_key.save(update_fields=["revoked_at"])
    return Response(status=status.HTTP_204_NO_CONTENT)
