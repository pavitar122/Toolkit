// Four high-CTR Shorts thumbnails (1080x1920). What makes people tap: ONE big expressive face (tight close-up,
// blurred background), 2-4 huge words, strong contrast, a curiosity gap or a visible contrast (wrong vs right,
// before vs after). The faces come from the Short itself: thumbMoments() scores every acted reaction (tears and
// shock first) and each design gets its own close-up camera on that moment (acting.ts CamOverride).
// Look: the same notebook paper as the cards (ruled page torn along its edge, taped slips, Kalam handwriting,
// highlighter, red / green pen). Every text is MEASURED and broken into the lines that let it be written biggest.
//   1 word + face      the word highlighted on a torn page, the Hindi meaning on a yellow note, the strongest face
//   2 curiosity        a yellow torn page: the word + "का मतलब?" underlined in red pen, over a shocked face
//   3 wrong vs right   a checked notebook page: the wrong one struck out, the right one ticked, over a worried face
//   4 before / after   the picture torn across: the mistake face (hook line) on top, the happy face (WORD = meaning) below
// Text stays inside x 60-1020 and y 140-1650 (Shorts UI covers the bottom). Override texts in script.json
// "thumbnail": title, meaning, question, mistake_title, hook, after.
import React from "react";
import { AbsoluteFill } from "remotion";
import type { Data } from "./data";
import { castOf } from "./acting";
import { NAVY, HAND, TAPE_CLIP, paperBg, jag } from "./cards";

export type Moment = { seg: number; member: number; who: string; t: number; expr: string; score: number; neg: boolean };
const EMO: Record<string, number> = { pained: 10, shock: 9, laugh: 8, dazed: 7, nervous: 6, relief_open: 6, grin: 5, stern: 5, lick: 4, whistle: 4, relief: 4, smile_closed: 3, smile: 2 };
const NEG = new Set(["pained", "shock", "nervous", "dazed", "stern", "whistle"]);
const POS = new Set(["laugh", "grin", "relief_open", "relief", "smile_closed", "smile"]);

/** every acted face in the story / hook / examples, scored by how strongly it reads (tears / food on the face +3) */
export const thumbMoments = (data: Data) => {
  const all: Moment[] = [];
  data.segments.forEach((s, si) => {
    if (!["hook", "story", "example", "literal", "mistake"].includes(s.type)) return;
    const { cast } = castOf(s);
    cast.forEach((m, k) => {
      const rs = [...(m.react ?? [])].sort((a, b) => a.t - b.t);
      const faceFx = (t: number) => rs.some((r) => r.t <= t && (r.fx === "tears" || r.fx === "crumbs"));
      const add = (expr: string | undefined, t: number) => {
        if (!expr || !EMO[expr]) return;
        const tt = Math.min(s.scene[1] - 0.05, t);
        all.push({ seg: si, member: k, who: m.who, t: tt, expr, neg: NEG.has(expr), score: EMO[expr] + (faceFx(tt) ? 3 : 0) + (s.type === "hook" || s.type === "story" ? 1 : 0) });
      };
      add(m.expr, s.scene[0] + 0.4);
      for (const r of rs) add(r.expr, r.t + 0.35);
    });
  });
  all.sort((a, b) => b.score - a.score);
  const fallback: Moment = { seg: 0, member: 0, who: "", t: 0.6, expr: "neutral", score: 0, neg: false };
  // the 4 designs pick their faces TOGETHER: never the same moment twice, a new person scores +6, a new scene +3,
  // a new expression +2, so a Short with one expressive hero still gives 4 different pictures
  const used: Moment[] = [];
  const same = (a: Moment, b: Moment) => a.seg === b.seg && a.member === b.member && Math.abs(a.t - b.t) < 0.8;
  const pick = (want?: (m: Moment) => boolean): Moment => {
    const pool = all.filter((m) => !used.some((u) => same(u, m)));
    const fits = want ? pool.filter(want) : pool;
    const cands = fits.length ? fits : pool.length ? pool : all;
    let bestM = cands[0] ?? fallback, bestV = -1e9;
    for (const m of cands) {
      const v = m.score + (used.some((u) => u.who === m.who) ? 0 : 6) + (used.some((u) => u.seg === m.seg) ? 0 : 3) + (used.some((u) => u.expr === m.expr) ? 0 : 2);
      if (v > bestV) { bestV = v; bestM = m; }
    }
    used.push(bestM);
    return bestM;
  };
  const SURPRISE = ["shock", "dazed", "nervous"];
  const best = pick();                                                  // 1: the strongest face
  const shock = pick((m) => SURPRISE.includes(m.expr));                 // 2: curiosity, a surprised face
  const neg = pick((m) => m.neg);                                       // 3: wrong vs right, a worried face
  const pos = pick((m) => POS.has(m.expr));                             // 4 bottom: the happy "after" face
  const before = pick((m) => m.neg);                                    // 4 top: another "before" face
  return { best, shock, neg, pos, before, other: shock };
};
export type Moments = ReturnType<typeof thumbMoments>;

const strip = (s?: string) => String(s ?? "").replace(/<[^>]+>/g, "").trim();

// ---------------- text that fills its space (measured, not guessed) ----------------
let ruler: CanvasRenderingContext2D | null = null;
const widthAt100 = (s: string) => {
  ruler = ruler ?? document.createElement("canvas").getContext("2d")!;
  ruler.font = "700 100px Kalam, 'Baloo 2', 'Nirmala UI', sans-serif";
  return ruler.measureText(s).width;
};
const LH = 1.12;
/** break txt into 1..maxLines lines so that it can be written as big as possible inside w x h px */
const layout = (txt: string, w: number, h: number, max: number, maxLines = 3) => {
  const words = txt.split(/\s+/).filter(Boolean);
  let best = { lines: [txt], size: 0 };
  const tryLines = (lines: string[]) => {
    const size = Math.floor(Math.min(max, (w / Math.max(...lines.map(widthAt100), 1)) * 100, h / (lines.length * LH)));
    if (size > best.size) best = { lines, size };
  };
  const split = (from: number, left: number, acc: string[]) => {
    if (left === 1) { tryLines([...acc, words.slice(from).join(" ")]); return; }
    for (let k = from + 1; k <= words.length - left + 1; k++) split(k, left - 1, [...acc, words.slice(from, k).join(" ")]);
  };
  for (let n = 1; n <= Math.min(maxLines, words.length); n++) split(0, n, []);
  return best;
};

// ---------------- paper ----------------
const YEL_HL = "rgba(255,221,51,.95)", GRN_HL = "rgba(140,236,170,.95)", RED_PEN = "#d6322a", GREEN_PEN = "#17703a";
/** handwriting that fills w x h; hl = highlighter colour behind every line */
const Hand: React.FC<{ txt: string; w: number; h: number; max?: number; lines?: number; color?: string; hl?: string; align?: "left" | "center"; strike?: boolean }> =
  ({ txt, w, h, max = 260, lines = 3, color = NAVY, hl, align = "center", strike }) => {
    const f = layout(txt, w - (hl ? 36 : 0), h, max, lines);
    return (
      <div style={{ fontFamily: HAND, fontWeight: 700, fontSynthesis: "none", fontSize: f.size, lineHeight: LH, color, textAlign: align, whiteSpace: "nowrap" } as React.CSSProperties}>
        {f.lines.map((l, k) => (
          <div key={k}><span style={{ position: "relative", display: "inline-block", padding: hl ? "0 18px" : 0,
            backgroundImage: hl ? `linear-gradient(${hl}, ${hl})` : undefined, backgroundRepeat: "no-repeat", backgroundSize: "100% 46%", backgroundPosition: "0 72%" }}>{l}
            {strike && <svg viewBox="0 0 100 100" preserveAspectRatio="none" style={{ position: "absolute", left: "-4%", top: 0, width: "108%", height: "100%" }}>
              <path d="M2 58 L98 34" stroke={RED_PEN} strokeWidth="13" strokeLinecap="round" vectorEffect="non-scaling-stroke" /></svg>}
          </span></div>
        ))}
      </div>
    );
  };
/** a torn line from right to left at height y (px), for clip-paths */
const tornX = (seed: number, y: number, amp: number) => {
  const n = 26;
  return jag(seed, n, amp).map((d, k) => `${(102 - (k * 104) / n).toFixed(1)}% ${y + d}px`).join(", ");
};
const TORN_SHADOW = "drop-shadow(0 16px 16px rgba(10,8,24,.45))";
/** ruled page filling the top of the picture down to y = h, torn along its bottom edge (white paper fibre shows) */
const TornPage: React.FC<{ h: number; tint?: string; seed?: number }> = ({ h, tint = "#fffdf4", seed = 3 }) => (
  <div style={{ position: "absolute", inset: 0, filter: TORN_SHADOW }}>
    <div style={{ position: "absolute", inset: 0, background: "#fff", clipPath: `polygon(0 0, 100% 0, ${tornX(seed + 4, h + 18, 13)})` }} />
    <div style={{ position: "absolute", inset: 0, ...paperBg(tint, 92), backgroundPosition: "0 0, 24px 0, 0 40px", clipPath: `polygon(0 0, 100% 0, ${tornX(seed, h, 15)})` }} />
  </div>
);
/** a taped slip with handwriting; w x h is the writing space */
const Slip: React.FC<{ txt: string; txt2?: string; w: number; h: number; tint?: string; color?: string; rot?: number; max?: number; lines?: number }> =
  ({ txt, txt2, w, h, tint = "#fff3a8", color = NAVY, rot = -2, max = 170, lines = 2 }) => (
    <div style={{ position: "relative", transform: `rotate(${rot}deg)`, ...paperBg(tint, 1000), borderRadius: 6, boxShadow: "0 16px 26px rgba(10,8,24,.42)", padding: "30px 44px 12px 56px" }}>
      <div style={{ position: "absolute", width: 210, height: 60, left: "50%", marginLeft: -105, top: -32, background: "rgba(255,228,130,.9)", clipPath: TAPE_CLIP, transform: "rotate(-3deg)" }} />
      <Hand txt={txt} w={w} h={h} max={max} lines={lines} color={color} />
      {txt2 && <Hand txt={txt2} w={w} h={h} max={max} lines={1} color={GREEN_PEN} />}
    </div>
  );
/** punchier picture + a soft vignette for the 3D frame */
const Pic: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill style={{ filter: "saturate(1.22) contrast(1.07) brightness(1.04)" }}>
    {children}
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 60%, transparent 55%, rgba(20,10,28,.36) 100%)" }} />
  </AbsoluteFill>
);
const Mark: React.FC<{ ok: boolean; size: number }> = ({ ok, size }) => (
  <svg width={size} height={size} viewBox="0 0 100 100" style={{ flex: "none" }}>
    <path d={ok ? "M12 54 L40 82 L90 16" : "M18 18 L82 82 M82 18 L18 82"} stroke={ok ? GREEN_PEN : RED_PEN} strokeWidth="16" strokeLinecap="round" strokeLinejoin="round" fill="none" />
  </svg>
);
const stack = (top: number, gap: number): React.CSSProperties => ({ position: "absolute", top, left: 60, right: 60, display: "flex", flexDirection: "column", alignItems: "center", gap });

type SceneFn = (m: Moment, faceY: number, dist?: number) => React.ReactNode;

export const ThumbArt: React.FC<{ data: Data; kind: number; mo: Moments; scene: SceneFn }> = ({ data, kind, mo, scene }) => {
  const th = (data.thumbnail ?? {}) as Record<string, string>, seg = (type: string) => data.segments.find((s) => s.type === type);
  const word = String(th.title ?? data.word).toUpperCase();
  const meaning = strip(th.meaning ?? seg("freeze")?.display.meaning_hi ?? seg("meaning")?.display.meaning_hi ?? seg("literal")?.display.real);
  const hookLine = strip(th.hook ?? seg("hook")?.display.subtitle) || "ये गलती मत करना!";
  const qz = seg("quiz"), qd = qz?.display, qr = Number(qz?.cues.right ?? 0);
  const mis = seg("mistake")?.display;
  const wrong = strip(mis?.wrong_word ?? mis?.wrong ?? (qd && qd.options?.length > 1 ? qd.options[qr ? 0 : 1] : ""));
  const right = strip(mis?.right_word ?? mis?.right ?? (qd && qd.options?.length > 1 ? qd.options[qr] : data.word));

  if (kind === 1) return ( // the word on a torn page, its meaning on a yellow note, the strongest face
    <AbsoluteFill>
      <Pic>{scene(mo.best, 1370, 2.35)}</Pic>
      <TornPage h={590} seed={3} />
      <div style={{ ...stack(140, 0), height: 400, justifyContent: "center" }}><Hand txt={word} w={930} h={400} hl={YEL_HL} /></div>
      {meaning && <div style={stack(590, 0)}><Slip txt={meaning} w={760} h={150} max={140} lines={1} color={RED_PEN} rot={-3} /></div>}
    </AbsoluteFill>
  );
  if (kind === 2) { // curiosity gap: the word + "का मतलब?" in red pen on a yellow page over a shocked face
    const q = strip(th.question).replace(new RegExp(data.word.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "i"), "").trim() || "का मतलब?";
    return (
      <AbsoluteFill>
        <Pic>{scene(mo.shock, 1330, 2.2)}</Pic>
        <TornPage h={700} tint="#ffe873" seed={11} />
        <div style={{ ...stack(140, 14), height: 530, justifyContent: "center" }}>
          <Hand txt={word} w={930} h={300} max={190} lines={2} />
          <div style={{ position: "relative" }}>
            <Hand txt={q} w={900} h={210} max={190} lines={1} color={RED_PEN} />
            <svg viewBox="0 0 100 20" preserveAspectRatio="none" style={{ position: "absolute", left: 0, bottom: -14, width: "100%", height: 34 }}>
              <path d="M1 9 Q 30 2 99 6 M8 16 Q 50 9 92 14" stroke={RED_PEN} strokeWidth="9" strokeLinecap="round" fill="none" vectorEffect="non-scaling-stroke" /></svg>
          </div>
        </div>
      </AbsoluteFill>
    );
  }
  if (kind === 3) { // wrong vs right, marked like a checked notebook
    const title = strip(th.mistake_title) || "ये गलती मत करना!";
    const row = (txt: string, ok: boolean) => (
      <div style={{ display: "flex", alignItems: "center", gap: 34, width: 900 }}>
        <Mark ok={ok} size={130} />
        <Hand txt={txt} w={730} h={170} max={150} lines={2} align="left" color={ok ? GREEN_PEN : NAVY} hl={ok ? GRN_HL : undefined} strike={!ok} />
      </div>
    );
    return (
      <AbsoluteFill>
        <Pic>{scene(mo.neg, 1420, 2.5)}</Pic>
        <TornPage h={760} seed={19} />
        <div style={{ ...stack(140, 22), height: 580, justifyContent: "center" }}>
          <Hand txt={title} w={930} h={180} max={150} lines={2} color={RED_PEN} />
          {wrong && row(wrong, false)}
          {right && row(right, true)}
        </div>
      </AbsoluteFill>
    );
  }
  // 4: before / after - the picture is torn across: the mistake face on top, the happy face below
  const after = strip(th.after);
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", left: 0, top: 560, width: 1080, height: 1360, overflow: "hidden" }}>
        <div style={{ position: "absolute", left: 0, top: 10, width: 1080, height: 1920 }}><Pic>{scene(mo.pos, 1010, 3.0)}</Pic></div>
      </div>
      <div style={{ position: "absolute", inset: 0, filter: TORN_SHADOW }}>
        <div style={{ position: "absolute", inset: 0, background: "#fff", clipPath: `polygon(0 0, 100% 0, ${tornX(31, 972, 16)})` }} />
        <div style={{ position: "absolute", inset: 0, clipPath: `polygon(0 0, 100% 0, ${tornX(27, 942, 15)})` }}>
          <div style={{ position: "absolute", left: 0, top: -300, width: 1080, height: 1920 }}><Pic>{scene(mo.before, 1010, 3.0)}</Pic></div>
        </div>
      </div>
      <div style={stack(130, 0)}><Slip txt={hookLine} w={820} h={190} max={130} lines={2} tint="#fffdf4" color={RED_PEN} rot={-2} /></div>
      <div style={stack(985, 0)}>{after ? <Slip txt={after} w={800} h={210} max={120} lines={2} tint="#c9f5d3" rot={1.5} />
        : <Slip txt={word} txt2={meaning ? `= ${meaning}` : undefined} w={800} h={130} max={112} lines={1} tint="#c9f5d3" rot={1.5} />}</div>
    </AbsoluteFill>
  );
};
