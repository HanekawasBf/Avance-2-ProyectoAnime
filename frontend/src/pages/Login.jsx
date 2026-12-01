import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api";
import { useAuth } from "../context/AuthContext";
import { useTitulo } from "../hooks/useTitulo";
import Layout from "../components/Layout";

function Login() {
  const [modo, setModo] = useState("login"); // "login" o "registro"
  useTitulo(modo === "login" ? "Iniciar sesión" : "Crear cuenta");

  const { iniciarSesion } = useAuth();
  const navigate = useNavigate();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [mensaje, setMensaje] = useState("");
  const [enviando, setEnviando] = useState(false);

  async function enviar(e) {
    e.preventDefault();
    setMensaje("");
    setEnviando(true);
    try {
      const datos = { username, password };
      const sesion = modo === "login" ? await api.login(datos) : await api.registro(datos);
      iniciarSesion(sesion);
      navigate("/");
    } catch (error) {
      setMensaje(error.datos?.detail ?? "No se pudo conectar con el servidor.");
      setEnviando(false);
    }
  }

  return (
    <Layout>
      <h2>{modo === "login" ? "Iniciar sesión" : "Crear cuenta"}</h2>
      <form className="resena-form" onSubmit={enviar}>
        <input
          type="text"
          placeholder="Usuario"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          autoComplete="username"
          required
        />
        <input
          type="password"
          placeholder="Contraseña"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          autoComplete={modo === "login" ? "current-password" : "new-password"}
          required
        />
        {mensaje && <p className="resena-error" role="alert">{mensaje}</p>}
        <button type="submit" className="boton principal" disabled={enviando}>
          {enviando ? "Enviando..." : modo === "login" ? "Entrar" : "Registrarme"}
        </button>
      </form>

      <p className="vacio">
        {modo === "login" ? "¿No tienes cuenta? " : "¿Ya tienes cuenta? "}
        <button
          type="button"
          className="enlace"
          style={{ background: "none", border: "none", cursor: "pointer", font: "inherit" }}
          onClick={() => {
            setModo(modo === "login" ? "registro" : "login");
            setMensaje("");
          }}
        >
          {modo === "login" ? "Crear una" : "Iniciar sesión"}
        </button>
      </p>
    </Layout>
  );
}

export default Login;