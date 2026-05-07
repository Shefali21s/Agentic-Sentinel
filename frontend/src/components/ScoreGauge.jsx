import React from "react";

export const ScoreGauge = ({ score, size = 56, label }) => {
  const radius = (size - 8) / 2;
  const circumference = 2 * Math.PI * radius;
  const pct = Math.max(0, Math.min(1, score));
  const offset = circumference * (1 - pct);
  const color = pct >= 0.7 ? "#FF4B4B" : pct >= 0.5 ? "#FFA500" : "#21C55D";

  return (
    <div className="relative inline-flex items-center justify-center" style={{ width: size, height: size }} data-testid="score-gauge">
      <svg width={size} height={size} className="-rotate-90">
        <circle cx={size / 2} cy={size / 2} r={radius} stroke="#2E3445" strokeWidth="4" fill="none" />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          stroke={color}
          strokeWidth="4"
          fill="none"
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          style={{ transition: "stroke-dashoffset 800ms ease-out, stroke 300ms" }}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="font-mono font-semibold text-white" style={{ fontSize: size * 0.24 }}>
          {(pct * 100).toFixed(0)}
        </span>
        {label && <span className="text-[8px] text-[#64748B] uppercase tracking-wider">{label}</span>}
      </div>
    </div>
  );
};
