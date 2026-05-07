export const labelColor = (label) => {
  if (label === "Known Signal") return { bg: "#FF4B4B", text: "#fff", border: "#FF4B4B", emoji: "🔴" };
  if (label === "Novel Signal") return { bg: "#FFA500", text: "#0f1117", border: "#FFA500", emoji: "🟠" };
  return { bg: "#21C55D", text: "#0f1117", border: "#21C55D", emoji: "🟢" };
};

export const sourceEmoji = (source) => {
  const map = { Reddit: "👽", Quora: "❓", "1mg": "💊", Twitter: "🐦" };
  return map[source] || "🌐";
};

export const exportCSV = (posts) => {
  const headers = ["id", "source", "drug", "brand", "original", "translated", "symptoms", "severity", "safety_score", "label", "cdsco_matched"];
  const rows = posts.map((p) =>
    headers
      .map((h) => {
        const v = p[h];
        const s = Array.isArray(v) ? v.join("; ") : v == null ? "" : String(v);
        return `"${s.replace(/"/g, '""')}"`;
      })
      .join(",")
  );
  const csv = [headers.join(","), ...rows].join("\n");
  const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `agentic-sentinel-${Date.now()}.csv`;
  a.click();
  URL.revokeObjectURL(url);
};
