import { Link, NavLink } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useFavoritos } from "../context/FavoritosContext";
import { useTema } from "../hooks/useTema";
import Icono from "./Icono";

function Navbar({ onMenu }) {
  const [tema, alternarTema] = useTema();
  const { favoritos } = useFavoritos();
  const { usuario, cerrarSesion } = useAuth();

  return (
    <header className="navbar">
      <div className="navbar-izq">
        {onMenu && (
          <button type="button" className="icono-btn" onClick={onMenu} aria-label="Abrir filtros">
            <Icono nombre="filtro" tamano={22} />
          </button>
        )}
      </div>

      <Link to="/" className="navbar-link">
        <h1>AnimeCatálogo</h1>
        <p>Tus series favoritas con reseñas.</p>
      </Link>

      <nav className="navbar-der" aria-label="Principal">
        <NavLink to="/favoritos" className="navbar-enlace">
          <Icono nombre="corazon" tamano={18} />
          <span>Favoritos</span>
          {favoritos.length > 0 && <b className="contador">{favoritos.length}</b>}
        </NavLink>
        {usuario ? (
          <>
            <span className="navbar-enlace">{usuario.username}</span>
            <button
              type="button"
              className="navbar-enlace"
              onClick={cerrarSesion}
              style={{ background: "none", cursor: "pointer", font: "inherit" }}
            >
              Salir
            </button>
          </>
        ) : (
          <NavLink to="/login" className="navbar-enlace">Iniciar sesión</NavLink>
        )}
        <button
          type="button"
          className="icono-btn"
          onClick={alternarTema}
          aria-label={tema === "claro" ? "Cambiar a tema oscuro" : "Cambiar a tema claro"}
        >
          <Icono nombre={tema === "claro" ? "luna" : "sol"} tamano={22} />
        </button>
      </nav>
    </header>
  );
}

export default Navbar;