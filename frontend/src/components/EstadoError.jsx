import Icono from "./Icono";

function EstadoError({ mensaje, onReintentar }) {
  return (
    <div className="estado-error" role="alert">
      <Icono nombre="alerta" tamano={36} />
      <p>{mensaje}</p>
      {onReintentar && (
        <button type="button" className="boton" onClick={onReintentar}>Reintentar</button>
      )}
    </div>
  );
}

export default EstadoError;
