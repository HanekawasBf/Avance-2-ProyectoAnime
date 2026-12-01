import random

from django.core.management.base import BaseCommand

from catalogo.models import Anime
from resenas.models import Resena

AUTORES = ["Ana", "Luis", "Marta", "Carlos", "Sofía", "Diego", "Valeria", "Jorge", "Paola", "Hugo"]
COMENTARIOS = [
    "Una historia muy bien llevada de principio a fin.",
    "Los personajes están muy bien desarrollados.",
    "La banda sonora es excelente.",
    "Empieza lento, pero vale totalmente la pena.",
    "La animación es espectacular en las escenas clave.",
    "Me dejó pensando varios días después de terminarla.",
    "Muy recomendable para quien empieza en el anime.",
    "Tiene momentos geniales, aunque el final pudo ser mejor.",
]


class Command(BaseCommand):
    help = "Crea reseñas de demostración para probar el promedio y el ranking."

    def add_arguments(self, parser):
        parser.add_argument("--por-anime", type=int, default=3)
        parser.add_argument("--semilla", type=int, default=7)

    def handle(self, *args, **options):
        azar = random.Random(options["semilla"])
        creadas = 0
        for anime in Anime.objects.all():
            if anime.resenas.exists():
                continue
            for _ in range(options["por_anime"]):
                Resena.objects.create(
                    anime=anime,
                    autor=azar.choice(AUTORES),
                    calificacion=azar.randint(6, 10),
                    comentario=azar.choice(COMENTARIOS),
                )
                creadas += 1
        self.stdout.write(self.style.SUCCESS(f"Reseñas de demo creadas: {creadas}"))
