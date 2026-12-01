import { Link } from "react-router-dom";
import { useFavoritos } from "../context/FavoritosContext";
import Estrellas from "./Estrellas";
import Icono from "./Icono";
import Portada from "./Portada";

function AnimeCard({ anime }) {
  const { esFavorito, alternar } = useFavoritos();
  const activo = esFavorito(anime.id);

  return (
    <div className="card-wrap">
      <button
        type="button"
        className={`fav-btn ${activo ? "activo" : ""}`}
        onClick={() => alternar(anime.id)}
        aria-pressed={activo}
        aria-label={activo ? `Quitar ${anime.titulo} de favoritos` : `Agregar ${anime.titulo} a favoritos`}
      >
        <Icono nombre="corazon" relleno={activo} tamano={18} />
      </button>

      <Link to={`/anime/${anime.id}`} className="card">
        <Portada src={anime.imagen} titulo={anime.titulo} />
        <div className="card-body">
          <div className="badges">
            {anime.generos.slice(0, 2).map((g) => <span className="badge" key={g}>{g}</span>)}
            {anime.generos.length > 2 && <span className="badge mas">+{anime.generos.length - 2}</span>}
          </div>
          <h3>{anime.titulo}</h3>
          <p className="card-anio">{anime.anio}{anime.estado ? ` · ${anime.estado}` : ""}</p>
          <p className="card-rating"><Estrellas valor={anime.calificacion} /></p>
        </div>
      </Link>
    </div>
  );
}

export default AnimeCard;
