from django.db import migrations, models


def set_existing_key_names(apps, schema_editor):
    """Atribui um nome às credenciais existentes antes da migração.

    Input recebe o registro de aplicativos (Apps) e o editor de schema
    (SchemaEditor) fornecidos pelo Django.

    Output atualiza os nomes das API Keys antigas e retorna None.
    """
    api_key_model = apps.get_model("authentication", "APIKey")
    api_key_model.objects.filter(name__isnull=True).update(name="Chave sem nome")


class Migration(migrations.Migration):

    dependencies = [("authentication", "0001_initial")]

    operations = [
        migrations.AddField(
            model_name="apikey",
            name="name",
            field=models.CharField(max_length=100, null=True),
        ),
        migrations.RunPython(
            set_existing_key_names,
            migrations.RunPython.noop,
        ),
        migrations.AlterField(
            model_name="apikey",
            name="name",
            field=models.CharField(max_length=100),
        ),
    ]
