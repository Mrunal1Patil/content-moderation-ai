import { useEffect, useState } from "react";

function badge(label = "SAFE") {
  const map = {
    HATE: { bg: "#2a0000", border: "#ff4d4f", text: "#ff7875" },
    RISK: { bg: "#2a1b00", border: "#faad14", text: "#ffd666" },
    SAFE: { bg: "#002a28", border: "#36cfc9", text: "#87e8de" },
  };
  const s = map[label] || map.SAFE;
  return {
    background: s.bg,
    border: `1px solid ${s.border}`,
    color: s.text,
    borderRadius: "12px",
    padding: "2px 8px",
    fontSize: "12px",
    fontWeight: 700,
  };
}

export default function App() {
  const [rows, setRows] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState("ALL");

  async function load() {
    try {
      const res = await fetch("http://127.0.0.1:8000/feed?limit=50");
      const data = await res.json();
      setRows(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
    const t = setInterval(load, 5000);
    return () => clearInterval(t);
  }, []);

  const filtered = rows.filter((r) =>
    filter === "ALL" ? true : r.hate_label === filter
  );

  const btnStyle = (active) => ({
    marginRight: 8,
    padding: "6px 14px",
    borderRadius: 10,
    border: active ? "2px solid #1890ff" : "1px solid #555",
    background: active ? "#1890ff" : "#333",
    color: active ? "#fff" : "#eee",
    fontWeight: 700,
    cursor: "pointer",
  });

  return (
    <div
      style={{
        minHeight: "100vh",
        background: "#1a1a1a",
        color: "#eaeaea",
        maxWidth: 900,
        margin: "24px auto",
        padding: "0 16px",
        fontFamily: "Inter, system-ui, Arial",
      }}
    >
      <h1 style={{ marginBottom: 6, letterSpacing: 0.2 }}>Content Safety Feed</h1>
      <p style={{ color: "#9aa0a6", marginBottom: 16 }}>
        Latest posts with toxicity labels (auto-refreshing).
      </p>

      {/* Filters */}
      <div style={{ marginBottom: 16 }}>
        {["ALL", "SAFE", "RISK", "HATE"].map((f) => (
          <button key={f} onClick={() => setFilter(f)} style={btnStyle(filter === f)}>
            {f}
          </button>
        ))}
      </div>

      {loading && <div>Loading…</div>}

      {filtered.map((r) => (
        <div
          key={r.id}
          style={{
            border: "1px solid #2b2b2b",
            background: "#242526",
            borderRadius: 14,
            padding: 14,
            marginBottom: 12,
            boxShadow: "0 2px 8px rgba(0,0,0,0.25)",
          }}
        >
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              gap: 12,
              alignItems: "center",
            }}
          >
            <div style={{ fontSize: 16, fontWeight: 700, lineHeight: 1.35 }}>
              {r.url ? (
                <a
                  href={r.url}
                  target="_blank"
                  rel="noreferrer"
                  style={{ textDecoration: "none", color: "#c3e7ff" }}
                >
                  {r.text}
                </a>
              ) : (
                r.text
              )}
            </div>
            <span style={badge(r.hate_label)}>{r.hate_label || "—"}</span>
          </div>
          <div style={{ marginTop: 6, color: "#b0b3b8", fontSize: 13 }}>
            <b>Source:</b> {r.source} &nbsp;|&nbsp; <b>Score:</b>{" "}
            {typeof r.hate_score === "number" ? r.hate_score.toFixed(4) : "—"}
          </div>
        </div>
      ))}

      {!loading && filtered.length === 0 && (
        <div style={{ color: "#9aa0a6", marginTop: 24 }}>No posts match this filter.</div>
      )}
    </div>
  );
}