// Karaoke captions: the same lines and word times as english-unlocked-shorts (MMS-aligned, up to 4 words, quotes on a
// fresh line), drawn as a notebook strip: navy Kalam handwriting on a cream paper strip with a slight tilt, a yellow
// highlighter swipes under the spoken word, upcoming words wait faint. Sits above the Shorts UI (centre y ~1490).
import React from "react";
import { AbsoluteFill } from "remotion";
import type { Data } from "./data";
import { clamp01 } from "./data";
import { NAVY } from "./cards";

const HL = "#ffe14d";
const ease = (x: number) => 1 - Math.pow(1 - clamp01(x), 3);

export const Captions: React.FC<{ data: Data; t: number }> = ({ data, t }) => {
  const idx = data.captions.findIndex((c) => t >= c.s && t < c.e);
  if (idx < 0) return null;
  const line = data.captions[idx];
  const p = ease((t - line.s) / 0.22);
  const chars = line.w.reduce((n, w) => n + w.t.length + 1, 0), size = chars > 26 ? 64 : 72;
  const rot = idx % 2 ? 1.2 : -1.2;
  return (
    <AbsoluteFill style={{ fontFamily: "'Kalam', 'Nirmala UI', sans-serif" }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1410, display: "flex", justifyContent: "center" }}>
        <div style={{ maxWidth: 940, display: "flex", flexWrap: "wrap", justifyContent: "center", columnGap: 16, rowGap: 0,
          background: "#fffdf4", borderRadius: 6, padding: "16px 36px 4px", boxShadow: "0 14px 26px rgba(0,0,0,.32)",
          opacity: clamp01((t - line.s) / 0.1), transform: `translateY(${(1 - p) * 24}px) rotate(${rot}deg) scale(${0.96 + 0.04 * p})` }}>
          {line.w.map((w, k) => {
            const done = t >= w.e, hl = ease((t - w.s) / 0.16), said = t >= w.s;
            return (
              <span key={k} style={{ display: "inline-block", fontSize: size, fontWeight: 700, lineHeight: 1.3, color: NAVY,
                opacity: said || done ? 1 : 0.35, padding: "0 6px",
                backgroundImage: `linear-gradient(${HL}, ${HL})`, backgroundRepeat: "no-repeat", backgroundPosition: "0 82%",
                backgroundSize: `${said && !done ? hl * 100 : 0}% 46%` } as React.CSSProperties}>{w.t}</span>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};
