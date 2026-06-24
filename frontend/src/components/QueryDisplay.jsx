import { useState } from "react";

export default function QueryDisplay({ query, label, color }) {
  const [open, setOpen] = useState(false);
  return (
    <div style={{ marginTop: 8 }}>
      <button
        type="button"
        onClick={() => setOpen(o => !o)}
        style={{ background: "transparent", color, padding: "4px 0", fontSize: 12 }}
      >
        {open ? "▼" : "▶"} Ver query {label}
      </button>
      {open && <pre style={{ marginTop: 6 }}>{query}</pre>}
    </div>
  );
}
