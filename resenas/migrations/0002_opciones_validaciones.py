import django.core.validators
import django.db.models.deletion
from django.db import migrations, models
from django.db.models import Q


class Migration(migrations.Migration):

    dependencies = [
        ("catalogo", "0005_opciones_validaciones"),
        ("resenas", "0001_initial"),
    ]

    operations = [
        migrations.AlterModelOptions(
            name="resena",
            options={
                "ordering": ["-fecha", "-id"],
                "verbose_name": "reseña",
                "verbose_name_plural": "reseñas",
            },
        ),
        migrations.AlterField(
            model_name="resena",
            name="anime",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="resenas",
                to="catalogo.anime",
            ),
        ),
        migrations.AlterField(
            model_name="resena",
            name="calificacion",
            field=models.IntegerField(
                help_text="De 1 a 10",
                validators=[
                    django.core.validators.MinValueValidator(1),
                    django.core.validators.MaxValueValidator(10),
                ],
            ),
        ),
        migrations.AddConstraint(
            model_name="resena",
            constraint=models.CheckConstraint(
                condition=Q(("calificacion__gte", 1), ("calificacion__lte", 10)),
                name="resena_calificacion_1_a_10",
            ),
        ),
    ]
