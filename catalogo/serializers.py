from rest_framework import serializers

from .models import Anime


class AnimeSerializer(serializers.ModelSerializer):
    """Versión compacta, usada en listados."""

    generos = serializers.SerializerMethodField()
    anio = serializers.IntegerField(source="anio_estreno", read_only=True)
    imagen = serializers.CharField(source="imagen_url", read_only=True)
    calificacion = serializers.SerializerMethodField()
    total_resenas = serializers.SerializerMethodField()

    class Meta:
        model = Anime
        fields = [
            "id", "titulo", "sinopsis", "anio", "imagen", "generos",
            "calificacion", "total_resenas", "episodios", "estudio", "estado",
        ]

    def get_generos(self, obj):
        # Usa el prefetch de la vista (sin consultas extra por anime).
        return [g.nombre for g in obj.generos.all()]

    def get_calificacion(self, obj):
        # Si la vista anoto el promedio se usa; si no, se calcula (1 consulta).
        if hasattr(obj, "promedio_anotado"):
            valor = obj.promedio_anotado
            return round(valor, 1) if valor else 0
        return obj.calificacion_promedio

    def get_total_resenas(self, obj):
        if hasattr(obj, "total_resenas_anotado"):
            return obj.total_resenas_anotado
        return obj.resenas.count()


class AnimeDetalleSerializer(AnimeSerializer):
    """Versión completa: agrega galería, tráiler y títulos relacionados."""

    imagenes = serializers.SlugRelatedField(many=True, read_only=True, slug_field="url")
    relacionados = serializers.SerializerMethodField()

    class Meta(AnimeSerializer.Meta):
        fields = AnimeSerializer.Meta.fields + ["trailer_url", "imagenes", "relacionados"]

    def get_relacionados(self, obj):
        from .views import animes_con_promedio

        comparten = Anime.objects.filter(generos__in=obj.generos.all()).values("pk")
        cercanos = (
            animes_con_promedio()
            .filter(pk__in=comparten)
            .exclude(pk=obj.pk)
            .order_by("-promedio_anotado", "titulo")[:8]
        )
        return AnimeSerializer(cercanos, many=True).data
