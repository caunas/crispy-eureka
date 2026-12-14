from django.db import DatabaseError, connections
from rest_framework.decorators import api_view
from rest_framework.response import Response


@api_view(["GET"])
def ready(request):
    """Verifica se a API consegue consultar o banco de dados.

    Args:
        request (HttpRequest): Requisição HTTP recebida pela rota GET
            ``/api/health/ready/``.

    Returns:
        Response: Resposta JSON com ``{"status": "ready"}`` e HTTP 200
        quando a consulta ao banco funciona, ou ``{"status": "unavailable"}``
        e HTTP 503 quando ocorre um erro de banco. A rota também pode retornar
        HTTP 405 para métodos diferentes de GET.
    """
    try:
        with connections["default"].cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except DatabaseError:
        return Response({"status": "unavailable"}, status=503)
    return Response({"status": "ready"})


@api_view(["GET"])
def live(request):
    """Confirma que o processo da API está respondendo.

    Args:
        request (HttpRequest): Requisição HTTP recebida pela rota GET
            ``/api/health/live/``.

    Returns:
        Response: Resposta JSON ``{"status": "alive"}`` com HTTP 200.
        A rota também pode retornar HTTP 405 para métodos diferentes de GET.
    """
    return Response({"status": "alive"})
