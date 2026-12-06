// The English Unlocked cartoon town: one painted 3D street (bridge-short houses, cobbles, grass, sky, clouds, two-tone
// light) with a "spot" per place. Every segment of the Short stands at one spot; the camera cuts between spots on
// segment changes, so each card gets a fresh background. Characters and effects are camera-facing Canvas2D cards.
import * as THREE from "three";
import { Batch, V, lam, boxGeo, quad, house } from "../look/build";
import { grassHD, cobbleHD, cloudHD, ctex, stoneHD, rng } from "../look/paint";
import { LIGHTS, LOOK } from "../look/lights";
import { TONE, CHAR, twoTone, untone } from "../look/shade";
import { NOINK } from "../look/ink";
import { cardShade, blobMaterial, CARD_K } from "../look/cardshade";
import { Pen } from "../look/toon";
import type { Place, Data, Town } from "./data";
import { drawChar, drawFx, drawBlob, CHAR_K } from "./cast";
import type { Pose, FxDraw } from "./acting";
import { ROOM_SPOTS, buildRooms, plant, notice, customSpot, PROP_KIT } from "./rooms";
import type { PropSpec } from "./rooms";

export const SPOTS: Record<string, number> = { street: 0, square: 40, park: 80, river: 80, market: 120, school: 160, home: 200, office: 240,
  station: 280, chai: 320, busstop: 360, ground: 400, library: 440, clinic: 480, sweets: 520, ...ROOM_SPOTS };
const X0 = -60, X1 = 560;

// ---------------- per-Short town look ----------------
// Every Short gets its own town: the house row (widths, heights, facade styles), the street dressing and the tree
// season come from a seed. Default seed = the word, so two Shorts never share a backdrop; script.json "town":
// {"seed": 12, "season": "autumn"} picks one by hand.
const SEASONS: Record<NonNullable<Town["season"]>, string[]> = {
  summer: ["#62ae4c", "#56a447", "#72b853"],
  spring: ["#8cc63f", "#7dbb4a", "#a5d35a"],
  autumn: ["#e08a2e", "#d2642c", "#e8b03a"],
  blossom: ["#f2a5c0", "#ea8fb0", "#62ae4c"],
};
const hashWord = (w: string) => { let h = 7; for (const ch of w) h = (h * 31 + ch.charCodeAt(0)) % 100003; return h; };
export const townOf = (data: Data) => {
  const seed = data.town?.seed ?? hashWord(data.word || "town");
  const names = Object.keys(SEASONS) as NonNullable<Town["season"]>[];
  const season = data.town?.season && SEASONS[data.town.season] ? data.town.season : names[seed % names.length];
  return { seed, season, leaves: SEASONS[season], style: seed % 8 };
};
let LEAVES = SEASONS.summer;

const quadUp = (x0: number, x1: number, z0: number, z1: number, u: number, v: number, y = 0) =>
  quad(V(x0, y, z1), V(x1, y, z1), V(x1, y, z0), V(x0, y, z0), u, v);
const UB = new THREE.BoxGeometry(1, 1, 1);
const box = (b: Batch, mat: THREE.Material, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number) =>
  b.add(UB, mat, new THREE.Matrix4().compose(V((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), new THREE.Quaternion(), V(x1 - x0, y1 - y0, z1 - z0)));
const cyl = (b: Batch, mat: THREE.Material, x: number, y0: number, z: number, r0: number, r1: number, h: number, n = 14) =>
  b.add(new THREE.CylinderGeometry(r1, r0, h, n), mat, new THREE.Matrix4().makeTranslation(x, y0 + h / 2, z));
const ball = (b: Batch, mat: THREE.Material, x: number, y: number, z: number, r: number, sy = 1) =>
  b.add(new THREE.SphereGeometry(1, 20, 14), mat, new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion(), V(r, r * sy, r)));

const M = {
  grass: () => lam("grassHD", () => ({ map: grassHD() })),
  cobble: () => lam("cobbleHD", () => ({ map: cobbleHD() })),
  kerb: () => lam("kerbEU", () => ({ map: stoneHD("copeHD", ["#e6dccd", "#ddd3c3", "#ece4d6", "#d6cbba"], "#aea293") })),
  trunk: () => lam("trunkEU", () => ({ color: "#8a5a3c" })),
  leaf: (k: number) => { const c = LEAVES[((k % 3) + 3) % 3]; return lam("leafEU" + c, () => ({ color: c })); },
  wood: () => lam("woodEU", () => ({ color: "#a8724a" })),
  dark: () => lam("ironEU", () => ({ color: "#3a3d48" })),
  cream: () => lam("creamEU", () => ({ color: "#efe3c8" })),
  water: () => lam("waterEU", () => ({ color: "#5fb8e0" })),
  red: () => lam("redEU", () => ({ color: "#d9573f" })),
};
const awningTex = (a: string, b2: string) => ctex("awning" + a + b2, 256, 128, (g) => {
  for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? b2 : a; g.fillRect(i * 32, 0, 32, 128); }
  g.fillStyle = "rgba(40,30,40,.85)"; g.fillRect(0, 118, 256, 10);
});
const boardTex = (word: string) => ctex("board" + word, 1024, 512, (g) => {
  g.fillStyle = "#2f5a45"; g.fillRect(0, 0, 1024, 512);
  g.strokeStyle = "rgba(255,255,255,.18)"; g.lineWidth = 3;
  for (let i = 0; i < 40; i++) { g.beginPath(); g.moveTo(Math.random() * 0 + i * 26, 470); g.lineTo(i * 26 + 30, 480); g.stroke(); }
  g.fillStyle = "#f4f1e8"; g.font = "800 120px 'Baloo 2', Arial"; g.textAlign = "center"; g.textBaseline = "middle";
  g.fillText(word.length > 14 ? word.split(" ").slice(0, 2).join(" ") : word, 512, 230);
  g.strokeStyle = "#8a5a3c"; g.lineWidth = 36; g.strokeRect(0, 0, 1024, 512);
});
const signTex = (txt: string, bg: string) => ctex("sign" + txt + bg, 512, 160, (g) => {
  g.fillStyle = bg; g.fillRect(0, 0, 512, 160);
  g.fillStyle = "#fff8e8"; g.textAlign = "center"; g.textBaseline = "middle";
  let px = 88; g.font = `800 ${px}px 'Baloo 2', Arial`;
  while (px > 40 && g.measureText(txt).width > 460) { px -= 4; g.font = `800 ${px}px 'Baloo 2', Arial`; }   // long signs shrink to fit
  g.fillText(txt, 256, 86);
  g.strokeStyle = "rgba(40,30,40,.9)"; g.lineWidth = 14; g.strokeRect(0, 0, 512, 160);
});
const unlit = (key: string, map: THREE.Texture) => lam(key, () => ({ map, emissive: new THREE.Color("#000") }));

/** storybook tree: tapered trunk + 3-4 smooth canopy lobes (two-tone gives each lobe a lit cap and a cool belly) */
const tree = (b: Batch, x: number, z: number, s: number, k: number) => {
  cyl(b, M.trunk(), x, 0, z, 0.26 * s, 0.16 * s, 2.4 * s, 10);
  const r = rng(k * 31 + 7);
  ball(b, M.leaf(k), x, 3.3 * s, z, 1.55 * s, 0.9);
  for (let i = 0; i < 3; i++) { const a = r() * 6.28; ball(b, M.leaf(k + i + 1), x + Math.cos(a) * 0.9 * s, (2.7 + r() * 1.2) * s, z + Math.sin(a) * 0.7 * s, (0.9 + r() * 0.4) * s, 0.9); }
};
const bush = (b: Batch, x: number, z: number, s: number, k: number) => { ball(b, M.leaf(k), x, 0.45 * s, z, 0.7 * s, 0.75); ball(b, M.leaf(k + 1), x + 0.6 * s, 0.35 * s, z + 0.1, 0.5 * s, 0.75); };
const lamp = (b: Batch, x: number, z: number) => { cyl(b, M.dark(), x, 0, z, 0.09, 0.06, 3.6, 10); ball(b, M.cream(), x, 3.8, z, 0.28); box(b, M.dark(), x - 0.2, x + 0.2, 3.5, 3.56, z - 0.2, z + 0.2); };
const bench = (b: Batch, x: number, z: number) => {
  box(b, M.wood(), x - 1, x + 1, 0.45, 0.55, z - 0.25, z + 0.25); box(b, M.wood(), x - 1, x + 1, 0.6, 1.0, z - 0.3, z - 0.22);
  for (const sx of [-0.85, 0.85]) box(b, M.dark(), x + sx - 0.05, x + sx + 0.05, 0, 0.45, z - 0.2, z + 0.2);
};
const stall = (b: Batch, x: number, z: number, k: number) => {
  box(b, M.wood(), x - 1.3, x + 1.3, 0, 1.0, z - 0.6, z + 0.6);
  for (const sx of [-1.2, 1.2]) box(b, M.wood(), x + sx - 0.06, x + sx + 0.06, 1.0, 2.5, z + 0.45, z + 0.57);
  const cols: [string, string][] = [["#e2453c", "#fff4df"], ["#3f6fb5", "#fff4df"], ["#2f8f8a", "#ffd84a"]];
  const aw = lam("awn" + k, () => ({ map: awningTex(...cols[k % 3]), side: THREE.DoubleSide }));
  b.add(quad(V(x - 1.45, 2.5, z + 0.9), V(x + 1.45, 2.5, z + 0.9), V(x + 1.45, 2.75, z - 0.6), V(x - 1.45, 2.75, z - 0.6)), aw);
  for (let i = 0; i < 5; i++) ball(b, lam("fruit" + (i % 3), () => ({ color: ["#f08a2c", "#e2453c", "#ffd84a"][i % 3] })), x - 0.9 + i * 0.45, 1.12, z + 0.1, 0.17);
};
const fountain = (b: Batch, x: number, z: number) => {
  cyl(b, M.kerb(), x, 0, z, 2.2, 2.2, 0.55, 28); cyl(b, M.water(), x, 0.5, z, 1.95, 1.95, 0.08, 28);
  cyl(b, M.kerb(), x, 0.5, z, 0.3, 0.22, 1.5, 14); cyl(b, M.kerb(), x, 2.0, z, 0.9, 0.9, 0.18, 20); cyl(b, M.water(), x, 2.15, z, 0.75, 0.75, 0.05, 20);
};
const blackboard = (b: Batch, x: number, z: number, word: string) => {
  for (const sx of [-1.4, 1.4]) box(b, M.wood(), x + sx - 0.06, x + sx + 0.06, 0, 2.6, z - 0.06, z + 0.06);
  b.add(quad(V(x - 1.35, 1.0, z + 0.07), V(x + 1.35, 1.0, z + 0.07), V(x + 1.35, 2.35, z + 0.07), V(x - 1.35, 2.35, z + 0.07)), unlit("board" + word, boardTex(word)));
};
const desk = (b: Batch, x: number, z: number) => {
  box(b, M.wood(), x - 0.8, x + 0.8, 0.72, 0.8, z - 0.4, z + 0.4);
  for (const sx of [-0.7, 0.7]) for (const sz of [-0.32, 0.32]) box(b, M.wood(), x + sx - 0.04, x + sx + 0.04, 0, 0.72, z + sz - 0.04, z + sz + 0.04);
};
const shopSign = (b: Batch, x: number, z: number, txt: string, bg: string) =>
  b.add(quad(V(x - 1.6, 3.0, z), V(x + 1.6, 3.0, z), V(x + 1.6, 4.0, z), V(x - 1.6, 4.0, z)), unlit("sign" + txt, signTex(txt, bg)));
/** a sign on two posts, standing on its own (station board, bus stop, ground) */
const postSign = (b: Batch, x: number, z: number, txt: string, bg: string) => {
  for (const sx of [-1.4, 1.4]) box(b, M.dark(), x + sx - 0.07, x + sx + 0.07, 0, 3.0, z - 0.07, z + 0.07);
  b.add(quad(V(x - 1.6, 2.2, z + 0.08), V(x + 1.6, 2.2, z + 0.08), V(x + 1.6, 3.2, z + 0.08), V(x - 1.6, 3.2, z + 0.08)), unlit("sign" + txt, signTex(txt, bg)));
};
/** bus-stop shelter: two posts, a flat roof, a bench under it */
const shelter = (b: Batch, x: number, z: number) => {
  for (const sx of [-1.6, 1.6]) box(b, M.dark(), x + sx - 0.06, x + sx + 0.06, 0, 2.5, z - 0.5, z - 0.38);
  box(b, M.red(), x - 1.9, x + 1.9, 2.5, 2.65, z - 1.0, z + 0.5);
  bench(b, x, z - 0.2);
};
/** railway platform edge + track at the back of the spot */
const platform = (b: Batch, x: number) => {
  // the street is the platform: a yellow safety line, then the track laid along the back pavement (houses behind)
  box(b, lam("platEdgeEU", () => ({ color: "#e8c23a" })), x - 16, x + 16, 0, 0.03, -3.9, -3.5);
  box(b, lam("ballastEU", () => ({ color: "#8a8178" })), x - 18, x + 18, 0.12, 0.16, -8.2, -5.0);
  for (let k = -17; k <= 17; k += 1.1) box(b, M.wood(), x + k - 0.16, x + k + 0.16, 0.16, 0.24, -7.7, -5.5);
  for (const rz of [-6.0, -7.2]) box(b, M.dark(), x - 18, x + 18, 0.24, 0.38, rz - 0.06, rz + 0.06);
};
/** cricket stumps */
const stumps = (b: Batch, x: number, z: number) => {
  for (const sx of [-0.12, 0, 0.12]) box(b, M.cream(), x + sx - 0.025, x + sx + 0.025, 0, 0.72, z - 0.025, z + 0.025);
  box(b, M.wood(), x - 0.16, x + 0.16, 0.72, 0.75, z - 0.02, z + 0.02);
};

const SET: Record<string, (b: Batch, x: number, z: number, k: number, word: string) => void> = {
  bench: (b, x, z) => bench(b, x, z), stall: (b, x, z, k) => stall(b, x, z, k), fountain: (b, x, z) => fountain(b, x, z - 3),
  board: (b, x, z, _k, w) => blackboard(b, x, z, w), desk: (b, x, z) => desk(b, x, z), tree: (b, x, z, k) => tree(b, x, z - 2, 1, k),
  lamp: (b, x, z) => lamp(b, x, z), bush: (b, x, z, k) => bush(b, x, z, 1, k), plant: (b, x, z) => plant(b, x, z, 1.2),
};

// ---------------- the town ----------------
const buildTown = (root: THREE.Object3D, data: Data) => {
  const T = townOf(data);
  LEAVES = T.leaves;
  const b = new Batch(), r = rng(T.seed + 5);
  b.add(quadUp(X0 - 300, X1 + 1700, -260, 260, 470, 130, -0.01), M.grass());
  b.add(quadUp(X0, X1, -4.6, 4.6, (X1 - X0) / 4, 2.3, 0.0), M.cobble());                         // street
  b.add(quadUp(X0, X1, -9.6, -4.9, (X1 - X0) / 4, 1.1, 0.12), M.kerb());                         // pavement
  box(b, M.kerb(), X0, X1, 0, 0.12, -4.9, -4.6);
  b.add(quadUp(X0, X1, 4.9, 9.6, (X1 - X0) / 4, 1.1, 0.12), M.kerb());
  box(b, M.kerb(), X0, X1, 0, 0.12, 4.6, 4.9);
  b.add(quadUp(SPOTS.square - 12, SPOTS.square + 12, -20, -9.6, 6, 2.7, 0.005), M.cobble());   // square plaza
  // house rows: back row (fronts face the camera, +z), front row behind the camera for reverse shots
  const open = (x: number) => Math.abs(x - SPOTS.park) < 15 || Math.abs(x - SPOTS.square) < 11 || Math.abs(x - SPOTS.ground) < 18;
  for (const [zc, yaw] of [[-9.6, 0], [9.6, Math.PI]] as const) {
    let x = X0;
    while (x < X1) {
      const w = [7, 9, 8][Math.floor(r() * 3)], h = [7, 8.4, 9.8][Math.floor(r() * 3)];
      const st = (Math.floor(r() * 8) + T.style) % 8;   // the seed shifts the facade styles: another colour mix per Short
      if (!open(x + w / 2)) house(b, x + w / 2, zc + (yaw ? 4 : -4), yaw, w, 8, h, st, 0.12);
      x += w + (r() < 0.25 ? 2.2 : 0.3);
    }
  }
  // street trees + lamps on the back pavement (their rhythm comes from the seed), park full of trees, a few behind the square
  const gap = 11 + (T.seed % 5), flip = T.seed % 2;
  for (let x = X0 + 4 + (T.seed % 7); x < X1; x += gap) {
    if (open(x) || Math.abs(x - SPOTS.station) < 20) continue;
    if ((Math.floor(x / gap) + flip) % 2) tree(b, x, -7.6, 0.85 + r() * 0.25, Math.floor(x)); else lamp(b, x, -5.6);
  }
  for (let i = 0; i < 16; i++) tree(b, SPOTS.park - 14 + r() * 28, -9 - r() * 26, 0.9 + r() * 0.5, i);
  for (let i = 0; i < 10; i++) bush(b, SPOTS.park - 12 + r() * 24, -6.5 - r() * 3, 0.8 + r() * 0.4, i);
  for (let i = 0; i < 6; i++) tree(b, SPOTS.square - 10 + r() * 20, -24 - r() * 10, 1.1, 40 + i);
  // fixed dressing per spot
  fountain(b, SPOTS.square, -13);
  bench(b, SPOTS.park + 3.5, -5.8); bench(b, SPOTS.park - 4, -6.2);
  stall(b, SPOTS.market - 4.5, -6.4, 0); stall(b, SPOTS.market + 4.2, -6.6, 1); stall(b, SPOTS.market + 11, -6.4, 2);
  shopSign(b, SPOTS.market, -9.95, "BAZAAR", "#c0353a");
  blackboard(b, SPOTS.school + 3.2, -6.2, data.word); shopSign(b, SPOTS.school - 3, -9.95, "SCHOOL", "#3f6fb5");
  bench(b, SPOTS.home + 2.8, -5.9); bush(b, SPOTS.home - 3, -6, 1, 3); bush(b, SPOTS.home + 5.5, -6.2, 0.8, 5);
  desk(b, SPOTS.office + 2.5, -4.2); shopSign(b, SPOTS.office, -9.95, "OFFICE", "#2f3b52");
  // more places, so every Short can be set somewhere new
  // each place's sign + main prop stand just behind the cast (x within +-1.6 m, z -3..-5), so they are in frame in
  // medium / two / over shots, sign above the heads like the reference's named places
  platform(b, SPOTS.station); postSign(b, SPOTS.station + 0.9, -8.8, "STATION", "#c98a12");
  bench(b, SPOTS.station - 2.4, -3.0); lamp(b, SPOTS.station - 5, -3.2); lamp(b, SPOTS.station + 6, -3.2);
  stall(b, SPOTS.chai + 1.6, -4.0, 2); postSign(b, SPOTS.chai - 1.0, -6.4, "CHAI", "#b5653f"); bench(b, SPOTS.chai - 3.0, -3.2);
  shelter(b, SPOTS.busstop + 1.4, -3.6); postSign(b, SPOTS.busstop - 1.6, -6.2, "BUS STOP", "#3f6fb5");
  for (let i = 0; i < 14; i++) tree(b, SPOTS.ground - 16 + r() * 32, -16 - r() * 22, 0.9 + r() * 0.5, 60 + i);
  stumps(b, SPOTS.ground + 1.2, -3.0); stumps(b, SPOTS.ground - 4, -3.2); postSign(b, SPOTS.ground - 0.6, -6.8, "GROUND", "#2f8f4a");
  desk(b, SPOTS.library + 1.6, -3.0); bench(b, SPOTS.library - 2.6, -3.4); postSign(b, SPOTS.library - 0.4, -6.0, "LIBRARY", "#6b4a9a");
  bench(b, SPOTS.clinic + 2.2, -3.2); postSign(b, SPOTS.clinic + 0.2, -6.0, "CLINIC", "#2f8f8a"); bush(b, SPOTS.clinic - 3.0, -4.2, 0.9, 7);
  stall(b, SPOTS.sweets - 2.2, -4.0, 0); stall(b, SPOTS.sweets + 2.4, -4.2, 1); postSign(b, SPOTS.sweets, -6.4, "MITHAI", "#e0762c");
  // per-segment props asked for in script.json (cartoon.set), placed around that segment's spot
  const seen = new Set<string>();
  data.segments.forEach((s, i) => {
    const place = (s.cartoon?.place ?? defaultPlace(s.type, i, data)) as Place;
    (s.cartoon?.set ?? []).forEach((entry: string | PropSpec, k) => {
      // "bench" = beside the cast; {"name": "bench", "x": -0.5, "z": -0.3} = exactly there (e.g. behind someone sitting)
      const name = typeof entry === "string" ? entry : entry.name;
      const x = typeof entry === "object" && entry.x !== undefined ? spotOf(data, place) + entry.x : spotOf(data, place) + (k % 2 ? 2.6 : -2.6) + k * 0.4;
      const z = typeof entry === "object" && entry.z !== undefined ? entry.z : -3.2 - (k % 3) * 0.6;
      const key = place + name + x.toFixed(1) + z.toFixed(1);
      if (seen.has(key)) return;
      // a story sign: {"name": "sign", "text": "CAKE SHOP", "color": "#c0353a"} on two posts behind the cast
      if (name === "sign" && typeof entry === "object" && entry.text) {
        seen.add(key);
        postSign(b, x, entry.z !== undefined ? z : -7.4, entry.text.toUpperCase().slice(0, 14), entry.color ?? "#c0353a");
        return;
      }
      if (name === "notice" && typeof entry === "object" && entry.text) { seen.add(key); notice(b, x, entry.text); return; }
      if (!SET[name] && PROP_KIT[name] && typeof entry === "object") { seen.add(key); PROP_KIT[name](b, x, z, entry); return; }
      if (!SET[name]) return;
      seen.add(key);
      SET[name](b, x, z, k + i, data.word);
    });
  });
  b.build(root);
  buildRooms(root, data.word, data.rooms);
};

/** x of a place: a fixed town spot / set, or a room this Short describes in script.json "rooms" (unknown -> street) */
export const spotOf = (data: Data, place: string) => SPOTS[place] ?? customSpot(data.rooms, place) ?? 0;

export const defaultPlace = (type: string, i: number, data: Data): Place => {
  const exN = data.segments.slice(0, i).filter((s) => s.type === "example").length;
  if (type === "story" || type === "freeze") { // the story stays where it started
    for (let j = i - 1; j >= 0; j--) { const p = data.segments[j]; if (p.type === "story" || p.type === "hook") return (p.cartoon?.place ?? (p.type === "hook" ? "street" : "home")) as Place; }
    return "home";
  }
  // examples and the quiz default to places picked by the town seed, so two Shorts do not visit the same places
  const seed = townOf(data).seed;
  const POOL: Place[] = ["market", "chai", "station", "park", "busstop", "library", "ground", "office", "sweets", "clinic", "square"];
  if (type === "example") return POOL[(seed + exN * 4) % POOL.length];
  if (type === "quiz") return POOL[(seed + 9) % POOL.length];
  return ({ hook: "street", intro: "square", meaning: "square", literal: "park", usage: "school", mistake: "school",
    synonyms: "square", outro: "street", generic: "park" } as Record<string, Place>)[type] ?? "street";
};

// ---------------- sprites ----------------
const blank = (() => { const c = document.createElement("canvas"); c.width = c.height = 2; return new THREE.CanvasTexture(c); })();
const SU = 0.00216;
const BODY = (() => { const g = new THREE.PlaneGeometry(600 * SU, 1000 * SU); g.translate(0, (975 - 500) * SU, 0); return g; })();
const CARD = new THREE.PlaneGeometry(1, 1);
const texCache = new Map<string, THREE.CanvasTexture>();
const canvasTex = (key: string, w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => {
  let t = texCache.get(key);
  if (!t) {
    const cv = document.createElement("canvas");
    cv.width = Math.round(w); cv.height = Math.round(h);
    draw(cv.getContext("2d")!);
    t = new THREE.CanvasTexture(cv);
    t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
    texCache.set(key, t);
    if (texCache.size > 600) { const first = texCache.keys().next().value!; texCache.get(first)!.dispose(); texCache.delete(first); }
  }
  return t;
};

class Actor {
  mesh: THREE.Mesh; mat: THREE.MeshLambertMaterial; blob: THREE.Mesh;
  constructor(root: THREE.Object3D) {
    this.mat = cardShade(new THREE.MeshLambertMaterial({ map: blank, alphaTest: 0.5, side: THREE.DoubleSide }));
    this.mesh = new THREE.Mesh(BODY, this.mat);
    this.mesh.onBeforeRender = (r) => { const rt = r.getRenderTarget(); CARD_K.uPx.value = (rt ? rt.height : r.domElement.height) / 1920; };
    this.mesh.receiveShadow = true; this.mesh.renderOrder = 1; this.mesh.layers.set(NOINK); this.mesh.rotation.order = "YXZ";
    const bt = canvasTex("blob", 256, 128, (g) => drawBlob(g, 256, 128));
    bt.generateMipmaps = false; bt.minFilter = THREE.LinearFilter;
    this.blob = new THREE.Mesh(CARD, blobMaterial(bt));
    this.blob.rotation.x = -Math.PI / 2; this.blob.renderOrder = 0.5; this.blob.layers.set(NOINK);
    root.add(this.mesh, this.blob);
    this.hide();
  }
  hide() { this.mesh.visible = this.blob.visible = false; }
}
class FxCard {
  mesh: THREE.Mesh; mat: THREE.MeshBasicMaterial;
  constructor(root: THREE.Object3D) {
    this.mat = new THREE.MeshBasicMaterial({ map: blank, transparent: true, depthWrite: false, side: THREE.DoubleSide, toneMapped: true });
    this.mesh = new THREE.Mesh(CARD, this.mat); this.mesh.layers.set(NOINK); this.mesh.renderOrder = 3; this.mesh.visible = false;
    root.add(this.mesh);
  }
}

// ---------------- world ----------------
export type CamPose = { pos: THREE.Vector3; look: THREE.Vector3; fov: number; roll: number; light: "day" | "golden"; x: number; sunFwd?: THREE.Vector3 };

export class Stage {
  root = new THREE.Group();
  private sun = new THREE.DirectionalLight("#fff0d6", 2.6);
  private hemi = new THREE.HemisphereLight("#cfe6ff", "#6c5c8c", 0.5);
  private fog = new THREE.Fog("#b8d0ec", 25, 300);
  private sky: THREE.Mesh; private skyMat: THREE.ShaderMaterial;
  private clouds: THREE.Mesh[] = [];
  private cloudMaps: Record<"day" | "golden", THREE.Texture[]>;
  private actors: Actor[] = []; private fxs: FxCard[] = [];
  private sunDir = new THREE.Vector3();

  constructor(data: Data) {
    const R = this.root;
    this.skyMat = new THREE.ShaderMaterial({
      uniforms: { c0: { value: new THREE.Color() }, c1: { value: new THREE.Color() }, c2: { value: new THREE.Color() },
        c3: { value: new THREE.Color() }, c4: { value: new THREE.Color() }, e: { value: new THREE.Vector4() } },
      vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: `uniform vec3 c0, c1, c2, c3, c4; uniform vec4 e; varying vec3 vP;
        void main(){ float el = asin(clamp(normalize(vP).y, -1.0, 1.0));
          vec3 c = mix(c0, c1, smoothstep(0.0, e.x, el));
          c = mix(c, c2, smoothstep(e.x, e.y, el)); c = mix(c, c3, smoothstep(e.y, e.z, el)); c = mix(c, c4, smoothstep(e.z, e.w, el));
          gl_FragColor = vec4(c, 1.0); }`,
      side: THREE.BackSide, depthWrite: false, fog: false,
    });
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(1100, 48, 24), this.skyMat);
    this.sky.renderOrder = -1; this.sky.frustumCulled = false; this.sky.layers.set(NOINK);
    R.add(this.sky);
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048);
    R.add(this.sun, this.sun.target, this.hemi);
    this.cloudMaps = { day: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.day.cloud)), golden: [0, 1, 2, 3].map((k) => cloudHD(k, LOOK.golden.cloud)) };
    for (let i = 0; i < 14; i++) {
      const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: this.cloudMaps.day[i % 4], color: new THREE.Color(1.1, 1.1, 1.1), transparent: true, depthWrite: false, fog: false }));
      const w = 110 + (i % 4) * 28;
      m.position.set(X0 + (i / 14) * (X1 - X0 + 200) - 60, 95 + (i % 4) * 30, -480 - (i % 3) * 60); m.scale.set(w, w / 2, 1);
      m.layers.set(NOINK); this.clouds.push(m); R.add(m);
    }
    buildTown(R, data);
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new FxCard(this.root)); return this.fxs[i]; }

  /** pose the world for one frame: camera, light, sky, characters (poses) and effect cards */
  update(c: CamPose, poses: Pose[], fx: FxDraw[], cam: THREE.PerspectiveCamera, scene: THREE.Scene, t: number) {
    cam.position.copy(c.pos); cam.up.set(0, 1, 0); cam.lookAt(c.look); cam.rotateZ(c.roll);
    cam.fov = c.fov; cam.near = 0.2; cam.far = 1500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    cam.layers.enable(NOINK);
    const L = LIGHTS[c.light], K = LOOK[c.light];
    // camera-relative sun (az from the view axis toward screen right, el up), like the bridge
    const fwd = (c.sunFwd ? c.sunFwd.clone() : new THREE.Vector3().subVectors(c.look, c.pos)).setY(0).normalize(), right = new THREE.Vector3(-fwd.z, 0, fwd.x);
    const az = THREE.MathUtils.degToRad(L.az), el = THREE.MathUtils.degToRad(L.el);
    this.sunDir.copy(fwd).multiplyScalar(Math.cos(az)).addScaledVector(right, Math.sin(az)).multiplyScalar(Math.cos(el)).setY(Math.sin(el)).normalize();
    const focus = new THREE.Vector3(c.x, 0, 0);
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    this.sun.position.copy(focus).addScaledVector(this.sunDir, 200); this.sun.target.position.copy(focus);
    const Rr = c.light === "golden" ? 32 : 20, sc = this.sun.shadow.camera;
    sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 20; sc.far = 420; sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * (Rr / 12);
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.ground); this.hemi.intensity = L.hemiI;
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
    TONE.uLambert.value = L.lambert; TONE.uSideK.value = L.sideK; TONE.uTerm.value = L.term; TONE.uBounce.value.set(...K.bounce); TONE.uSat.value = K.sat;
    CHAR.uCharTint.value.set(...L.charTint); CHAR.uCharShade.value = L.charShade; CHAR.uGrad.value = L.charGrad;
    CHAR.uBodyGrad.value = L.bodyGrad; CHAR.uSideTint.value.set(...L.sideTint);
    const su = this.skyMat.uniforms;
    K.sky.c.forEach((h, i) => untone(h, su["c" + i].value));
    const e = K.sky.e.map((deg) => THREE.MathUtils.degToRad(deg));
    su.e.value.set(e[1], e[2], e[3], e[4]);
    this.sky.position.copy(cam.position);
    untone(L.fog, this.fog.color); this.fog.near = L.fogNear; this.fog.far = L.fogFar;
    scene.fog = this.fog; scene.background = null;
    this.clouds.forEach((m, i) => {
      (m.material as THREE.MeshBasicMaterial).map = this.cloudMaps[c.light][i % 4];
      m.position.x += 0; m.lookAt(cam.position.x, m.position.y, cam.position.z);
      m.position.x = X0 + (i / 14) * (X1 - X0 + 200) - 60 + t * 0.6;
    });
    // ---- characters ----
    const k = CHAR_K;
    this.actors.forEach((a) => a.hide());
    poses.forEach((p, i) => {
      const a = this.actor(i);
      const key = `${p.key}`;
      const tex = canvasTex(key, 600 * k, 1000 * k, (g) => { g.setTransform(k, 0, 0, k, 0, 0); drawChar(new Pen(g), p.who, p.expr, p.blink, p.wave, p.facing, p.sit, p.ice, p.prop); });
      a.mat.map = tex;
      a.mesh.visible = true;
      a.mesh.position.set(p.x, p.y, p.z);
      a.mesh.scale.set(p.flip * p.size * p.sx, p.size * p.sy, 1);
      a.mesh.rotation.set(0, Math.atan2(cam.position.x - p.x, cam.position.z - p.z), p.lean);
      a.blob.visible = true; a.blob.position.set(p.x, 0.135, p.z + 0.02); a.blob.scale.set(1.05 * p.size, 0.42 * p.size, 1);
    });
    // ---- effects ----
    this.fxs.forEach((f) => (f.mesh.visible = false));
    fx.forEach((d, i) => {
      const f = this.fx(i), cw = 400, ch = 400;
      const q = Math.round(d.phase * 12) / 12;
      f.mat.map = canvasTex(`fx|${d.kind}|${q}|${d.color ?? ""}`, cw, ch, (g) => drawFx(new Pen(g), d.kind, q, d.color));
      f.mat.opacity = d.alpha;
      f.mesh.visible = d.alpha > 0.01 && d.scale > 0.01;
      f.mesh.position.set(d.x, d.y, d.z);
      f.mesh.scale.set(d.size * d.scale * (cw / Math.max(cw, ch)), d.size * d.scale * (ch / Math.max(cw, ch)), 1);
      f.mesh.rotation.set(0, Math.atan2(cam.position.x - d.x, cam.position.z - d.z), d.rot);
    });
  }
}
