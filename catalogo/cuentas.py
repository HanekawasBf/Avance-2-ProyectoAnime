from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404
from rest_framework.authentication import TokenAuthentication
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Anime, Favorito


def respuesta_con_token(usuario, codigo=200):
    token, _ = Token.objects.get_or_create(user=usuario)
    return Response({"token": token.key, "username": usuario.username}, status=codigo)


@api_view(["POST"])
def registro(request):
    username = str(request.data.get("username", "")).strip()
    password = str(request.data.get("password", ""))

    if not username or not password:
        return Response({"detail": "Escribe usuario y contraseña."}, status=400)
    if User.objects.filter(username=username).exists():
        return Response({"detail": "Ese usuario ya existe."}, status=400)
    try:
        validate_password(password)
    except ValidationError as e:
        return Response({"detail": " ".join(e.messages)}, status=400)

    usuario = User.objects.create_user(username=username, password=password)
    return respuesta_con_token(usuario, 201)


@api_view(["POST"])
def login(request):
    usuario = authenticate(
        username=str(request.data.get("username", "")).strip(),
        password=str(request.data.get("password", "")),
    )
    if usuario is None:
        return Response({"detail": "Usuario o contraseña incorrectos."}, status=400)
    return respuesta_con_token(usuario)


@api_view(["GET"])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def lista_favoritos(request):
    """Devuelve solo los ids de los animes favoritos del usuario."""
    ids = Favorito.objects.filter(usuario=request.user).values_list("anime_id", flat=True)
    return Response(list(ids))


@api_view(["POST", "DELETE"])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def favorito(request, anime_id):
    anime = get_object_or_404(Anime, id=anime_id)
    if request.method == "POST":
        Favorito.objects.get_or_create(usuario=request.user, anime=anime)
        return Response(status=201)
    Favorito.objects.filter(usuario=request.user, anime=anime).delete()
    return Response(status=204)