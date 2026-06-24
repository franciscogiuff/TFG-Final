import { useEffect, useState } from "react";
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer,
} from "recharts";
import { api } from "../services/api";

function ResultsModal({ entry, onClose }) {
  if (!entry) return null;

  const renderTable = (rows) => {
    if (!rows || rows.length === 0) {
      return <div style={{ color: "#64748b", fontSize: 13, padding: "12px 0" }}>Sin resultados</div>;
    }
    const cols = Object.keys(rows[0]);
    return (
      <div style={{ overflowX: "auto", overflowY: "auto", maxHeight: 260 }}>
        <table style={{ minWidth: "100%" }}>
          <thead>
            <tr>
              {cols.map(c => <th key={c}>{c}</th>)}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, i) => (
              <tr key={i}>
                {cols.map(c => (
                  <td key={c} style={{ fontSize: 12, maxWidth: 220, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                    {row[c] === null || row[c] === undefined ? <span style={{ color: "#475569" }}>null</span> : String(row[c])}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  };

  return (
    <div
      onClick={onClose}
      style={{
        position: "fixed", inset: 0, background: "rgba(0,0,0,0.65)",
        display: "flex", alignItems: "center", justifyContent: "center",
        zIndex: 1000,
      }}
    >
      <div
        onClick={e => e.stopPropagation()}
        style={{
          background: "#1e2533", border: "1px solid #334155", borderRadius: 10,
          padding: 24, width: "min(860px, 95vw)", maxHeight: "85vh",
          overflowY: "auto", boxShadow: "0 20px 60px rgba(0,0,0,0.5)",
        }}
      >
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: 16 }}>
          <div>
            <div style={{ fontWeight: 700, color: "#f1f5f9", fontSize: 15 }}>
              #{entry.id} — {entry.tipo_consulta}. {entry.consulta_nombre}
            </div>
            <div style={{ fontSize: 12, color: "#475569", marginTop: 4 }}>
              {entry.timestamp} · params: {JSON.stringify(entry.params)}
            </div>
          </div>
          <button
            onClick={onClose}
            style={{
              background: "none", border: "1px solid #334155", color: "#94a3b8",
              borderRadius: 6, padding: "4px 10px", cursor: "pointer", fontSize: 14,
            }}
          >
            ✕
          </button>
        </div>

        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
          <div>
            <div style={{ fontSize: 12, fontWeight: 600, color: "#60a5fa", marginBottom: 8 }}>
              Neo4j · {entry.neo4j_ms} ms · {(entry.neo4j_resultados || []).length} filas
            </div>
            {renderTable(entry.neo4j_resultados)}
          </div>
          <div>
            <div style={{ fontSize: 12, fontWeight: 600, color: "#f97316", marginBottom: 8 }}>
              MySQL · {entry.mysql_ms} ms · {(entry.mysql_resultados || []).length} filas
            </div>
            {renderTable(entry.mysql_resultados)}
          </div>
        </div>
      </div>
    </div>
  );
}

export default function MetricsPanel({ refreshTrigger }) {
  const [historial, setHistorial] = useState([]);
  const [selectedEntry, setSelectedEntry] = useState(null);

  useEffect(() => {
    api.historial().then(r => setHistorial(r.historial || []));
  }, [refreshTrigger]);

  if (historial.length === 0) {
    return (
      <div className="card">
        <h2 style={{ marginBottom: 8, color: "#f1f5f9" }}>Métricas de performance</h2>
        <div className="empty-state">Ejecutá al menos una consulta para ver métricas</div>
      </div>
    );
  }

  const chartData = historial
    .slice(0, 20)
    .reverse()
    .map(h => ({
      name: `#${h.id} Q${h.tipo_consulta}`,
      Neo4j: parseFloat(h.neo4j_ms.toFixed(2)),
      MySQL: parseFloat(h.mysql_ms.toFixed(2)),
    }));

  const validPairs = historial.filter(h => h.neo4j_ms > 0 && h.mysql_ms > 0);
  const avgSpeedup = validPairs.length > 0
    ? (validPairs.reduce((acc, h) => acc + h.mysql_ms / h.neo4j_ms, 0) / validPairs.length).toFixed(1)
    : null;

  const byQuery = {};
  historial.forEach(h => {
    if (!byQuery[h.tipo_consulta]) byQuery[h.tipo_consulta] = { neo4j: [], mysql: [], name: h.consulta_nombre };
    byQuery[h.tipo_consulta].neo4j.push(h.neo4j_ms);
    byQuery[h.tipo_consulta].mysql.push(h.mysql_ms);
  });

  const avg = arr => arr.length ? (arr.reduce((a, b) => a + b, 0) / arr.length).toFixed(2) : "-";

  return (
    <>
      <ResultsModal entry={selectedEntry} onClose={() => setSelectedEntry(null)} />

      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 20 }}>
          <h2 style={{ color: "#f1f5f9" }}>Métricas de performance</h2>
          {avgSpeedup && (
            <div style={{ textAlign: "right" }}>
              <div style={{ fontSize: 12, color: "#64748b" }}>Speedup promedio</div>
              <div style={{ fontSize: 24, fontWeight: 700, color: "#4ade80" }}>
                {avgSpeedup}× más rápido
              </div>
              <div style={{ fontSize: 11, color: "#64748b" }}>Neo4j vs MySQL</div>
            </div>
          )}
        </div>

        <ResponsiveContainer width="100%" height={220}>
          <BarChart data={chartData} margin={{ top: 4, right: 8, left: 0, bottom: 4 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e2533" />
            <XAxis dataKey="name" tick={{ fill: "#64748b", fontSize: 11 }} />
            <YAxis tick={{ fill: "#64748b", fontSize: 11 }} unit=" ms" />
            <Tooltip
              contentStyle={{ background: "#1e2533", border: "1px solid #334155", borderRadius: 6 }}
              labelStyle={{ color: "#94a3b8" }}
              formatter={(val, name) => [`${val} ms`, name]}
            />
            <Legend wrapperStyle={{ fontSize: 12 }} />
            <Bar dataKey="Neo4j" fill="#3b82f6" radius={[3, 3, 0, 0]} />
            <Bar dataKey="MySQL" fill="#f97316" radius={[3, 3, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>

        <div style={{ marginTop: 20 }}>
          <h3 style={{ color: "#94a3b8", fontSize: 13, marginBottom: 10 }}>Promedios por tipo de consulta</h3>
          <table>
            <thead>
              <tr>
                <th>Consulta</th>
                <th style={{ color: "#60a5fa" }}>Neo4j avg (ms)</th>
                <th style={{ color: "#f97316" }}>MySQL avg (ms)</th>
                <th>Speedup</th>
                <th>Ejecuciones</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(byQuery).map(([k, v]) => {
                const nAvg = parseFloat(avg(v.neo4j));
                const mAvg = parseFloat(avg(v.mysql));
                const speedup = nAvg > 0 ? (mAvg / nAvg).toFixed(1) : "-";
                return (
                  <tr key={k}>
                    <td>{k}. {v.name}</td>
                    <td style={{ color: "#60a5fa" }}>{avg(v.neo4j)}</td>
                    <td style={{ color: "#f97316" }}>{avg(v.mysql)}</td>
                    <td>
                      <span className="badge badge-green">{speedup}×</span>
                    </td>
                    <td>{v.neo4j.length}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        <div style={{ marginTop: 16 }}>
          <h3 style={{ color: "#94a3b8", fontSize: 13, marginBottom: 10 }}>Historial reciente</h3>
          <div style={{ overflowX: "auto" }}>
            <table>
              <thead>
                <tr>
                  <th>#</th>
                  <th>Consulta</th>
                  <th>Params</th>
                  <th style={{ color: "#60a5fa" }}>Neo4j (ms)</th>
                  <th style={{ color: "#f97316" }}>MySQL (ms)</th>
                  <th>Consistente</th>
                  <th>Timestamp</th>
                  <th>Resultados</th>
                </tr>
              </thead>
              <tbody>
                {historial.slice(0, 15).map(h => (
                  <tr key={h.id}>
                    <td>{h.id}</td>
                    <td>{h.tipo_consulta}. {h.consulta_nombre}</td>
                    <td style={{ fontSize: 11 }}>{JSON.stringify(h.params)}</td>
                    <td style={{ color: "#60a5fa" }}>{h.neo4j_ms}</td>
                    <td style={{ color: "#f97316" }}>{h.mysql_ms}</td>
                    <td>
                      <span className={`badge ${h.consistentes ? "badge-green" : "badge-red"}`}>
                        {h.consistentes ? "✓" : "✗"}
                      </span>
                    </td>
                    <td style={{ fontSize: 11, color: "#475569" }}>{h.timestamp}</td>
                    <td style={{ textAlign: "center" }}>
                      <button
                        onClick={() => setSelectedEntry(h)}
                        title="Ver registros"
                        style={{
                          background: "none", border: "1px solid #334155",
                          borderRadius: 6, cursor: "pointer", padding: "3px 8px",
                          color: "#94a3b8", fontSize: 15, lineHeight: 1,
                          transition: "border-color 0.15s, color 0.15s",
                        }}
                        onMouseEnter={e => { e.currentTarget.style.borderColor = "#60a5fa"; e.currentTarget.style.color = "#60a5fa"; }}
                        onMouseLeave={e => { e.currentTarget.style.borderColor = "#334155"; e.currentTarget.style.color = "#94a3b8"; }}
                      >
                        👁
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </>
  );
}
