const BASE = import.meta.env.VITE_BACKEND_URL || "";

async function get(path) {
  const res = await fetch(`${BASE}${path}`);
  if (!res.ok) throw new Error(`HTTP ${res.status} — ${path}`);
  return res.json();
}

async function post(path, body) {
  const res = await fetch(`${BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `HTTP ${res.status}`);
  }
  return res.json();
}

export const api = {
  health:          () => get("/api/health"),
  inversores:      () => get("/api/inversores"),
  wallets:         () => get("/api/wallets"),
  entidades:       () => get("/api/entidades"),
  consultasInfo:   () => get("/api/consultas/info"),
  historial:       () => get("/api/historial"),
  ejecutarConsulta: (tipo_consulta, params) =>
    post("/api/consulta", { tipo_consulta, params }),
};
