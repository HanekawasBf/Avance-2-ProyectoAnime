// Cliente de la API. En desarrollo, Vite redirige /api al servidor Django.
const BASE = import.meta.env.VITE_API_URL ?? "/api";

// Si hay sesión guardada, se envía el token en cada petición.
function leerToken() {
  try {
    return JSON.parse(localStorage.getItem("sesion"))?.token ?? null;
  } catch {
    return null;
  }
}

async function pedir(ruta, opciones = {}) {
  const { sinToken, ...resto } = opciones;
  const headers = { "Content-Type": "application/json" };
  const token = leerToken();
  if (token && !sinToken) headers.Authorization = `Token ${token}`;

  const respuesta = await fetch(`${BASE}${ruta}`, { ...resto, headers });
  const cuerpo = await respuesta.json().catch(() => null);
  if (!respuesta.ok) {
    const error = new Error(`Error ${respuesta.status}`);
    error.status = respuesta.status;
    error.datos = cuerpo;
    throw error;
  }
  return cuerpo;
}

export const api = {
  animes: () => pedir("/animes/"),
  anime: (id) => pedir(`/animes/${id}/`),
  generos: () => pedir("/generos/"),
  estadisticas: () => pedir("/estadisticas/"),
  resenas: (id) => pedir(`/animes/${id}/resenas/`, { sinToken: true }),
  crearResena: (id, datos) =>
    pedir(`/animes/${id}/resenas/`, { method: "POST", body: JSON.stringify(datos) }),

  // Cuenta y favoritos
  registro: (datos) => pedir("/registro/", { method: "POST", body: JSON.stringify(datos) }),
  login: (datos) => pedir("/login/", { method: "POST", body: JSON.stringify(datos) }),
  favoritos: () => pedir("/favoritos/"),
  agregarFavorito: (id) => pedir(`/favoritos/${id}/`, { method: "POST" }),
  quitarFavorito: (id) => pedir(`/favoritos/${id}/`, { method: "DELETE" }),
};