// Teaching cards in the NOTEBOOK look: each card is a slip of ruled notebook paper (paper grain, blue rules, red
// margin, a strip of masking tape) written in Kalam handwriting in navy pen, with Vox-style stop-motion: cards slap
// in on 12 fps steps and write on left to right, they boil slightly while they stay, a highlighter swipes across the
// key words when they are said, and a segment's cards leave by TEARING in two (the halves fall away). Same layout
// and timing as before: cards live in the top band (y 180-800) above the characters; nothing goes in the bottom
// ~350 px except captions (Shorts UI).
import React, { createContext, useContext } from "react";
import { AbsoluteFill, staticFile } from "remotion";
import type { Data, Seg } from "./data";
import { clamp01, smooth, segAt } from "./data";

export const INK = "#241726", PAPER = "#fff8e8", YEL = "#ffd84a", RED = "#e8453c", GRN = "#3fbf5a", BLU = "#3f6fb5", ORG = "#e8823a", PINK = "#d4547e";
export const NAVY = "#1d2b4a";
const RED_PEN = "#d6423a", BLUE_PEN = "#2f5fb0", GREEN_PEN = "#1f7a3c", PENCIL = "#55607a";
const HL = "rgba(255,226,77,.85)", HL_GREEN = "rgba(140,236,170,.9)";
const FONT = "'Baloo 2', 'Nirmala UI', sans-serif";
export const HAND = "'Kalam', 'Baloo 2', 'Nirmala UI', sans-serif";
const GRAIN = `url("data:image/svg+xml;utf8,${encodeURIComponent("<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 .42  0 0 0 0 .36  0 0 0 0 .25  0 0 0 .22 0'/></filter><rect width='300' height='300' filter='url(#n)'/></svg>")}")`;
/** ruled notebook paper: grain + red margin line + blue rules (line = rule spacing; 1000 = no rules) */
export const paperBg = (tint = "#fffdf4", line = 64): React.CSSProperties => ({
  backgroundColor: tint,
  backgroundImage: `${GRAIN}, linear-gradient(90deg, transparent 16px, rgba(214,66,58,.7) 16px 20px, transparent 20px), linear-gradient(transparent ${line - 3}px, rgba(120,160,215,.5) ${line - 3}px)`,
  backgroundSize: `300px 300px, 100% 100%, 100% ${line}px`, backgroundPosition: "0 0, 0 0, 0 10px",
});
export const TAPE_CLIP = "polygon(0 8%, 4% 0, 96% 0, 100% 10%, 97% 30%, 100% 50%, 97% 70%, 100% 90%, 96% 100%, 4% 100%, 0 92%, 3% 70%, 0 50%, 3% 30%)";

// ---------------- stop-motion helpers ----------------

/** time quantized to 12 fps: cards move "on twos" like cut paper */
const q = (t: number) => t; // smooth: no stop-motion stepping
const rnd = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
/** current time, for highlighter swipes deep inside a card */
const TimeCtx = createContext(0);

export const FontFaces: React.FC = () => (
  <style>{[500, 700, 800].flatMap((w) => ["latin", "devanagari"].map((s) =>
    `@font-face{font-family:'Baloo 2';font-weight:${w};src:url(${staticFile(`fonts/baloo-2-${s}-${w}-normal.woff2`)}) format('woff2');}`)).join("\n")
    + `\n@font-face{font-family:'Kalam';font-weight:100 900;src:url(${staticFile("fonts/Kalam-Bold.ttf")}) format('truetype');}`
    + `\n.nb{position:relative}.nb::before{content:"";position:absolute;left:50%;top:-24px;width:170px;height:46px;margin-left:-85px;background:rgba(255,228,130,.85);transform:rotate(-3deg);clip-path:${TAPE_CLIP}}`}</style>
);

// ---------------- helpers ----------------
/** "<b>x</b>" -> highlighted span */
const Rich: React.FC<{ s?: string; hi?: string; color?: string; t0?: number }> = ({ s = "", hi = HL, color, t0 }) => {
  const t = useContext(TimeCtx), p = t0 == null ? 1 : clamp01((t - t0) / 0.3);
  return <>{s.split(/(<b>.*?<\/b>)/g).filter(Boolean).map((x, i) => x.startsWith("<b>")
    ? <span key={i} style={{ backgroundImage: `linear-gradient(${hi}, ${hi})`, backgroundRepeat: "no-repeat", backgroundSize: `${p * 100}% 44%`, backgroundPosition: "0 86%",
        color: color ?? NAVY, padding: "0 6px", WebkitBoxDecorationBreak: "clone", boxDecorationBreak: "clone" } as React.CSSProperties}>{x.slice(3, -4)}</span>
    : <span key={i}>{x}</span>)}</>;
};
const esc = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
/** split an English sentence around the word / phrase (any ending) like english-unlocked-shorts hl() */
const markParts = (sentence: string, word: string, mark?: string): [string, boolean][] => {
  const pat = mark ? esc(mark) : word.split(" ").length === 1 ? esc(word) + "\\w*"
    : word.split(" ").map((w) => esc(w.slice(0, Math.max(3, w.length - 2))) + "\\w*").join("\\s+");
  const out: [string, boolean][] = [];
  let last = 0;
  for (const m of sentence.matchAll(new RegExp(pat, "gi"))) { out.push([sentence.slice(last, m.index!), false]); out.push([m[0], true]); last = m.index! + m[0].length; }
  out.push([sentence.slice(last), false]);
  return out.filter((p) => p[0]);
};

/** eased entrance at t0: fade + a short slide (or a slight scale), no overshoot, no tilt (rot is ignored) */
const easeOut = (x: number) => 1 - Math.pow(1 - clamp01(x), 3);
/** stop-motion entrance at t0: the paper slaps down (stepped at 12 fps, a small tilt that settles) and the writing
 *  wipes on left to right; while it stays the slip "boils" (a 1-2 px jitter 8 times a second) */
const backOut = (x: number) => { const c = 1.6, u = clamp01(x) - 1; return 1 + (c + 1) * u * u * u + c * u * u; };
/** a jagged torn edge: n offsets in px (deterministic per seed) */
export const jag = (seed: number, n: number, amp: number) => Array.from({ length: n + 1 }, (_, k) => Math.round((rnd(seed * 53 + k * 7.3) - 0.5) * 2 * amp));
/** clip that reveals a slip left to right behind a TORN edge (0..1) */
const tornReveal = (w: number, seed: number) => {
  const o = jag(seed, 10, 22), pts = o.map((d, k) => `calc(${w * 100}% + ${d}px) ${-10 + k * 12}%`);
  return `polygon(-80px -80px, ${pts.join(", ")}, -80px calc(100% + 80px))`;
};
type EnterKind = "slap" | "unfold" | "flip" | "drop";
/** Vox-style paper entrance at t0, stepped at 12 fps, then a slight boil (1-2 px jitter 8x a second) while it stays:
 *  slap   - slapped down (scale + tilt settles), revealed behind a torn edge left to right
 *  unfold - unfolds down from a fold along its top edge
 *  flip   - turns in like a notebook page from its left edge
 *  drop   - drops in from above on a pin and swings to rest, torn-edge reveal */
const In: React.FC<{ t: number; t0: number; children: React.ReactNode; style?: React.CSSProperties; from?: "up" | "left" | "pop"; rot?: number; kind?: EnterKind }> = ({ t, t0, children, style, from = "pop", kind }) => {
  const tq = q(t), seed = Math.round(t0 * 10), side = rnd(seed) > 0.5 ? 1 : -1, k = Math.floor(t * 8) + seed;
  const ek: EnterKind = kind ?? (from === "up" ? (seed % 2 ? "unfold" : "drop") : from === "left" ? "flip" : (seed % 3 === 0 ? "drop" : seed % 3 === 1 ? "unfold" : "slap"));
  const p = easeOut((tq - t0) / 0.3), b = backOut((tq - t0) / 0.36), a = tq >= t0 ? 1 : 0, w = clamp01((tq - t0) / 0.34);
  const jx = 0, jy = 0, jr = 0; void k;
  const tf = ek === "unfold" ? `perspective(1400px) rotateX(${(1 - p) * -100}deg)`
    : ek === "flip" ? `perspective(1400px) rotateY(${(1 - p) * 95}deg)`
    : ek === "drop" ? `translateY(${-(1 - b) * 260}px) rotate(${(1 - b) * side * 10}deg)`
    : `scale(${1.12 - 0.12 * p}) rotate(${(1 - p) * side * 5}deg)`;
  const origin = ek === "unfold" ? "50% 0%" : ek === "flip" ? "0% 50%" : ek === "drop" ? "50% 0%" : "50% 60%";
  const reveal = (ek === "slap" || ek === "drop") && w < 1 ? tornReveal(w, seed) : undefined;
  return <div style={{ opacity: a, transform: `${tf} translate(${jx}px, ${jy}px) rotate(${jr}deg)`, transformOrigin: origin, clipPath: reveal, ...style }}>{children}</div>;
};

// ---------------- paper exits (no crumple): every piece is a copy of the slip / page clipped along torn seams ----------------
export type ExitKind = "tearV" | "tearH" | "peel" | "strips" | "fold";
export const EXITS: ExitKind[] = ["tearV", "peel", "tearH", "strips", "fold"];
const vSeam = (seed: number, base: number) => jag(seed, 15, 30).map((d, k) => `calc(${base}% + ${d}px) ${-10 + k * 8}%`);
const hSeam = (seed: number, base: number) => jag(seed, 15, 26).map((d, k) => `${-10 + k * 8}% calc(${base}% + ${d}px)`);
/** pieces of a paper exit at progress x (0..1, already stepped); render(style) draws one clipped, moved copy */
const exitPieces = (kind: ExitKind, x: number, seed: number, render: (st: React.CSSProperties, key: string) => React.ReactNode) => {
  const xe = x * x, side = seed % 2 ? 1 : -1;
  switch (kind) {
    case "tearV": { // rip down the middle, the halves fall apart
      const s = vSeam(seed, 50);
      return [
        render({ clipPath: `polygon(-60% -20%, ${s.join(",")}, -60% 120%)`, transformOrigin: "0% 100%", transform: `translate(${-(30 + x * 220)}px, ${xe * 1400}px) rotate(${-(2 + x * 20)}deg)` }, "l"),
        render({ clipPath: `polygon(160% -20%, 160% 120%, ${[...s].reverse().join(",")})`, transformOrigin: "100% 100%", transform: `translate(${30 + x * 220}px, ${xe * 1400}px) rotate(${2 + x * 20}deg)` }, "r"),
      ];
    }
    case "tearH": { // ripped across: the top half is yanked up, the bottom half drops
      const s = hSeam(seed, 52);
      return [
        render({ clipPath: `polygon(-20% -60%, 120% -60%, ${[...s].reverse().join(",")})`, transformOrigin: "50% 0%", transform: `translateY(${-(20 + x * 260 + xe * 500)}px) rotate(${side * x * 10}deg)` }, "t"),
        render({ clipPath: `polygon(${s.join(",")}, 120% 160%, -20% 160%)`, transformOrigin: "50% 100%", transform: `translateY(${20 + xe * 1500}px) rotate(${-side * x * 14}deg)` }, "b"),
      ];
    }
    case "peel": { // one tape lets go: the slip swings down from its other corner, then falls
      const swing = Math.min(1, x / 0.4), fall = clamp01((x - 0.4) / 0.6);
      return [render({ transformOrigin: side > 0 ? "6% 4%" : "94% 4%", transform: `translateY(${fall * fall * 1600}px) rotate(${side * (swing * 28 + fall * 60)}deg)` }, "p")];
    }
    case "strips": { // torn into three strips that fall one after another
      const a = vSeam(seed, 33), b = vSeam(seed + 5, 67);
      const clips = [`polygon(-60% -20%, ${a.join(",")}, -60% 120%)`,
        `polygon(${a.join(",")}, ${[...b].reverse().join(",")})`,
        `polygon(160% -20%, 160% 120%, ${[...b].reverse().join(",")})`];
      return clips.map((cp, k) => {
        const xk = clamp01((x - k * 0.14) / 0.72);
        return render({ clipPath: cp, transformOrigin: "50% 0%", transform: `translate(${(k - 1) * xk * 70}px, ${xk * xk * 1500 + xk * 30}px) rotate(${(k - 1) * xk * 22 + side * xk * 6}deg)` }, `s${k}`);
      });
    }
    case "fold": // folds up along its top edge like a page turned over, and is gone
      return [render({ transformOrigin: "50% 0%", transform: `perspective(1600px) translateY(${-x * 60}px) rotateX(${x * 100}deg)`, opacity: x > 0.85 ? 0 : 1, filter: `brightness(${1 - 0.3 * x})` }, "f")];
  }
};
const card: React.CSSProperties = { ...paperBg(), borderRadius: 6, boxShadow: "0 14px 26px rgba(0,0,0,.3), 0 2px 0 rgba(0,0,0,.08)", padding: "30px 40px 30px 52px", color: NAVY, lineHeight: 1.25 };
/** a tinted notebook slip (sticky-note yellow, green for right, pink for wrong) */
const tinted = (c: string): React.CSSProperties => paperBg(c);
/** a word / phrase as 1 line (short) or 2 balanced lines (long), sized to fill ~860 px: no empty bands in the card */
const fitWord = (txt: string, max = 118, w = 860) => {
  const words = txt.split(" ");
  let lines = [txt];
  if (txt.length > 13 && words.length > 1) {
    let best = 1, diff = 1e9;
    for (let k = 1; k < words.length; k++) { const d = Math.abs(words.slice(0, k).join(" ").length - words.slice(k).join(" ").length); if (d < diff) { diff = d; best = k; } }
    lines = [words.slice(0, best).join(" "), words.slice(best).join(" ")];
  }
  const longest = Math.max(...lines.map((l) => l.length), 4);
  return { lines, size: Math.min(max, Math.floor(w / (longest * 0.5))) };
};
const WordLines: React.FC<{ txt: string; max?: number; color?: string; style?: React.CSSProperties }> = ({ txt, max = 118, color, style }) => {
  const f = fitWord(txt, max);
  return <div style={{ fontSize: f.size, fontWeight: 800, lineHeight: 1.02, color, ...style }}>{f.lines.map((l, k) => <div key={k}>{l}</div>)}</div>;
};
const Chip: React.FC<{ bg?: string; color?: string; rot?: number; size?: number; children: React.ReactNode }> = ({ bg = YEL, color = NAVY, size = 44, rot = -2, children }) => (
  <div style={{ display: "inline-block", ...paperBg(bg === YEL ? "#fff3a8" : bg === PAPER ? "#fffdf4" : bg === RED ? "#ffe1dc" : bg, 1000), color: color === "#fff" ? RED_PEN : color,
    borderRadius: 6, boxShadow: "0 10px 18px rgba(0,0,0,.28)", padding: "6px 30px 0 34px", fontSize: size, fontWeight: 700, lineHeight: 1.35, transform: `rotate(${rot}deg)` }}>{children}</div>
);
/** big title written on a notebook slip */
const Outline: React.FC<{ size: number; color?: string; w?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ size, color = NAVY, children, style }) => (
  <div className="nb" style={{ ...card, fontSize: size, fontWeight: 700, color: color === "#fff" || color === YEL ? NAVY : color, lineHeight: 1.1, padding: "26px 44px 12px 56px", ...style } as React.CSSProperties}>{children}</div>
);
const Icon: React.FC<{ kind: "x" | "ok" | "spk" | "bulb"; size?: number }> = ({ kind, size = 70 }) => {
  return (
    <svg width={size} height={size} viewBox="0 0 100 100" style={{ flex: "none" }}>
      {kind === "x" && <path d="M20 20 L80 80 M80 20 L20 80" stroke={RED_PEN} strokeWidth="13" strokeLinecap="round" />}
      {kind === "ok" && <path d="M14 54 L40 80 L88 18" stroke={GREEN_PEN} strokeWidth="13" strokeLinecap="round" strokeLinejoin="round" fill="none" />}
      {kind === "spk" && <path d="M16 40 h16 l22 -18 v56 l-22 -18 h-16 z M66 36 q10 14 0 28 M76 26 q18 24 0 48" stroke={BLUE_PEN} strokeWidth="8" fill="none" strokeLinejoin="round" strokeLinecap="round" />}
      {kind === "bulb" && <path d="M50 22 a18 18 0 0 1 10 33 v9 h-20 v-9 a18 18 0 0 1 10 -33 z M42 72 h16" stroke={NAVY} strokeWidth="6" fill="#fff8c8" />}
    </svg>
  );
};
/** the segment's cards; on the way out they leave with a paper exit (tear / rip / peel / strips / fold) */
const Zone: React.FC<{ children: React.ReactNode; top?: number; out: number; ex?: ExitKind }> = ({ children, top = 200, out, ex = "tearV" }) => {
  const box = { position: "absolute", left: 70, right: 70, top, display: "flex", flexDirection: "column", alignItems: "center", gap: 34,
    fontFamily: HAND, fontWeight: 700, fontSynthesis: "none" } as React.CSSProperties;
  if (out <= 0) return <div style={box}>{children}</div>;
  const x = out * out * (3 - 2 * out);   // out runs 0..1 over the last 0.5 s, smoothstep   // out runs 0..1 over the last 0.5 s, stepped like stop-motion
  return <>{exitPieces(ex, x, top, (st, key) => <div key={key} style={{ ...box, ...st }}>{children}</div>)}</>;
};

// ---------------- the ONE full-screen card: the page that explains the word / phrase (freeze, or meaning) ----------------
/** when the explain page is up: from the word's reveal (freeze) / the meaning (meaning) until its exit at segment end */
const explainSpan = (s: Seg, i: number) => {
  const c = s.cues ?? {}, a = i ? s.start - 0.08 : 0;
  if (s.type === "freeze") return { tin: Math.max(s.scene[0], (c.reveal ?? a + 1.0) - 0.15), tout: s.scene[1] - 0.5 };
  if (s.type === "meaning") return { tin: Math.max(s.scene[0], (c.m ?? a + 1.5) - 0.4), tout: s.scene[1] - 0.5 };
  return null;
};
/** 0..1: how much the explain page covers the picture now (EUCartoon blurs + dims the 3D picture by it) */
export const explainCover = (data: Data, t: number) => {
  const i = segAt(data, t), s = data.segments[i], sp = s && explainSpan(s, i);
  if (!sp || t >= s.scene[1]) return 0;
  return Math.max(0, Math.min(smooth((t - sp.tin) / 0.4), 1 - smooth((t - sp.tout) / 0.5)));
};
/** text written on left to right behind a torn edge (stepped); before t0 it keeps its space so the page never jumps */
const Write: React.FC<{ t: number; t0: number; dur?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ t, t0, dur = 0.5, children, style }) => {
  if (t < t0) return <div style={{ ...style, visibility: "hidden" }}>{children}</div>;
  const p = clamp01((q(t) - t0) / dur);
  return <div style={{ ...style, clipPath: p >= 1 ? undefined : tornReveal(p, Math.round(t0 * 10)) }}>{children}</div>;
};
const wDur = (s: string) => Math.max(0.25, Math.min(0.75, s.length * 0.032));
/** a full notebook sheet (punch holes, margin, rules, two tapes): slams up from below on 12 fps steps while the tapes
 *  slap on, boils while it stays, and leaves with a paper exit */
const FullPage: React.FC<{ t: number; tin: number; tout: number; ex: ExitKind; children: React.ReactNode }> = ({ t, tin, tout, ex, children }) => {
  if (t < tin) return null;
  const xo = clamp01((t - tout) / 0.5), x = xo * xo * (3 - 2 * xo);
  if (x >= 1) return null;
  const W = 960, H = 1230, tq = q(t), e = backOut((tq - tin) / 0.4), k = Math.floor(t * 8);
  const jx = 0, jy = 0, jr = 0; void k;
  const ts = clamp01((tq - tin - 0.3) / 0.12);
  const sheet = (
    <>
      <div style={{ position: "absolute", inset: 0, ...paperBg("#fffdf4", 92), backgroundPosition: "0 0, 96px 0, 0 46px", borderRadius: 10, overflow: "hidden" }}>
        {[0.18, 0.5, 0.82].map((y) => <div key={y} style={{ position: "absolute", left: 30, top: H * y - 22, width: 44, height: 44, borderRadius: 99, background: "#38323f", boxShadow: "inset 0 5px 7px rgba(0,0,0,.65)" }} />)}
        <div style={{ position: "absolute", left: 150, right: 56, top: 110, bottom: 90, display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "flex-start", gap: 24,
          fontFamily: HAND, fontWeight: 700, fontSynthesis: "none", color: NAVY } as React.CSSProperties}>{children}</div>
      </div>
      {[[-50, -20, -34], [W - 180, -20, 32]].map(([tx, ty, r], n) => <div key={n} style={{ position: "absolute", left: tx, top: ty, width: 230, height: 64, background: "rgba(255,228,130,.85)",
        opacity: ts > 0 ? 1 : 0, transform: `rotate(${r}deg) scale(${1 + 0.5 * (1 - ts)})`, clipPath: TAPE_CLIP }} />)}
    </>
  );
  return (
    <div style={{ position: "absolute", left: 60, top: 140, width: W, height: H, transform: `translateY(${(1 - e) * 1500}px) rotate(${(1 - e) * -9}deg) translate(${jx}px, ${jy}px) rotate(${-1.1 + jr}deg)`,
      filter: "drop-shadow(0 20px 22px rgba(0,0,0,.35))" }}>
      {x > 0 ? exitPieces(ex, x, 7, (st, key) => <div key={key} style={{ position: "absolute", inset: 0, ...st }}>{sheet}</div>) : sheet}
    </div>
  );
};
/** word / phrase in 1-2 balanced lines sized for the page */
const PageWord: React.FC<{ txt: string; max?: number }> = ({ txt, max = 150 }) => {
  const f = fitWord(txt, max, 750);
  return <div style={{ fontSize: f.size, lineHeight: 1.04 }}>{f.lines.map((l, n) => <div key={n}>{l}</div>)}</div>;
};
const hiSize = (s: string, a: number, b: number, c: number) => (s.length <= 12 ? a : s.length <= 24 ? b : c);
const plain = (s: unknown) => String(s ?? "").replace(/<\/?b>/g, "");

// ---------------- one segment's card: ONLY the key line (the captions already carry everything spoken) ----------------
// Text stays small and high (y ~190-480) so the characters and their effects own the frame.
const SegCard: React.FC<{ s: Seg; i: number; t: number; data: Data }> = ({ s, i, t, data }) => {
  const d = s.display ?? {}, c = s.cues;
  const a = i ? s.start - 0.08 : 0;
  const se = s.scene[1], out = s.type === "outro" ? 0 : clamp01((t - (se - 0.5)) / 0.5);
  const ex = EXITS[i % EXITS.length];
  const big = (txt: string, max = 120, w = 860) => Math.min(max, Math.floor(w / (Math.max(...txt.split(" ").map((x) => x.length), 4) * 0.56)));
  switch (s.type) {
    case "hook": { // one clean title rising in (white, ink outline, a yellow bar drawing under it), then the Hindi hook line
      const title = String(d.title ?? data.word).toUpperCase(), words = title.split(" ");
      const size = Math.min(150, Math.floor(860 / (Math.max(...words.map((w) => w.length)) * 0.64)), words.length > 1 ? 120 : 999);
      const bar = easeOut((t - 0.35) / 0.45), sub = c.sub ?? 1;
      return (
        <Zone ex={ex} out={out} top={180}>
          <In t={t} t0={0.05} from="up"><div style={{ textAlign: "center" }}>
            <Outline size={size} style={{ letterSpacing: 1 }}><span style={{ backgroundImage: `linear-gradient(${HL}, ${HL})`, backgroundRepeat: "no-repeat", backgroundSize: `${bar * 100}% 30%`, backgroundPosition: "0 88%" }}>{title}</span></Outline>
          </div></In>
          {d.subtitle && t >= sub - 0.1 && <In t={t} t0={sub - 0.1} from="up"><div className="nb" style={{ ...card, fontSize: 50, fontWeight: 800, padding: "8px 32px 4px", textAlign: "center" }}><Rich s={d.subtitle} /></div></In>}
        </Zone>
      );
    }
    case "intro": { // the word un-blurs on its reveal (+ pronunciation for single words)
      const w = String(d.word ?? data.word), reveal = c.reveal ?? a + 1.2, blur = 26 * (1 - smooth((t - reveal + 0.05) / 0.4));
      return (
        <Zone ex={ex} out={out}>
          {t >= reveal - 0.5 && <In t={t} t0={reveal - 0.5}><div className="nb" style={{ ...card, textAlign: "center", padding: "14px 40px 18px" }}>
            <WordLines txt={w} max={110} color={BLUE_PEN} style={{ filter: `blur(${blur}px)`, transform: `scale(${0.94 + 0.06 * easeOut((t - reveal) / 0.3)})` }} />
            {data.kind !== "phrase" && d.pron && t >= (c.when ?? 1e9) - 0.08 && <In t={t} t0={c.when - 0.08} from="up"><div style={{ display: "flex", alignItems: "center", gap: 14, justifyContent: "center" }}><Icon kind="spk" size={56} /><div style={{ fontSize: 52, fontWeight: 800 }}>{d.pron}</div></div></In>}
          </div></In>}
        </Zone>
      );
    }
    case "meaning": { // the full-screen explain page: the word, then its Hindi meaning
      const m = c.m ?? a + 1.5, sp = explainSpan(s, i)!, mt = plain(d.meaning_hi);
      return (<FullPage t={t} tin={sp.tin} tout={sp.tout} ex={ex}>
        <Write t={t} t0={sp.tin + 0.3} dur={0.3} style={{ fontSize: 42, color: RED_PEN, letterSpacing: 3 }}>मतलब</Write>
        <Write t={t} t0={sp.tin + 0.4} dur={wDur(data.word)} style={{ color: BLUE_PEN }}><PageWord txt={data.word} max={120} /></Write>
        <Write t={t} t0={m - 0.05} dur={wDur(mt)} style={{ fontSize: hiSize(mt, 130, 104, 82), lineHeight: 1.2, marginTop: 14 }}>= <Rich s={`<b>${mt}</b>`} t0={m + 0.4} /></Write>
      </FullPage>);
    }
    case "example": { // the English sentence (word highlighted, bumps when said) + what it means in Hindi underneath
      const q = c.q ?? a + 0.4, hit = c.hit ?? q + 1, hi = c.hi ?? hit + 1.5, en = String(d.en ?? "");
      const parts = markParts(en, data.word, d.mark), lit = t >= hit - 0.08;
      const bump = 1 + 0.04 * Math.sin(Math.PI * clamp01((t - hit) / 0.4));
      const fs = en.length > 46 ? 50 : en.length > 30 ? 56 : 64;
      return (
        <Zone ex={ex} out={out} top={180}>
          {t >= q - 0.1 && <In t={t} t0={q - 0.1} from="up"><div className="nb" style={{ ...card, padding: "14px 34px 10px", textAlign: "center", maxWidth: 940 }}>
            <div style={{ fontSize: fs, fontWeight: 800, lineHeight: 1.25 }}>{parts.map(([x, m], k) => m
              ? <span key={k} style={{ display: "inline-block", backgroundImage: `linear-gradient(${HL}, ${HL})`, backgroundRepeat: "no-repeat", backgroundSize: `${clamp01((t - hit + 0.08) / 0.3) * 100}% 44%`, backgroundPosition: "0 86%", padding: "0 8px", transform: `scale(${lit ? bump : 1})`, color: BLUE_PEN }}>{x}</span>
              : <span key={k}>{x}</span>)}</div>
            {t >= hi - 0.1 && d.hi && <In t={t} t0={hi - 0.1} from="up"><div style={{ marginTop: 8, paddingTop: 8, borderTop: `3px dashed ${NAVY}33`, fontSize: 44, fontWeight: 700, color: PENCIL, lineHeight: 1.3 }}><Rich s={d.hi} t0={hi + 0.3} /></div></In>}
          </div></In>}
        </Zone>
      );
    }
    case "story": { // removed: no small where/when chips
      if (d.scene !== undefined) return null;
      return (<Zone ex={ex} out={out} top={190}><In t={t} t0={s.scene[0] + 0.15} from="up"><div className="nb" style={{ display: "flex", alignItems: "center", gap: 12, ...paperBg("#fffdf4", 1000), borderRadius: 6, boxShadow: "0 10px 18px rgba(0,0,0,.28)", padding: "8px 34px 0 30px", fontSize: 50, fontWeight: 700, color: NAVY, transform: "rotate(-2deg)" }}>
        <svg width="44" height="56" viewBox="0 0 44 56"><path d="M22 53 C10 36 4 28 4 19 a18 18 0 0 1 36 0 c0 9 -6 17 -18 34 z" fill={RED_PEN} /><circle cx="22" cy="19" r="7" fill="#fff" /></svg>
        <Rich s={d.scene} /></div></In></Zone>);
    }
    case "freeze": { // ⏸ "रुको!" -> the word (big) -> its Hindi meaning; the picture behind is the frozen story moment
      const reveal = c.reveal ?? a + 1.0, m = c.m ?? reveal + 1.2, w = String(d.word ?? data.word);
      const bump = 1 + 0.04 * Math.sin(Math.PI * clamp01((t - reveal) / 0.4));
      // "रुको!" slip on the frozen picture, then the ONE full-screen page that explains the word / phrase
      const sp = explainSpan(s, i)!, mt = plain(d.meaning_hi), sm = c.simple ?? m + 0.9;
      return (<>
        {t < sp.tin && <Zone out={0} top={150}>{t >= a + 0.7 && <In t={t} t0={a + 0.7} kind="slap"><Chip bg={RED} color="#fff" size={62} rot={-4}>{d.stop ?? "रुको!"}</Chip></In>}</Zone>}
        <FullPage t={t} tin={sp.tin} tout={sp.tout} ex={ex}>
          <Write t={t} t0={sp.tin + 0.3} dur={0.3} style={{ fontSize: 42, color: RED_PEN, letterSpacing: 3 }}>{data.kind === "phrase" ? "PHRASE OF THE DAY" : "WORD OF THE DAY"}</Write>
          <Write t={t} t0={reveal - 0.05} dur={wDur(w)}><PageWord txt={w} max={150} /></Write>
          {d.pron && <Write t={t} t0={reveal + 0.4} dur={0.3} style={{ display: "flex", alignItems: "center", gap: 14, fontSize: 50, color: BLUE_PEN }}><Icon kind="spk" size={52} />{d.pron}</Write>}
          {mt && <Write t={t} t0={m - 0.05} dur={wDur(mt)} style={{ fontSize: hiSize(mt, 110, 92, 74), lineHeight: 1.2, marginTop: 14 }}>= <Rich s={`<b>${mt}</b>`} t0={m + 0.35} /></Write>}
          {d.simple && <Write t={t} t0={sm - 0.1} dur={0.45} style={{ fontSize: 50, color: PENCIL, lineHeight: 1.25 }}><Rich s={d.simple} hi={HL_GREEN} t0={sm + 0.3} /></Write>}
          {d.en_meaning && <Write t={t} t0={sm + 0.3} dur={0.45} style={{ fontSize: 46, color: RED_PEN, lineHeight: 1.25 }}>{d.en_meaning}</Write>}
        </FullPage>
      </>);
    }
    case "quiz": { // question, A/B(/C) options popping as they are read, then the right one lights up (ticks = sound only)
      const opts: string[] = d.options ?? [], ot: number[] = c.opts ?? [], ans = c.ans ?? a + 5, right = Number(c.right ?? 0);
      const done = t >= ans - 0.08;
      return (
        <Zone ex={ex} out={out} top={180}>
          <In t={t} t0={c.q ?? a}><div className="nb" style={{ ...card, fontSize: 56, fontWeight: 800, padding: "14px 34px 8px", textAlign: "center", lineHeight: 1.3, position: "relative" }}>
            <Rich s={d.q ?? "सही जवाब?"} />
          </div></In>
          <div style={{ display: "flex", flexDirection: "column", gap: 18, alignItems: "stretch", minWidth: 640 }}>
            {opts.map((o, k) => {
              const t0 = (ot[k] ?? a + 0.8 * (k + 1)) - 0.1;
              if (t < t0) return null;
              const ok = k === right, bg = done ? (ok ? "#e3f8e4" : "#f1eff3") : "#fffdf4";
              const sc = done && ok ? 1 + 0.03 * easeOut((t - ans + 0.08) / 0.3) : 1;
              return <In key={k} t={t} t0={t0} from="left"><div style={{ display: "flex", alignItems: "center", gap: 18, ...paperBg(bg, 1000), borderRadius: 6, boxShadow: "0 10px 18px rgba(0,0,0,.28)", padding: "6px 26px 0 32px", transform: `scale(${sc})`, opacity: done && !ok ? 0.6 : 1 }}>
                <div style={{ width: 64, height: 64, flex: "none", borderRadius: 999, border: `5px solid ${[RED_PEN, BLUE_PEN, GREEN_PEN][k % 3]}`, color: [RED_PEN, BLUE_PEN, GREEN_PEN][k % 3], fontSize: 40, fontWeight: 800, display: "flex", alignItems: "center", justifyContent: "center", lineHeight: 1 }}>{"ABC"[k]}</div>
                <span style={{ fontSize: o.length > 18 ? 46 : 54, fontWeight: 800, textDecoration: done && !ok ? `line-through 7px ${RED_PEN}` : "none", color: done && ok ? GREEN_PEN : NAVY }}>{o}</span>
              </div></In>;
            })}
          </div>
          {d.why && t >= (c.why ?? ans + 0.8) - 0.1 && <In t={t} t0={(c.why ?? ans + 0.8) - 0.1} from="up"><div className="nb" style={{ ...card, ...tinted("#eafbea"), fontSize: 44, fontWeight: 800, padding: "24px 30px 4px", textAlign: "center", maxWidth: 900, lineHeight: 1.3 }}><Rich s={d.why} hi={HL_GREEN} t0={(c.why ?? ans + 0.8) + 0.3} /></div></In>}
        </Zone>
      );
    }
    case "mistake": { // the wrong word shakes and gets struck out, then the right word replaces it (one card)
      const right = t >= c.right - 0.12, shake = t > c.galat && t < c.galat + 0.45 ? 18 * Math.sin((t - c.galat) * 60) : 0;
      const wrongW = String(d.wrong_word ?? d.wrong ?? ""), rightW = String(d.right_word ?? d.right ?? "");
      return (
        <Zone ex={ex} out={out}>
          {t >= c.wrong - 0.1 && !right && <In t={t} t0={c.wrong - 0.1}><div className="nb" style={{ ...card, ...tinted("#ffece8"), display: "flex", alignItems: "center", gap: 20, padding: "10px 36px", transform: `translateX(${shake}px)` }}>
            <Icon kind="x" size={80} /><span style={{ fontSize: big(wrongW, 96, 700), fontWeight: 800, color: t >= c.galat ? RED_PEN : NAVY, textDecoration: t >= c.galat ? `line-through 9px ${RED_PEN}` : "none" }}>{wrongW}</span></div></In>}
          {right && <In t={t} t0={c.right - 0.12}><div className="nb" style={{ ...card, ...tinted("#eafbea"), display: "flex", alignItems: "center", gap: 20, padding: "10px 36px" }}>
            <Icon kind="ok" size={80} /><span style={{ fontSize: big(rightW, 96, 700), fontWeight: 800, color: GREEN_PEN }}>{rightW}</span></div></In>}
        </Zone>
      );
    }
    case "literal": { // removed: no small literal/real cards
      if (1 > 0) return null;
      const real = t >= c.real - 0.1;
      return (
        <Zone ex={ex} out={out}>
          {t >= c.lit - 0.1 && !real && <In t={t} t0={c.lit - 0.1}><div className="nb" style={{ ...card, ...tinted("#f6f1f8"), fontSize: 62, fontWeight: 800, padding: "12px 36px" }}><span style={{ color: RED_PEN }}>✕ </span><Rich s={d.literal} /></div></In>}
          {real && <In t={t} t0={c.real - 0.1}><div className="nb" style={{ ...card, ...tinted("#eafbea"), fontSize: 66, fontWeight: 800, padding: "12px 36px" }}><span style={{ color: GREEN_PEN }}>✓ </span><Rich s={d.real} hi={HL_GREEN} t0={c.real + 0.3} /></div></In>}
        </Zone>
      );
    }
    case "usage": { // just the forms, popping as they are said
      const forms: string[] = d.forms ?? [], ft: number[] = c.forms ?? [];
      return (
        <Zone ex={ex} out={out}>
          <div style={{ display: "flex", gap: 22, justifyContent: "center", flexWrap: "wrap" }}>
            {forms.map((f, k) => t >= (ft[k] ?? 1e9) - 0.08 && <In key={k} t={t} t0={ft[k] - 0.08}><Chip bg={[YEL, "#ffb3c7", "#b6f0c0", "#cfe9ff"][k % 4]} rot={k % 2 ? 4 : -4} size={64}>{f}</Chip></In>)}
          </div>
        </Zone>
      );
    }
    case "synonyms": { // chips in a row, the classy one glows with PRO
      const items: string[] = d.items ?? [], it: number[] = c.items ?? [], star = String(d.highlight ?? "").toLowerCase();
      return (
        <Zone ex={ex} out={out}>
          <div style={{ display: "flex", gap: 20, justifyContent: "center", flexWrap: "wrap" }}>
            {items.map((x, k) => {
              const isStar = x.toLowerCase() === star, t0 = (it[k] ?? a + 0.6 * (k + 1)) - 0.08;
              const glow = 1;
              return t >= t0 && <In key={k} t={t} t0={t0}><div style={{ position: "relative", transform: `scale(${glow})` }}><Chip bg={isStar ? YEL : PAPER} rot={k % 2 ? 3 : -3} size={x.length > 16 ? 48 : 58}>{x}</Chip>
                {isStar && <span style={{ position: "absolute", top: -26, right: -18, background: RED, color: "#fff", fontSize: 30, fontWeight: 800, borderRadius: 14, padding: "0 12px", }}>PRO</span>}</div></In>;
            })}
          </div>
        </Zone>
      );
    }
    case "outro": {
      // story Shorts end on a "save this" card: word = meaning (+ the first example). display.recap: false turns it off
      const fzd = data.segments.find((x) => x.type === "freeze")?.display, ex0 = data.segments.find((x) => x.type === "example")?.display;
      const rc = d.recap === false ? null : typeof d.recap === "object" ? d.recap : fzd ? {} : null;
      const recap = rc ? { label: rc.label ?? "याद रखो", word: rc.word ?? fzd?.word ?? data.word, meaning: rc.meaning ?? fzd?.meaning_hi ?? "", ex: rc.example ?? ex0?.en } : null;
      const pulse = t > c.sub + 0.4 ? 1 + 0.02 * Math.sin((t - c.sub) * 5) : 1, bell = 0;
      return (
        <Zone out={0} top={170}>
          {recap && <In t={t} t0={s.scene[0] + 0.1}><div className="nb" style={{ ...card, padding: "10px 32px 10px", textAlign: "center", maxWidth: 920 }}>
            <Chip bg={RED} color="#fff" size={34} rot={-3}>{recap.label}</Chip>
            <div style={{ fontSize: 60, fontWeight: 800, marginTop: 6, lineHeight: 1.2 }}><span style={{ color: BLUE_PEN }}>{recap.word}</span> = <Rich s={`<b>${recap.meaning}</b>`} /></div>
            {recap.ex && <div style={{ fontSize: 40, fontWeight: 700, color: PENCIL, marginTop: 4 }}>{recap.ex}</div>}
          </div></In>}
          {d.comment && t >= (c.cm ?? a + 0.3) - 0.1 && <In t={t} t0={(c.cm ?? a + 0.3) - 0.1} from="up"><div className="nb" style={{ position: "relative", ...paperBg("#fffdf4"), borderRadius: 6, boxShadow: "0 10px 18px rgba(0,0,0,.28)", padding: "14px 34px 4px 52px", fontSize: 54, fontWeight: 700, color: NAVY, textAlign: "center" }}>
            <Rich s={d.comment} /></div></In>}
          {t >= c.sub - 0.15 && <In t={t} t0={c.sub - 0.15}><div style={{ fontFamily: FONT, background: "#fffdf4", color: RED_PEN, border: `8px solid ${RED_PEN}`, outline: `3px solid ${RED_PEN}`, outlineOffset: 7, borderRadius: 16, boxShadow: "0 12px 20px rgba(0,0,0,.28)", fontSize: 70, fontWeight: 800, letterSpacing: 3, padding: "8px 46px 2px", transform: `rotate(-5deg) scale(${pulse})`, display: "flex", alignItems: "center", gap: 18 }}>
            SUBSCRIBE <svg width="66" height="66" viewBox="0 0 100 100" style={{ transform: `rotate(${bell}deg)` }}><path d="M50 12 c-18 0 -28 14 -28 32 v18 l-10 12 h76 l-10 -12 v-18 c0 -18 -10 -32 -28 -32 z M40 80 a10 10 0 0 0 20 0" fill="none" stroke={RED_PEN} strokeWidth="7" strokeLinejoin="round" /></svg></div></In>}
        </Zone>
      );
    }
    default:
      return (<Zone ex={ex} out={out}><In t={t} t0={a}><Outline size={90} color={YEL}>{d.title}</Outline></In></Zone>);
  }
};

export const Cards: React.FC<{ data: Data; t: number }> = ({ data, t }) => (
  <AbsoluteFill>
    <TimeCtx.Provider value={t}>
      {data.segments.map((s, i) => (t >= s.scene[0] && t < s.scene[1] + 1e-3) ? <SegCard key={s.id} s={s} i={i} t={t} data={data} /> : null)}
    </TimeCtx.Provider>
  </AbsoluteFill>
);

// ---------------- HUD: progress bar + a small channel pill (nothing else on screen) ----------------
export const Hud: React.FC<{ data: Data; t: number }> = ({ data, t }) => (
  <AbsoluteFill style={{ fontFamily: FONT }}>
    <div style={{ position: "absolute", left: 0, top: 0, height: 12, width: `${(100 * t) / data.total}%`, background: HL, borderBottom: `3px solid ${NAVY}` }} />
    <div style={{ position: "absolute", left: 44, top: 84, display: "flex", alignItems: "center", gap: 10, ...paperBg("#fffdf4", 1000), borderRadius: 6, padding: "4px 22px 0 26px", boxShadow: "0 8px 14px rgba(0,0,0,.25)", transform: "scale(.85) rotate(-2deg)", transformOrigin: "left top" }}>
      <div style={{ width: 50, height: 50, borderRadius: 999, background: ORG, color: "#fff", fontSize: 32, fontWeight: 800, display: "flex", alignItems: "center", justifyContent: "center", lineHeight: 1 }}>{data.channel.trim()[0]?.toUpperCase()}</div>
      <div style={{ fontFamily: HAND, fontSize: 34, fontWeight: 700, color: NAVY }}>{data.channel}</div>
    </div>
  </AbsoluteFill>
);
