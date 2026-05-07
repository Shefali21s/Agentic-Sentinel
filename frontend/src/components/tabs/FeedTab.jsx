import React, { useMemo, useState } from "react";
import { PostCard } from "../PostCard";
import { HowItWorks } from "../HowItWorks";
import { Input } from "../ui/input";
import { Button } from "../ui/button";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "../ui/select";
import { Search, Download } from "lucide-react";
import { exportCSV } from "../../lib/sentinel";
import { toast } from "sonner";

const METRICS = [
  { key: "total", label: "Total Posts", emoji: "📦", color: "#4B9FFF" },
  { key: "known", label: "Known Signals", emoji: "🔴", color: "#FF4B4B" },
  { key: "novel", label: "Novel Signals", emoji: "🟠", color: "#FFA500" },
  { key: "low", label: "Low Concern", emoji: "🟢", color: "#21C55D" },
];

export const FeedTab = ({ posts, onView }) => {
  const [search, setSearch] = useState("");
  const [labelFilter, setLabelFilter] = useState("all");
  const [sourceFilter, setSourceFilter] = useState("all");
  const [drugFilter, setDrugFilter] = useState("all");

  const counts = useMemo(() => {
    return {
      total: posts.length,
      known: posts.filter((p) => p.label === "Known Signal").length,
      novel: posts.filter((p) => p.label === "Novel Signal").length,
      low: posts.filter((p) => p.label === "Low Concern").length,
    };
  }, [posts]);

  const drugs = useMemo(() => Array.from(new Set(posts.map((p) => p.drug))), [posts]);
  const sources = useMemo(() => Array.from(new Set(posts.map((p) => p.source))), [posts]);

  const filtered = useMemo(() => {
    return posts.filter((p) => {
      if (labelFilter !== "all" && p.label !== labelFilter) return false;
      if (sourceFilter !== "all" && p.source !== sourceFilter) return false;
      if (drugFilter !== "all" && p.drug !== drugFilter) return false;
      if (search) {
        const q = search.toLowerCase();
        const haystack = `${p.original} ${p.translated} ${p.drug} ${p.brand || ""} ${p.symptoms.join(" ")}`.toLowerCase();
        if (!haystack.includes(q)) return false;
      }
      return true;
    });
  }, [posts, search, labelFilter, sourceFilter, drugFilter]);

  const handleExport = () => {
    if (filtered.length === 0) return toast.error("No posts to export");
    exportCSV(filtered);
    toast.success(`Exported ${filtered.length} post(s) to CSV`);
  };

  return (
    <div className="space-y-6 fade-up" data-testid="feed-tab">
      {/* Metrics */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {METRICS.map((m) => (
          <div
            key={m.key}
            data-testid={`metric-${m.key}`}
            className="bg-[#1e2130] border border-[#2E3445] rounded-lg p-5"
          >
            <div className="flex items-center justify-between mb-2">
              <span className="text-[10px] uppercase tracking-[0.2em] text-[#64748B] font-medium">{m.label}</span>
              <span className="text-xl">{m.emoji}</span>
            </div>
            <div className="font-mono text-3xl font-semibold" style={{ color: m.color }}>
              {counts[m.key]}
            </div>
          </div>
        ))}
      </div>

      {/* Top bar */}
      <div className="flex flex-col md:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-[#64748B]" />
          <Input
            data-testid="feed-search-input"
            placeholder="Search posts, drugs, symptoms…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="pl-10 bg-[#1e2130] border-[#2E3445] text-[#F8FAFC]"
          />
        </div>
        <Select value={labelFilter} onValueChange={setLabelFilter}>
          <SelectTrigger data-testid="filter-label" className="w-full md:w-44 bg-[#1e2130] border-[#2E3445] text-[#F8FAFC]">
            <SelectValue placeholder="Label" />
          </SelectTrigger>
          <SelectContent className="bg-[#1e2130] border-[#2E3445] text-[#F8FAFC]">
            <SelectItem value="all">All labels</SelectItem>
            <SelectItem value="Known Signal">🔴 Known Signal</SelectItem>
            <SelectItem value="Novel Signal">🟠 Novel Signal</SelectItem>
            <SelectItem value="Low Concern">🟢 Low Concern</SelectItem>
          </SelectContent>
        </Select>
        <Select value={sourceFilter} onValueChange={setSourceFilter}>
          <SelectTrigger data-testid="filter-source" className="w-full md:w-36 bg-[#1e2130] border-[#2E3445] text-[#F8FAFC]">
            <SelectValue placeholder="Source" />
          </SelectTrigger>
          <SelectContent className="bg-[#1e2130] border-[#2E3445] text-[#F8FAFC]">
            <SelectItem value="all">All sources</SelectItem>
            {sources.map((s) => <SelectItem key={s} value={s}>{s}</SelectItem>)}
          </SelectContent>
        </Select>
        <Select value={drugFilter} onValueChange={setDrugFilter}>
          <SelectTrigger data-testid="filter-drug" className="w-full md:w-40 bg-[#1e2130] border-[#2E3445] text-[#F8FAFC]">
            <SelectValue placeholder="Drug" />
          </SelectTrigger>
          <SelectContent className="bg-[#1e2130] border-[#2E3445] text-[#F8FAFC]">
            <SelectItem value="all">All drugs</SelectItem>
            {drugs.map((d) => <SelectItem key={d} value={d}>{d}</SelectItem>)}
          </SelectContent>
        </Select>
        <Button
          data-testid="export-csv-btn"
          onClick={handleExport}
          variant="outline"
          className="border-[#21C55D]/50 text-[#21C55D] hover:bg-[#21C55D]/10"
        >
          <Download className="w-4 h-4 mr-2" /> Export CSV
        </Button>
      </div>

      <HowItWorks />

      {/* Posts */}
      <div className="space-y-4">
        {filtered.length === 0 && (
          <div className="text-center py-12 text-[#64748B] bg-[#1e2130] border border-dashed border-[#2E3445] rounded-lg">
            No posts match your filters.
          </div>
        )}
        {filtered.map((p) => (
          <PostCard key={p.id} post={p} onView={onView} />
        ))}
      </div>
    </div>
  );
};
