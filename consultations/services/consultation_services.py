from consultations.models import Consultation


def list_consultations(collaborator_id=None):
    """Context: Recupera consultas em ordem crescente de ID.

    Input: Recebe collaborator_id (int ou None) para filtrar pelo profissional.

    Output: Retorna QuerySet de Consultation ordenado pelo ID crescente.
    """
    consultations = Consultation.objects.select_related("collaborator").all()
    if collaborator_id is not None:
        consultations = consultations.filter(collaborator_id=collaborator_id)
    return consultations.order_by("id")


def create_consultation(**validated_data):
    """Context: Persiste uma consulta com os dados validados.

    Input: Recebe campos nomeados aceitos pelo modelo Consultation.

    Output: Retorna a instância recém-criada de Consultation.
    """
    return Consultation.objects.create(**validated_data)


def update_consultation(consultation, **validated_data):
    """Context: Persiste os campos alterados de uma consulta existente.

    Input: Recebe consultation (Consultation) e campos validados (dict).

    Output: Retorna a instância atualizada e persistida de Consultation.
    """
    for field, value in validated_data.items():
        setattr(consultation, field, value)
    if validated_data:
        consultation.save(update_fields=validated_data.keys())
    return consultation


def delete_consultation(consultation):
    """Context: Remove uma consulta persistida.

    Input: Recebe consultation (Consultation) que será removida.

    Output: Retorna o resultado de exclusão do Django (int, dict).
    """
    return consultation.delete()
