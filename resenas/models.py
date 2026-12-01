from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Q

from catalogo.models import Anime


class Resena(models.Model):
    # Si se borra un anime, tambien se borran sus resenas.
    anime = models.ForeignKey(Anime, on_delete=models.CASCADE, related_name="resenas")
    autor = models.CharField(max_length=80)
    calificacion = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(10)],
        help_text="De 1 a 10",
    )
    comentario = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-fecha", "-id"]
        verbose_name = "reseña"
        verbose_name_plural = "reseñas"
        constraints = [
            models.CheckConstraint(
                condition=Q(calificacion__gte=1) & Q(calificacion__lte=10),
                name="resena_calificacion_1_a_10",
            )
        ]

    def __str__(self):
        return f"{self.autor} - {self.anime.titulo}"
