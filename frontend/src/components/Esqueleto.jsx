// Tarjetas de carga mientras llegan los datos.
function Esqueleto({ cantidad = 8 }) {
  return (
    <div className="anime-list" aria-busy="true" aria-label="Cargando">
      {Array.from({ length: cantidad }, (_, i) => (
        <div className="card esqueleto" key={i}>
          <div className="esq-img" />
          <div className="card-body">
            <div className="esq-linea corta" />
            <div className="esq-linea" />
            <div className="esq-linea media" />
          </div>
        </div>
      ))}
    </div>
  );
}

export default Esqueleto;
