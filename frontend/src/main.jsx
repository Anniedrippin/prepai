import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App.jsx";

const style = document.createElement("style");
style.textContent = `
  * { box-sizing: border-box; }
  body { margin: 0; padding: 0; background: #0a0a0f; }
  @keyframes spin { to { transform: rotate(360deg); } }
  input::placeholder, textarea::placeholder { color: rgba(255,255,255,0.25); }
  input:focus, textarea:focus { border-color: rgba(167,139,250,0.5) !important; }
  button:hover { filter: brightness(1.1); }
  ::-webkit-scrollbar { width: 6px; }
  ::-webkit-scrollbar-track { background: rgba(255,255,255,0.02); }
  ::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.1); border-radius: 3px; }
`;
document.head.appendChild(style);

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <App />
  </StrictMode>
);