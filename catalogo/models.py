from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Avg
from django.conf import settings

class Genero(models.Model):
    nombre = models.CharField(max_length=50, unique=True)

    class Meta:
        ordering = ["nombre"]
        verbose_name = "género"
        verbose_name_plural = "géneros"

    def __str__(self):
        return self.nombre


class Anime(models.Model):
    ESTADOS = [
        ("Finalizado", "Finalizado"),
        ("En emisión", "En emisión"),
    ]

    titulo = models.CharField(max_length=150)
    sinopsis = models.TextField()
    anio_estreno = models.IntegerField(
        validators=[MinValueValidator(1900), MaxValueValidator(2100)]
    )
    imagen_url = models.CharField(max_length=500, blank=True)
    generos = models.ManyToManyField(Genero, related_name="animes")
    episodios = models.PositiveIntegerField(default=0)
    estudio = models.CharField(max_length=100, blank=True)
    estado = models.CharField(max_length=20, choices=ESTADOS, blank=True)
    trailer_url = models.URLField(blank=True)

    class Meta:
        ordering = ["titulo"]
        verbose_name = "anime"
        verbose_name_plural = "animes"
        indexes = [models.Index(fields=["anio_estreno"], name="anime_anio_idx")]

    def __str__(self):
        return self.titulo

    @property
    def nombres_generos(self):
        return [g.nombre for g in self.generos.all()]

    @property
    def calificacion_promedio(self):
        """Promedio de reseñas (0 si no tiene). Una sola consulta SQL."""
        valor = self.resenas.aggregate(prom=Avg("calificacion"))["prom"]
        return round(valor, 1) if valor else 0

    def promedio(self):
        return self.calificacion_promedio

    promedio.short_description = "Calificación"


class ImagenAnime(models.Model):
    anime = models.ForeignKey(Anime, on_delete=models.CASCADE, related_name="imagenes")
    url = models.URLField()

    class Meta:
        verbose_name = "imagen"
        verbose_name_plural = "imágenes"

    def __str__(self):
        return f"Imagen de {self.anime.titulo}"


class Favorito(models.Model):
    """Un anime marcado como favorito por un usuario."""

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="favoritos"
    )
    anime = models.ForeignKey(Anime, on_delete=models.CASCADE, related_name="favoritos")

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["usuario", "anime"], name="favorito_unico")
        ]

    def __str__(self):
        return f"{self.usuario.username} - {self.anime.titulo}"