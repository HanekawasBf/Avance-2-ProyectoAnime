from django.contrib import admin

from .models import Resena


@admin.register(Resena)
class ResenaAdmin(admin.ModelAdmin):
    list_display = ("anime", "autor", "calificacion", "fecha")
    list_filter = ("calificacion", "anime__generos")
    search_fields = ("autor", "comentario", "anime__titulo")
    list_select_related = ("anime",)
    date_hierarchy = "fecha"
