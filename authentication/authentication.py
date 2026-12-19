import hashlib
import hmac

from rest_framework import exceptions
from rest_framework.authentication import BaseAuthentication

from authentication.models import APIKey


class APIKeyAuthentication(BaseAuthentication):
    """Autentica consumidores usando API Keys no cabeçalho Authorization."""

    keyword = "apikey"

    def authenticate(self, request):
        """Context: Valida API Key enviada no cabeçalho HTTP Authorization.

        Input: Recebe request (Request) com Authorization: ApiKey <segredo>.

        Output: Retorna (Account, APIKey) válida ou None sem este esquema;
        credenciais inválidas ou revogadas geram AuthenticationFailed (401).
        """
        authorization = request.headers.get("Authorization", "")
        parts = authorization.split()
        if not parts or parts[0].lower() != self.keyword:
            return None
        if len(parts) != 2:
            raise exceptions.AuthenticationFailed("API Key inválida.")

        prefix = parts[1].split(".", maxsplit=1)[0]
        try:
            api_key = APIKey.objects.select_related("account").get(prefix=prefix)
        except APIKey.DoesNotExist as error:
            raise exceptions.AuthenticationFailed("API Key inválida.") from error

        submitted_hash = hashlib.sha256(parts[1].encode("utf-8")).hexdigest()
        if api_key.revoked_at is not None or not hmac.compare_digest(
            api_key.key_hash,
            submitted_hash,
        ):
            raise exceptions.AuthenticationFailed("API Key inválida.")
        return api_key.account, api_key

    def authenticate_header(self, request):
        """Context: Informa o esquema de autenticação esperado pelo endpoint.

        Input: Recebe request (Request) processada pelo DRF.

        Output: Retorna o desafio HTTP (str) ApiKey para respostas 401.
        """
        return "ApiKey"
