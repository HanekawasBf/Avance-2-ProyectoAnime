import { useEffect, useState } from "react";

function leerTema() {
  try {
    const guardado = localStorage.getItem("tema");
    if (guardado) return guardado;
  } catch {
    // almacenamiento no disponible
  }
  return window.matchMedia?.("(prefers-color-scheme: light)").matches ? "claro" : "oscuro";
}

export function useTema() {
  const [tema, setTema] = useState(leerTema);

  useEffect(() => {
    document.body.classList.toggle("claro", tema === "claro");
    try {
      localStorage.setItem("tema", tema);
    } catch {
      // se ignora
    }
  }, [tema]);

  return [tema, () => setTema((t) => (t === "claro" ? "oscuro" : "claro"))];
}
