import Icono from "./Icono";

// Muestra una calificacion de 0 a 10 como 5 estrellas.
function Estrellas({ valor = 0, mostrarNumero = true }) {
  const llenas = Math.round(valor / 2);
  return (
    <span className="estrellas" role="img" aria-label={`Calificación ${valor} de 10`}>
      {[1, 2, 3, 4, 5].map((i) => (
        <Icono key={i} nombre="estrella" tamano={15} relleno={i <= llenas} className={i <= llenas ? "" : "estrella-vacia"} />
      ))}
      {mostrarNumero && (
        <span className="estrellas-num">{valor ? `${valor}/10` : "Sin reseñas"}</span>
      )}
    </span>
  );
}

export default Estrellas;
