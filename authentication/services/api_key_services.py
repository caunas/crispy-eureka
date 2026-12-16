import hashlib
import secrets

from authentication.models import APIKey


def create_api_key(*, account, name):
    """Gera uma API Key e persiste somente seu hash.

    Input recebe a conta proprietária (Account) e o nome de reconhecimento
    (str) validado pelo serializer.

    Output devolve dicionário (dict) com a instância APIKey, o prefixo público
    (str) e o segredo completo (str), que só deve ser exibido uma vez.
    """
    prefix = f"lcr_{secrets.token_hex(4)}"
    secret = secrets.token_urlsafe(32)
    api_key = f"{prefix}.{secret}"
    key = APIKey.objects.create(
        account=account,
        name=name,
        prefix=prefix,
        key_hash=hashlib.sha256(api_key.encode("utf-8")).hexdigest(),
    )
    return {"api_key_record": key, "prefix": prefix, "api_key": api_key}
