import { Link, useParams } from "react-router-dom";
import { api } from "../api";
import { useFavoritos } from "../context/FavoritosContext";
import { useFetch } from "../hooks/useFetch";
import { useTitulo } from "../hooks/useTitulo";
import Carrusel from "../components/Carrusel";
import EstadoError from "../components/EstadoError";
import Estrellas from "../components/Estrellas";
import Icono from "../components/Icono";
import Layout from "../components/Layout";
import Portada from "../components/Portada";
import ReviewList from "../components/ReviewList";

function AnimeDetalle() {
  const { id } = useParams();
  const { datos: anime, cargando, error, recargar } = useFetch(() => api.anime(id), [id]);
  const { esFavorito, alternar } = useFavoritos();
  useTitulo(anime?.titulo);

  const noExiste = error?.status === 404;

  return (
    <Layout>
      <Link to="/" className="volver"><Icono nombre="izquierda" tamano={16} /> Volver al catálogo</Link>

      {noExiste && <p className="vacio">No se encontró este anime.</p>}
      {error && !noExiste && <EstadoError mensaje="No se pudo cargar el anime." onReintentar={recargar} />}
      {cargando && !error && <p className="vacio">Cargando...</p>}

      {anime && (
        <>
          <div className="detalle-top">
            <Portada src={anime.imagen} titulo={anime.titulo} className="detalle-portada" placeholderClassName="detalle-portada card-placeholder" />
            <div className="detalle-info">
              <div className="badges">
                {anime.generos.map((g) => <span className="badge" key={g}>{g}</span>)}
              </div>
              <h2>{anime.titulo}</h2>
              <p className="card-rating">
                <Estrellas valor={anime.calificacion} />
                <span className="estrellas-num"> ({anime.total_resenas} reseña{anime.total_resenas === 1 ? "" : "s"})</span>
              </p>

              <ul className="ficha">
                <li><Icono nombre="calendario" tamano={16} /> {anime.anio}</li>
                {anime.estado && <li><Icono nombre="reloj" tamano={16} /> {anime.estado}</li>}
                {anime.episodios > 0 && <li><Icono nombre="tv" tamano={16} /> {anime.episodios} episodio{anime.episodios === 1 ? "" : "s"}</li>}
                {anime.estudio && <li><Icono nombre="estudio" tamano={16} /> {anime.estudio}</li>}
              </ul>

              <h3>Sinopsis</h3>
              <p className="card-sinopsis">{anime.sinopsis}</p>

              <div className="acciones">
                {anime.trailer_url && (
                  <a className="boton principal" href={anime.trailer_url} target="_blank" rel="noreferrer">
                    <Icono nombre="play" tamano={16} relleno /> Ver tráiler
                  </a>
                )}
                <button type="button" className="boton" onClick={() => alternar(anime.id)} aria-pressed={esFavorito(anime.id)}>
                  <Icono nombre="corazon" tamano={16} relleno={esFavorito(anime.id)} />
                  {esFavorito(anime.id) ? "En favoritos" : "Agregar a favoritos"}
                </button>
              </div>
            </div>
          </div>

          {anime.imagenes.length > 0 && (
            <>
              <h3>Imágenes</h3>
              <div className="galeria">
                {anime.imagenes.map((url) => <img key={url} src={url} alt={`Imagen de ${anime.titulo}`} loading="lazy" />)}
              </div>
            </>
          )}

          <ReviewList animeId={anime.id} onGuardada={recargar} />

          {anime.relacionados.length > 0 && (
            <section className="relacionados">
              <h3>Títulos similares</h3>
              <Carrusel animes={anime.relacionados} />
            </section>
          )}
        </>
      )}
    </Layout>
  );
}

export default AnimeDetalle;
