import { Link } from "react-router-dom";
import { api } from "../api";
import { useFavoritos } from "../context/FavoritosContext";
import { useFetch } from "../hooks/useFetch";
import { useTitulo } from "../hooks/useTitulo";
import AnimeList from "../components/AnimeList";
import EstadoError from "../components/EstadoError";
import Esqueleto from "../components/Esqueleto";
import Layout from "../components/Layout";

function Favoritos() {
  useTitulo("Mis favoritos");
  const { favoritos } = useFavoritos();
  const { datos, cargando, error, recargar } = useFetch(api.animes);
  const guardados = (datos ?? []).filter((a) => favoritos.includes(a.id));

  return (
    <Layout>
      <h2>Mis favoritos</h2>
      {error && <EstadoError mensaje="No se pudo cargar tu lista." onReintentar={recargar} />}
      {cargando && <Esqueleto cantidad={4} />}
      {!cargando && !error && guardados.length === 0 && (
        <p className="vacio">
          Aún no tienes favoritos. <Link to="/" className="enlace">Explora el catálogo</Link> y marca los que te gusten.
        </p>
      )}
      {guardados.length > 0 && <AnimeList animes={guardados} />}
    </Layout>
  );
}

export default Favoritos;
