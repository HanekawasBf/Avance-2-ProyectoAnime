import django.core.validators
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("catalogo", "0004_anime_episodios_anime_estado_anime_estudio_and_more"),
    ]

    operations = [
        migrations.AlterModelOptions(
            name="genero",
            options={"ordering": ["nombre"], "verbose_name": "género", "verbose_name_plural": "géneros"},
        ),
        migrations.AlterModelOptions(
            name="anime",
            options={"ordering": ["titulo"], "verbose_name": "anime", "verbose_name_plural": "animes"},
        ),
        migrations.AlterModelOptions(
            name="imagenanime",
            options={"verbose_name": "imagen", "verbose_name_plural": "imágenes"},
        ),
        migrations.AlterField(
            model_name="genero",
            name="nombre",
            field=models.CharField(max_length=50, unique=True),
        ),
        migrations.AlterField(
            model_name="anime",
            name="anio_estreno",
            field=models.IntegerField(
                validators=[
                    django.core.validators.MinValueValidator(1900),
                    django.core.validators.MaxValueValidator(2100),
                ]
            ),
        ),
        migrations.AlterField(
            model_name="anime",
            name="genero",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="animes",
                to="catalogo.genero",
            ),
        ),
        migrations.AddIndex(
            model_name="anime",
            index=models.Index(fields=["anio_estreno"], name="anime_anio_idx"),
        ),
    ]
