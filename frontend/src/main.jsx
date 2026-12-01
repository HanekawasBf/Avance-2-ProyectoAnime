import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import "./index.css";
import App from "./App.jsx";
import LimiteError from "./components/LimiteError.jsx";
import { FavoritosProvider } from "./context/FavoritosContext.jsx";
import { AuthProvider } from "./context/AuthContext.jsx";

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <BrowserRouter>
      <AuthProvider>
        <FavoritosProvider>
          <LimiteError>
            <App />
          </LimiteError>
        </FavoritosProvider>
      </AuthProvider>
    </BrowserRouter>
  </StrictMode>
);
