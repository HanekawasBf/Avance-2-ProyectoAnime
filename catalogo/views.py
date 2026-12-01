from django.core.paginator import EmptyPage, Paginator
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, render
from rest_framework.decorators import api_view
from rest_framework.response import Response

from resenas.models import Resena

from .models import Anime, Genero
from .serializers import AnimeDetalleSerializer, AnimeSerializer

ORDENES = {
    "titulo": "titulo",
    "anio": "anio_estreno",
    "calificacion": "promedio_anotado",
    "resenas": "total_resenas_anotado",
}


def animes_con_promedio():
    """Queryset base: evita consultas N+1 anotando promedio y total de reseñas."""
    return Anime.objects.prefetch_related("generos").annotate(
        promedio_anotado=Avg("resenas__calificacion"),
        total_resenas_anotado=Count("resenas", distinct=True),
    )


def pagina_catalogo(request):
    return render(request, "catalogo/catalogo.html")


@api_view(["GET"])
def lista_animes(request):
    """
    Lista de animes.

    Parámetros opcionales:
      q          texto a buscar en título o sinopsis
      genero     nombre exacto de un género (el anime puede tener varios)
      estado     "Finalizado" o "En emisión"
      orden      titulo | anio | calificacion | resenas (prefijo "-" = descendente)
      page       activa la paginación (con page_size, por defecto 12, máximo 100)
    """
    animes = animes_con_promedio()
    params = request.query_params

    q = params.get("q", "").strip()
    if q:
        animes = animes.filter(Q(titulo__icontains=q) | Q(sinopsis__icontains=q))

    if params.get("genero"):
        con_genero = Anime.objects.filter(generos__nombre=params["genero"]).values("pk")
        animes = animes.filter(pk__in=con_genero)

    if params.get("estado"):
        animes = animes.filter(estado=params["estado"])

    orden = params.get("orden", "titulo")
    descendente = orden.startswith("-")
    campo = ORDENES.get(orden.lstrip("-"))
    if campo:
        animes = animes.order_by(("-" if descendente else "") + campo, "titulo")

    if "page" not in params:
        return Response(AnimeSerializer(animes, many=True).data)

    try:
        tamano = min(max(int(params.get("page_size", 12)), 1), 100)
        numero = max(int(params["page"]), 1)
    except ValueError:
        return Response({"detail": "page y page_size deben ser enteros."}, status=400)

    paginador = Paginator(animes, tamano)
    try:
        pagina = paginador.page(numero)
    except EmptyPage:
        pagina = paginador.page(paginador.num_pages)

    return Response({
        "total": paginador.count,
        "paginas": paginador.num_pages,
        "pagina": pagina.number,
        "resultados": AnimeSerializer(pagina.object_list, many=True).data,
    })


@api_view(["GET"])
def destacados(request):
    """Animes mejor calificados (solo los que tienen al menos una reseña)."""
    animes = (
        animes_con_promedio()
        .filter(total_resenas_anotado__gt=0)
        .order_by("-promedio_anotado", "-total_resenas_anotado", "titulo")[:10]
    )
    return Response(AnimeSerializer(animes, many=True).data)


@api_view(["GET"])
def detalle_anime(request, anime_id):
    anime = get_object_or_404(animes_con_promedio().prefetch_related("imagenes"), id=anime_id)
    return Response(AnimeDetalleSerializer(anime).data)


@api_view(["GET"])
def lista_generos(request):
    return Response(list(Genero.objects.order_by("nombre").values_list("nombre", flat=True)))


@api_view(["GET"])
def animes_por_genero(request, genero_id):
    genero = get_object_or_404(Genero, id=genero_id)
    animes = animes_con_promedio().filter(pk__in=genero.animes.values("pk"))
    return Response({
        "genero": genero.nombre,
        "animes": AnimeSerializer(animes, many=True).data,
    })


@api_view(["GET"])
def estadisticas(request):
    """Cifras generales del catálogo."""
    promedio = Resena.objects.aggregate(p=Avg("calificacion"))["p"]
    por_genero = (
        Genero.objects.annotate(total=Count("animes"))
        .filter(total__gt=0)
        .order_by("-total", "nombre")
        .values("nombre", "total")
    )
    return Response({
        "animes": Anime.objects.count(),
        "generos": Genero.objects.count(),
        "resenas": Resena.objects.count(),
        "promedio_general": round(promedio, 1) if promedio else 0,
        "animes_por_genero": list(por_genero),
    })
