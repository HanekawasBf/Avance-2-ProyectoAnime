import { useEffect, useState } from "react";

export function useDebounce(valor, retraso = 250) {
  const [retrasado, setRetrasado] = useState(valor);
  useEffect(() => {
    const t = setTimeout(() => setRetrasado(valor), retraso);
    return () => clearTimeout(t);
  }, [valor, retraso]);
  return retrasado;
}
