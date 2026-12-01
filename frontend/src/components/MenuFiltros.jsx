import { useEffect } from "react";
import Icono from "./Icono";

function MenuFiltros({ filtros, setFiltros, generos, onCerrar, total }) {
  useEffect(() => {
    const alTeclear = (e) => e.key === "Escape" && onCerrar();
    window.addEventListener("keydown", alTeclear);
    return () => window.removeEventListener("keydown", alTeclear);
  }, [onCerrar]);

  const cambiar = (campo) => (e) =>
    setFiltros({ ...filtros, [campo]: e.target.type === "checkbox" ? e.target.checked : e.target.value });

  return (
    <>
      <div className="panel-fondo" onClick={onCerrar} aria-hidden="true" />
      <aside className="panel" aria-label="Filtros">
        <div className="panel-top">
          <h2>Filtros</h2>
          <button type="button" className="icono-btn" onClick={onCerrar} aria-label="Cerrar filtros">
            <Icono nombre="cerrar" />
          </button>
        </div>

        <label htmlFor="f-busqueda">Buscar por título</label>
        <input id="f-busqueda" type="search" value={filtros.busqueda} onChange={cambiar("busqueda")} placeholder="Ej: Death Note" />

        <label htmlFor="f-genero">Género</label>
        <select id="f-genero" value={filtros.genero} onChange={cambiar("genero")}>
          <option value="Todos">Todos</option>
          {generos.map((g) => <option key={g} value={g}>{g}</option>)}
        </select>

        <label htmlFor="f-estado">Estado</label>
        <select id="f-estado" value={filtros.estado} onChange={cambiar("estado")}>
          <option value="Todos">Todos</option>
          <option value="Finalizado">Finalizado</option>
          <option value="En emisión">En emisión</option>
        </select>

        <label htmlFor="f-orden">Ordenar por</label>
        <select id="f-orden" value={filtros.orden} onChange={cambiar("orden")}>
          <option value="ninguno">Sin ordenar</option>
          <option value="calificacion">Mejor calificación</option>
          <option value="anio">Más reciente</option>
          <option value="antiguo">Más antiguo</option>
          <option value="titulo">Título (A-Z)</option>
        </select>

        <label className="check">
          <input type="checkbox" checked={filtros.soloFavoritos} onChange={cambiar("soloFavoritos")} />
          Solo favoritos
        </label>

        <p className="panel-total">{total} resultado{total === 1 ? "" : "s"}</p>
        <button type="button" className="panel-clear" onClick={() => setFiltros({ busqueda: "", genero: "Todos", estado: "Todos", orden: "ninguno", soloFavoritos: false })}>
          Limpiar filtros
        </button>
      </aside>
    </>
  );
}

export default MenuFiltros;
