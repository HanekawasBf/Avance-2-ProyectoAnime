import { useRef } from "react";
import AnimeCard from "./AnimeCard";
import Icono from "./Icono";

function Carrusel({ animes }) {
  const pista = useRef(null);
  const mover = (direccion) =>
    pista.current?.scrollBy({ left: direccion * 480, behavior: "smooth" });

  return (
    <div className="carrusel">
      <button type="button" className="carrusel-flecha izq" onClick={() => mover(-1)} aria-label="Anterior">
        <Icono nombre="izquierda" />
      </button>
      <div className="carrusel-pista" ref={pista}>
        {animes.map((anime) => (
          <div className="carrusel-item" key={anime.id}>
            <AnimeCard anime={anime} />
          </div>
        ))}
      </div>
      <button type="button" className="carrusel-flecha der" onClick={() => mover(1)} aria-label="Siguiente">
        <Icono nombre="derecha" />
      </button>
    </div>
  );
}

export default Carrusel;
