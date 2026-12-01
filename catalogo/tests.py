from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APITestCase

from resenas.models import Resena

from .models import Anime, Genero


def crear_anime(titulo, generos, anio=2010, **extra):
    if isinstance(generos, Genero):
        generos = [generos]
    anime = Anime.objects.create(
        titulo=titulo, sinopsis=f"Sinopsis de {titulo}", anio_estreno=anio, **extra,
    )
    anime.generos.set(generos)
    return anime


class ModeloTests(TestCase):
    def setUp(self):
        self.accion = Genero.objects.create(nombre="Acción")
        self.anime = crear_anime("Naruto", self.accion)

    def test_promedio_sin_resenas_es_cero(self):
        self.assertEqual(self.anime.promedio(), 0)

    def test_promedio_con_resenas(self):
        Resena.objects.create(anime=self.anime, autor="A", calificacion=8, comentario="bien")
        Resena.objects.create(anime=self.anime, autor="B", calificacion=9, comentario="muy bien")
        self.assertEqual(self.anime.promedio(), 8.5)

    def test_genero_unico(self):
        from django.db import IntegrityError, transaction

        with self.assertRaises(IntegrityError), transaction.atomic():
            Genero.objects.create(nombre="Acción")


class ApiCatalogoTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.accion = Genero.objects.create(nombre="Acción")
        self.drama = Genero.objects.create(nombre="Drama")
        self.a = crear_anime("Naruto", self.accion, 2002, estado="Finalizado")
        self.b = crear_anime("Violet Evergarden", self.drama, 2018, estado="Finalizado")
        self.c = crear_anime("Demon Slayer", self.accion, 2019, estado="En emisión")
        Resena.objects.create(anime=self.b, autor="Ana", calificacion=10, comentario="excelente")
        Resena.objects.create(anime=self.a, autor="Luis", calificacion=6, comentario="regular")

    def test_lista_devuelve_todos(self):
        r = self.client.get("/api/animes/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.data), 3)

    def test_lista_incluye_calificacion_y_total(self):
        r = self.client.get("/api/animes/")
        violet = next(x for x in r.data if x["titulo"] == "Violet Evergarden")
        self.assertEqual(violet["calificacion"], 10)
        self.assertEqual(violet["total_resenas"], 1)

    def test_busqueda_por_texto(self):
        r = self.client.get("/api/animes/", {"q": "demon"})
        self.assertEqual([x["titulo"] for x in r.data], ["Demon Slayer"])

    def test_filtro_por_genero_y_estado(self):
        r = self.client.get("/api/animes/", {"genero": "Acción", "estado": "En emisión"})
        self.assertEqual([x["titulo"] for x in r.data], ["Demon Slayer"])

    def test_orden_por_anio_descendente(self):
        r = self.client.get("/api/animes/", {"orden": "-anio"})
        self.assertEqual([x["anio"] for x in r.data], [2019, 2018, 2002])

    def test_paginacion(self):
        r = self.client.get("/api/animes/", {"page": 1, "page_size": 2})
        self.assertEqual(r.data["total"], 3)
        self.assertEqual(r.data["paginas"], 2)
        self.assertEqual(len(r.data["resultados"]), 2)

    def test_paginacion_parametro_invalido(self):
        r = self.client.get("/api/animes/", {"page": "abc"})
        self.assertEqual(r.status_code, 400)

    def test_destacados_solo_con_resenas(self):
        r = self.client.get("/api/animes/destacados/")
        self.assertEqual([x["titulo"] for x in r.data], ["Violet Evergarden", "Naruto"])

    def test_detalle_incluye_ficha_y_relacionados(self):
        r = self.client.get(f"/api/animes/{self.a.id}/")
        self.assertEqual(r.status_code, 200)
        for campo in ("episodios", "estudio", "estado", "trailer_url", "imagenes", "relacionados"):
            self.assertIn(campo, r.data)
        self.assertEqual([x["titulo"] for x in r.data["relacionados"]], ["Demon Slayer"])

    def test_detalle_inexistente_404(self):
        self.assertEqual(self.client.get("/api/animes/9999/").status_code, 404)

    def test_generos(self):
        r = self.client.get("/api/generos/")
        self.assertEqual(list(r.data), ["Acción", "Drama"])

    def test_animes_por_genero(self):
        r = self.client.get(f"/api/generos/{self.drama.id}/")
        self.assertEqual(r.data["genero"], "Drama")
        self.assertEqual(len(r.data["animes"]), 1)

    def test_estadisticas(self):
        r = self.client.get("/api/estadisticas/")
        self.assertEqual(r.data["animes"], 3)
        self.assertEqual(r.data["resenas"], 2)
        self.assertEqual(r.data["promedio_general"], 8.0)

    def test_anime_con_varios_generos(self):
        e = crear_anime("Death Note", [self.drama, self.accion], 2006)
        r = self.client.get(f"/api/animes/{e.id}/")
        self.assertEqual(r.data["generos"], ["Acción", "Drama"])
        for genero in ("Acción", "Drama"):
            titulos = [x["titulo"] for x in self.client.get("/api/animes/", {"genero": genero}).data]
            self.assertIn("Death Note", titulos)

    def test_filtro_por_genero_no_altera_promedios(self):
        e = crear_anime("Multi", [self.drama, self.accion], 2020)
        Resena.objects.create(anime=e, autor="X", calificacion=8, comentario="bien")
        r = self.client.get("/api/animes/", {"genero": "Acción"})
        multi = next(x for x in r.data if x["titulo"] == "Multi")
        self.assertEqual((multi["calificacion"], multi["total_resenas"]), (8, 1))

    def test_pocas_consultas_en_listado(self):
        # 1 consulta de animes + 1 de géneros (prefetch), sin importar cuántos animes haya.
        with self.assertNumQueries(2):
            self.client.get("/api/animes/")


class ComandosTests(TestCase):
    def test_cargar_animes_es_idempotente(self):
        call_command("cargar_animes", verbosity=0)
        total = Anime.objects.count()
        self.assertGreaterEqual(total, 30)
        call_command("cargar_animes", verbosity=0)
        self.assertEqual(Anime.objects.count(), total)
        naruto = Anime.objects.get(titulo="Naruto")
        self.assertEqual(naruto.episodios, 220)
        self.assertGreaterEqual(naruto.generos.count(), 1)
        self.assertTrue(Anime.objects.get(titulo="Death Note").generos.count() >= 2)


class PortadasTests(TestCase):
    def test_elige_el_titulo_mas_parecido(self):
        from .portadas import elegir_mejor

        candidatos = [
            {"titulos": ["Naruto: Shippuden"], "imagen": "a", "tipo": "TV"},
            {"titulos": ["Naruto"], "imagen": "b", "tipo": "TV"},
        ]
        self.assertEqual(elegir_mejor("Naruto", candidatos)["imagen"], "b")

    def test_rechaza_resultados_no_relacionados(self):
        from .portadas import elegir_mejor

        self.assertIsNone(
            elegir_mejor("Death Note", [{"titulos": ["Cooking Show"], "imagen": "x", "tipo": "TV"}])
        )

    def test_parsear_anilist(self):
        from .portadas import parsear_anilist

        r = {"data": {"Page": {"media": [{
            "format": "TV", "title": {"romaji": "Shingeki no Kyojin", "english": "Attack on Titan", "native": None},
            "synonyms": [], "coverImage": {"extraLarge": "http://img/x.jpg"},
            "trailer": {"id": "abc", "site": "youtube"},
        }]}}}
        c = parsear_anilist(r)[0]
        self.assertEqual(c["imagen"], "http://img/x.jpg")
        self.assertEqual(c["trailer"], "https://www.youtube.com/watch?v=abc")

    def test_parsear_kitsu_y_jikan(self):
        from .portadas import parsear_jikan, parsear_kitsu

        k = parsear_kitsu({"data": [{"attributes": {
            "titles": {"en": "Death Note"}, "canonicalTitle": "Death Note",
            "posterImage": {"large": "http://k/p.jpg"}, "youtubeVideoId": "yt1", "subtype": "TV"}}]})
        self.assertEqual(k[0]["imagen"], "http://k/p.jpg")
        j = parsear_jikan({"data": [{"title": "Death Note", "type": "TV",
                                      "images": {"jpg": {"large_image_url": "http://j/p.jpg"}}}]})
        self.assertEqual(j[0]["imagen"], "http://j/p.jpg")
