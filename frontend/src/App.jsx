import { useState, useEffect } from "react";
import QuerySelector from "./components/QuerySelector";
import ResultsPanel  from "./components/ResultsPanel";
import MetricsPanel  from "./components/MetricsPanel";
import { api }       from "./services/api";

export default function App() {
  const [result, setResult]           = useState(null);
  const [loading, setLoading]         = useState(false);
  const [refreshMetrics, setRefresh]  = useState(0);
  const [health, setHealth]           = useState(null);

  useEffect(() => {
    api.health().then(setHealth).catch(() => setHealth({ neo4j: false, mysql: false }));
  }, []);

  function handleResult(r) {
    setResult(r);
    if (r) setRefresh(n => n + 1);
  }

  return (
    <div style={{ maxWidth: 1400, margin: "0 auto", padding: "24px 16px", display: "flex", flexDirection: "column", gap: 20 }}>

      {/* Header */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div>
          <h1 style={{ fontSize: 22, color: "#f8fafc" }}>
            Compliance POC — <span style={{ color: "#60a5fa" }}>Neo4j</span> vs <span style={{ color: "#f97316" }}>MySQL</span>
          </h1>
          <p style={{ fontSize: 13, color: "#64748b", marginTop: 4 }}>
            Benchmark de consultas de compliance en tokenización de activos reales (RWA)
          </p>
        </div>
        {health && (
          <div style={{ display: "flex", gap: 10 }}>
            <span className={`badge ${health.neo4j === true ? "badge-green" : "badge-red"}`}>
              Neo4j {health.neo4j === true ? "●" : "✗"}
            </span>
            <span className={`badge ${health.mysql === true ? "badge-green" : "badge-red"}`}>
              MySQL {health.mysql === true ? "●" : "✗"}
            </span>
          </div>
        )}
      </div>

      {/* Query selector */}
      <QuerySelector onResult={handleResult} onLoading={setLoading} />

      {/* Results */}
      <ResultsPanel result={result} loading={loading} />

      {/* Metrics */}
      <MetricsPanel refreshTrigger={refreshMetrics} />

    </div>
  );
}
