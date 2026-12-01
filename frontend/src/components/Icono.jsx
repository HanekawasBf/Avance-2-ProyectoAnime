// Iconos SVG propios (trazo, estilo "outline"). Sin dependencias ni emojis.
const RUTAS = {
  menu: <path d="M4 6h16M4 12h16M4 18h16" />,
  cerrar: <path d="M6 6l12 12M18 6L6 18" />,
  corazon: (
    <path d="M12 20.5s-7.5-4.6-9.3-9.2C1.5 8 3.4 5 6.5 5c2 0 3.5 1.1 4.5 2.6h2C14 6.1 15.5 5 17.5 5c3.1 0 5 3 3.8 6.3-1.8 4.6-9.3 9.2-9.3 9.2z" />
  ),
  estrella: (
    <path d="M12 3.5l2.6 5.4 5.9.8-4.3 4.1 1.1 5.9L12 16.9l-5.3 2.8 1.1-5.9L3.5 9.7l5.9-.8L12 3.5z" />
  ),
  play: <path d="M8 5.5v13l11-6.5-11-6.5z" />,
  izquierda: <path d="M19 12H5M11 6l-6 6 6 6" />,
  derecha: <path d="M5 12h14M13 6l6 6-6 6" />,
  sol: (
    <>
      <circle cx="12" cy="12" r="4" />
      <path d="M12 2.5v2.5M12 19v2.5M2.5 12H5M19 12h2.5M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8" />
    </>
  ),
  luna: <path d="M20 14.5A8 8 0 019.5 4a8 8 0 1010.5 10.5z" />,
  buscar: (
    <>
      <circle cx="11" cy="11" r="6.5" />
      <path d="M16 16l4.5 4.5" />
    </>
  ),
  calendario: (
    <>
      <rect x="3.5" y="5" width="17" height="15" rx="2" />
      <path d="M3.5 10h17M8 3v4M16 3v4" />
    </>
  ),
  tv: (
    <>
      <rect x="3" y="6" width="18" height="12" rx="2" />
      <path d="M8 21h8M12 18v3" />
    </>
  ),
  estudio: <path d="M4 20V9l8-5 8 5v11M9 20v-6h6v6" />,
  reloj: (
    <>
      <circle cx="12" cy="12" r="8.5" />
      <path d="M12 7.5V12l3 2" />
    </>
  ),
  alerta: (
    <>
      <path d="M12 4l9 16H3L12 4z" />
      <path d="M12 10v4M12 17v.5" />
    </>
  ),
  usuario: (
    <>
      <circle cx="12" cy="8" r="3.5" />
      <path d="M5 20c.8-3.5 3.5-5.5 7-5.5s6.2 2 7 5.5" />
    </>
  ),
  filtro: <path d="M4 5h16l-6 7.5V19l-4-2v-4.5L4 5z" />,
  hogar: <path d="M4 11l8-7 8 7M6 10v10h12V10" />,
};

function Icono({ nombre, tamano = 20, relleno = false, className = "", titulo }) {
  const ruta = RUTAS[nombre];
  if (!ruta) return null;
  return (
    <svg
      className={`icono ${className}`}
      width={tamano}
      height={tamano}
      viewBox="0 0 24 24"
      fill={relleno ? "currentColor" : "none"}
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
      role={titulo ? "img" : undefined}
      aria-label={titulo}
      aria-hidden={titulo ? undefined : true}
      focusable="false"
    >
      {ruta}
    </svg>
  );
}

export default Icono;
