import { useMemo, useState } from "react";
import { api } from "../api";
import { useFavoritos } from "../context/FavoritosContext";
import { useDebounce } from "../hooks/useDebounce";
import { useFetch } from "../hooks/useFetch";
import { useTitulo } from "../hooks/useTitulo";
import AnimeList from "../components/AnimeList";
import Carrusel from "../components/Carrusel";
import EstadoError from "../components/EstadoError";
import Esqueleto from "../components/Esqueleto";
import Icono from "../components/Icono";
import Layout from "../components/Layout";
import MejoresCalificados from "../components/MejoresCalificados";
import MenuFiltros from "../components/MenuFiltros";

const FILTROS_INICIALES = {
  busqueda: "",
  genero: "Todos",
  estado: "Todos",
  orden: "ninguno",
  soloFavoritos: false,
};

const ORDENADORES = {
  calificacion: (a, b) => b.calificacion - a.calificacion,
  anio: (a, b) => b.anio - a.anio,
  antiguo: (a, b) => a.anio - b.anio,
  titulo: (a, b) => a.titulo.localeCompare(b.titulo, "es"),
};

function Inicio() {
  useTitulo("");
  const { datos: animes, cargando, error, recargar } = useFetch(api.animes);
  const { favoritos } = useFavoritos();
  const [menuAbierto, setMenuAbierto] = useState(false);
  const [filtros, setFiltros] = useState(FILTROS_INICIALES);
  const [categoriaAbierta, setCategoriaAbierta] = useState(null);

  const busqueda = useDebounce(filtros.busqueda);
  const lista = useMemo(() => animes ?? [], [animes]);

  const generos = useMemo(
    () => [...new Set(lista.flatMap((a) => a.generos))].sort((a, b) => a.localeCompare(b, "es")),
    [lista]
  );

  const mejores = useMemo(
    () => lista.filter((a) => a.calificacion > 0).sort((a, b) => b.calificacion - a.calificacion).slice(0, 8),
    [lista]
  );

  const sinFiltros =
    filtros.busqueda === "" && filtros.genero === "Todos" && filtros.estado === "Todos" && !filtros.soloFavoritos;

  const resultados = useMemo(() => {
    let r = lista.filter((a) => a.titulo.toLowerCase().includes(busqueda.trim().toLowerCase()));
    if (filtros.genero !== "Todos") r = r.filter((a) => a.generos.includes(filtros.genero));
    if (filtros.estado !== "Todos") r = r.filter((a) => a.estado === filtros.estado);
    if (filtros.soloFavoritos) r = r.filter((a) => favoritos.includes(a.id));
    const ordenar = ORDENADORES[filtros.orden];
    return ordenar ? [...r].sort(ordenar) : r;
  }, [lista, busqueda, filtros, favoritos]);

  function abrirCategoria(nombre) {
    setCategoriaAbierta(nombre);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function contenido() {
    if (error) return <EstadoError mensaje="No se pudo conectar con el servidor. ¿Está corriendo Django?" onReintentar={recargar} />;
    if (cargando) return <Esqueleto />;

    if (categoriaAbierta) {
      return (
        <section className="categoria-completa">
          <button type="button" className="boton" onClick={() => setCategoriaAbierta(null)}>
            <Icono nombre="izquierda" tamano={16} /> Volver al catálogo
          </button>
          <h2>{categoriaAbierta}</h2>
          <AnimeList animes={lista.filter((a) => a.generos.includes(categoriaAbierta))} />
        </section>
      );
    }

    if (sinFiltros) {
      return (
        <>
          <MejoresCalificados animes={mejores} />
          <h2>Catálogo por géneros</h2>
          {generos.length === 0 && <p className="vacio">Todavía no hay animes registrados.</p>}
          {generos.map((nombre) => (
            <section className="categorias-anime" key={nombre}>
              <div className="categoria-encabezado">
                <h3>{nombre}</h3>
                <button type="button" className="boton" onClick={() => abrirCategoria(nombre)}>
                  Ver más <Icono nombre="derecha" tamano={16} />
                </button>
              </div>
              <Carrusel animes={lista.filter((a) => a.generos.includes(nombre))} />
            </section>
          ))}
        </>
      );
    }

    return (
      <>
        <h2>{filtros.soloFavoritos ? "Mis favoritos" : filtros.genero !== "Todos" ? filtros.genero : "Resultados"}</h2>
        {resultados.length === 0 && <p className="vacio">No se encontraron animes.</p>}
        <AnimeList animes={resultados} />
      </>
    );
  }

  return (
    <Layout onMenu={() => setMenuAbierto((v) => !v)}>
      {menuAbierto && (
        <MenuFiltros
          filtros={filtros}
          setFiltros={(f) => { setFiltros(f); setCategoriaAbierta(null); }}
          generos={generos}
          total={resultados.length}
          onCerrar={() => setMenuAbierto(false)}
        />
      )}
      {contenido()}
    </Layout>
  );
}

export default Inicio;
