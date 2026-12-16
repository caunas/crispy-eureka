import hashlib
import secrets

from django.contrib.auth import get_user_model
from django.db import transaction

from authentication.models import APIKey, Account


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

    prefix = f"lcr_{secrets.token_hex(4)}"
    secret = secrets.token_urlsafe(32)
    api_key = f"{prefix}.{secret}"
    APIKey.objects.create(
        account=account,
        prefix=prefix,
        key_hash=hashlib.sha256(api_key.encode("utf-8")).hexdigest(),
    )

    return {
        "user": user,
        "account": account,
        "api_key_prefix": prefix,
        "api_key": api_key,
    }
