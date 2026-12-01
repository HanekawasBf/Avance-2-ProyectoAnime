import { useState } from "react";

function Portada({ src, titulo, className = "", placeholderClassName = "card-placeholder" }) {
  const [fallo, setFallo] = useState(null);

  if (!src || fallo === src) {
    return <div className={placeholderClassName} aria-label={titulo}>{titulo?.[0] || "A"}</div>;
  }

  return (
    <img
      className={className}
      src={src}
      alt={`Portada de ${titulo}`}
      loading="lazy"
      onError={() => setFallo(src)}
    />
  );
}

export default Portada;
