// Selector accesible de 1 a 10 (grupo de botones de opcion).
function SelectorCalificacion({ valor, onCambio }) {
  return (
    <div className="selector-nota" role="radiogroup" aria-label="Calificación de 1 a 10">
      {Array.from({ length: 10 }, (_, i) => i + 1).map((n) => (
        <button
          key={n}
          type="button"
          role="radio"
          aria-checked={valor === n}
          className={valor === n ? "activa" : ""}
          onClick={() => onCambio(n)}
        >
          {n}
        </button>
      ))}
    </div>
  );
}

export default SelectorCalificacion;
