import json
import socket
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

from django.core.management.base import BaseCommand

from catalogo.models import Anime
from catalogo.portadas import elegir_mejor, parsear_anilist, parsear_jikan, parsear_kitsu

AGENTE = "CatalogoAnime/2.0 (proyecto escolar)"
TIMEOUT = 10

CONSULTA_ANILIST = """
query ($search: String) {
  Page(perPage: 8) {
    media(search: $search, type: ANIME, isAdult: false, sort: SEARCH_MATCH) {
      format
      title { romaji english native }
      synonyms
      coverImage { extraLarge large }
      trailer { id site }
    }
  }
}
"""


def _leer(solicitud):
    with urlopen(solicitud, timeout=TIMEOUT) as respuesta:
        return json.loads(respuesta.read().decode("utf-8"))


def buscar_anilist(titulo):
    cuerpo = json.dumps({"query": CONSULTA_ANILIST, "variables": {"search": titulo}}).encode()
    solicitud = Request(
        "https://graphql.anilist.co", data=cuerpo, method="POST",
        headers={"Content-Type": "application/json", "Accept": "application/json", "User-Agent": AGENTE},
    )
    return parsear_anilist(_leer(solicitud))


def buscar_kitsu(titulo):
    url = f"https://kitsu.app/api/edge/anime?filter[text]={quote(titulo)}&page[limit]=8"
    solicitud = Request(url, headers={"Accept": "application/vnd.api+json", "User-Agent": AGENTE})
    return parsear_kitsu(_leer(solicitud))


def buscar_jikan(titulo):
    url = f"https://api.jikan.moe/v4/anime?{urlencode({'q': titulo, 'limit': 8, 'sfw': 'true'})}"
    solicitud = Request(url, headers={"User-Agent": AGENTE})
    return parsear_jikan(_leer(solicitud))


PROVEEDORES = {"anilist": buscar_anilist, "kitsu": buscar_kitsu, "jikan": buscar_jikan}
ERRORES_RED = (URLError, socket.timeout, TimeoutError, ConnectionError, OSError)


class Command(BaseCommand):
    help = (
        "Busca portadas (y tráiler) en AniList, Kitsu y Jikan; usa el primero que responda. "
        "Por defecto solo completa los animes sin portada."
    )

    def add_arguments(self, parser):
        parser.add_argument("--forzar", action="store_true", help="Reemplaza portadas ya asignadas.")
        parser.add_argument("--pausa", type=float, default=2.2, help="Segundos entre consultas.")
        parser.add_argument("--proveedor", choices=list(PROVEEDORES), help="Usar solo este proveedor.")
        parser.add_argument("--probar", action="store_true", help="Solo prueba qué proveedores responden.")

    def handle(self, *args, **options):
        nombres = [options["proveedor"]] if options["proveedor"] else list(PROVEEDORES)

        if options["probar"]:
            self.probar(nombres)
            return

        pendientes = Anime.objects.all()
        if not options["forzar"]:
            pendientes = pendientes.filter(imagen_url="")

        self.stdout.write(f"Buscando portadas para {pendientes.count()} animes...")
        vivos = list(nombres)
        fallos_seguidos = {n: 0 for n in nombres}
        ok = sin_resolver = 0

        try:
            for anime in pendientes:
                if not vivos:
                    self.stdout.write(self.style.ERROR(
                        "Ningún proveedor responde desde esta red. Prueba otra red o los datos del celular."
                    ))
                    break

                elegido = None
                for nombre in list(vivos):
                    try:
                        candidatos = self.consultar(PROVEEDORES[nombre], anime.titulo)
                        fallos_seguidos[nombre] = 0
                    except HTTPError as error:
                        # Un error HTTP (404, 500...) no significa que el servicio esté caído.
                        self.stdout.write(self.style.WARNING(f"{nombre} respondió {error.code} con {anime.titulo}"))
                        continue
                    except ERRORES_RED as error:
                        fallos_seguidos[nombre] += 1
                        if fallos_seguidos[nombre] >= 2:
                            vivos.remove(nombre)
                            self.stdout.write(self.style.WARNING(f"Sin conexión con {nombre} ({error}); se descarta."))
                        continue
                    except Exception as error:
                        self.stdout.write(self.style.WARNING(f"{nombre} falló con {anime.titulo}: {error}"))
                        continue

                    elegido = elegir_mejor(anime.titulo, candidatos)
                    if elegido:
                        origen = nombre
                        break

                if not elegido:
                    sin_resolver += 1
                    self.stdout.write(self.style.WARNING(f"Sin resultado: {anime.titulo}"))
                else:
                    anime.imagen_url = elegido["imagen"]
                    cambios = ["imagen_url"]
                    if elegido.get("trailer") and not anime.trailer_url:
                        anime.trailer_url = elegido["trailer"]
                        cambios.append("trailer_url")
                    anime.save(update_fields=cambios)
                    ok += 1
                    self.stdout.write(self.style.SUCCESS(f"OK ({origen}): {anime.titulo}"))

                time.sleep(options["pausa"])
        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING("\nInterrumpido. Lo avanzado ya quedó guardado."))

        self.stdout.write(self.style.SUCCESS(f"Terminado. Con portada: {ok}. Sin resolver: {sin_resolver}."))
        if sin_resolver:
            self.stdout.write("Vuelve a ejecutar el comando para reintentar solo los pendientes.")

    def consultar(self, funcion, titulo, intentos=6):
        for intento in range(intentos):
            try:
                return funcion(titulo)
            except HTTPError as error:
                if error.code == 429 and intento < intentos - 1:
                    # Límite de consultas por minuto: esperar lo que indique el servidor.
                    try:
                        espera = int(error.headers.get("Retry-After", ""))
                    except (TypeError, ValueError):
                        espera = 30
                    espera = min(max(espera, 5), 90) + 2
                    self.stdout.write(self.style.WARNING(f"Límite de consultas alcanzado; esperando {espera} s..."))
                    time.sleep(espera)
                    continue
                raise
        return []

    def probar(self, nombres):
        self.stdout.write("Probando conexión (máx. 10 s por proveedor)...")
        for nombre in nombres:
            inicio = time.time()
            try:
                candidatos = PROVEEDORES[nombre]("Naruto")
                elegido = elegir_mejor("Naruto", candidatos)
                estado = f"respondió; portada: {elegido['imagen'] if elegido else 'no encontrada'}"
                self.stdout.write(self.style.SUCCESS(f"  {nombre}: {estado} ({time.time() - inicio:.1f}s)"))
            except Exception as error:
                self.stdout.write(self.style.ERROR(f"  {nombre}: FALLÓ ({error})"))