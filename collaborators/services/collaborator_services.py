from collaborators.models import Collaborator


def list_collaborators():
    """Context: Recupera a coleção de colaboradores em ordem de ID.

    Input: Não recebe argumentos.

    Output: Retorna QuerySet de Collaborator ordenado pelo ID crescente.
    """
    return Collaborator.objects.all().order_by("id")


def create_collaborator(**validated_data):
    """Context: Persiste um colaborador com os campos validados.

    Input: Recebe campos nomeados (dict) aceitos pelo modelo Collaborator.

    Output: Retorna a instância recém-criada de Collaborator.
    """
    return Collaborator.objects.create(**validated_data)


def update_collaborator(collaborator, **validated_data):
    """Context: Persiste os campos alterados de um colaborador existente.

    Input: Recebe collaborator (Collaborator) e campos validados (dict).

    Output: Retorna a instância atualizada de Collaborator.
    """
    for field, value in validated_data.items():
        setattr(collaborator, field, value)
    if validated_data:
        collaborator.save(update_fields=validated_data.keys())
    return collaborator


def delete_collaborator(collaborator):
    """Context: Remove um colaborador persistido.

    Input: Recebe collaborator (Collaborator) que será removido.

    Output: Retorna o resultado de exclusão do Django (int, dict).
    """
    return collaborator.delete()
