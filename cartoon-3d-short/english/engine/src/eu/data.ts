// cartoon.json (written by eu_cartoon.py build): every time is in seconds of the paced narration.
import type { RoomSpec, PropSpec as RoomProp } from "./rooms";
import type { Expr } from "../look/toon";

export type Word = [string, number, number];
export type CapWord = { t: string; s: number; e: number; q: boolean; k: boolean };
export type CapLine = { s: number; e: number; w: CapWord[] };

/** a reaction of one character at a spoken word (resolved to time `t` by the build) */
export type React = {
  on?: string | number; t: number; expr?: Expr; fx?: FxKind; fxColor?: string; jump?: boolean; shake?: boolean;
  wave?: boolean; prop?: HeldProp; look?: number; kick?: boolean; say?: string; delay?: number;
  /** walk to this x (metres from the spot centre) over `dur` seconds (default 0.7) */
  to?: number; dur?: number;
  /** camera cut to this shot, framed on THIS character, from this word on */
  cam?: Shot;
};
export type HeldProp = "icecream" | "book" | "phone" | "cup" | "gift" | "flower" | "bag" | "cake" | "plate" | "umbrella"
  | "letter" | "trophy" | "ball" | "laptop" | "bat" | "none";
export type CastMember = {
  who: Who; x?: number; z?: number; expr?: Expr; facing?: -1 | 0 | 1; prop?: HeldProp; mode?: "stand" | "sit";
  react?: React[]; name?: string; size?: number;
  /** walk in from off-screen at the segment start */
  enter?: "left" | "right";
};
export type Who = "host" | "girl" | "boy" | "man" | "woman" | "kid" | "elder" | "boss" | "friend" | "student";
export type FxKind = "tears" | "heart" | "question" | "exclaim" | "cross" | "tick" | "bulb" | "sweat" | "sparkle"
  | "stars" | "burst" | "anger" | "note" | "zzz" | "rain" | "puff" | "confetti" | "speech" | "crumbs" | "steam";
export type FxEvent = { on?: string; t: number; fx: FxKind; x?: number; y?: number; size?: number; color?: string; dur?: number; text?: string };
export type Shot = "wide" | "medium" | "close" | "low" | "two" | "over" | "high" | "quiz";
export type Place = "street" | "square" | "park" | "market" | "school" | "home" | "river" | "office"
  | "station" | "chai" | "busstop" | "ground" | "library" | "clinic" | "sweets"
  | "workspace" | "cabin" | "livingroom" | "wedding" | "classroom" | "kitchen" | "bedroom" | "cafe" | "doctor" | "kirana"
  | (string & {});   // or the name of a room the Short describes in script.json "rooms"
/** per-Short town look (script.json "town"): seed = house layout and colours, season = tree colours. Default: from the word */
export type Town = { seed?: number; season?: "summer" | "spring" | "autumn" | "blossom" };
export type Cartoon = {
  place?: Place; light?: "day" | "golden"; shot?: Shot; camera?: "auto" | "still"; vary?: boolean; cast?: CastMember[]; fx?: FxEvent[]; push?: number;
  /** extra props standing in the world: "bench" | "cart" | "board" | "desk" | "tree" | "lamp" | "stall" | "fountain" */
  set?: (string | RoomProp)[];
};
/** freeze segment: rewind the picture to a story moment and hold it there (resolved by the build) */
export type Replay = { seg: number; t: number; from: number; spot: number };
export type Seg = {
  id: string; type: string; display: Record<string, any>; cartoon: Cartoon; cues: Record<string, any>;
  start: number; end: number; scene: [number, number]; words: Word[]; replay?: Replay;
};
export type Data = {
  fps: number; total: number; frames: number; word: string; slug: string; kind: "word" | "phrase"; channel: string;
  light: "day" | "golden"; music: boolean; format?: "story" | "lesson"; thumbnail: Record<string, string>;
  segments: Seg[]; captions: CapLine[]; town?: Town; rooms?: Record<string, RoomSpec>;
};

export const segAt = (d: Data, t: number) => {
  let i = 0;
  for (let k = 0; k < d.segments.length; k++) if (t >= d.segments[k].scene[0] - 1e-3) i = k;
  return i;
};
export const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => { const u = clamp01(x); return u * u * (3 - 2 * u); };
export const smoother = (x: number) => { const u = clamp01(x); return u * u * u * (u * (u * 6 - 15) + 10); };
/** springy pop 0 -> 1 with a little overshoot (damped spring), starting at t0 (seconds) */
export const pop = (t: number, t0: number, k = 1) => {
  const u = (t - t0) * k;
  if (u <= 0) return 0;
  return 1 - Math.exp(-7 * u) * Math.cos(13 * u);
};
export const ease = (t: number, t0: number, dur = 0.3) => smooth((t - t0) / dur);

/** rewind length at the start of a freeze segment (s) */
export const REWIND = 0.75;
/** the picture's time: equal to t, except inside a freeze segment, where the story is rewound and held */
export const sceneTime = (d: Data, t: number) => {
  const s = d.segments[segAt(d, t)];
  if (s.type !== "freeze" || !s.replay) return t;
  const u = (t - s.scene[0]) / REWIND;
  if (u >= 1) return s.replay.t;
  return s.replay.from + (s.replay.t - s.replay.from) * smoother(u);
};
/** freeze progress inside a freeze segment: -1 outside, 0..1 during the rewind, then seconds held + 1 */
export const freezeAt = (d: Data, t: number) => {
  const s = d.segments[segAt(d, t)];
  if (s.type !== "freeze" || !s.replay) return null;
  const k = t - s.scene[0];
  return { seg: s, rewind: k < REWIND ? k / REWIND : 1, held: Math.max(0, k - REWIND) };
};
