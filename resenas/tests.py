from django.core.cache import cache
from rest_framework.test import APITestCase

from catalogo.models import Anime, Genero

from .models import Resena


class ResenasApiTests(APITestCase):
    def setUp(self):
        cache.clear()
        genero = Genero.objects.create(nombre="Drama")
        self.anime = Anime.objects.create(titulo="Clannad", sinopsis="x", anio_estreno=2008)
        self.anime.generos.add(genero)
        self.url = f"/api/animes/{self.anime.id}/resenas/"

    def datos(self, **cambios):
        base = {"autor": "Ana", "calificacion": 9, "comentario": "Muy emotiva"}
        base.update(cambios)
        return base

    def test_listar_vacio(self):
        r = self.client.get(self.url)
        self.assertEqual((r.status_code, r.data), (200, []))

    def test_crear_resena(self):
        r = self.client.post(self.url, self.datos(), format="json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Resena.objects.count(), 1)
        self.assertEqual(self.client.get(self.url).data[0]["autor"], "Ana")

    def test_calificacion_fuera_de_rango(self):
        for valor in (0, 11, -3):
            r = self.client.post(self.url, self.datos(calificacion=valor), format="json")
            self.assertEqual(r.status_code, 400, valor)
        self.assertEqual(Resena.objects.count(), 0)

    def test_campos_obligatorios(self):
        r = self.client.post(self.url, {}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(set(r.data), {"autor", "calificacion", "comentario"})

    def test_normaliza_espacios_del_autor(self):
        r = self.client.post(self.url, self.datos(autor="  Ana   María "), format="json")
        self.assertEqual(r.data["autor"], "Ana María")

    def test_comentario_muy_corto(self):
        r = self.client.post(self.url, self.datos(comentario=" a "), format="json")
        self.assertEqual(r.status_code, 400)

    def test_anime_inexistente(self):
        r = self.client.post("/api/animes/999/resenas/", self.datos(), format="json")
        self.assertEqual(r.status_code, 404)

    def test_las_mas_recientes_primero(self):
        self.client.post(self.url, self.datos(autor="Primera"), format="json")
        self.client.post(self.url, self.datos(autor="Segunda"), format="json")
        self.assertEqual(self.client.get(self.url).data[0]["autor"], "Segunda")

    def test_limite_de_publicaciones(self):
        from unittest.mock import patch

        from rest_framework.throttling import SimpleRateThrottle

        with patch.object(SimpleRateThrottle, "THROTTLE_RATES", {"resenas": "2/hour"}):
            codigos = [
                self.client.post(self.url, self.datos(), format="json").status_code
                for _ in range(3)
            ]
        self.assertEqual(codigos, [201, 201, 429])
