import { useCallback, useEffect, useState } from "react";

// Ejecuta una llamada a la API y expone { datos, cargando, error, recargar }.
// Al recargar con las mismas dependencias conserva los datos anteriores
// (actualización silenciosa); si cambian las dependencias, descarta los viejos.
export function useFetch(funcion, dependencias = []) {
  const clave = dependencias.join("|");
  const [resultado, setResultado] = useState({ clave: null, datos: null, error: null });
  const [intento, setIntento] = useState(0);

  useEffect(() => {
    let activo = true;
    funcion()
      .then((datos) => activo && setResultado({ clave, datos, error: null }))
      .catch((error) => activo && setResultado({ clave, datos: null, error }));
    return () => {
      activo = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [clave, intento]);

  const vigente = resultado.clave === clave;
  const datos = vigente ? resultado.datos : null;
  const error = vigente ? resultado.error : null;
  const recargar = useCallback(() => setIntento((n) => n + 1), []);

  return { datos, error, cargando: !vigente, recargar };
}
