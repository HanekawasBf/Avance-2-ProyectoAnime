from django.contrib import admin
from django.db.models import Avg, Count

from .models import Anime, Genero, ImagenAnime


class ImagenInline(admin.TabularInline):
    model = ImagenAnime
    extra = 1


@admin.register(Genero)
class GeneroAdmin(admin.ModelAdmin):
    list_display = ("nombre", "total_animes")
    search_fields = ("nombre",)

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_total=Count("animes"))

    @admin.display(description="Animes", ordering="_total")
    def total_animes(self, obj):
        return obj._total


@admin.register(Anime)
class AnimeAdmin(admin.ModelAdmin):
    list_display = ("titulo", "generos_texto", "anio_estreno", "calificacion", "episodios", "estudio", "estado")
    list_editable = ("episodios", "estudio", "estado")
    list_filter = ("generos", "estado", "anio_estreno")
    search_fields = ("titulo", "sinopsis", "estudio")
    filter_horizontal = ("generos",)
    inlines = [ImagenInline]

    def get_queryset(self, request):
        return (
            super().get_queryset(request)
            .prefetch_related("generos")
            .annotate(_prom=Avg("resenas__calificacion"))
        )

    @admin.display(description="Géneros")
    def generos_texto(self, obj):
        return ", ".join(g.nombre for g in obj.generos.all())

    @admin.display(description="Calificación", ordering="_prom")
    def calificacion(self, obj):
        return round(obj._prom, 1) if obj._prom else "-"
