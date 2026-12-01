import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { api } from "../api";
import { useAuth } from "./AuthContext";

const FavoritosContext = createContext(null);

function leer() {
  try {
    const datos = JSON.parse(localStorage.getItem("favoritos"));
    return Array.isArray(datos) ? datos.filter(Number.isInteger) : [];
  } catch {
    return [];
  }
}

function guardarLocal(ids) {
  try {
    localStorage.setItem("favoritos", JSON.stringify(ids));
  } catch {
    // se ignora
  }
}

export function FavoritosProvider({ children }) {
  const { usuario, cerrarSesion } = useAuth();

  // Sin sesión: favoritos en localStorage. Con sesión: favoritos de la cuenta (BD).
  const [locales, setLocales] = useState(leer);
  const [remotos, setRemotos] = useState([]);
  const favoritos = usuario ? remotos : locales;

  // Al iniciar sesión se cargan los favoritos de la cuenta.
  useEffect(() => {
    if (!usuario) return;
    let activo = true;
    api
      .favoritos()
      .then((ids) => activo && setRemotos(ids))
      .catch((error) => {
        if (error.status === 401) cerrarSesion(); // token inválido o vencido
      });
    return () => {
      activo = false;
    };
  }, [usuario, cerrarSesion]);

  // Sincroniza pestañas abiertas (solo favoritos locales).
  useEffect(() => {
    const alCambiar = (e) => e.key === "favoritos" && setLocales(leer());
    window.addEventListener("storage", alCambiar);
    return () => window.removeEventListener("storage", alCambiar);
  }, []);

  const alternar = useCallback(
    (id) => {
      const quitar = favoritos.includes(id);
      const nuevos = quitar ? favoritos.filter((f) => f !== id) : [...favoritos, id];

      if (!usuario) {
        setLocales(nuevos);
        guardarLocal(nuevos);
        return;
      }

      // Con sesión: se actualiza la pantalla y se guarda en la BD.
      // Si el servidor falla, se regresa a la lista anterior.
      setRemotos(nuevos);
      const peticion = quitar ? api.quitarFavorito(id) : api.agregarFavorito(id);
      peticion.catch((error) => {
        setRemotos(favoritos);
        if (error.status === 401) cerrarSesion();
      });
    },
    [favoritos, usuario, cerrarSesion]
  );

  const valor = useMemo(
    () => ({ favoritos, alternar, esFavorito: (id) => favoritos.includes(id) }),
    [favoritos, alternar]
  );

  return <FavoritosContext.Provider value={valor}>{children}</FavoritosContext.Provider>;
}

// eslint-disable-next-line react-refresh/only-export-components
export function useFavoritos() {
  const contexto = useContext(FavoritosContext);
  if (!contexto) throw new Error("useFavoritos requiere FavoritosProvider");
  return contexto;
}