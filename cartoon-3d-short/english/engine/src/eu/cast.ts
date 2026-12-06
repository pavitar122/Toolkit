// English Unlocked cast + effect drawings, in the bridge short's character style (toon.ts: bean heads, plum ink,
// stick limbs, painted crescents). Everything is drawn on Canvas2D and used as camera-facing cards in the 3D town.
import { Pen, bodyFront, INK, Outfit, Expr, mix } from "../look/toon";
import type { Who, FxKind, HeldProp } from "./data";

// Indian everyday cast (our own): warm skin tones, black hair, bright kurta / shirt colours
const S = { light: "#f2c7a0", mid: "#e0ab80", warm: "#c99067", deep: "#a8724f" };
export const OUTFITS: Record<Who, Outfit> = {
  host: { jacket: "#e8823a", pants: "#2f3b52", boots: "#4a3426", hat: "hair", hair: "#22181a", skin: S.mid, moustache: "#22181a", buttons: "#ffd84a" },
  girl: { jacket: "#c25a7a", pants: "#3b3f52", boots: "#5a3b2a", hat: "hair", hair: "#22181a", skin: S.light, dress: "#d4547e" },
  boy: { jacket: "#3f6fb5", pants: "#2f3b52", boots: "#f4f1ea", hat: "cap", cap: "#e2453c", skin: S.warm, build: "kid" },
  man: { jacket: "#5d7a3a", pants: "#3b3f52", boots: "#4a3426", hat: "hair", hair: "#22181a", skin: S.warm },
  woman: { jacket: "#d9a441", pants: "#3b3f52", boots: "#5a3b2a", hat: "hair", hair: "#2a1d17", skin: S.mid, dress: "#2f8f8a" },
  kid: { jacket: "#f08a2c", pants: "#3b5b9a", boots: "#f4f1ea", hat: "hair", hair: "#22181a", skin: S.light, build: "kid" },
  elder: { jacket: "#f1efe6", pants: "#8a7a66", boots: "#5a3b2a", hat: "hair", hair: "#d9d6d0", skin: S.warm, moustache: "#d9d6d0", build: "stout" },
  boss: { jacket: "#2f3b52", pants: "#2a2f3d", boots: "#1e1a1c", hat: "hair", hair: "#22181a", skin: S.mid, build: "stout", buttons: "#d9dde0" },
  friend: { jacket: "#7b5ac9", pants: "#3b3f52", boots: "#4a3426", hat: "hair", hair: "#2a1d17", skin: S.deep },
  student: { jacket: "#f4f1ea", pants: "#3b5b9a", boots: "#1e1a1c", hat: "hair", hair: "#22181a", skin: S.light, build: "kid", buttons: "#3b5b9a" },
};
export const SEEDS: Record<Who, number> = { host: 3, girl: 7, boy: 11, man: 2, woman: 5, kid: 13, elder: 17, boss: 19, friend: 23, student: 29 };

/** canvas size of a character card (design 600 x 1000 at scale k) */
export const CHAR_K = 1.15;
export const charKey = (who: Who, expr: Expr, blink: number, wave: number | null, facing: number, sit: boolean, ice: boolean) =>
  `${who}|${expr}|${blink}|${wave === null ? "-" : wave.toFixed(1)}|${facing}|${sit ? 1 : 0}|${ice ? 1 : 0}`;

/** held props are drawn IN the right hand (same arm pose as the ice cream), never as a separate floating card */
const holdProp = (prop: HeldProp) => ({
  hold: (p: Pen, hx: number, hy: number, u: number) => {
    const k = (88 * u) / 300, g = p.g, rot = p.rot;
    p.rot = null;
    g.save(); g.translate(hx - 150 * k, hy - 252 * k); g.scale(k, k);
    drawProp(p, prop);
    g.restore();
    p.rot = rot;
  },
});

export const drawChar = (p: Pen, who: Who, expr: Expr, blink: number, wave: number | null, facing: -1 | 0 | 1, sit: boolean, ice: boolean, held?: HeldProp) => {
  bodyFront(p, OUTFITS[who], {
    mode: sit ? "sit" : "stand", expr, blink, facing, seed: SEEDS[who],
    prop: ice ? "icecream" : held && held !== "none" ? holdProp(held) : null,
    ...(wave === null ? {} : { wave }),
  });
};

// ---------------- effects (all on a 400 x 400 canvas unless noted; t = 0..1 loop phase) ----------------
type P2 = [number, number];
const R = (d: number) => (d * Math.PI) / 180;
const drop = (cx: number, cy: number, s: number): P2[] => {
  const pts: P2[] = [];
  for (let k = 0; k <= 24; k++) {
    const a = R(-90 + (k * 360) / 24), r = s * (1 - 0.55 * Math.max(0, -Math.sin(a)) ** 3);
    pts.push([cx + r * 0.72 * Math.cos(a), cy + r * Math.sin(a) - s * 0.2 * Math.max(0, -Math.sin(a)) ** 6 * 2.2]);
  }
  return pts;
};

export const FX_SIZE: Partial<Record<FxKind, [number, number]>> = {};

/** physical effects on a face only (card centred on the face): tears, food crumbs. No symbols. */
export const drawFx = (p: Pen, kind: FxKind, t: number, color?: string) => {
  switch (kind) {
    case "tears": { // two streams falling from the eyes
      for (const side of [-1, 1]) for (let k = 0; k < 3; k++) {
        const u = (t + k / 3) % 1, x = 200 + side * (62 + 30 * u), y = 150 + 230 * u;
        p.poly(drop(x, y, 26 - 8 * u), color ?? "#7fd0ff", 6);
      }
      for (const side of [-1, 1]) p.line([[200 + side * 58, 140], [200 + side * 66, 220]], "#bfe8ff", 10, false);
      break;
    }
    case "crumbs": { // food smeared at the mouth corners + under the lip, crumbs on the cheeks (the mouth stays visible)
      const c = color ?? "#7a4a2a";
      p.ell(118, 236, 52, 34, c, 0, 0, 360, -20); p.ell(286, 232, 54, 32, c, 0, 0, 360, 25); p.ell(205, 290, 70, 26, c, 0);
      for (const [x, y, r] of [[80, 180, 14], [325, 176, 12], [150, 318, 12], [268, 320, 14], [345, 262, 10], [58, 262, 11], [112, 150, 9]] as [number, number, number][]) p.ell(x, y, r, r, c, 4);
      p.ell(108, 228, 16, 8, "#a8714a", 0); p.ell(296, 224, 16, 8, "#a8714a", 0);
      break;
    }
    default: break;
  }
};

/** held props the bridge cast does not have, drawn as a small card next to the hand (300 x 300) */
export const drawProp = (p: Pen, prop: HeldProp) => {
  switch (prop) {
    case "book": p.poly([[40, 90], [150, 70], [150, 250], [40, 270]], "#3f6fb5", 10); p.poly([[150, 70], [260, 90], [260, 270], [150, 250]], "#5a8fd6", 10); p.stroke([[150, 70], [150, 250]], 10); break;
    case "phone": p.g.save(); p.g.beginPath(); p.g.roundRect(95, 40, 110, 210, 22); p.g.fillStyle = "#2f3b52"; p.g.fill(); p.g.lineWidth = 10; p.g.strokeStyle = INK; p.g.stroke(); p.g.restore(); p.poly([[110, 60], [190, 60], [190, 220], [110, 220]], "#8fd3ff", 0); break;
    case "cup": p.poly([[90, 110], [210, 110], [195, 250], [105, 250]], "#f4f1ea", 10); p.arc(220, 170, 34, 40, -80, 80, 12); p.stroke([[130, 90], [140, 50]], 8, "#cfd6e0"); p.stroke([[170, 90], [180, 40]], 8, "#cfd6e0"); break;
    case "gift": p.poly([[60, 120], [240, 120], [240, 270], [60, 270]], "#e8453c", 10); p.poly([[135, 120], [165, 120], [165, 270], [135, 270]], "#ffd84a", 6); p.ell(120, 100, 40, 26, "#ffd84a", 8); p.ell(180, 100, 40, 26, "#ffd84a", 8); break;
    case "flower": p.stroke([[150, 140], [150, 280]], 12, "#3f8f3a"); for (let k = 0; k < 6; k++) { const a = R(k * 60); p.ell(150 + 42 * Math.cos(a), 110 + 42 * Math.sin(a), 30, 30, "#ff8fb1", 8); } p.ell(150, 110, 28, 28, "#ffd84a", 8); break;
    case "bag": p.arc(150, 120, 60, 60, 180, 360, 14); p.poly([[60, 120], [240, 120], [260, 270], [40, 270]], "#b5653f", 10); break;
    case "cake": { // round two-layer cake with icing drips and a cherry
      p.poly([[50, 160], [250, 160], [250, 265], [50, 265]], "#8a4f2f", 10);
      p.poly([[50, 160], [250, 160], [250, 190], [218, 205], [190, 188], [150, 210], [110, 190], [80, 206], [50, 188]], "#ffd6e2", 8);
      p.ell(150, 160, 100, 26, "#ffe7ef", 10); p.ell(150, 128, 20, 20, "#e2453c", 8); p.stroke([[150, 110], [165, 82]], 7);
      p.ell(150, 268, 118, 18, "#f4f1ea", 8);
      break;
    }
    case "plate": p.ell(150, 190, 125, 48, "#f4f1ea", 10); p.ell(150, 186, 80, 28, "#e3dccd", 6); p.ell(130, 182, 10, 6, "#7a4a2a", 0); p.ell(172, 190, 8, 5, "#7a4a2a", 0); break;
    case "umbrella": p.stroke([[150, 120], [150, 270]], 12); p.arc(130, 270, 20, 20, 0, 180, 12); p.poly([[30, 130], [70, 70], [150, 40], [230, 70], [270, 130], [230, 120], [190, 130], [150, 120], [110, 130], [70, 120]], "#3f6fb5", 10); p.stroke([[150, 40], [150, 120]], 6); break;
    case "letter": p.poly([[40, 90], [260, 90], [260, 240], [40, 240]], "#fff8e8", 10); p.stroke([[40, 90], [150, 170], [260, 90]], 9); p.ell(150, 178, 18, 18, "#e2453c", 6); break;
    case "trophy": p.poly([[90, 50], [210, 50], [200, 140], [150, 175], [100, 140]], "#ffd84a", 10); p.arc(85, 85, 35, 35, 90, 270, 12); p.arc(215, 85, 35, 35, -90, 90, 12); p.poly([[135, 170], [165, 170], [170, 220], [130, 220]], "#e8b830", 8); p.poly([[95, 220], [205, 220], [215, 262], [85, 262]], "#8a5a3c", 10); p.ell(125, 85, 12, 26, "#fff8c8", 0); break;
    case "ball": p.ell(150, 160, 105, 105, "#e2453c", 10); p.arc(150, 160, 105, 40, 0, 360, 8, "#fff8e8"); p.ell(110, 115, 22, 14, "#ff8f80", 0, 0, 360, -30); break;
    case "bat": // cricket bat held upright, about a kid's height: grip in the hand (150, 252), blade above
      p.line([[150, 330], [150, 110]], "#3f6fb5", 46);
      p.poly([[86, 120], [214, 120], [208, -400], [150, -440], [92, -400]], "#d39a52", 14);
      p.stroke([[150, 80], [150, -370]], 10, "#b47a3a"); break;
    case "laptop": p.poly([[60, 60], [240, 60], [240, 190], [60, 190]], "#2f3b52", 10); p.poly([[75, 75], [225, 75], [225, 175], [75, 175]], "#8fd3ff", 0); p.poly([[30, 195], [270, 195], [250, 235], [50, 235]], "#9aa3b5", 10); break;
    default: break;
  }
};

/** soft contact shadow under the feet (multiplied onto the ground) */
export const drawBlob = (g: CanvasRenderingContext2D, w: number, h: number, col = "#6a5e70") => {
  g.fillStyle = "#ffffff"; g.fillRect(0, 0, w, h);
  const r = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
  r.addColorStop(0, mix(col, "#ffffff", 0.0)); r.addColorStop(0.55, mix(col, "#ffffff", 0.35)); r.addColorStop(1, "#ffffff");
  g.save(); g.translate(w / 2, h / 2); g.scale(1, h / w); g.translate(-w / 2, -h / 2);
  g.fillStyle = r; g.beginPath(); g.arc(w / 2, h / 2, w / 2, 0, Math.PI * 2); g.fill(); g.restore();
};
