import React, { useMemo, useState } from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, LineChart, Line, Legend } from "recharts";
import { labelColor } from "../../lib/sentinel";
import { ArrowUpDown } from "lucide-react";

export const TrendsTab = ({ posts }) => {
  const [sortDesc, setSortDesc] = useState(true);

  const drugMentions = useMemo(() => {
    const map = {};
    posts.forEach((p) => { map[p.drug] = (map[p.drug] || 0) + 1; });
    return Object.entries(map).map(([drug, count]) => ({ drug, count }));
  }, [posts]);

  const sourceScores = useMemo(() => {
    // Build by source: average score, plus per-post for line chart
    const sources = Array.from(new Set(posts.map((p) => p.source)));
    return posts.map((p, i) => ({
      idx: i + 1,
      ...sources.reduce((acc, s) => ({ ...acc, [s]: p.source === s ? p.safety_score : null }), {}),
    }));
  }, [posts]);

  const sourceList = useMemo(() => Array.from(new Set(posts.map((p) => p.source))), [posts]);
  const sourceColors = { Reddit: "#FF4B4B", Quora: "#FFA500", "1mg": "#4B9FFF", Twitter: "#21C55D" };

  const sortedTable = useMemo(() => {
    const arr = [...posts];
    arr.sort((a, b) => sortDesc ? b.safety_score - a.safety_score : a.safety_score - b.safety_score);
    return arr;
  }, [posts, sortDesc]);

  return (
    <div className="space-y-6 fade-up" data-testid="trends-tab">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Bar */}
        <div className="bg-[#1e2130] border border-[#2E3445] rounded-lg p-5">
          <h3 className="font-heading text-base font-medium text-[#F8FAFC] mb-4">Drug Mentions</h3>
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={drugMentions}>
              <CartesianGrid stroke="#2E3445" strokeDasharray="3 3" />
              <XAxis dataKey="drug" stroke="#94A3B8" tick={{ fontSize: 12 }} />
              <YAxis stroke="#94A3B8" tick={{ fontSize: 12 }} allowDecimals={false} />
              <Tooltip contentStyle={{ background: "#0f1117", border: "1px solid #2E3445", borderRadius: 8, color: "#F8FAFC" }} />
              <Bar dataKey="count" fill="#4B9FFF" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Line */}
        <div className="bg-[#1e2130] border border-[#2E3445] rounded-lg p-5">
          <h3 className="font-heading text-base font-medium text-[#F8FAFC] mb-4">Safety Scores by Source</h3>
          <ResponsiveContainer width="100%" height={260}>
            <LineChart data={sourceScores}>
              <CartesianGrid stroke="#2E3445" strokeDasharray="3 3" />
              <XAxis dataKey="idx" stroke="#94A3B8" tick={{ fontSize: 12 }} />
              <YAxis stroke="#94A3B8" tick={{ fontSize: 12 }} domain={[0, 1]} />
              <Tooltip contentStyle={{ background: "#0f1117", border: "1px solid #2E3445", borderRadius: 8, color: "#F8FAFC" }} />
              <Legend wrapperStyle={{ color: "#94A3B8", fontSize: 12 }} />
              {sourceList.map((s) => (
                <Line
                  key={s}
                  type="monotone"
                  dataKey={s}
                  stroke={sourceColors[s] || "#4B9FFF"}
                  strokeWidth={2}
                  dot={{ r: 5 }}
                  connectNulls
                />
              ))}
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Table */}
      <div className="bg-[#1e2130] border border-[#2E3445] rounded-lg overflow-hidden" data-testid="trends-table">
        <div className="px-5 py-4 border-b border-[#2E3445] flex items-center justify-between">
          <h3 className="font-heading text-base font-medium text-[#F8FAFC]">Posts ranked by safety score</h3>
          <button
            data-testid="trends-sort-btn"
            onClick={() => setSortDesc(!sortDesc)}
            className="flex items-center gap-1 text-xs text-[#4B9FFF] hover:text-[#3b8cee]"
          >
            <ArrowUpDown className="w-3 h-3" /> {sortDesc ? "Descending" : "Ascending"}
          </button>
        </div>
        <table className="w-full text-sm">
          <thead className="bg-[#0f1117] text-[#64748B] text-[10px] uppercase tracking-wider">
            <tr>
              <th className="text-left px-5 py-3">#</th>
              <th className="text-left px-5 py-3">Drug</th>
              <th className="text-left px-5 py-3">Source</th>
              <th className="text-left px-5 py-3">Score</th>
              <th className="text-left px-5 py-3">Label</th>
            </tr>
          </thead>
          <tbody>
            {sortedTable.map((p) => {
              const c = labelColor(p.label);
              return (
                <tr key={p.id} className="border-t border-[#2E3445] hover:bg-[#252938]">
                  <td className="px-5 py-3 text-[#94A3B8] font-mono">#{p.id}</td>
                  <td className="px-5 py-3 text-[#F8FAFC]">{p.drug}</td>
                  <td className="px-5 py-3 text-[#94A3B8]">{p.source}</td>
                  <td className="px-5 py-3">
                    <span className="font-mono font-semibold" style={{ color: c.border }}>
                      {(p.safety_score * 100).toFixed(0)}
                    </span>
                  </td>
                  <td className="px-5 py-3">
                    <span
                      className="inline-block px-2 py-0.5 rounded text-xs font-medium"
                      style={{ backgroundColor: c.bg, color: c.text }}
                    >
                      {c.emoji} {p.label}
                    </span>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
};
