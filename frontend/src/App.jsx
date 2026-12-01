import { useEffect } from "react";
import { Routes, Route, useLocation } from "react-router-dom";
import Inicio from "./pages/Inicio";
import AnimeDetalle from "./pages/AnimeDetalle";
import Favoritos from "./pages/Favoritos";
import NoEncontrado from "./pages/NoEncontrado";
import Login from "./pages/Login";

function SubirAlCambiar() {
  const { pathname } = useLocation();
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [pathname]);
  return null;
}

function App() {
  return (
    <>
      <SubirAlCambiar />
      <Routes>
        <Route path="/" element={<Inicio />} />
        <Route path="/anime/:id" element={<AnimeDetalle />} />
        <Route path="/favoritos" element={<Favoritos />} />
        <Route path="*" element={<NoEncontrado />} />
        <Route path="/favoritos" element={<Favoritos />} />
        <Route path="/login" element={<Login />} />
      </Routes>
    </>
  );
}

export default App;
