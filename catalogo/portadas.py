"""
Lógica pura (sin Django ni red) para buscar portadas.

Cada proveedor (AniList, Kitsu, Jikan) se convierte a un formato común:
    {"titulos": [...], "imagen": url, "trailer": url|None, "tipo": "TV"|"Movie"|...}
"""
import re
import unicodedata
from difflib import SequenceMatcher


def normalizar(texto):
    texto = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", texto.lower()).strip()


def puntaje(titulo, candidato):
    """Similitud 0-1 entre el título buscado y los nombres del candidato."""
    objetivo = normalizar(titulo)
    mejor = 0.0
    for nombre in filter(None, candidato.get("titulos", [])):
        n = normalizar(nombre)
        if n == objetivo:
            return 1.0
        mejor = max(mejor, SequenceMatcher(None, objetivo, n).ratio())
    return mejor


def elegir_mejor(titulo, candidatos, minimo=0.55):
    """Candidato más parecido; prefiere series de TV y películas sobre extras."""
    mejor, mejor_puntaje = None, 0.0
    for c in candidatos:
        if not c.get("imagen"):
            continue
        p = puntaje(titulo, c)
        if (c.get("tipo") or "").lower() in ("tv", "movie"):
            p += 0.05
        if p > mejor_puntaje:
            mejor, mejor_puntaje = c, p
    return mejor if mejor_puntaje >= minimo else None


# ---------- Conversores de respuesta de cada API ----------

def parsear_anilist(respuesta):
    medios = (((respuesta or {}).get("data") or {}).get("Page") or {}).get("media") or []
    salida = []
    for m in medios:
        t = m.get("title") or {}
        portada = m.get("coverImage") or {}
        video = m.get("trailer") or {}
        trailer = None
        if video.get("id") and video.get("site") == "youtube":
            trailer = f"https://www.youtube.com/watch?v={video['id']}"
        salida.append({
            "titulos": [t.get("romaji"), t.get("english"), t.get("native")] + list(m.get("synonyms") or []),
            "imagen": portada.get("extraLarge") or portada.get("large"),
            "trailer": trailer,
            "tipo": "Movie" if m.get("format") == "MOVIE" else m.get("format"),
        })
    return salida


def parsear_kitsu(respuesta):
    salida = []
    for item in (respuesta or {}).get("data") or []:
        a = item.get("attributes") or {}
        poster = a.get("posterImage") or {}
        titulos = list((a.get("titles") or {}).values()) + [a.get("canonicalTitle")]
        titulos += list(a.get("abbreviatedTitles") or [])
        video = a.get("youtubeVideoId")
        salida.append({
            "titulos": titulos,
            "imagen": poster.get("large") or poster.get("original") or poster.get("medium"),
            "trailer": f"https://www.youtube.com/watch?v={video}" if video else None,
            "tipo": a.get("subtype"),
        })
    return salida


def parsear_jikan(respuesta):
    salida = []
    for r in (respuesta or {}).get("data") or []:
        imgs = r.get("images") or {}
        webp, jpg = imgs.get("webp") or {}, imgs.get("jpg") or {}
        titulos = [r.get("title"), r.get("title_english")]
        titulos += [t.get("title") for t in r.get("titles", []) if isinstance(t, dict)]
        salida.append({
            "titulos": titulos,
            "imagen": webp.get("large_image_url") or jpg.get("large_image_url")
            or webp.get("image_url") or jpg.get("image_url"),
            "trailer": (r.get("trailer") or {}).get("url"),
            "tipo": r.get("type"),
        })
    return salida