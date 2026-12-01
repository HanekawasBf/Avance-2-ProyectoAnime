import { createContext, useCallback, useContext, useMemo, useState } from "react";

const AuthContext = createContext(null);

function leerSesion() {
  try {
    return JSON.parse(localStorage.getItem("sesion")) ?? null;
  } catch {
    return null;
  }
}

export function AuthProvider({ children }) {
  // usuario = { token, username } o null si no hay sesión
  const [usuario, setUsuario] = useState(leerSesion);

  const iniciarSesion = useCallback((datos) => {
    localStorage.setItem("sesion", JSON.stringify(datos));
    setUsuario(datos);
  }, []);

  const cerrarSesion = useCallback(() => {
    localStorage.removeItem("sesion");
    setUsuario(null);
  }, []);

  const valor = useMemo(
    () => ({ usuario, iniciarSesion, cerrarSesion }),
    [usuario, iniciarSesion, cerrarSesion]
  );

  return <AuthContext.Provider value={valor}>{children}</AuthContext.Provider>;
}

// eslint-disable-next-line react-refresh/only-export-components
export function useAuth() {
  const contexto = useContext(AuthContext);
  if (!contexto) throw new Error("useAuth requiere AuthProvider");
  return contexto;
}