import { useState, useEffect } from "react";
import { api } from "../services/api";

const PARAM_LABEL = {
  inversor_id: "Inversor",
  wallet_id:   "Wallet",
};

export default function QuerySelector({ onResult, onLoading }) {
  const [consultasInfo, setConsultasInfo] = useState({});
  const [inversores, setInversores]       = useState([]);
  const [wallets, setWallets]             = useState([]);
  const [tipoConsulta, setTipoConsulta]   = useState("1");
  const [params, setParams]               = useState({});
  const [loading, setLoading]             = useState(false);
  const [error, setError]                 = useState(null);

  useEffect(() => {
    Promise.all([
      api.consultasInfo(),
      api.inversores(),
      api.wallets(),
    ]).then(([info, inv, wal]) => {
      setConsultasInfo(info);
      setInversores(inv.inversores || []);
      setWallets(wal.wallets || []);
    }).catch(e => setError("No se pudo conectar al backend: " + e.message));
  }, []);

  const currentQuery = consultasInfo[tipoConsulta];
  const requiredParams = currentQuery?.params || [];

  function handleParamChange(name, value) {
    setParams(prev => ({ ...prev, [name]: value }));
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    onLoading(true);
    try {
      const result = await api.ejecutarConsulta(parseInt(tipoConsulta), params);
      onResult(result);
    } catch (e) {
      setError(e.message);
      onResult(null);
    } finally {
      setLoading(false);
      onLoading(false);
    }
  }

  function renderParamSelect(paramName) {
    const label = PARAM_LABEL[paramName] || paramName;
    if (paramName === "inversor_id") {
      return (
        <div key={paramName} style={{ display: "flex", flexDirection: "column", gap: 4 }}>
          <label style={{ fontSize: 12, color: "#94a3b8" }}>{label}</label>
          <select
            value={params[paramName] || ""}
            onChange={e => handleParamChange(paramName, e.target.value)}
            required
          >
            <option value="">— Seleccionar inversor —</option>
            {inversores.map(inv => (
              <option key={inv.id} value={inv.id}>
                {inv.nombre} [{inv.id}] — KYC: {inv.estado_kyc}
              </option>
            ))}
          </select>
        </div>
      );
    }
    if (paramName === "wallet_id") {
      return (
        <div key={paramName} style={{ display: "flex", flexDirection: "column", gap: 4 }}>
          <label style={{ fontSize: 12, color: "#94a3b8" }}>{label}</label>
          <select
            value={params[paramName] || ""}
            onChange={e => handleParamChange(paramName, e.target.value)}
            required
          >
            <option value="">— Seleccionar wallet —</option>
            {wallets.map(w => (
              <option key={w.id} value={w.id}>
                {w.id} — {w.red} — {w.estado}
              </option>
            ))}
          </select>
        </div>
      );
    }
    return null;
  }

  return (
    <div className="card">
      <h2 style={{ marginBottom: 16, color: "#f1f5f9" }}>Selección de consulta</h2>
      {error && (
        <div style={{ background: "#450a0a", color: "#fca5a5", padding: "10px 14px", borderRadius: 6, marginBottom: 12, fontSize: 13 }}>
          {error}
        </div>
      )}
      <form onSubmit={handleSubmit} style={{ display: "flex", flexWrap: "wrap", gap: 16, alignItems: "flex-end" }}>
        <div style={{ flex: "2 1 280px", display: "flex", flexDirection: "column", gap: 4 }}>
          <label style={{ fontSize: 12, color: "#94a3b8" }}>Tipo de consulta</label>
          <select value={tipoConsulta} onChange={e => { setTipoConsulta(e.target.value); setParams({}); }}>
            {Object.entries(consultasInfo).map(([k, v]) => (
              <option key={k} value={k}>{k}. {v.name}</option>
            ))}
          </select>
          {currentQuery && (
            <span style={{ fontSize: 11, color: "#64748b", marginTop: 2 }}>{currentQuery.description}</span>
          )}
        </div>

        {requiredParams.map(renderParamSelect)}

        <button
          type="submit"
          disabled={loading || requiredParams.some(p => !params[p])}
          style={{ background: "#2563eb", color: "white", height: 38, minWidth: 140 }}
        >
          {loading ? <><span className="spinner" style={{ marginRight: 8 }} />Ejecutando...</> : "Ejecutar consulta"}
        </button>
      </form>

      {/* Quick-access: sanctioned investors hint */}
      <div style={{ marginTop: 12, fontSize: 11, color: "#475569" }}>
        Tip — Q3/Q7 CASO: CASO_A_INV_FACHADA, CASO_B_INV_CUNADO | Q3/Q5/Q7 large: LF0010 | Q4 large: LW_F0010
        &nbsp;|&nbsp; Q6/Q8 auditoría global: sin parámetro — escanea todo el grafo (Neo4j gana aquí)
      </div>
    </div>
  );
}
