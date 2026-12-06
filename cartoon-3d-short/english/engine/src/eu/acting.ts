// Acting + camera per segment: who stands where, which face they pull on which spoken word, which effect pops,
// who walks where, and the camera (cut per segment, cut to a close-up on a reaction, creeping push-in, punch-in on
// the key word, flip-shake kicks on impacts). Every reaction lands 0-3 frames before its word (the build resolves
// `on` words to times).
import * as THREE from "three";
import type { Expr } from "../look/toon";
import type { Data, Seg, CastMember, React, FxKind, HeldProp, Who, Shot, Place } from "./data";
import { segAt, smooth, smoother } from "./data";
import { spotOf, defaultPlace, CamPose } from "./stage";

const LEAD = 2 / 30; // reactions start 2 frames before the word

export type Pose = {
  key: string; who: Who; expr: Expr; blink: number; wave: number | null; facing: -1 | 0 | 1; sit: boolean; ice: boolean;
  x: number; y: number; z: number; size: number; sx: number; sy: number; flip: number; lean: number; prop?: HeldProp;
};
export type FxDraw = { kind: FxKind; phase: number; x: number; y: number; z: number; size: number; scale: number; alpha: number; rot: number; color?: string; text?: string };

export const HEIGHT: Record<Who, number> = { host: 1.72, girl: 1.62, boy: 1.2, man: 1.74, woman: 1.62, kid: 1.15, elder: 1.66, boss: 1.72, friend: 1.7, student: 1.2 };

/** default cast when script.json has no cartoon block for a segment (the host explains, someone acts it out) */
export const defaultCartoon = (s: Seg): { cast: CastMember[]; shot: Shot } => {
  const c = s.cues;
  switch (s.type) {
    case "hook": return { shot: "close", cast: [{ who: "host", expr: "shock", react: [{ t: c.sub ?? s.start + 0.6, expr: "grin", fx: "exclaim", jump: true, kick: true }] }] };
    case "intro": return { shot: "medium", cast: [{ who: "host", expr: "smile", react: [{ t: c.reveal ?? s.start + 1, expr: "grin", wave: true, fx: "sparkle" }, { t: c.when ?? s.start + 2.5, expr: "smile_closed" }] }] };
    case "meaning": return { shot: "medium", cast: [{ who: "host", expr: "neutral", react: [{ t: c.m ?? s.start + 1, expr: "smile_closed", fx: "bulb", jump: true }] }] };
    case "literal": return { shot: "two", cast: [{ who: "host", x: -0.55, expr: "neutral", react: [{ t: c.lit ?? s.start + 0.6, expr: "dazed", fx: "question" }, { t: c.real ?? s.start + 2.5, expr: "relief_open", fx: "tick", jump: true }] }, { who: "friend", x: 0.6, expr: "smile" }] };
    case "usage": return { shot: "medium", cast: [{ who: "host", x: -0.4, expr: "smile", prop: "book", react: (c.forms ?? []).map((t: number, i: number) => ({ t, expr: (i % 2 ? "grin" : "smile_closed") as Expr, fx: "sparkle" as FxKind })) }] };
    case "example": return { shot: "two", cast: [{ who: "girl", x: -0.6, expr: "smile", react: [{ t: c.hit ?? s.start + 1, expr: "grin", fx: "sparkle", jump: true }] }, { who: "man", x: 0.65, expr: "neutral", react: [{ t: (c.hit ?? s.start + 1) + 0.3, expr: "smile_closed" }] }] };
    case "story": return { shot: "two", cast: [{ who: "girl", x: -0.6, expr: "smile" }, { who: "boy", x: 0.6, expr: "neutral" }] };
    case "quiz": return { shot: "quiz", cast: [{ who: "student", expr: "nervous", react: [{ t: s.start + 0.2, fx: "question" }, { t: c.ans ?? s.start + 4, expr: "laugh", fx: "tick", jump: true }] }] };
    case "mistake": return { shot: "medium", cast: [{ who: "student", x: -0.55, expr: "smile", react: [{ t: c.galat ?? s.start + 2, expr: "shock", fx: "cross", shake: true, kick: true }, { t: c.right ?? s.start + 3.5, expr: "relief", fx: "tick", jump: true }] }, { who: "host", x: 0.6, expr: "neutral", react: [{ t: c.galat ?? s.start + 2, expr: "stern" }, { t: c.right ?? s.start + 3.5, expr: "grin", wave: true }] }] };
    case "synonyms": return { shot: "medium", cast: [{ who: "host", expr: "smile", react: (c.items ?? []).map((t: number, i: number, a: number[]) => ({ t, expr: (i === a.length - 1 ? "laugh" : "grin") as Expr, fx: (i === a.length - 1 ? "stars" : "sparkle") as FxKind, jump: i === a.length - 1 })) }] };
    case "outro": return { shot: "medium", cast: [{ who: "host", expr: "grin", react: [{ t: c.brand ?? s.start + 1, expr: "laugh", wave: true }, { t: c.sub ?? s.start + 2, expr: "grin", fx: "heart", wave: true, jump: true }] }] };
    default: return { shot: "medium", cast: [{ who: "host", expr: "smile" }] };
  }
};

export const castOf = (s: Seg) => {
  const d = defaultCartoon(s);
  const cast = s.cartoon?.cast?.length ? s.cartoon.cast : d.cast;
  const n = cast.length, slots = n === 1 ? [0] : n === 2 ? [-0.62, 0.62] : n === 3 ? [-1.05, 0, 1.05] : cast.map((_, i) => -1.4 + (2.8 * i) / (n - 1));
  return { cast: cast.map((m, i) => ({ ...m, x: m.x ?? slots[i] })), shot: (s.cartoon?.shot ?? d.shot) as Shot };
};

export const placeOf = (data: Data, i: number): Place => {
  const s = data.segments[i];
  return (s.cartoon?.place ?? defaultPlace(s.type, i, data)) as Place;
};
export const placeX = (data: Data, i: number) => spotOf(data, placeOf(data, i));

/** people already on screen in the previous scene at the same place (they do not spring in again: story continuity) */
const carried = (data: Data, i: number): Set<Who> => {
  let j = i - 1;
  while (j >= 0 && data.segments[j].type === "freeze") j--;
  if (j < 0 || placeOf(data, j) !== placeOf(data, i)) return new Set();
  return new Set(castOf(data.segments[j]).cast.map((m) => m.who));
};

const stateAt = (m: CastMember, t: number) => {
  const rs = [...(m.react ?? [])].sort((a, b) => a.t - b.t);
  let cur: React | null = null;
  const last: Partial<Record<"wave" | "jump" | "shake", number>> = {};
  let expr = (m.expr ?? "neutral") as Expr, prop = m.prop;
  for (const r of rs) {
    if (r.t - LEAD > t) break;
    if (r.expr || r.jump || r.shake || r.wave) cur = r;
    if (r.expr) expr = r.expr;
    if (r.prop) prop = r.prop;
    if (r.wave) last.wave = r.t - LEAD; if (r.jump) last.jump = r.t - LEAD; if (r.shake) last.shake = r.t - LEAD;
  }
  return { cur, expr, prop, last };
};

const WALK_IN = 0.9;
/** where a cast member stands at time t (walk-ins and `to` walks), and whether they are walking (direction) */
export const xAt = (m: CastMember, t: number, scene0: number): { x: number; walk: number; dir: number } => {
  const base = m.x ?? 0;
  let x = base, walk = 0, dir = 0;
  if (m.enter) {
    const from = base + (m.enter === "left" ? -3.8 : 3.8), u = (t - scene0 - 0.05) / WALK_IN;
    x = from + (base - from) * smooth(u);
    if (u < 1) { walk = Math.max(0, u); dir = Math.sign(base - from); }
  }
  for (const r of [...(m.react ?? [])].sort((a, b) => a.t - b.t)) {
    if (r.to === undefined || r.t - LEAD > t) continue;
    const dur = r.dur ?? 0.7, u = (t - r.t + LEAD) / dur, from = x;
    x = from + (r.to - from) * smooth(u);
    if (u < 1) { walk = Math.max(0, u); dir = Math.sign(r.to - from); } else { walk = 0; dir = 0; }
  }
  return { x, walk, dir };
};

const blinkAt = (t: number, seed: number) => {
  const per = 1.4 + 0.9 * Math.sin(seed * 1.7), ph = ((t + seed * 0.37) % per) / (1 / 30);
  return ph < 1 ? 0.5 : ph < 3 ? 1 : ph < 4 ? 0.5 : 0;
};

/** where the characters of segment `s` stand and how they look at time t */
export const posesAt = (data: Data, i: number, t: number, cx: number, _camX: number): Pose[] => {
  const s = data.segments[i];
  const { cast } = castOf(s);
  const keep = carried(data, i);
  return cast.map((m, k) => {
    const st = stateAt(m, t);
    const size = m.size ?? 1;
    const w = xAt(m, t, s.scene[0]);
    const x = cx + w.x, z = m.z ?? 0;
    // facing: toward the middle of the group (or the camera when alone); walking = toward where they go
    let facing = (m.facing ?? (cast.length === 1 ? 0 : w.x < 0 ? 1 : -1)) as -1 | 0 | 1;
    if (w.dir) facing = (w.dir > 0 ? 1 : -1) as -1 | 1;
    let y = 0, sx = 1, sy = 1, lean = 0, dx = 0;
    const breathe = Math.sin((t + k) * 2.4);
    sy *= 1 + 0.012 * breathe; sx *= 1 - 0.006 * breathe;
    lean += 0.025 * Math.sin((t + k * 1.3) * 1.7);                       // idle sway
    void keep;
    // walking: hop-bob and lean into the walk
    if (w.dir) { y += 0.04 * Math.abs(Math.sin(t * 11)); lean -= 0.04 * w.dir; }
    // squash-and-stretch pop on every reaction (face change)
    if (st.cur) { const u = (t - st.cur.t + LEAD) / 0.3; if (u >= 0 && u < 1) { const q = Math.sin(Math.PI * u); sy *= 1 + 0.035 * q; sx *= 1 - 0.02 * q; } }
    if (st.last.jump !== undefined) {
      const u = (t - st.last.jump) / 0.42;
      if (u >= 0 && u < 1) { y += 0.18 * Math.sin(Math.PI * u); const sq = u < 0.12 ? 1 - u / 0.12 : 0; sy *= 1 - 0.04 * sq + 0.02 * Math.sin(Math.PI * u); }
    }
    if (st.last.shake !== undefined) { const u = t - st.last.shake; if (u >= 0 && u < 0.45) dx = 0.035 * Math.sin(u * 60) * (1 - u / 0.45); }
    let wave: number | null = null;
    if (st.last.wave !== undefined) { const u = t - st.last.wave; if (u >= 0 && u < 2.2) wave = Math.round(5 * (0.5 + 0.5 * Math.sin(u * 11))) / 5; }
    if (st.expr === "shock") lean = -0.03 * facing; if (st.expr === "laugh") lean = 0.04 * Math.sin(t * 9);
    const blink = blinkAt(t, k * 3 + i);
    const ice = st.prop === "icecream";
    const sit = m.mode === "sit";
    const held = st.prop && st.prop !== "none" && !ice ? st.prop : undefined;
    const key = `${m.who}|${st.expr}|${blink}|${wave}|${facing}|${sit}|${ice}|${held ?? "-"}`;
    return { key, who: m.who, expr: st.expr, blink, wave, facing, sit, ice, x: x + dx, y, z, size, sx, sy, flip: 1, lean, prop: held };
  });
};

/** the only effects drawn: physical things on a face (tears, food crumbs). Floating symbols (ticks, crosses, !, ?,
 *  bulbs, hearts, stars, zzz, ...) and speech bubbles are not drawn: the acting, the cards and the captions carry it. */
export const FACE_FX = new Set<FxKind>(["tears", "crumbs"]);
export const fxAt = (data: Data, i: number, t: number, cx: number): FxDraw[] => {
  const s = data.segments[i], end = s.scene[1];
  const { cast } = castOf(s);
  const out: FxDraw[] = [];
  cast.forEach((m) => {
    const H = HEIGHT[m.who] * (m.size ?? 1);
    for (const r of m.react ?? []) {
      if (!r.fx || !FACE_FX.has(r.fx)) continue;
      const t0 = r.t - LEAD;
      if (t < t0 || t > end) continue;
      const mx = xAt(m, t, s.scene[0]).x;
      const y = H * 0.8 - (r.fx === "crumbs" ? 0.03 * (m.size ?? 1) : 0);
      out.push({ kind: r.fx, phase: ((t - t0) * 0.9) % 1, x: cx + mx, y, z: (m.z ?? 0) + 0.12,
        size: (r.fx === "tears" ? 0.42 : 0.44) * (m.size ?? 1), scale: 1, alpha: Math.min(1, (t - t0) / 0.15), rot: 0, color: r.fxColor });
    }
  });
  return out;
};

// ---------------- camera ----------------
type Rig = { D: number; h: number; fov: number; lookH: number; side: number; cInf: number };
// characters fill the frame: medium = head ~y 600, feet ~y 1500 (cards stay in the top band, captions over the legs)
const RIGS: Record<Shot, Rig> = {
  close: { D: 3.4, h: 1.25, fov: 38, lookH: 1.24, side: 0, cInf: 14 },
  medium: { D: 5.0, h: 1.05, fov: 40, lookH: 1.05, side: 0.15, cInf: 11 },
  two: { D: 5.6, h: 1.1, fov: 40, lookH: 1.08, side: 0.55, cInf: 11 },
  wide: { D: 9.0, h: 1.6, fov: 42, lookH: 1.4, side: 0, cInf: 0 },
  low: { D: 4.6, h: 0.5, fov: 42, lookH: 0.95, side: 0.35, cInf: 9 },
  over: { D: 4.2, h: 1.25, fov: 38, lookH: 1.2, side: 1.2, cInf: 13 },
  // high: looking down ~35 deg on the group (where is everything; the reference opens places this way)
  high: { D: 5.4, h: 4.2, fov: 42, lookH: 0.7, side: 0.3, cInf: 6 },
  // quiz: people sit lower in the frame so the question + options own the top half
  quiz: { D: 6.4, h: 1.5, fov: 40, lookH: 1.85, side: 0.3, cInf: 8 },
};

/** key words that get a camera punch-in (0.35 s, +8 %) */
const punches = (s: Seg): number[] => {
  const c = s.cues, out: number[] = [];
  for (const k of ["hit", "galat", "real", "reveal", "m", "brand", "ans"]) if (typeof c[k] === "number") out.push(c[k]);
  return out;
};
const kicks = (s: Seg) => [...castOf(s).cast.flatMap((m) => (m.react ?? []).filter((r) => r.kick).map((r) => r.t))];

// ---------------- shot planner: every segment is cut into 2-4 s shots that MOVE through the 3D town ----------------
// - a new place opens on an establishing shot: high and wide, angled down the street, craning down into the scene
// - a strong reaction gets a close-up on that person (cut just before it), then the camera cuts back from the other side
// - no shot holds longer than ~4.6 s: a new angle comes in the middle
// - every shot moves: a slow orbit around the subject (the houses, trees and street slide past in depth), a push-in,
//   and a gentle push on the key word; card-heavy segments (quiz, outro, ...) get one slow lateral track instead
// Script control: `cam` on a reaction forces a cut; cartoon.camera = "still" keeps the old fixed framing.
const STRONG = new Set<Expr>(["shock", "pained", "laugh", "nervous", "stern", "relief_open", "dazed", "grin", "lick", "whistle", "relief"]);
type Key = { t: number; yaw: number; dk: number; dh: number };   // yaw around the subject (rad), distance scale, extra height (m)
export type PlannedShot = { t0: number; t1: number; shot: Shot; focus: number | null; keys: Key[]; kind: string };
const deg = (d: number) => (d * Math.PI) / 180;
const CARD_HEAVY = new Set(["quiz", "outro", "synonyms", "usage", "intro", "meaning"]);
const VARY: Shot[] = ["over", "low", "high", "medium", "two"];
const planCache = new WeakMap<Data, PlannedShot[][]>();

const prevPlace = (data: Data, i: number) => {
  let j = i - 1;
  while (j >= 0 && data.segments[j].type === "freeze") j--;
  return j < 0 ? null : placeOf(data, j);
};

const planSegment = (data: Data, i: number): PlannedShot[] => {
  const s = data.segments[i], [a, b] = s.scene;
  const { cast, shot: base } = castOf(s);
  const sg = i % 2 ? 1 : -1;
  const move = (t0: number, t1: number, shot: Shot, focus: number | null, y0: number, y1: number, d0 = 1, d1 = 0.93, kind = "arc"): PlannedShot =>
    ({ t0, t1, shot, focus, kind, keys: [{ t: t0, yaw: deg(y0), dk: d0, dh: 0 }, { t: t1, yaw: deg(y1), dk: d1, dh: 0 }] });
  if (s.cartoon?.camera === "still") return [move(a, b, base, null, 0, 0, 1, 0.91, "still")];
  const manual = cast.flatMap((m, k) => (m.react ?? []).filter((r) => r.cam).map((r) => ({ t: r.t - LEAD - 0.05, shot: r.cam as Shot, focus: k as number | null })));
  if (CARD_HEAVY.has(s.type) && !manual.length) {
    // one slow lateral track; a long card scene cuts to the opposite angle halfway (the quiz: on the answer)
    const mid = s.type === "quiz" && typeof s.cues.ans === "number" ? s.cues.ans - 0.25 : (a + b) / 2;
    if (b - a < 6.5 || mid - a < 2.5 || b - mid < 2) return [move(a, b, base, null, -16 * sg, 16 * sg, 1.02, 0.95, "track")];
    return [move(a, mid, base, null, -18 * sg, 4 * sg, 1.04, 0.97, "track"), move(mid, b, base, null, 20 * sg, 6 * sg, 0.98, 0.92, "track")];
  }
  const cuts: { t: number; shot: Shot; focus: number | null }[] = [...manual];
  // cut-backs and mid-scene cuts rotate through other angles (over the shoulder, low, medium, two-shot) instead of
  // repeating the base framing, so a 3-4 beat story never shows the same angle twice in a row
  let nv = i;
  const vary = (): Shot => {
    const opts = VARY.filter((x) => x !== base);
    return s.cartoon?.vary === false ? base : opts[nv++ % opts.length];
  };
  if (!manual.length && s.type !== "hook") {
    let last = a;
    const reacts = cast.flatMap((m, k) => (m.react ?? []).filter((r) => (r.expr && STRONG.has(r.expr)) || r.kick || r.jump || r.shake).map((r) => ({ t: r.t, k })))
      .sort((x, y) => x.t - y.t);
    for (const r of reacts) {
      const tc = r.t - LEAD - 0.3;
      if (tc - last < 1.8 || b - tc < 1.5) continue;
      cuts.push({ t: tc, shot: "close", focus: r.k });
      last = tc;
      const back = tc + 1.9;
      if (b - back >= 1.8) { cuts.push({ t: back, shot: vary(), focus: null }); last = back; }
    }
    const pts = [a, ...cuts.map((c) => c.t).sort((x, y) => x - y), b];
    for (let k = 0; k < pts.length - 1; k++) if (pts[k + 1] - pts[k] > 4.6) cuts.push({ t: (pts[k] + pts[k + 1]) / 2, shot: vary(), focus: null });
  }
  cuts.sort((x, y) => x.t - y.t);
  const prev = data.segments[i - 1];
  // a new place, or the story's real start after a cold-open hook, opens on an establishing shot
  const fresh = prevPlace(data, i) !== placeOf(data, i) || (prev?.type === "hook" && (s.type === "story" || s.type === "example"));
  const bounds = [a, ...cuts.map((c) => c.t), b];
  const out: PlannedShot[] = [];
  for (let k = 0; k < bounds.length - 1; k++) {
    const t0 = bounds[k], t1 = bounds[k + 1], c = k ? cuts[k - 1] : null, side = k % 2 ? -sg : sg;
    if (t1 - t0 < 0.05) continue;
    if (k === 0 && s.type === "hook") { out.push(move(t0, t1, base, null, 14 * side, -6 * side, 1.0, 0.9)); continue; }
    if (k === 0 && fresh && t1 - t0 > 2.2) {   // establishing: high, wide, angled down the street, craning down into the scene
      const land = t0 + Math.min(2.0, (t1 - t0) * 0.6);
      out.push({ t0, t1, shot: base, focus: null, kind: "establish",
        keys: [{ t: t0, yaw: deg(40 * side), dk: 1.7, dh: 2.4 }, { t: land, yaw: deg(22 * side), dk: 1.0, dh: 0 }, { t: t1, yaw: deg(14 * side), dk: 0.94, dh: 0 }] });
      continue;
    }
    const shot = c?.shot ?? base, focus = c?.focus ?? null;
    out.push(shot === "close" ? move(t0, t1, "close", focus, 10 * side, 2 * side, 1.0, 0.92, "close") : move(t0, t1, shot, focus, 26 * side, 12 * side, 1.0, 0.93, "arc"));
  }
  return out.length ? out : [move(a, b, base, null, 0, 0)];
};

export const shotsOf = (data: Data, i: number): PlannedShot[] => {
  let all = planCache.get(data);
  if (!all) { all = []; planCache.set(data, all); }
  if (!all[i]) all[i] = planSegment(data, i);
  return all[i];
};

const SUN_FWD = new THREE.Vector3(0, 0, -1);   // the sun is fixed to the scene (not the moving camera): steady shadows

/** thumbnail camera: a tight close-up on one cast member, the face placed at screen height faceY (px of 1920) */
export type CamOverride = { member: number; dist?: number; yaw?: number; faceY?: number };
const thumbCam = (data: Data, t: number, ov: CamOverride): CamPose & { i: number; cInf: number; focus: number } => {
  const i = segAt(data, t), s = data.segments[i];
  const { cast } = castOf(s);
  const m = cast[Math.max(0, Math.min(cast.length - 1, ov.member))];
  const H = m ? HEIGHT[m.who] * (m.size ?? 1) : 1.7, spot = placeX(data, i);
  const cx = spot + (m ? xAt(m, t, s.scene[0]).x : 0);
  const fov = 36, D = (ov.dist ?? 2.5) * Math.max(0.72, H / 1.72), yaw = deg(ov.yaw ?? 10);
  const face = H * 0.8, half = D * Math.tan(deg(fov / 2));
  const lookY = face + (((ov.faceY ?? 1100) - 960) / 960) * half;     // face lands at faceY on screen
  const pos = new THREE.Vector3(cx + Math.sin(yaw) * D, face + 0.04, Math.cos(yaw) * D);
  const look = new THREE.Vector3(cx, lookY, 0);
  const light = (s.cartoon?.light ?? data.light ?? "day") as "day" | "golden";
  return { pos, look, fov, roll: 0, light, x: spot, i, cInf: 16, sunFwd: SUN_FWD, focus: Math.hypot(pos.x - cx, pos.y - 1.3, pos.z) };
};

export const camAt = (data: Data, t: number, ov?: CamOverride): CamPose & { i: number; cInf: number; focus: number } => {
  if (ov) return thumbCam(data, t, ov);
  const i = segAt(data, t), s = data.segments[i];
  const shots = shotsOf(data, i);
  let sh = shots[0];
  for (const x of shots) if (t >= x.t0 - 1e-4) sh = x;
  const R = RIGS[sh.shot] ?? RIGS.medium, spot = placeX(data, i);
  const { cast } = castOf(s);
  // subject: one person (close-up, followed if they walk) or the middle of the group where it stands after walk-ins
  let fx = 0, H = 1.72;
  if (sh.focus !== null && cast[sh.focus]) {
    const m = cast[sh.focus];
    fx = xAt(m, t, s.scene[0]).x; H = HEIGHT[m.who] * (m.size ?? 1);
  } else if (cast.length) {
    const xs = cast.map((m) => xAt(m, Math.max(sh.t0, s.scene[0] + 1.2), s.scene[0]).x);
    fx = (Math.min(...xs) + Math.max(...xs)) / 2;
  }
  // keys -> yaw / distance / height at t (smootherstep between keys)
  const ks = sh.keys;
  let k0 = ks[0], k1 = ks[ks.length - 1];
  for (let j = 0; j < ks.length - 1; j++) if (t >= ks[j].t) { k0 = ks[j]; k1 = ks[j + 1]; }
  const u = smoother((t - k0.t) / Math.max(0.01, k1.t - k0.t));
  const yaw = k0.yaw + (k1.yaw - k0.yaw) * u, dk = k0.dk + (k1.dk - k0.dk) * u, dh = k0.dh + (k1.dh - k0.dh) * u;
  let push = 0;
  for (const p of punches(s)) push += 0.04 * smooth((t - p + 0.1) / 0.45);   // gentle push on the key word
  const kid = sh.shot === "close" ? Math.max(0.7, H / 1.72) : 1;            // close-ups frame kids at their own height
  const D = R.D * kid * dk * (1 - push), cx = spot + fx;
  const pos = new THREE.Vector3(cx + Math.sin(yaw) * D, R.h * kid + dh, Math.min(8.8, Math.cos(yaw) * D));
  const look = new THREE.Vector3(cx, R.lookH * kid + dh * 0.15, 0);
  let roll = 0;
  for (const k of kicks(s)) {                                     // soft shake on `kick`, decaying over 7 frames
    const f = Math.floor((t - k + LEAD) * 30);
    if (f >= 0 && f < 8) { const amp = (1 - f / 8) * (f % 2 ? -1 : 1); look.x += 0.03 * amp; look.y += 0.02 * amp; roll += 0.007 * amp; }
  }
  if (sh.shot === "low" || sh.shot === "over") roll += 0.04 * (i % 2 ? 1 : -1);
  const light = (s.cartoon?.light ?? data.light ?? "day") as "day" | "golden";
  return { pos, look, fov: R.fov, roll, light, x: spot, i, cInf: R.cInf, sunFwd: SUN_FWD,
    focus: Math.hypot(pos.x - cx, pos.y - 1.3, pos.z) };
};

/** screen position (1080x1920 px) and radius of a cast member's face at picture time t (freeze spotlight, thumbnails) */
export const faceOnScreen = (data: Data, t: number, member: number) => {
  const c = camAt(data, t), s = data.segments[c.i];
  const { cast } = castOf(s);
  const m = cast[Math.max(0, Math.min(cast.length - 1, member))];
  if (!m) return { x: 540, y: 820, r: 170 };
  const cam = new THREE.PerspectiveCamera(c.fov, 1080 / 1920, 0.2, 1500);
  cam.position.copy(c.pos); cam.up.set(0, 1, 0); cam.lookAt(c.look); cam.rotateZ(c.roll); cam.updateMatrixWorld();
  const H = HEIGHT[m.who] * (m.size ?? 1), x = c.x + xAt(m, t, s.scene[0]).x;
  const head = new THREE.Vector3(x, H * 0.8, m.z ?? 0).project(cam);
  const top = new THREE.Vector3(x, H * 1.02, m.z ?? 0).project(cam);
  const px = (v: THREE.Vector3) => ({ x: (v.x * 0.5 + 0.5) * 1080, y: (1 - (v.y * 0.5 + 0.5)) * 1920 });
  const h = px(head), tp = px(top);
  return { x: h.x, y: h.y, r: Math.max(120, Math.min(420, 1.45 * Math.abs(h.y - tp.y))) };
};
