from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers


class RegistrationSerializer(serializers.Serializer):
    """Valida os dados públicos necessários para criar uma conta."""

    username = serializers.CharField(max_length=150)
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate_username(self, value):
        """Verifica se o nome de usuário ainda está disponível.

        Input lista um username (str) enviado no corpo JSON.

        Output devolve o username validado (str) ou lança ValidationError.
        """
        user_model = get_user_model()
        if user_model.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("Este username já está em uso.")
        return value

    def validate_email(self, value):
        """Verifica se o email ainda está disponível.

        Input lista um email (str) enviado no corpo JSON.

        Output devolve o email normalizado (str) ou lança ValidationError.
        """
        normalized_email = value.strip().lower()
        user_model = get_user_model()
        if user_model.objects.filter(email__iexact=normalized_email).exists():
            raise serializers.ValidationError("Este email já está em uso.")
        return normalized_email

    def validate_password(self, value):
        """Aplica as regras de senha configuradas no Django.

        Input lista uma senha em texto (str) enviada no corpo JSON.

        Output devolve a senha validada (str) ou lança ValidationError.
        """
        try:
            validate_password(value)
        except DjangoValidationError as error:
            raise serializers.ValidationError(list(error.messages)) from error
        return value
