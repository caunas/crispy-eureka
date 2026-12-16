from django.contrib.auth import get_user_model
from django.db import transaction

from authentication.models import Account
from authentication.services.api_key_services import create_api_key


@transaction.atomic
def create_registration(*, username, email, password):
    """Cria usuário, conta e a primeira API Key em uma transação.

    Input recebe username (str), email (str) e password (str) já validados.

    Output devolve um dicionário (dict) com o usuário, a conta, o prefixo e a
    chave original, que só deve ser apresentada nesta resposta.
    """
    user_model = get_user_model()
    user = user_model.objects.create_user(
        username=username,
        email=email,
        password=password,
    )
    account = Account.objects.create(owner=user)

    issued_key = create_api_key(account=account, name="Chave inicial")

    return {
        "user": user,
        "account": account,
        "api_key_prefix": issued_key["prefix"],
        "api_key": issued_key["api_key"],
    }
