from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from authentication.serializers.account_serializers import RegistrationSerializer
from authentication.services.account_services import create_registration


@api_view(["POST"])
@permission_classes([AllowAny])
def register(request):
    """Cadastra um usuário, sua conta e a primeira API Key.

    Input: aceita POST com corpo JSON contendo username (str), email (str) e
    password (str). Outros métodos retornam HTTP 405.
    Nota: O password deve seguir as diretrizes de senha do Django

    Output: retorna HTTP 201 com os dados públicos do usuário, a conta e a
    API Key original. Dados inválidos ou duplicados retornam HTTP 400.
    """
    serializer = RegistrationSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    registration = create_registration(**serializer.validated_data)

    return Response(
        {
            "user": {
                "id": registration["user"].pk,
                "username": registration["user"].username,
                "email": registration["user"].email,
            },
            "account": {"id": registration["account"].pk},
            "api_key": registration["api_key"],
            "api_key_prefix": registration["api_key_prefix"],
        },
        status=status.HTTP_201_CREATED,
    )
