from django.urls import path

from . import cuentas, views

urlpatterns = [
    path("", views.pagina_catalogo, name="pagina_catalogo"),
    path("animes/", views.lista_animes, name="lista_animes"),
    path("animes/destacados/", views.destacados, name="destacados"),
    path("animes/<int:anime_id>/", views.detalle_anime, name="detalle_anime"),
    path("generos/", views.lista_generos, name="lista_generos"),
    path("generos/<int:genero_id>/", views.animes_por_genero, name="animes_por_genero"),
    path("estadisticas/", views.estadisticas, name="estadisticas"),
    path("registro/", cuentas.registro, name="registro"),
    path("login/", cuentas.login, name="login"),
    path("favoritos/", cuentas.lista_favoritos, name="lista_favoritos"),
    path("favoritos/<int:anime_id>/", cuentas.favorito, name="favorito"),
]
