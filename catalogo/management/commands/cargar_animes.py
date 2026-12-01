import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from catalogo.models import Anime, Genero, ImagenAnime


class Command(BaseCommand):
    help = "Carga o actualiza animes desde un archivo JSON (por defecto animes.json)."

    def add_arguments(self, parser):
        parser.add_argument("archivo", nargs="?", default="animes.json")

    def handle(self, *args, **options):
        ruta = Path(options["archivo"])
        if not ruta.is_absolute():
            ruta = settings.BASE_DIR / ruta
        if not ruta.is_file():
            raise CommandError(f"No existe el archivo: {ruta}")

        with open(ruta, encoding="utf-8") as f:
            datos = json.load(f)

        creados = actualizados = 0
        for item in datos:
            # El JSON puede traer "generos" (lista) o "genero" (texto, formato antiguo).
            nombres = item.get("generos") or [item["genero"]]
            generos = [Genero.objects.get_or_create(nombre=n)[0] for n in nombres]

            valores = {
                "sinopsis": item["sinopsis"],
                "anio_estreno": item["anio"],
                "episodios": item.get("episodios", 0),
                "estudio": item.get("estudio", ""),
                "estado": item.get("estado", ""),
                "trailer_url": item.get("trailer_url", ""),
            }
            # No pisar una portada ya asignada con una cadena vacia.
            if item.get("imagen"):
                valores["imagen_url"] = item["imagen"]

            anime, nuevo = Anime.objects.update_or_create(
                titulo=item["titulo"], defaults=valores
            )
            if nuevo or "generos" in item:
                anime.generos.set(generos)
            if nuevo:
                creados += 1
                for url in item.get("imagenes", []):
                    ImagenAnime.objects.create(anime=anime, url=url)
            else:
                actualizados += 1

        self.stdout.write(
            self.style.SUCCESS(f"Listo: {creados} nuevos, {actualizados} actualizados.")
        )
