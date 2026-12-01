import { Link } from "react-router-dom";
import { useTitulo } from "../hooks/useTitulo";
import Layout from "../components/Layout";

function NoEncontrado() {
  useTitulo("Página no encontrada");
  return (
    <Layout>
      <div className="estado-error">
        <h2>404</h2>
        <p>La página que buscas no existe.</p>
        <Link to="/" className="boton principal">Ir al inicio</Link>
      </div>
    </Layout>
  );
}

export default NoEncontrado;
