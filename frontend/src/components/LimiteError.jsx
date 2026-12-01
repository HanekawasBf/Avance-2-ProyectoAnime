import { Component } from "react";

// Si algo falla al dibujar la aplicación, muestra el error en pantalla
// en lugar de dejar la página en blanco.
class LimiteError extends Component {
  state = { error: null };

  static getDerivedStateFromError(error) {
    return { error };
  }

  componentDidCatch(error, info) {
    console.error("Error de la aplicación:", error, info?.componentStack);
  }

  render() {
    if (!this.state.error) return this.props.children;
    return (
      <div className="estado-error" role="alert" style={{ padding: 32 }}>
        <h2 style={{ fontSize: 28 }}>Algo salió mal</h2>
        <p>{String(this.state.error?.message || this.state.error)}</p>
        <pre style={{ maxWidth: "90vw", overflow: "auto", textAlign: "left", fontSize: 12 }}>
          {String(this.state.error?.stack || "").slice(0, 1200)}
        </pre>
        <button type="button" className="boton" onClick={() => location.reload()}>Recargar</button>
      </div>
    );
  }
}

export default LimiteError;
