from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.authentication import TokenAuthentication
from rest_framework.decorators import api_view, authentication_classes, throttle_classes
from rest_framework.response import Response
from rest_framework.throttling import UserRateThrottle

from catalogo.models import Anime

from .models import Resena
from .serializers import ResenaSerializer


class LimiteResenas(UserRateThrottle):
    """Limita solo la publicación de reseñas (POST) por usuario para evitar spam."""

    scope = "resenas"

    def allow_request(self, request, view):
        if request.method != "POST":
            return True
        return super().allow_request(request, view)


@api_view(["GET", "POST"])
@authentication_classes([TokenAuthentication])
@throttle_classes([LimiteResenas])
def lista_resenas(request, anime_id):
    anime = get_object_or_404(Anime, id=anime_id)

    if request.method == "GET":
        resenas = Resena.objects.filter(anime=anime)
        return Response(ResenaSerializer(resenas, many=True).data)

    # Para publicar hay que iniciar sesión; el autor es el usuario de la cuenta.
    if not request.user.is_authenticated:
        return Response(
            {"detail": "Inicia sesión para escribir una reseña."},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    serializer = ResenaSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(anime=anime, autor=request.user.username)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)