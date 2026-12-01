import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../context/AuthContext";
import Estrellas from "./Estrellas";
import SelectorCalificacion from "./SelectorCalificacion";

function formatearFecha(iso) {
  return new Date(iso).toLocaleDateString("es-MX", { day: "numeric", month: "short", year: "numeric" });
}

function mensajeDeError(error) {
  if (error.status === 401) return "Tu sesión venció. Inicia sesión de nuevo.";
  if (error.status === 429) return "Has publicado demasiadas reseñas. Intenta más tarde.";
  if (error.status === 400 && error.datos) {
    return Object.values(error.datos).flat().join(" ");
  }
  return "No se pudo conectar con el servidor.";
}

function ReviewList({ animeId, onGuardada }) {
  const { usuario, cerrarSesion } = useAuth();
  const [resenas, setResenas] = useState([]);
  const [cargando, setCargando] = useState(true);
  const [calificacion, setCalificacion] = useState(0);
  const [comentario, setComentario] = useState("");
  const [mensaje, setMensaje] = useState("");
  const [enviando, setEnviando] = useState(false);

  useEffect(() => {
    let activo = true;
    api.resenas(animeId)
      .then((datos) => activo && setResenas(datos))
      .catch(() => {})
      .finally(() => activo && setCargando(false));
    return () => { activo = false; };
  }, [animeId]);

  async function enviar(e) {
    e.preventDefault();
    if (!calificacion) {
      setMensaje("Elige una calificación del 1 al 10.");
      return;
    }
    setMensaje("");
    setEnviando(true);
    try {
      const nueva = await api.crearResena(animeId, { calificacion, comentario });
      setResenas((actuales) => [nueva, ...actuales]);
      setCalificacion(0);
      setComentario("");
      onGuardada?.();
    } catch (error) {
      if (error.status === 401) cerrarSesion();
      setMensaje(mensajeDeError(error));
    } finally {
      setEnviando(false);
    }
  }

  return (
    <section className="resenas" aria-labelledby="titulo-resenas">
      <h3 id="titulo-resenas">Reseñas ({resenas.length})</h3>

      {usuario ? (
        <form className="resena-form" onSubmit={enviar}>
          <p className="resena-vacio">Publicarás como <b>{usuario.username}</b></p>
          <SelectorCalificacion valor={calificacion} onCambio={setCalificacion} />
          <textarea placeholder="Escribe tu reseña" aria-label="Tu reseña" maxLength={2000} value={comentario} onChange={(e) => setComentario(e.target.value)} required />
          {mensaje && <p className="resena-error" role="alert">{mensaje}</p>}
          <button type="submit" className="boton principal" disabled={enviando}>
            {enviando ? "Publicando..." : "Publicar reseña"}
          </button>
        </form>
      ) : (
        <p className="resena-vacio">
          <Link to="/login" className="enlace">Inicia sesión</Link> para escribir una reseña.
        </p>
      )}

      {cargando && <p className="resena-vacio">Cargando reseñas...</p>}
      {!cargando && resenas.length === 0 && <p className="resena-vacio">Aún no hay reseñas. Sé el primero.</p>}

      {resenas.map((r) => (
        <article key={r.id} className="resena">
          <p className="resena-autor">
            {r.autor} <Estrellas valor={r.calificacion} />
            <time className="resena-fecha" dateTime={r.fecha}>{formatearFecha(r.fecha)}</time>
          </p>
          <p className="resena-comentario">{r.comentario}</p>
        </article>
      ))}
    </section>
  );
}

export default ReviewList;