import React, { useState, useEffect } from "react";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "../ui/select";
import { ScoreGauge } from "../ScoreGauge";
import { labelColor, sourceEmoji } from "../../lib/sentinel";
import { ChevronDown, AlertTriangle, Search } from "lucide-react";

const STEP_META = [
  { emoji: "🔒", title: "Privacy" },
  { emoji: "🌐", title: "Translate" },
  { emoji: "💊", title: "Normalise" },
  { emoji: "🔬", title: "Extract" },
  { emoji: "📊", title: "Score" },
  { emoji: "🏛️", title: "CDSCO Validate" },
];

const StepRow = ({ step, last, defaultOpen }) => {
  const [open, setOpen] = useState(defaultOpen);
  const meta = STEP_META[step.step - 1];
  return (
    <div className="relative pl-12" data-testid={`stepper-step-${step.step}`}>
      {!last && <div className="absolute left-[19px] top-10 bottom-0 w-px bg-[#2E3445]" />}
      <div className="absolute left-0 top-0 w-10 h-10 rounded-full bg-[#1e2130] border border-[#2E3445] flex items-center justify-center text-lg">
        {meta.emoji}
      </div>
      <button
        data-testid={`stepper-toggle-${step.step}`}
        onClick={() => setOpen(!open)}
        className="w-full flex items-center justify-between text-left bg-[#1e2130] border border-[#2E3445] rounded-md p-3 hover:border-[#4B9FFF] transition-colors"
      >
        <div>
          <div className="text-[10px] uppercase tracking-wider text-[#64748B]">Step {step.step}</div>
          <div className="font-heading text-sm font-medium text-[#F8FAFC]">{meta.title}</div>
        </div>
        <ChevronDown className={`w-4 h-4 text-[#94A3B8] transition-transform ${open ? "rotate-180" : ""}`} />
      </button>
      {open && (
        <div className="mt-2 mb-4 ml-2 p-3 bg-[#0f1117] border border-[#2E3445] rounded-md text-xs text-[#E2E8F0] font-mono leading-relaxed slide-in">
          {step.detail}
        </div>
      )}
      {!open && <div className="mb-4" />}
    </div>
  );
};

export const AlertDetailTab = ({ posts, selectedId, onSelect }) => {
  const [localId, setLocalId] = useState(selectedId || (posts[0]?.id?.toString() ?? ""));

  useEffect(() => {
    if (selectedId) setLocalId(selectedId.toString());
  }, [selectedId]);

  const post = posts.find((p) => p.id.toString() === localId);

  if (!post) {
    return <div className="text-[#64748B] text-center py-12">No post selected</div>;
  }

  const c = labelColor(post.label);

  return (
    <div className="space-y-6 fade-up" data-testid="alert-detail-tab">
      <div className="flex items-center gap-3">
        <Search className="w-4 h-4 text-[#64748B]" />
        <Select
          value={localId}
          onValueChange={(v) => {
            setLocalId(v);
            onSelect && onSelect(parseInt(v));
          }}
        >
          <SelectTrigger data-testid="post-selector" className="w-80 bg-[#1e2130] border-[#2E3445] text-[#F8FAFC]">
            <SelectValue />
          </SelectTrigger>
          <SelectContent className="bg-[#1e2130] border-[#2E3445] text-[#F8FAFC]">
            {posts.map((p) => (
              <SelectItem key={p.id} value={p.id.toString()}>
                #{p.id} — {p.drug} ({p.source}) — {p.label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      {/* Warning banner */}
      {post.label !== "Low Concern" && (
        <div
          data-testid="warning-banner"
          className="flex items-center gap-3 rounded-lg p-4 border-2"
          style={{
            backgroundColor: `${c.border}15`,
            borderColor: c.border,
          }}
        >
          <AlertTriangle className="w-5 h-5 shrink-0" style={{ color: c.border }} />
          <div className="font-heading font-semibold" style={{ color: c.border }}>
            {post.label === "Known Signal" ? "⚠️ ESCALATE FOR REVIEW" : "🔍 FLAG FOR INVESTIGATION"}
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Original Post */}
        <div className="space-y-4">
          <div
            className="rounded-lg p-5 border-2"
            style={{ backgroundColor: `${c.border}10`, borderColor: `${c.border}40` }}
          >
            <div className="flex items-center gap-2 mb-3">
              <span className="text-xl">{sourceEmoji(post.source)}</span>
              <span className="text-xs uppercase tracking-wider text-[#94A3B8]">{post.source} • Post #{post.id}</span>
            </div>
            <div className="text-[10px] uppercase tracking-wider text-[#64748B] mb-1">Original</div>
            <p className="text-[#F8FAFC] leading-relaxed mb-3">{post.original}</p>
            {post.translated !== post.original && (
              <>
                <div className="text-[10px] uppercase tracking-wider text-[#64748B] mb-1 mt-3">Translated</div>
                <p className="text-[#94A3B8] italic leading-relaxed">{post.translated}</p>
              </>
            )}
          </div>

          {/* Final Verdict */}
          <div
            data-testid="verdict-box"
            className="rounded-lg p-5 border-2"
            style={{ backgroundColor: `${c.border}15`, borderColor: c.border }}
          >
            <div className="text-[10px] uppercase tracking-[0.2em] text-[#94A3B8] mb-2">Final Verdict</div>
            <div className="flex items-center gap-4">
              <ScoreGauge score={post.safety_score} size={96} label="SCORE" />
              <div>
                <div className="font-heading text-2xl font-semibold" style={{ color: c.border }}>
                  {c.emoji} {post.label}
                </div>
                <div className="text-sm text-[#94A3B8] mt-1 font-mono">
                  Score: {(post.safety_score * 100).toFixed(0)}/100 · Confidence: {(post.confidence * 100).toFixed(0)}%
                </div>
                <div className="text-xs text-[#64748B] mt-1">
                  Drug: {post.drug}{post.brand ? ` (${post.brand})` : ""} · Severity: {post.severity}
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Stepper */}
        <div data-testid="explainability-stepper">
          <h3 className="font-heading text-base font-medium text-[#F8FAFC] mb-4">Explainability Trail</h3>
          {post.trail.map((step, i) => (
            <StepRow key={step.step} step={step} last={i === post.trail.length - 1} defaultOpen={i === 0} />
          ))}
        </div>
      </div>
    </div>
  );
};
