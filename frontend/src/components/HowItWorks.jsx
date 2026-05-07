import React, { useState } from "react";
import { ChevronDown } from "lucide-react";

const STEPS = [
  { emoji: "🔒", name: "Privacy", desc: "Scrub PII (names, phones, addresses) before any downstream processing." },
  { emoji: "🌐", name: "Translate", desc: "Detect language; translate Hindi/Hinglish posts to English using LLM." },
  { emoji: "💊", name: "Normalise", desc: "Map Indian brand names (e.g. Combiflam, Augmentin) to generic compounds." },
  { emoji: "🔬", name: "Extract", desc: "Identify drug, symptoms, and severity with structured extraction." },
  { emoji: "📊", name: "Score", desc: "Combine rule-based and AI signals into a unified safety score (0–1)." },
  { emoji: "🏛️", name: "CDSCO Validate", desc: "Cross-check against CDSCO India alerts. Match → Known Signal. No match → Novel." },
];

export const HowItWorks = () => {
  const [open, setOpen] = useState(false);
  return (
    <div className="bg-[#1e2130] border border-[#2E3445] rounded-lg overflow-hidden">
      <button
        data-testid="how-it-works-toggle"
        onClick={() => setOpen(!open)}
        className="w-full flex items-center justify-between p-4 text-left hover:bg-[#252938] transition-colors"
      >
        <div>
          <h3 className="font-heading text-base font-medium text-[#F8FAFC]">How it works</h3>
          <p className="text-xs text-[#64748B] mt-0.5">6-step pharmacovigilance pipeline</p>
        </div>
        <ChevronDown className={`w-4 h-4 text-[#94A3B8] transition-transform ${open ? "rotate-180" : ""}`} />
      </button>
      {open && (
        <div className="px-4 pb-4 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3 fade-up">
          {STEPS.map((s, i) => (
            <div key={i} className="bg-[#0f1117] border border-[#2E3445] rounded-md p-3">
              <div className="flex items-center gap-2 mb-1">
                <span className="text-lg">{s.emoji}</span>
                <span className="text-xs uppercase tracking-wider text-[#64748B]">Step {i + 1}</span>
              </div>
              <div className="font-heading text-sm font-medium text-[#F8FAFC] mb-1">{s.name}</div>
              <p className="text-xs text-[#94A3B8] leading-relaxed">{s.desc}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
