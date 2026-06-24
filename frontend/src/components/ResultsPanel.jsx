import QueryDisplay from "./QueryDisplay";

function DBPanel({ label, color, data, loading }) {
  if (loading) {
    return (
      <div className="card" style={{ flex: 1, borderColor: color + "44" }}>
        <h3 style={{ color }}>{label}</h3>
        <div style={{ display: "flex", justifyContent: "center", padding: "40px 0" }}>
          <span className="spinner" />
        </div>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="card" style={{ flex: 1 }}>
        <h3 style={{ color }}>{label}</h3>
        <div className="empty-state">Ejecutá una consulta para ver resultados</div>
      </div>
    );
  }

  const cols = data.resultados.length > 0 ? Object.keys(data.resultados[0]) : [];

  return (
    <div className="card" style={{ flex: 1, borderColor: color + "44" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: 16 }}>
        <h3 style={{ color }}>{label}</h3>
        <span className={`time-display ${label === "Neo4j" ? "time-neo4j" : "time-mysql"}`}>
          {data.tiempo_ms.toFixed(2)} ms
        </span>
      </div>

      {data.error ? (
        <div style={{ background: "#450a0a", color: "#fca5a5", padding: "10px 14px", borderRadius: 6, fontSize: 13 }}>
          Error: {data.error}
        </div>
      ) : data.resultados.length === 0 ? (
        <div className="empty-state">Sin resultados</div>
      ) : (
        <div style={{ overflowX: "auto" }}>
          <table>
            <thead>
              <tr>{cols.map(c => <th key={c}>{c}</th>)}</tr>
            </thead>
            <tbody>
              {data.resultados.map((row, i) => (
                <tr key={i}>
                  {cols.map(c => <td key={c}>{String(row[c] ?? "")}</td>)}
                </tr>
              ))}
            </tbody>
          </table>
          <div style={{ marginTop: 8, fontSize: 12, color: "#475569" }}>
            {data.resultados.length} fila{data.resultados.length !== 1 ? "s" : ""}
          </div>
        </div>
      )}

      <QueryDisplay query={data.query} label={label} color={color} />
    </div>
  );
}

export default function ResultsPanel({ result, loading }) {
  return (
    <div>
      {result && (
        <div style={{ display: "flex", justifyContent: "center", marginBottom: 12 }}>
          <span className={`badge ${result.consistentes ? "badge-green" : "badge-red"}`}>
            {result.consistentes ? "✓ Resultados consistentes" : "⚠ Resultados inconsistentes"}
          </span>
          <span style={{ marginLeft: 16, color: "#94a3b8", fontSize: 13, alignSelf: "center" }}>
            {result.consulta_nombre}
          </span>
        </div>
      )}

      <div style={{ display: "flex", gap: 16, flexWrap: "wrap" }}>
        <DBPanel label="Neo4j"  color="#60a5fa" data={result?.neo4j}  loading={loading} />
        <DBPanel label="MySQL"  color="#f97316" data={result?.mysql}  loading={loading} />
      </div>

      {result && !loading && (
        <div style={{ marginTop: 12, textAlign: "center" }}>
          {result.mysql.tiempo_ms > 0 && result.neo4j.tiempo_ms > 0 && (
            <span style={{ fontSize: 14, color: "#94a3b8" }}>
              Neo4j fue{" "}
              <strong style={{ color: "#4ade80" }}>
                {(result.mysql.tiempo_ms / result.neo4j.tiempo_ms).toFixed(1)}×
              </strong>{" "}
              más rápido que MySQL en esta consulta
            </span>
          )}
        </div>
      )}
    </div>
  );
}
