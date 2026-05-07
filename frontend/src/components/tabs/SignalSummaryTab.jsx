import React, { useMemo } from "react";

export const SignalSummaryTab = ({ posts }) => {
  const drugSummary = useMemo(() => {
    const map = {};
    posts.forEach((p) => {
      if (!map[p.drug]) map[p.drug] = { drug: p.drug, total: 0, known: 0, novel: 0, low: 0, sum: 0 };
      const r = map[p.drug];
      r.total += 1;
      r.sum += p.safety_score;
      if (p.label === "Known Signal") r.known += 1;
      else if (p.label === "Novel Signal") r.novel += 1;
      else r.low += 1;
    });
    return Object.values(map).map((r) => ({ ...r, avg: r.sum / r.total }));
  }, [posts]);

  const sourceBreakdown = useMemo(() => {
    const map = {};
    posts.forEach((p) => {
      if (!map[p.source]) map[p.source] = { source: p.source, total: 0, known: 0, novel: 0, low: 0 };
      const r = map[p.source];
      r.total += 1;
      if (p.label === "Known Signal") r.known += 1;
      else if (p.label === "Novel Signal") r.novel += 1;
      else r.low += 1;
    });
    return Object.values(map);
  }, [posts]);

  const stats = useMemo(() => {
    const total = posts.length;
    const avg = total ? posts.reduce((a, p) => a + p.safety_score, 0) / total : 0;
    const cdsco = posts.filter((p) => p.cdsco_matched).length;
    const sevSevere = posts.filter((p) => p.severity === "severe").length;
    return { total, avg, cdsco, sevSevere };
  }, [posts]);

  const cards = [
    { label: "Posts processed", value: stats.total, color: "#4B9FFF", emoji: "📦" },
    { label: "Avg safety score", value: (stats.avg * 100).toFixed(0), color: "#FFA500", emoji: "📊" },
    { label: "CDSCO matches", value: stats.cdsco, color: "#FF4B4B", emoji: "🏛️" },
    { label: "Severe cases", value: stats.sevSevere, color: "#FF4B4B", emoji: "⚠️" },
  ];

  return (
    <div className="space-y-6 fade-up" data-testid="signal-summary-tab">
      {/* Stat cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {cards.map((c) => (
          <div key={c.label} className="bg-[#1e2130] border border-[#2E3445] rounded-lg p-5">
            <div className="flex items-center justify-between mb-2">
              <span className="text-[10px] uppercase tracking-[0.2em] text-[#64748B]">{c.label}</span>
              <span className="text-xl">{c.emoji}</span>
            </div>
            <div className="font-mono text-3xl font-semibold" style={{ color: c.color }}>{c.value}</div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Drug summary */}
        <div className="lg:col-span-2 bg-[#1e2130] border border-[#2E3445] rounded-lg overflow-hidden">
          <div className="px-5 py-4 border-b border-[#2E3445]">
            <h3 className="font-heading text-base font-medium text-[#F8FAFC]">By Drug</h3>
          </div>
          <table className="w-full text-sm">
            <thead className="bg-[#0f1117] text-[#64748B] text-[10px] uppercase tracking-wider">
              <tr>
                <th className="text-left px-5 py-3">Drug</th>
                <th className="text-right px-5 py-3">Total</th>
                <th className="text-right px-5 py-3">🔴 Known</th>
                <th className="text-right px-5 py-3">🟠 Novel</th>
                <th className="text-right px-5 py-3">🟢 Low</th>
                <th className="text-right px-5 py-3">Avg Score</th>
              </tr>
            </thead>
            <tbody>
              {drugSummary.map((r) => (
                <tr key={r.drug} className="border-t border-[#2E3445]" data-testid={`drug-row-${r.drug}`}>
                  <td className="px-5 py-3 text-[#F8FAFC]">{r.drug}</td>
                  <td className="px-5 py-3 text-right text-[#94A3B8] font-mono">{r.total}</td>
                  <td className="px-5 py-3 text-right text-[#FF4B4B] font-mono">{r.known}</td>
                  <td className="px-5 py-3 text-right text-[#FFA500] font-mono">{r.novel}</td>
                  <td className="px-5 py-3 text-right text-[#21C55D] font-mono">{r.low}</td>
                  <td className="px-5 py-3 text-right text-[#F8FAFC] font-mono font-semibold">
                    {(r.avg * 100).toFixed(0)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Source breakdown */}
        <div className="bg-[#1e2130] border border-[#2E3445] rounded-lg overflow-hidden">
          <div className="px-5 py-4 border-b border-[#2E3445]">
            <h3 className="font-heading text-base font-medium text-[#F8FAFC]">By Source</h3>
          </div>
          <table className="w-full text-sm">
            <thead className="bg-[#0f1117] text-[#64748B] text-[10px] uppercase tracking-wider">
              <tr>
                <th className="text-left px-5 py-3">Source</th>
                <th className="text-right px-5 py-3">Total</th>
                <th className="text-right px-5 py-3">🔴</th>
                <th className="text-right px-5 py-3">🟠</th>
                <th className="text-right px-5 py-3">🟢</th>
              </tr>
            </thead>
            <tbody>
              {sourceBreakdown.map((r) => (
                <tr key={r.source} className="border-t border-[#2E3445]" data-testid={`source-row-${r.source}`}>
                  <td className="px-5 py-3 text-[#F8FAFC]">{r.source}</td>
                  <td className="px-5 py-3 text-right text-[#94A3B8] font-mono">{r.total}</td>
                  <td className="px-5 py-3 text-right text-[#FF4B4B] font-mono">{r.known}</td>
                  <td className="px-5 py-3 text-right text-[#FFA500] font-mono">{r.novel}</td>
                  <td className="px-5 py-3 text-right text-[#21C55D] font-mono">{r.low}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
