"""
Convierte Anime.genero (un solo género) en Anime.generos (varios géneros),
conservando el género que ya tenía cada anime.
"""
import django.db.models.deletion
from django.db import migrations, models


def copiar_genero(apps, schema_editor):
    Anime = apps.get_model("catalogo", "Anime")
    for anime in Anime.objects.all():
        anime.generos.add(anime.genero_id)


class Migration(migrations.Migration):

    dependencies = [("catalogo", "0005_opciones_validaciones")]

    operations = [
        migrations.AlterField(
            model_name="anime",
            name="genero",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="+",
                to="catalogo.genero",
            ),
        ),
        migrations.AddField(
            model_name="anime",
            name="generos",
            field=models.ManyToManyField(related_name="animes", to="catalogo.genero"),
        ),
        migrations.RunPython(copiar_genero, migrations.RunPython.noop),
        migrations.RemoveField(model_name="anime", name="genero"),
    ]