import React from "react";
import { labelColor, sourceEmoji } from "../lib/sentinel";
import { ScoreGauge } from "./ScoreGauge";
import { Button } from "./ui/button";
import { Badge } from "./ui/badge";

export const PostCard = ({ post, onView }) => {
  const c = labelColor(post.label);

  return (
    <div
      data-testid={`post-card-${post.id}`}
      className="bg-[#1e2130] border border-[#2E3445] rounded-lg p-5 transition-all duration-200 hover:border-[#4B9FFF] hover:-translate-y-0.5"
      style={{ borderLeft: `4px solid ${c.border}` }}
    >
      <div className="flex items-start gap-4">
        <ScoreGauge score={post.safety_score} />
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap mb-2">
            <span className="text-lg">{c.emoji}</span>
            <Badge
              data-testid={`post-label-${post.id}`}
              className="font-medium border-0"
              style={{ backgroundColor: c.bg, color: c.text }}
            >
              {post.label}
            </Badge>
            <Badge variant="outline" className="border-[#2E3445] text-[#94A3B8]">
              {sourceEmoji(post.source)} {post.source}
            </Badge>
            <Badge variant="outline" className="border-[#2E3445] text-[#4B9FFF]">
              💊 {post.drug}
            </Badge>
            {post.brand && (
              <span className="text-xs text-[#64748B]">brand: {post.brand}</span>
            )}
            {post.cdsco_matched && (
              <Badge className="bg-[#FF4B4B]/20 text-[#FF4B4B] border border-[#FF4B4B]/40">
                🏛️ CDSCO {post.matched_year}
              </Badge>
            )}
          </div>

          <p className="text-[#E2E8F0] text-sm mb-1 leading-relaxed">{post.original}</p>
          {post.translated !== post.original && (
            <p className="text-[#94A3B8] text-xs italic mb-2 leading-relaxed">
              🌐 {post.translated}
            </p>
          )}

          <div className="mt-3 flex items-center gap-4">
            <div className="flex-1">
              <div className="flex justify-between text-[10px] uppercase tracking-wider text-[#64748B] mb-1">
                <span>Safety Score</span>
                <span className="font-mono text-[#E2E8F0]">{(post.safety_score * 100).toFixed(0)}/100</span>
              </div>
              <div className="h-1.5 bg-[#2E3445] rounded-full overflow-hidden">
                <div
                  className="h-full rounded-full transition-all duration-700"
                  style={{ width: `${post.safety_score * 100}%`, backgroundColor: c.border }}
                />
              </div>
            </div>
            <Button
              data-testid={`view-detail-btn-${post.id}`}
              onClick={() => onView(post.id)}
              size="sm"
              className="bg-[#4B9FFF] hover:bg-[#3b8cee] text-white"
            >
              View Detail →
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
};
