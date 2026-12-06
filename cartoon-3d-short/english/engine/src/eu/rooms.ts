// Story sets that are not the street: an office floor (workspace), the boss's cabin, a living room, a wedding lawn, a
// classroom (the word on the blackboard), a kitchen, a bedroom, a cafe, a doctor's room and a kirana store. Each one is
// an open-roofed stage set standing on its own spot past the end of the street: a floor, a painted back wall and two
// side walls (10 m tall, so no shot sees over them; they cast no shadows, so the inside stays evenly lit), and 3D
// furniture just behind the cast (z -2..-6) so it is in frame in every shot.
import * as THREE from "three";
import { Batch, V, lam, quad } from "../look/build";
import { ctex, rng } from "../look/paint";

const UB = new THREE.BoxGeometry(1, 1, 1);
const box = (b: Batch, mat: THREE.Material, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number) =>
  b.add(UB, mat, new THREE.Matrix4().compose(V((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), new THREE.Quaternion(), V(x1 - x0, y1 - y0, z1 - z0)));
const cyl = (b: Batch, mat: THREE.Material, x: number, y0: number, z: number, r0: number, r1: number, h: number, n = 16) =>
  b.add(new THREE.CylinderGeometry(r1, r0, h, n), mat, new THREE.Matrix4().makeTranslation(x, y0 + h / 2, z));
const ball = (b: Batch, mat: THREE.Material, x: number, y: number, z: number, r: number, sy = 1) =>
  b.add(new THREE.SphereGeometry(1, 18, 12), mat, new THREE.Matrix4().compose(V(x, y, z), new THREE.Quaternion(), V(r, r * sy, r)));
const col = (c: string) => lam("rm" + c, () => ({ color: c }));
const tex = (key: string, t: THREE.Texture) => lam("rmt" + key, () => ({ map: t, side: THREE.DoubleSide }));
/** a picture standing flat on a wall (facing +z) */
const panel = (b: Batch, mat: THREE.Material, x0: number, x1: number, y0: number, y1: number, z: number) =>
  b.add(quad(V(x0, y0, z), V(x1, y0, z), V(x1, y1, z), V(x0, y1, z)), mat);

let skylineDusk = false;   // windows painted with an evening sky (a described room's "view": "dusk")
const W = 26, H = 10, Z0 = -7, Z1 = 10;   // room: 26 m wide, back wall at z -7, open towards the camera
const rr = (g: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) => { g.beginPath(); g.roundRect(x, y, w, h, r); };

/** floor, back wall and side walls (no shadows), skirting */
const shell = (nb: Batch, b: Batch, x: number, key: string, floor: THREE.Texture, fu: number, fv: number, back: THREE.Texture, side: THREE.Texture, skirt: string) => {
  const xl = x - W / 2, xr = x + W / 2;
  nb.add(quad(V(xl, 0.02, Z1), V(xr, 0.02, Z1), V(xr, 0.02, Z0), V(xl, 0.02, Z0), fu, fv), tex(key + "floor", floor));
  nb.add(quad(V(xl, 0, Z0), V(xr, 0, Z0), V(xr, H, Z0), V(xl, H, Z0)), tex(key + "back", back));
  nb.add(quad(V(xl, 0, Z1), V(xl, 0, Z0), V(xl, H, Z0), V(xl, H, Z1)), tex(key + "side", side));
  nb.add(quad(V(xr, 0, Z0), V(xr, 0, Z1), V(xr, H, Z1), V(xr, H, Z0)), tex(key + "side", side));
  box(b, col(skirt), xl, xr, 0, 0.22, Z0, Z0 + 0.08);
};

// ---------------- painted walls / floors ----------------
const skyline = (g: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: () => number, dusk = false) => {
  const gr = g.createLinearGradient(0, y, 0, y + h);
  gr.addColorStop(0, dusk ? "#f6b26b" : "#8fd0f5"); gr.addColorStop(1, dusk ? "#fbe3b0" : "#d8f0fb");
  g.fillStyle = gr; g.fillRect(x, y, w, h);
  g.fillStyle = "rgba(255,255,255,.85)";
  for (let i = 0; i < 3; i++) { const cx = x + r() * w, cy = y + h * (0.12 + r() * 0.2); g.beginPath(); g.ellipse(cx, cy, 40, 14, 0, 0, 7); g.ellipse(cx + 30, cy - 8, 30, 14, 0, 0, 7); g.fill(); }
  let bx = x;
  while (bx < x + w) {
    const bw = 30 + r() * 60, bh = h * (0.25 + r() * 0.45);
    g.fillStyle = ["#9db3c9", "#b7c6d6", "#8aa1ba", "#c4cfdc"][Math.floor(r() * 4)];
    g.fillRect(bx, y + h - bh, bw, bh);
    g.fillStyle = "rgba(255,255,255,.55)";
    for (let wy = y + h - bh + 10; wy < y + h - 10; wy += 18) for (let wx = bx + 6; wx < bx + bw - 8; wx += 14) g.fillRect(wx, wy, 7, 9);
    bx += bw + 4;
  }
};
const frameWin = (g: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: () => number, frame: string, panes = 2) => {
  skyline(g, x, y, w, h, r, skylineDusk);
  g.strokeStyle = frame; g.lineWidth = 16; g.strokeRect(x, y, w, h);
  g.lineWidth = 8; for (let k = 1; k < panes; k++) { g.beginPath(); g.moveTo(x + (w * k) / panes, y); g.lineTo(x + (w * k) / panes, y + h); g.stroke(); }
  g.fillStyle = frame; g.fillRect(x - 14, y + h, w + 28, 14);
};
const clock = (g: CanvasRenderingContext2D, x: number, y: number, s: number) => {
  g.fillStyle = "#fffdf4"; g.strokeStyle = "#2b2f3a"; g.lineWidth = s * 0.12;
  g.beginPath(); g.arc(x, y, s, 0, 7); g.fill(); g.stroke();
  g.lineWidth = s * 0.09; g.beginPath(); g.moveTo(x, y); g.lineTo(x, y - s * 0.7); g.moveTo(x, y); g.lineTo(x + s * 0.5, y + s * 0.15); g.stroke();
};
/** the wall canvases are 2080 x 800 for 26 x 10 m: 80 px a metre, y = 800 at the floor */
const M = 80, FL = 800;

const officeBack = () => ctex("rmOfficeBack", 2080, 800, (g, r) => {
  g.fillStyle = "#dfe7ee"; g.fillRect(0, 0, 2080, 800);
  g.fillStyle = "#c9d6e2"; g.fillRect(0, FL - 1.1 * M, 2080, 1.1 * M);
  for (const wx of [180, 640, 1240, 1700]) frameWin(g, wx, FL - 5.6 * M, 2.6 * M, 3.4 * M, r, "#5d6b7d", 3);
  clock(g, 1040, FL - 6.2 * M, 34);
  g.fillStyle = "#2f3b52"; rr(g, 900, FL - 8.6 * M, 280, 70, 10); g.fill();
  g.fillStyle = "#fff"; g.font = "800 44px 'Baloo 2', Arial"; g.textAlign = "center"; g.fillText("WORK HARD", 1040, FL - 8.6 * M + 50);
});
const officeSide = () => ctex("rmOfficeSide", 1360, 800, (g) => { g.fillStyle = "#d6e0ea"; g.fillRect(0, 0, 1360, 800); g.fillStyle = "#c2d0dd"; g.fillRect(0, FL - 1.1 * M, 1360, 1.1 * M); });
const carpet = () => ctex("rmCarpet", 256, 256, (g, r) => {
  g.fillStyle = "#8d97a6"; g.fillRect(0, 0, 256, 256);
  g.fillStyle = "#838d9c"; g.fillRect(0, 0, 128, 128); g.fillRect(128, 128, 128, 128);
  for (let i = 0; i < 500; i++) { g.fillStyle = r() > 0.5 ? "rgba(255,255,255,.05)" : "rgba(0,0,0,.05)"; g.fillRect(r() * 256, r() * 256, 3, 3); }
});
const cabinBack = () => ctex("rmCabinBack", 2080, 800, (g, r) => {
  g.fillStyle = "#efe2c6"; g.fillRect(0, 0, 2080, 800);
  g.fillStyle = "#8a5a3c"; g.fillRect(0, FL - 1.4 * M, 2080, 1.4 * M);
  g.strokeStyle = "#744a30"; g.lineWidth = 6; for (let x = 0; x < 2080; x += 120) { g.beginPath(); g.moveTo(x, FL - 1.4 * M); g.lineTo(x, FL); g.stroke(); }
  g.fillStyle = "#6a432b"; g.fillRect(0, FL - 1.4 * M - 12, 2080, 14);
  frameWin(g, 1180, FL - 6.0 * M, 4.2 * M, 3.8 * M, r, "#6a432b", 3);
  g.fillStyle = "rgba(255,255,255,.35)"; for (let y = FL - 6.0 * M; y < FL - 4.6 * M; y += 16) g.fillRect(1180, y, 4.2 * M, 7);   // blinds pulled half up
  // framed certificates + clock
  for (const [fx, fy] of [[620, FL - 5.4 * M], [820, FL - 5.0 * M]]) { g.fillStyle = "#b0873f"; g.fillRect(fx, fy, 150, 110); g.fillStyle = "#fffdf4"; g.fillRect(fx + 12, fy + 12, 126, 86); g.fillStyle = "#c0353a"; g.beginPath(); g.arc(fx + 75, fy + 72, 12, 0, 7); g.fill(); g.fillStyle = "#b9b2a0"; for (let k = 0; k < 3; k++) g.fillRect(fx + 30, fy + 26 + k * 12, 90, 5); }
  clock(g, 1000, FL - 7.6 * M, 40);
});
const cabinSide = () => ctex("rmCabinSide", 1360, 800, (g) => { g.fillStyle = "#e9dbbd"; g.fillRect(0, 0, 1360, 800); g.fillStyle = "#8a5a3c"; g.fillRect(0, FL - 1.4 * M, 1360, 1.4 * M); });
const planks = (key: string, a: string, bcol: string) => ctex(key, 256, 256, (g, r) => {
  for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? a : bcol; g.fillRect(0, i * 32, 256, 32); g.fillStyle = "rgba(0,0,0,.18)"; g.fillRect(0, i * 32, 256, 2); const o = r() * 256; g.fillRect(o, i * 32, 2, 32); }
});
const books = () => ctex("rmBooks", 256, 512, (g, r) => {
  g.fillStyle = "#6a432b"; g.fillRect(0, 0, 256, 512);
  for (let s = 0; s < 4; s++) {
    const y0 = 20 + s * 122; let x = 14;
    g.fillStyle = "#4e301e"; g.fillRect(0, y0 + 100, 256, 14);
    while (x < 236) { const w = 10 + r() * 16, h = 60 + r() * 38; g.fillStyle = ["#c0353a", "#3f6fb5", "#2f8f4a", "#e0a030", "#6b4a9a", "#efe3c8"][Math.floor(r() * 6)]; g.fillRect(x, y0 + 100 - h, w, h); x += w + 2; }
  }
});
const homeBack = () => ctex("rmHomeBack", 2080, 800, (g, r) => {
  g.fillStyle = "#f6dcc4"; g.fillRect(0, 0, 2080, 800);
  g.fillStyle = "rgba(214,120,90,.18)";
  for (let y = 20; y < FL; y += 70) for (let x = (y / 70) % 2 ? 35 : 0; x < 2080; x += 70) { g.beginPath(); g.arc(x, y, 9, 0, 7); g.fill(); }
  g.fillStyle = "#e7c3a4"; g.fillRect(0, FL - 1.0 * M, 2080, 1.0 * M);
  // window with curtains
  const wx = 300, wy = FL - 5.8 * M, ww = 3.0 * M, wh = 3.4 * M;
  frameWin(g, wx, wy, ww, wh, r, "#ffffff", 2);
  for (const cx of [wx - 50, wx + ww - 30]) { g.fillStyle = "#d9573f"; g.fillRect(cx, wy - 40, 80, wh + 90); g.fillStyle = "rgba(255,255,255,.18)"; for (let k = 0; k < 4; k++) g.fillRect(cx + 8 + k * 18, wy - 40, 6, wh + 90); }
  g.fillStyle = "#8a5a3c"; g.fillRect(wx - 80, wy - 50, ww + 160, 12);
  // family photos + clock above the sofa
  const ph = [[860, FL - 5.2 * M, 150, 120], [1040, FL - 5.6 * M, 120, 150], [1190, FL - 5.1 * M, 160, 110]];
  for (const [px, py, pw, phh] of ph) {
    g.fillStyle = "#8a5a3c"; g.fillRect(px, py, pw, phh); g.fillStyle = "#bfe3f5"; g.fillRect(px + 10, py + 10, pw - 20, phh - 20);
    g.fillStyle = "#62ae4c"; g.fillRect(px + 10, py + phh - 40, pw - 20, 30);
    for (let k = 0; k < 2; k++) { g.fillStyle = "#f0c29a"; g.beginPath(); g.arc(px + pw * (0.35 + k * 0.3), py + phh * 0.45, 14, 0, 7); g.fill(); g.fillStyle = ["#2f8f8a", "#d4576b"][k]; g.fillRect(px + pw * (0.35 + k * 0.3) - 12, py + phh * 0.45 + 14, 24, 30); }
  }
  clock(g, 1620, FL - 6.0 * M, 38);
  g.fillStyle = "#62ae4c"; g.fillRect(1500, FL - 3.2 * M, 260, 10);   // a small shelf with pots
  for (let k = 0; k < 3; k++) { g.fillStyle = "#c9775a"; g.fillRect(1520 + k * 80, FL - 3.2 * M - 40, 40, 40); g.fillStyle = "#56a447"; g.beginPath(); g.arc(1540 + k * 80, FL - 3.2 * M - 50, 24, 0, 7); g.fill(); }
});
const homeSide = () => ctex("rmHomeSide", 1360, 800, (g) => { g.fillStyle = "#f2d4ba"; g.fillRect(0, 0, 1360, 800); g.fillStyle = "#e7c3a4"; g.fillRect(0, FL - M, 1360, M); });
const tiles = (key: string, a: string, bcol: string) => ctex(key, 256, 256, (g) => {
  g.fillStyle = a; g.fillRect(0, 0, 256, 256); g.fillStyle = bcol; g.fillRect(0, 0, 128, 128); g.fillRect(128, 128, 128, 128);
  g.strokeStyle = "rgba(0,0,0,.12)"; g.lineWidth = 3; g.strokeRect(0, 0, 128, 128); g.strokeRect(128, 128, 128, 128);
});
const rugTex = () => ctex("rmRug", 512, 320, (g) => {
  g.fillStyle = "#3f6fb5"; g.fillRect(0, 0, 512, 320);
  g.fillStyle = "#e8c23a"; g.fillRect(24, 24, 464, 272); g.fillStyle = "#c0353a"; g.fillRect(48, 48, 416, 224);
  g.fillStyle = "#e8c23a"; g.beginPath(); g.ellipse(256, 160, 120, 70, 0, 0, 7); g.fill(); g.fillStyle = "#3f6fb5"; g.beginPath(); g.ellipse(256, 160, 70, 38, 0, 0, 7); g.fill();
});
const tvTex = () => ctex("rmTv", 256, 160, (g) => {
  g.fillStyle = "#1c2230"; g.fillRect(0, 0, 256, 160);
  const gr = g.createLinearGradient(0, 0, 256, 160); gr.addColorStop(0, "#2f6fb5"); gr.addColorStop(1, "#7cc4ef");
  g.fillStyle = gr; g.fillRect(10, 10, 236, 140); g.fillStyle = "#ffd84a"; g.beginPath(); g.arc(80, 70, 26, 0, 7); g.fill();
  g.fillStyle = "#62ae4c"; g.beginPath(); g.moveTo(10, 150); g.lineTo(120, 80); g.lineTo(246, 150); g.fill();
});
const draped = (key: string, wide: number, banner: string | null) => ctex(key, wide, 800, (g, r) => {
  const cols = ["#c0353a", "#e0762c", "#d4576b", "#e8b03a"];
  const n = Math.round(wide / 104);
  for (let i = 0; i < n; i++) {
    const gr = g.createLinearGradient(i * 104, 0, i * 104 + 104, 0);
    gr.addColorStop(0, cols[i % 4]); gr.addColorStop(0.5, "#fff1d6"); gr.addColorStop(0.52, cols[i % 4]); gr.addColorStop(1, cols[(i + 1) % 4]);
    g.fillStyle = gr; g.globalAlpha = 0.9; g.fillRect(i * 104, 0, 104, 800); g.globalAlpha = 1;
  }
  // swags of marigold strings
  for (let k = 0; k < n; k++) for (let j = 0; j <= 20; j++) {
    const u = j / 20, x = k * 104 + u * 104, y = 120 + Math.sin(u * Math.PI) * 60;
    g.fillStyle = j % 2 ? "#f08a2c" : "#ffd84a"; g.beginPath(); g.arc(x, y, 9, 0, 7); g.fill();
  }
  for (let k = 0; k <= n; k++) for (let j = 0; j < 22; j++) { g.fillStyle = j % 2 ? "#f08a2c" : "#ffd84a"; g.beginPath(); g.arc(k * 104, 130 + j * 14, 8, 0, 7); g.fill(); }
  // fairy lights
  for (let i = 0; i < 160; i++) { g.fillStyle = "rgba(255,240,170,.95)"; g.beginPath(); g.arc(r() * wide, 40 + r() * 500, 3 + r() * 2, 0, 7); g.fill(); }
  if (banner) {
    g.fillStyle = "#8c1d3a"; rr(g, wide / 2 - 420, 240, 840, 130, 26); g.fill();
    g.strokeStyle = "#ffd84a"; g.lineWidth = 10; g.stroke();
    g.fillStyle = "#ffe9a8"; g.font = "800 92px 'Baloo 2', Arial"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(banner, wide / 2, 312);
  }
});
const redCarpet = () => ctex("rmRedCarpet", 128, 256, (g) => { g.fillStyle = "#b8283a"; g.fillRect(0, 0, 128, 256); g.fillStyle = "#e8c23a"; g.fillRect(0, 0, 10, 256); g.fillRect(118, 0, 10, 256); });
const lawn = () => ctex("rmLawn", 256, 256, (g, r) => { g.fillStyle = "#6cb54e"; g.fillRect(0, 0, 256, 256); for (let i = 0; i < 900; i++) { g.fillStyle = r() > 0.5 ? "#5ea845" : "#7cc25a"; g.fillRect(r() * 256, r() * 256, 2, 7); } });
const noticeTex = (txt: string) => ctex("rmNotice" + txt, 512, 400, (g) => {
  g.fillStyle = "#b07a48"; g.fillRect(0, 0, 512, 400); g.fillStyle = "#d9b48a"; g.fillRect(18, 18, 476, 364);
  g.save(); g.translate(256, 200); g.rotate(-0.04);
  g.fillStyle = "#fffdf4"; g.fillRect(-190, -140, 380, 280);
  g.fillStyle = "#c0353a"; g.font = "800 78px 'Baloo 2', Arial"; g.textAlign = "center"; g.textBaseline = "middle";
  const words = txt.split(" "), lines = words.length > 2 ? [words.slice(0, Math.ceil(words.length / 2)).join(" "), words.slice(Math.ceil(words.length / 2)).join(" ")] : [txt];
  let px = 78; while (px > 36 && Math.max(...lines.map((l) => g.measureText(l).width)) > 340) { px -= 4; g.font = `800 ${px}px 'Baloo 2', Arial`; }
  lines.forEach((l, k) => g.fillText(l, 0, (k - (lines.length - 1) / 2) * px * 1.05));
  g.restore();
  for (const [x, y] of [[80, 70], [430, 66], [90, 330], [424, 334]]) { g.fillStyle = "#c0353a"; g.beginPath(); g.arc(x, y, 10, 0, 7); g.fill(); }
  g.fillStyle = "#ffd84a"; g.fillRect(40, 250, 70, 70); g.fillStyle = "#9fdcf0"; g.fillRect(400, 120, 70, 60);
});
const nameplate = (txt = "BOSS") => ctex("rmNameplate" + txt, 256, 64, (g) => { g.fillStyle = "#2b2f3a"; g.fillRect(0, 0, 256, 64); g.fillStyle = "#e8c23a"; g.font = "800 44px 'Baloo 2', Arial"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(txt, 128, 34); });

// ---------------- furniture ----------------
const chair = (b: Batch, x: number, z: number, c: string, tall = false) => {
  box(b, col(c), x - 0.32, x + 0.32, 0.5, 0.62, z - 0.3, z + 0.3);
  box(b, col(c), x - 0.32, x + 0.32, 0.62, tall ? 1.7 : 1.25, z - 0.32, z - 0.2);
  cyl(b, col("#3a3d48"), x, 0.1, z, 0.05, 0.05, 0.4, 8); box(b, col("#3a3d48"), x - 0.32, x + 0.32, 0.04, 0.1, z - 0.05, z + 0.05);
};
const monitor = (b: Batch, x: number, y: number, z: number) => {
  box(b, col("#2b2f3a"), x - 0.38, x + 0.38, y + 0.22, y + 0.7, z - 0.04, z + 0.04);
  panel(b, lam("rmScreen", () => ({ color: "#7cc4ef" })), x - 0.33, x + 0.33, y + 0.26, y + 0.66, z + 0.045);
  box(b, col("#2b2f3a"), x - 0.05, x + 0.05, y, y + 0.22, z - 0.03, z + 0.03);
};
export const plant = (b: Batch, x: number, z: number, s = 1) => {
  cyl(b, col("#c9775a"), x, 0, z, 0.22 * s, 0.3 * s, 0.55 * s);
  for (let k = 0; k < 6; k++) { const a = k * 1.05; ball(b, col(k % 2 ? "#56a447" : "#3f8f3a"), x + Math.cos(a) * 0.22 * s, (0.8 + (k % 3) * 0.22) * s, z + Math.sin(a) * 0.18 * s, 0.26 * s, 1.3); }
};
const cubicle = (b: Batch, x: number, z: number) => {
  box(b, col("#5b8fa8"), x - 1.3, x + 1.3, 0, 1.35, z - 0.65, z - 0.58);              // partition behind
  box(b, col("#efe3c8"), x - 1.2, x + 1.2, 0.72, 0.78, z - 0.55, z + 0.15);            // desk top
  for (const sx of [-1.1, 1.1]) box(b, col("#9aa3b0"), x + sx - 0.04, x + sx + 0.04, 0, 0.72, z - 0.5, z + 0.1);
  monitor(b, x - 0.2, 0.78, z - 0.35);
  box(b, col("#fffdf4"), x + 0.55, x + 0.9, 0.78, 0.84, z - 0.3, z);                    // papers
  chair(b, x, z + 0.55, "#2f3b52");
};
const cooler = (b: Batch, x: number, z: number) => {
  box(b, col("#e8ecf2"), x - 0.3, x + 0.3, 0, 1.1, z - 0.3, z + 0.3);
  cyl(b, lam("rmWater", () => ({ color: "#8fd0f5", transparent: true, opacity: 0.85 })), x, 1.1, z, 0.26, 0.26, 0.55);
};
const desk = (b: Batch, x: number, z: number, plate = "BOSS") => {
  box(b, col("#6a432b"), x - 1.4, x + 1.4, 0.74, 0.84, z - 0.6, z + 0.6);
  box(b, col("#8a5a3c"), x - 1.35, x - 0.6, 0, 0.74, z - 0.55, z + 0.55); box(b, col("#8a5a3c"), x + 0.6, x + 1.35, 0, 0.74, z - 0.55, z + 0.55);
  box(b, col("#7a4e33"), x - 0.6, x + 0.6, 0.3, 0.74, z + 0.45, z + 0.55);
  monitor(b, x - 0.5, 0.84, z - 0.3);
  b.add(quad(V(x + 0.3, 0.84, z + 0.5), V(x + 0.9, 0.84, z + 0.5), V(x + 0.9, 1.0, z + 0.44), V(x + 0.3, 1.0, z + 0.44)), tex("nameplate" + plate, nameplate(plate)));
  for (let k = 0; k < 3; k++) box(b, col(["#c0353a", "#3f6fb5", "#e8c23a"][k]), x + 0.9, x + 1.25, 0.84 + k * 0.07, 0.9 + k * 0.07, z - 0.3, z + 0.1);   // files
  box(b, col("#2b2f3a"), x + 0.2, x + 0.45, 0.84, 0.92, z - 0.1, z + 0.12);           // phone
};

// ---------------- the sets ----------------
export const ROOM_SPOTS = { workspace: 620, cabin: 680, livingroom: 740, wedding: 800,
  classroom: 860, kitchen: 920, bedroom: 980, cafe: 1040, doctor: 1100, kirana: 1160 } as const;
export type RoomName = keyof typeof ROOM_SPOTS;

const workspace = (nb: Batch, b: Batch, x: number) => {
  shell(nb, b, x, "ws", carpet(), W / 2, (Z1 - Z0) / 2, officeBack(), officeSide(), "#5d6b7d");
  for (const cx of [-8.5, -5.2, 5.2, 8.5]) cubicle(b, x + cx, -3.6);
  for (const cx of [-6.9, -3.6, 0, 3.6, 6.9]) cubicle(b, x + cx, -5.6);
  cooler(b, x - 11.2, -5.4); plant(b, x + 11.2, -5.8, 1.3); plant(b, x - 2.6, -2.6, 1.0);
  box(b, col("#e8ecf2"), x + 10, x + 11.2, 0, 1.0, -3.2, -2.4); box(b, col("#2b2f3a"), x + 10.1, x + 11.1, 1.0, 1.08, -3.1, -2.5);   // printer
};
const cabin = (nb: Batch, b: Batch, x: number) => {
  shell(nb, b, x, "cb", planks("rmWood", "#b98a5e", "#ad7f55"), W / 3, (Z1 - Z0) / 3, cabinBack(), cabinSide(), "#4e301e");
  desk(b, x + 0.6, -2.6); chair(b, x + 0.6, -3.7, "#2b2f3a", true); chair(b, x - 1.6, -1.4, "#7a4e33");
  b.add(boxGeoTex(x - 6.2, x - 4.2, 0, 4.2, -6.9, -6.3), tex("books", books()));   // bookshelf
  box(b, col("#4e301e"), x - 6.3, x - 4.1, 0, 4.3, -6.95, -6.88);
  plant(b, x + 4.2, -4.8, 1.4); plant(b, x - 3.2, -5.6, 1.1);
  box(b, col("#6a432b"), x + 6, x + 8.4, 0, 0.9, -6.6, -5.9);                         // side cabinet
  cyl(b, col("#e8ecf2"), x + 7.2, 0.9, -6.25, 0.12, 0.09, 0.35);                     // trophy
  ball(b, col("#e8c23a"), x + 7.2, 1.38, -6.25, 0.16);
};
const livingroom = (nb: Batch, b: Batch, x: number) => {
  shell(nb, b, x, "lr", tiles("rmHomeTile", "#efe3c8", "#e6d6b6"), W / 2.5, (Z1 - Z0) / 2.5, homeBack(), homeSide(), "#b8684a");
  nb.add(quad(V(x - 3.2, 0.03, 0.8), V(x + 3.2, 0.03, 0.8), V(x + 3.2, 0.03, -3.2), V(x - 3.2, 0.03, -3.2)), tex("rug", rugTex()));
  // sofa against the back wall
  const so = col("#2f8f8a"), cu = col("#3fa7a1");
  box(b, so, x - 2.6, x + 2.6, 0.2, 0.62, -5.9, -4.7); box(b, so, x - 2.6, x + 2.6, 0.62, 1.55, -6.1, -5.7);
  for (const s of [-1, 1]) box(b, so, x + s * 2.6 - 0.25, x + s * 2.6 + 0.25, 0.2, 1.05, -6.1, -4.6);
  for (const s of [-1, 0, 1]) box(b, cu, x + s * 1.6 - 0.75, x + s * 1.6 + 0.75, 0.62, 0.8, -5.7, -4.8);
  ball(b, col("#e8c23a"), x - 1.8, 0.95, -5.5, 0.28, 0.8); ball(b, col("#d4576b"), x + 1.9, 0.95, -5.5, 0.28, 0.8);   // cushions
  // coffee table + tea
  box(b, col("#8a5a3c"), x - 1.0, x + 1.0, 0.42, 0.5, -3.6, -2.9);
  for (const sx of [-0.9, 0.9]) box(b, col("#6a432b"), x + sx - 0.05, x + sx + 0.05, 0, 0.42, -3.5, -3.0);
  cyl(b, col("#fffdf4"), x - 0.3, 0.5, -3.25, 0.08, 0.08, 0.14); cyl(b, col("#fffdf4"), x + 0.2, 0.5, -3.2, 0.08, 0.08, 0.14);
  // TV unit on the right, turned towards the sofa
  box(b, col("#8a5a3c"), x + 5.2, x + 8.2, 0, 0.7, -6.4, -5.6);
  box(b, col("#1c2230"), x + 5.6, x + 7.8, 0.75, 2.05, -6.1, -6.0);
  panel(b, tex("tv", tvTex()), x + 5.66, x + 7.74, 0.81, 1.99, -5.99);
  // floor lamp, plant, a toy ball
  cyl(b, col("#3a3d48"), x - 4.2, 0, -5.4, 0.05, 0.05, 1.9, 8); cyl(b, col("#ffe9a8"), x - 4.2, 1.9, -5.4, 0.45, 0.25, 0.5);
  plant(b, x - 7.2, -6.0, 1.3); ball(b, col("#c0353a"), x + 3.4, 0.22, -1.8, 0.22);
};
const wedding = (nb: Batch, b: Batch, x: number) => {
  shell(nb, b, x, "wd", lawn(), W / 3, (Z1 - Z0) / 3, draped("rmDrapeBack", 2080, "SHAADI MUBARAK"), draped("rmDrapeSide", 1360, null), "#8c1d3a");
  nb.add(quad(V(x - 1.2, 0.035, Z1), V(x + 1.2, 0.035, Z1), V(x + 1.2, 0.035, -4.6), V(x - 1.2, 0.035, -4.6), 1, 4), tex("redcarpet", redCarpet()));
  // stage with two thrones
  box(b, col("#fff1d6"), x - 5, x + 5, 0, 0.6, -6.9, -4.6);
  box(b, col("#e8b03a"), x - 5, x + 5, 0.5, 0.62, -4.66, -4.56);
  for (const s of [-1, 1]) {
    const tx = x + s * 1.0;
    box(b, col("#c0353a"), tx - 0.5, tx + 0.5, 0.6, 1.1, -6.4, -5.6); box(b, col("#e8b03a"), tx - 0.55, tx + 0.55, 1.1, 2.6, -6.55, -6.35);
    ball(b, col("#e8b03a"), tx, 2.7, -6.45, 0.3);
  }
  // flower pillars (marigold strings) at the stage corners and along the aisle
  for (const px of [-5.3, 5.3, -3.2, 3.2]) {
    const pz = Math.abs(px) > 4 ? -4.8 : -1.5;
    cyl(b, col("#fff1d6"), x + px, 0, pz, 0.14, 0.14, 3.2, 10);
    for (let k = 0; k < 10; k++) ball(b, col(k % 2 ? "#f08a2c" : "#ffd84a"), x + px, 0.3 + k * 0.32, pz + 0.16, 0.13);
    ball(b, col("#d4576b"), x + px, 3.35, pz, 0.32);
  }
  // round tables with white cloths and plates
  for (const [tx, tz] of [[-8.2, -3.4], [-9.6, -0.6], [8.4, -3.2], [9.8, -0.4]]) {
    cyl(b, col("#fffdf4"), x + tx, 0, tz, 0.95, 0.85, 0.78, 22);
    for (let k = 0; k < 4; k++) { const a = k * 1.57 + 0.4; cyl(b, col("#e8ecf2"), x + tx + Math.cos(a) * 0.55, 0.78, tz + Math.sin(a) * 0.55, 0.18, 0.18, 0.03, 14); }
    ball(b, col("#d4576b"), x + tx, 0.95, tz, 0.16);
  }
  // fairy-light strings over the lawn
  for (const lz of [-2.5, 1.5]) for (let k = 0; k <= 26; k++) { const u = k / 26; ball(b, col(k % 3 ? "#ffe9a8" : "#ffd84a"), x - 12 + u * 24, 6.2 - Math.sin(u * Math.PI * 3) ** 2 * 0.6, lz, 0.08); }
};
// ---------------- more sets: classroom, kitchen, bedroom, cafe, doctor, kirana ----------------
const plainWall = (key: string, base: string, low: string, lowH: number, wide: number) => ctex(key, wide, 800, (g) => { g.fillStyle = base; g.fillRect(0, 0, wide, 800); g.fillStyle = low; g.fillRect(0, FL - lowH * M, wide, lowH * M); });
const chalkboard = (word: string) => ctex("rmChalk" + word, 1024, 400, (g) => {
  g.fillStyle = "#8a5a3c"; g.fillRect(0, 0, 1024, 400); g.fillStyle = "#2f5a45"; g.fillRect(20, 20, 984, 360);
  g.strokeStyle = "rgba(255,255,255,.12)"; g.lineWidth = 30; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(60 + i * 160, 340); g.lineTo(160 + i * 160, 60); g.stroke(); }
  g.fillStyle = "#f4f1e8"; g.textAlign = "center"; g.textBaseline = "middle";
  let px = 110; g.font = `700 ${px}px 'Kalam', 'Baloo 2', Arial`;
  while (px > 50 && g.measureText(word).width > 900) { px -= 6; g.font = `700 ${px}px 'Kalam', 'Baloo 2', Arial`; }
  g.fillText(word, 512, 170);
  g.strokeStyle = "#ffd84a"; g.lineWidth = 6; g.beginPath(); g.moveTo(200, 250); g.lineTo(824, 250); g.stroke();
  g.font = "700 46px 'Kalam', Arial"; g.fillStyle = "#cfe9ff"; g.fillText("Today’s word", 512, 315);
});
const classBack = (word: string) => ctex("rmClassBack" + word, 2080, 800, (g, r) => {
  g.fillStyle = "#f3e7b8"; g.fillRect(0, 0, 2080, 800); g.fillStyle = "#7fb36a"; g.fillRect(0, FL - 1.2 * M, 2080, 1.2 * M);
  for (const wx of [120, 1640]) frameWin(g, wx, FL - 5.4 * M, 3.4 * M, 3.0 * M, r, "#3f6fb5", 2);
  g.fillStyle = "#fffdf4"; g.fillRect(470, FL - 7.6 * M, 240, 160); g.fillStyle = "#c0353a"; g.font = "800 60px 'Baloo 2', Arial"; g.textAlign = "center"; g.fillText("A B C", 590, FL - 7.6 * M + 100);
  g.fillStyle = "#9fdcf0"; g.fillRect(1380, FL - 7.6 * M, 240, 160); g.fillStyle = "#62ae4c"; g.beginPath(); g.ellipse(1450, FL - 7.6 * M + 70, 40, 50, 0.3, 0, 7); g.ellipse(1550, FL - 7.6 * M + 90, 50, 35, 0, 0, 7); g.fill();
  clock(g, 1040, FL - 8.4 * M, 36);
});
const kitchenBack = () => ctex("rmKitchenBack", 2080, 800, (g, r) => {
  g.fillStyle = "#fdf3dc"; g.fillRect(0, 0, 2080, 800);
  for (let y = FL - 3.0 * M; y < FL; y += 40) for (let x = 0; x < 2080; x += 40) { g.fillStyle = ((x + y) / 40) % 2 ? "#e6f2f0" : "#d4ebe6"; g.fillRect(x, y, 39, 39); }
  frameWin(g, 820, FL - 6.0 * M, 3.0 * M, 2.6 * M, r, "#ffffff", 2);
  g.fillStyle = "#8a5a3c"; g.fillRect(1260, FL - 4.6 * M, 520, 14); g.fillRect(260, FL - 4.6 * M, 460, 14);
  for (let k = 0; k < 9; k++) { const jx = k < 4 ? 290 + k * 110 : 1290 + (k - 4) * 100; g.fillStyle = "rgba(255,255,255,.7)"; g.fillRect(jx, FL - 4.6 * M - 80, 60, 80); g.fillStyle = ["#e8b03a", "#c0353a", "#f08a2c", "#62ae4c", "#8a5a3c"][k % 5]; g.fillRect(jx + 4, FL - 4.6 * M - 50, 52, 46); g.fillStyle = "#c0353a"; g.fillRect(jx - 2, FL - 4.6 * M - 90, 64, 12); }
  clock(g, 1040, FL - 7.6 * M, 34);
});
const bedroomBack = () => ctex("rmBedBack", 2080, 800, (g, r) => {
  g.fillStyle = "#cfe3f5"; g.fillRect(0, 0, 2080, 800);
  g.fillStyle = "rgba(255,255,255,.7)"; for (let i = 0; i < 70; i++) { const x = r() * 2080, y = r() * 600; g.beginPath(); g.moveTo(x, y - 10); g.lineTo(x + 4, y); g.lineTo(x, y + 10); g.lineTo(x - 4, y); g.fill(); }
  frameWin(g, 1500, FL - 5.8 * M, 2.8 * M, 3.0 * M, r, "#ffffff", 2);
  for (const cx of [1450, 1500 + 2.8 * M - 30]) { g.fillStyle = "#6b4a9a"; g.fillRect(cx, FL - 6.3 * M, 80, 3.9 * M); }
  g.fillStyle = "#ffd84a"; g.fillRect(380, FL - 6.6 * M, 220, 300); g.fillStyle = "#c0353a"; g.beginPath(); g.arc(490, FL - 6.6 * M + 120, 60, 0, 7); g.fill(); g.fillStyle = "#2b2f3a"; g.fillRect(410, FL - 6.6 * M + 220, 160, 20);
  g.fillStyle = "#2f8f8a"; g.fillRect(660, FL - 6.2 * M, 200, 240); g.fillStyle = "#fffdf4"; g.font = "800 50px 'Baloo 2', Arial"; g.textAlign = "center"; g.fillText("DREAM", 760, FL - 6.2 * M + 110); g.fillText("BIG", 760, FL - 6.2 * M + 170);
});
const cafeBack = () => ctex("rmCafeBack", 2080, 800, (g, r) => {
  g.fillStyle = "#3b2f2a"; g.fillRect(0, 0, 2080, 800);
  for (let y = 0; y < FL - 1.4 * M; y += 34) for (let x = (y / 34) % 2 ? 0 : 40; x < 2080; x += 80) { g.fillStyle = "#a9553e"; g.fillRect(x, y, 76, 30); }
  g.fillStyle = "#6a432b"; g.fillRect(0, FL - 1.4 * M, 2080, 1.4 * M);
  g.fillStyle = "#1f2a24"; g.fillRect(760, FL - 7.4 * M, 560, 300); g.strokeStyle = "#c9a06a"; g.lineWidth = 16; g.strokeRect(760, FL - 7.4 * M, 560, 300);
  g.fillStyle = "#ffe9a8"; g.font = "700 64px 'Kalam', Arial"; g.textAlign = "center"; g.fillText("MENU", 1040, FL - 7.4 * M + 70);
  g.font = "700 38px 'Kalam', Arial"; g.textAlign = "left"; g.fillStyle = "#f4f1e8";
  ["Chai ...... 20", "Coffee .... 40", "Samosa .... 15", "Sandwich .. 50"].forEach((l, k) => g.fillText(l, 820, FL - 7.4 * M + 130 + k * 44));
  for (const wx of [180, 1600]) frameWin(g, wx, FL - 5.6 * M, 3.2 * M, 3.2 * M, r, "#2b2f3a", 2);
  for (let k = 0; k < 8; k++) { const x = 140 + k * 260; g.strokeStyle = "#111"; g.lineWidth = 3; g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 120); g.stroke(); g.fillStyle = "#ffe9a8"; g.beginPath(); g.arc(x, 135, 18, 0, 7); g.fill(); }
});
const doctorBack = () => ctex("rmDocBack", 2080, 800, (g, r) => {
  g.fillStyle = "#e6f4f1"; g.fillRect(0, 0, 2080, 800); g.fillStyle = "#bfe0da"; g.fillRect(0, FL - 1.2 * M, 2080, 1.2 * M);
  frameWin(g, 1560, FL - 5.6 * M, 3.0 * M, 3.0 * M, r, "#ffffff", 2);
  g.fillStyle = "#fffdf4"; g.fillRect(400, FL - 6.8 * M, 200, 300); g.fillStyle = "#2b2f3a"; g.textAlign = "center";
  ([["E", 90], ["F P", 54], ["T O Z", 38], ["L P E D", 26]] as [string, number][]).forEach(([t, px], k) => { g.font = `800 ${px}px Arial`; g.fillText(t, 500, FL - 6.8 * M + 90 + k * 60); });
  g.fillStyle = "#fffdf4"; g.fillRect(680, FL - 6.6 * M, 190, 260); g.fillStyle = "#f0c29a"; g.beginPath(); g.arc(775, FL - 6.6 * M + 50, 26, 0, 7); g.fill(); g.fillRect(755, FL - 6.6 * M + 76, 40, 110); g.fillRect(720, FL - 6.6 * M + 86, 110, 18);
  g.fillStyle = "#e2453c"; g.fillRect(1010, FL - 8.6 * M, 60, 160); g.fillRect(960, FL - 8.6 * M + 50, 160, 60);
  clock(g, 1300, FL - 7.6 * M, 34);
});
const kiranaBack = () => ctex("rmKiranaBack", 2080, 800, (g, r) => {
  g.fillStyle = "#f2d38a"; g.fillRect(0, 0, 2080, 800);
  for (let s = 0; s < 5; s++) {
    const y = FL - (1.4 + s * 1.25) * M;
    g.fillStyle = "#8a5a3c"; g.fillRect(0, y, 2080, 14);
    let x = 10;
    while (x < 2070) { const w = 34 + r() * 40, h = 46 + r() * 40; g.fillStyle = ["#c0353a", "#3f6fb5", "#2f8f4a", "#e0a030", "#6b4a9a", "#f08a2c", "#ffffff", "#d4576b"][Math.floor(r() * 8)]; g.fillRect(x, y - h, w, h); g.fillStyle = "rgba(255,255,255,.55)"; g.fillRect(x + 6, y - h + 10, w - 12, 8); x += w + 6; }
  }
  g.fillStyle = "#c0353a"; rr(g, 740, 14, 600, 90, 14); g.fill(); g.fillStyle = "#fff1d6"; g.font = "800 66px 'Baloo 2', Arial"; g.textAlign = "center"; g.fillText("KIRANA STORE", 1040, 82);
});
const quiltTex = () => ctex("rmQuilt", 256, 256, (g) => { g.fillStyle = "#f08a2c"; g.fillRect(0, 0, 256, 256); g.fillStyle = "#ffd84a"; for (let y = 0; y < 256; y += 64) for (let x = (y / 64) % 2 ? 32 : 0; x < 256; x += 64) g.fillRect(x, y, 32, 32); });

const classroom = (nb: Batch, b: Batch, x: number, word: string) => {
  shell(nb, b, x, "cl", tiles("rmClassTile", "#e6dccd", "#ddd3c3"), W / 2.5, (Z1 - Z0) / 2.5, classBack(word), plainWall("rmClassSide", "#f3e7b8", "#7fb36a", 1.2, 1360), "#4e7a3c");
  panel(b, tex("chalk" + word, chalkboard(word)), x - 3.4, x + 3.4, 1.4, 4.1, Z0 + 0.06);
  box(b, col("#8a5a3c"), x - 3.6, x + 3.6, 1.3, 1.4, Z0 + 0.05, Z0 + 0.3);
  box(b, col("#8a5a3c"), x + 4.2, x + 6.2, 0, 0.9, -5.6, -4.8);
  for (let k = 0; k < 3; k++) box(b, col(["#c0353a", "#3f6fb5", "#e8c23a"][k]), x + 4.5, x + 5.3, 0.9 + k * 0.08, 0.97 + k * 0.08, -5.4, -5.0);
  ball(b, col("#3f6fb5"), x + 5.8, 1.15, -5.2, 0.22);
  for (const [bx, bz] of [[-7.5, -3.2], [-4.2, -3.2], [-7.5, -5.0], [-4.2, -5.0], [7.6, -2.6], [7.6, -0.6]]) {
    box(b, col("#b98a5e"), x + bx - 1.2, x + bx + 1.2, 0.72, 0.8, bz - 0.35, bz + 0.15); box(b, col("#b98a5e"), x + bx - 1.2, x + bx + 1.2, 0.42, 0.5, bz + 0.4, bz + 0.75);
    for (const sx of [-1.1, 1.1]) box(b, col("#3a3d48"), x + bx + sx - 0.04, x + bx + sx + 0.04, 0, 0.8, bz - 0.3, bz + 0.7);
    box(b, col("#fffdf4"), x + bx - 0.4, x + bx + 0.1, 0.8, 0.83, bz - 0.25, bz + 0.05);
  }
};
const kitchen = (nb: Batch, b: Batch, x: number) => {
  shell(nb, b, x, "kt", tiles("rmKitchenTile", "#f2e2c2", "#e8d2ac"), W / 2.5, (Z1 - Z0) / 2.5, kitchenBack(), plainWall("rmKitchenSide", "#fdf3dc", "#d4ebe6", 3, 1360), "#8a5a3c");
  box(b, col("#2f8f8a"), x - 9, x + 9, 0, 0.9, -7, -6.1); box(b, col("#e8ecf2"), x - 9.1, x + 9.1, 0.9, 1.0, -7, -6.0);
  box(b, col("#2b2f3a"), x - 4.6, x - 2.4, 1.0, 1.08, -6.8, -6.2);
  cyl(b, col("#c9ced6"), x - 4.0, 1.08, -6.5, 0.28, 0.28, 0.5); cyl(b, col("#2b2f3a"), x - 4.0, 1.58, -6.5, 0.12, 0.08, 0.14);
  cyl(b, col("#8a5a3c"), x - 3.0, 1.08, -6.5, 0.3, 0.32, 0.18);
  box(b, col("#c9ced6"), x + 2.0, x + 3.4, 0.98, 1.02, -6.8, -6.2); cyl(b, col("#c9ced6"), x + 2.7, 1.0, -6.9, 0.04, 0.04, 0.5, 8);
  for (let k = 0; k < 4; k++) cyl(b, col(["#e8b03a", "#c0353a", "#62ae4c", "#f08a2c"][k]), x + 5.2 + k * 0.45, 1.0, -6.6, 0.14, 0.14, 0.32);
  box(b, col("#e8ecf2"), x + 7.4, x + 8.8, 0, 3.1, -6.9, -5.7); box(b, col("#9aa3b0"), x + 7.5, x + 7.6, 1.6, 2.4, -5.69, -5.6);
  cyl(b, col("#b98a5e"), x - 7.6, 0.72, -3.2, 0.9, 0.9, 0.08, 20); cyl(b, col("#6a432b"), x - 7.6, 0, -3.2, 0.1, 0.1, 0.72, 10);
  for (const sx of [-1.2, 1.2]) cyl(b, col("#c0353a"), x - 7.6 + sx, 0, -3.2, 0.25, 0.25, 0.5, 14);
  cyl(b, col("#fffdf4"), x - 7.6, 0.8, -3.2, 0.25, 0.25, 0.04, 14); ball(b, col("#e8b03a"), x - 7.6, 0.9, -3.2, 0.12, 0.6);
};
const bedroom = (nb: Batch, b: Batch, x: number) => {
  shell(nb, b, x, "bd", planks("rmWoodLight", "#d8b27c", "#cda46d"), W / 3, (Z1 - Z0) / 3, bedroomBack(), plainWall("rmBedSide", "#c3dbf0", "#b0cbe3", 0, 1360), "#6b4a9a");
  box(b, col("#8a5a3c"), x - 4.6, x - 1.2, 0, 0.5, -7, -3.2); box(b, col("#8a5a3c"), x - 4.7, x - 1.1, 0, 1.6, -7, -6.75);
  b.add(boxGeoTex(x - 4.5, x - 1.3, 0.5, 0.75, -6.7, -3.3), tex("quilt", quiltTex()));
  box(b, col("#fffdf4"), x - 4.2, x - 1.6, 0.75, 0.95, -6.6, -6.0);
  box(b, col("#b98a5e"), x + 1.6, x + 4.2, 0.74, 0.82, -6.8, -5.8);
  for (const sx of [1.7, 4.1]) box(b, col("#8a5a3c"), x + sx - 0.05, x + sx + 0.05, 0, 0.74, -6.7, -5.9);
  chair(b, x + 2.9, -5.2, "#3f6fb5");
  cyl(b, col("#3a3d48"), x + 3.8, 0.82, -6.5, 0.05, 0.05, 0.5, 8); cyl(b, col("#ffd84a"), x + 3.8, 1.3, -6.5, 0.25, 0.12, 0.25);
  for (let k = 0; k < 3; k++) box(b, col(["#c0353a", "#2f8f4a", "#3f6fb5"][k]), x + 1.9, x + 2.6, 0.82 + k * 0.07, 0.88 + k * 0.07, -6.6, -6.1);
  box(b, col("#7a4e33"), x + 6.2, x + 8.4, 0, 3.4, -6.9, -6.0); box(b, col("#5a3b2a"), x + 7.28, x + 7.32, 0.2, 3.2, -5.99, -5.95);
  ball(b, col("#fffdf4"), x + 5.4, 0.22, -2.4, 0.22);
};
const cafe = (nb: Batch, b: Batch, x: number) => {
  shell(nb, b, x, "cf", planks("rmWoodDark", "#7a4e33", "#6a432b"), W / 3, (Z1 - Z0) / 3, cafeBack(), plainWall("rmCafeSide", "#a9553e", "#6a432b", 1.4, 1360), "#2b2f3a");
  box(b, col("#6a432b"), x + 3.6, x + 9.8, 0, 1.1, -6.2, -5.2); box(b, col("#2b2f3a"), x + 3.5, x + 9.9, 1.1, 1.18, -6.3, -5.1);
  box(b, col("#c9ced6"), x + 4.2, x + 5.2, 1.18, 1.9, -6.1, -5.5);
  for (let k = 0; k < 4; k++) cyl(b, col("#fffdf4"), x + 6.0 + k * 0.35, 1.18, -5.6, 0.1, 0.12, 0.16, 12);
  cyl(b, col("#e8ecf2"), x + 8.2, 1.18, -5.7, 0.4, 0.4, 0.04, 18); cyl(b, col("#d4576b"), x + 8.2, 1.22, -5.7, 0.3, 0.3, 0.26, 18);
  for (const [tx, tz] of [[-7.6, -4.6], [-4.0, -5.2], [-8.4, -1.6], [7.8, -1.8]]) {
    cyl(b, col("#e8ecf2"), x + tx, 0.74, tz, 0.55, 0.55, 0.06, 18); cyl(b, col("#2b2f3a"), x + tx, 0, tz, 0.06, 0.06, 0.74, 8);
    for (const sx of [-0.85, 0.85]) chair(b, x + tx + sx, tz, "#c0353a");
    cyl(b, col("#fffdf4"), x + tx + 0.15, 0.8, tz, 0.08, 0.1, 0.12, 12);
  }
  plant(b, x - 11, -6.2, 1.4);
};
const doctor = (nb: Batch, b: Batch, x: number) => {
  shell(nb, b, x, "dr", tiles("rmDocTile", "#f4f7f8", "#e4eef0"), W / 2.5, (Z1 - Z0) / 2.5, doctorBack(), plainWall("rmDocSide", "#e6f4f1", "#bfe0da", 1.2, 1360), "#6fa9a0");
  box(b, col("#e8ecf2"), x - 7.6, x - 4.4, 0.7, 0.9, -6.6, -5.6); box(b, col("#9aa3b0"), x - 7.5, x - 4.5, 0, 0.7, -6.5, -5.7);
  box(b, col("#fffdf4"), x - 7.4, x - 6.6, 0.9, 1.05, -6.5, -5.7);
  for (let k = 0; k < 7; k++) box(b, col(k % 2 ? "#9fdcf0" : "#8fd0f5"), x - 9.6 + k * 0.42, x - 9.2 + k * 0.42, 0.2, 3.0, -4.9 - (k % 2) * 0.12, -4.8 - (k % 2) * 0.12);
  box(b, col("#e8ecf2"), x + 1.4, x + 4.4, 0.74, 0.82, -5.2, -4.2);
  for (const sx of [1.5, 4.3]) box(b, col("#9aa3b0"), x + sx - 0.05, x + sx + 0.05, 0, 0.74, -5.1, -4.3);
  b.add(new THREE.TorusGeometry(0.22, 0.03, 8, 20).rotateX(Math.PI / 2).translate(x + 3.6, 0.85, -4.7), col("#2b2f3a"));
  box(b, col("#3f6fb5"), x + 1.8, x + 2.4, 0.82, 0.9, -5.0, -4.5); chair(b, x + 2.9, -5.8, "#2f8f8a", true); chair(b, x + 0.8, -3.6, "#9aa3b0");
  box(b, col("#fffdf4"), x + 6.2, x + 8.2, 0, 2.6, -6.9, -6.2); box(b, col("#e2453c"), x + 7.0, x + 7.4, 1.9, 2.3, -6.19, -6.15);
  plant(b, x + 10.6, -6.0, 1.2);
};
const kirana = (nb: Batch, b: Batch, x: number) => {
  shell(nb, b, x, "kr", tiles("rmShopTile", "#d9c7a6", "#cbb894"), W / 2.5, (Z1 - Z0) / 2.5, kiranaBack(), plainWall("rmShopSide", "#f2d38a", "#d9b56a", 1.0, 1360), "#8a5a3c");
  box(b, col("#8a5a3c"), x - 4.2, x + 4.2, 0, 1.05, -5.4, -4.6); box(b, lam("rmGlass", () => ({ color: "#bfe3f5", transparent: true, opacity: 0.6 })), x - 4.2, x + 4.2, 1.05, 1.12, -5.4, -4.6);
  for (let k = 0; k < 5; k++) cyl(b, lam("rmJar", () => ({ color: "#e8ecf2", transparent: true, opacity: 0.7 })), x - 3.4 + k * 0.6, 1.12, -5.0, 0.2, 0.2, 0.5, 14);
  for (let k = 0; k < 5; k++) ball(b, col(["#e8b03a", "#c0353a", "#f08a2c", "#62ae4c", "#d4576b"][k]), x - 3.4 + k * 0.6, 1.3, -5.0, 0.15);
  box(b, col("#c9ced6"), x + 2.2, x + 3.0, 1.12, 1.18, -5.2, -4.8); cyl(b, col("#c9ced6"), x + 2.6, 1.18, -5.0, 0.03, 0.03, 0.35, 8); box(b, col("#c9ced6"), x + 2.1, x + 3.1, 1.52, 1.55, -5.05, -4.95);
  for (const [sx, sz, c] of [[-8.6, -3.6, "#e8dcc0"], [-7.6, -3.6, "#e0c98a"], [-8.1, -4.5, "#d9b56a"], [7.8, -3.6, "#e8dcc0"], [8.8, -3.6, "#e0c98a"]] as [number, number, string][]) {
    cyl(b, col(c), x + sx, 0, sz, 0.42, 0.36, 0.9, 12);
    cyl(b, col("#fffdf4"), x + sx, 0.9, sz, 0.34, 0.2, 0.15, 12);
  }
};
/** a box with one texture on every face (bookshelf front) */
const boxGeoTex = (x0: number, x1: number, y0: number, y1: number, z0: number, z1: number) =>
  new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0).translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);

// ================= NEW LOCATIONS FROM script.json "rooms" =================
// A Short whose story happens somewhere none of the sets above fit (a salon, a gym, a temple courtyard, a police
// station, a rooftop...) describes it in script.json and uses its name as a place:
//   "rooms": {"salon": {"wall": "#f7d6e0", "lower": "#d4576b", "floor": "tiles", "floorColors": ["#fff", "#f2e6ea"],
//             "pattern": "stripes", "windows": 1, "sign": "STYLE SALON", "frames": 2, "clock": true,
//             "props": [{"name": "mirror", "x": -3}, {"name": "chair", "x": -3, "z": -4.6, "color": "#2b2f3a"}, ...]}}
//   segment: "cartoon": {"place": "salon"}
// The room is built like the sets above (painted back wall, side walls, floor, props just behind the cast). Each prop
// is one of PROP_KIT below; x is metres from the room centre (cast stands at x -1..1, z 0), z from -6.8 (against the
// back wall) to -1.5 (beside the cast). "walls": false makes an open-air place (lawn/stone ground, trees behind).
export type PropSpec = { name: string; x?: number; z?: number; y?: number; w?: number; h?: number; d?: number; r?: number; color?: string; color2?: string; text?: string; n?: number; size?: number };
export type RoomSpec = {
  walls?: boolean; floor?: "tiles" | "wood" | "lightwood" | "darkwood" | "carpet" | "lawn" | "stone" | "marble"; floorColors?: [string, string];
  wall?: string; lower?: string; lowerH?: number; pattern?: "none" | "dots" | "stars" | "stripes" | "brick" | "drapes";
  windows?: number; view?: "city" | "dusk"; sign?: string; signColor?: string; frames?: number; clock?: boolean;
  shelves?: "none" | "packets" | "books" | "jars"; skirt?: string; props?: PropSpec[];
};
export const CUSTOM_X0 = 1220, CUSTOM_STEP = 60;

const floorTex = (s: RoomSpec): [THREE.Texture, number] => {
  const [a, c] = s.floorColors ?? [];
  switch (s.floor ?? "tiles") {
    case "wood": return [planks("rmCW" + a + c, a ?? "#b98a5e", c ?? "#ad7f55"), 3];
    case "lightwood": return [planks("rmCLW" + a + c, a ?? "#d8b27c", c ?? "#cda46d"), 3];
    case "darkwood": return [planks("rmCDW" + a + c, a ?? "#7a4e33", c ?? "#6a432b"), 3];
    case "carpet": return [a ? tiles("rmCC" + a + c, a, c ?? a) : carpet(), 2];
    case "lawn": return [lawn(), 3];
    case "stone": return [tiles("rmCS" + a + c, a ?? "#c9c1b2", c ?? "#bdb4a4"), 1.6];
    case "marble": return [tiles("rmCM" + a + c, a ?? "#f4f1ea", c ?? "#e6e0d4"), 1.6];
    default: return [tiles("rmCT" + a + c, a ?? "#efe3c8", c ?? "#e6d6b6"), 2.5];
  }
};
/** the painted back wall of a described room */
const customBack = (key: string, s: RoomSpec, wide: number, back: boolean) => ctex(key + (back ? "B" : "S"), wide, 800, (g, r) => {
  const base = s.wall ?? "#efe3c8", low = s.lower ?? "#c9a77c", lowH = s.lowerH ?? 1.1;
  if (s.pattern === "drapes") { const d = draped(key + "drape" + wide, wide, null); g.drawImage(d.image as CanvasImageSource, 0, 0); }
  else {
    g.fillStyle = base; g.fillRect(0, 0, wide, 800);
    g.fillStyle = "rgba(0,0,0,.07)";
    if (s.pattern === "dots") for (let y = 20; y < FL; y += 70) for (let x = (y / 70) % 2 ? 35 : 0; x < wide; x += 70) { g.beginPath(); g.arc(x, y, 9, 0, 7); g.fill(); }
    if (s.pattern === "stripes") for (let x = 0; x < wide; x += 90) g.fillRect(x, 0, 40, FL);
    if (s.pattern === "stars") { g.fillStyle = "rgba(255,255,255,.7)"; for (let i = 0; i < 70; i++) { const x = r() * wide, y = r() * 600; g.beginPath(); g.moveTo(x, y - 10); g.lineTo(x + 4, y); g.lineTo(x, y + 10); g.lineTo(x - 4, y); g.fill(); } }
    if (s.pattern === "brick") for (let y = 0; y < FL - lowH * M; y += 34) for (let x = (y / 34) % 2 ? 0 : 40; x < wide; x += 80) { g.fillStyle = "rgba(120,40,20,.22)"; g.fillRect(x, y, 76, 30); }
    g.fillStyle = low; g.fillRect(0, FL - lowH * M, wide, lowH * M);
  }
  if (!back) return;
  // painted shelves of goods (shop / library / pantry)
  if (s.shelves && s.shelves !== "none") for (let k = 0; k < 4; k++) {
    const y = FL - (1.6 + k * 1.2) * M; let x = 10;
    g.fillStyle = "#8a5a3c"; g.fillRect(0, y, wide, 14);
    while (x < wide - 10) {
      const w = s.shelves === "books" ? 12 + r() * 14 : 34 + r() * 36, h = s.shelves === "books" ? 60 + r() * 30 : 46 + r() * 36;
      g.fillStyle = ["#c0353a", "#3f6fb5", "#2f8f4a", "#e0a030", "#6b4a9a", "#f08a2c", "#ffffff", "#d4576b"][Math.floor(r() * 8)];
      if (s.shelves === "jars") { g.fillStyle = "rgba(255,255,255,.7)"; g.fillRect(x, y - 70, 50, 70); g.fillStyle = ["#e8b03a", "#c0353a", "#f08a2c", "#62ae4c"][Math.floor(r() * 4)]; g.fillRect(x + 4, y - 44, 42, 40); x += 64; continue; }
      g.fillRect(x, y - h, w, h); x += w + (s.shelves === "books" ? 2 : 6);
    }
  }
  // windows spread to both sides of the cast (the middle of the wall stays for frames / the sign)
  const nw = Math.max(0, Math.min(4, s.windows ?? 2)), spots = [[0.1], [0.12, 0.72], [0.08, 0.72, 0.86], [0.04, 0.2, 0.68, 0.84]][Math.max(0, nw - 1)] ?? [];
  if (nw) for (const u of spots) { skylineDusk = s.view === "dusk"; frameWin(g, u * wide, FL - 5.6 * M, 2.6 * M, 3.2 * M, r, "#ffffff", 2); }
  skylineDusk = false;
  for (let k = 0; k < (s.frames ?? 0); k++) {
    const fx = wide / 2 - 330 + k * 230, fy = FL - (5.4 + (k % 2) * 0.4) * M;
    g.fillStyle = "#8a5a3c"; g.fillRect(fx, fy, 160, 130); g.fillStyle = ["#bfe3f5", "#ffe9a8", "#f6c6d4"][k % 3]; g.fillRect(fx + 12, fy + 12, 136, 106);
    g.fillStyle = "#62ae4c"; g.fillRect(fx + 12, fy + 86, 136, 32); g.fillStyle = "#f0c29a"; g.beginPath(); g.arc(fx + 80, fy + 56, 18, 0, 7); g.fill();
  }
  if (s.clock) clock(g, wide / 2 + 380, FL - 7.4 * M, 36);
  if (s.sign) {
    g.font = "800 84px 'Baloo 2', Arial"; const tw = Math.min(1500, g.measureText(s.sign).width + 120);
    g.fillStyle = s.signColor ?? "#c0353a"; rr(g, wide / 2 - tw / 2, FL - 9.4 * M, tw, 120, 18); g.fill();
    g.fillStyle = "#fff8e8"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(s.sign, wide / 2, FL - 9.4 * M + 64, tw - 60);
  }
});

const posterTex = (txt: string, bg: string) => ctex("rmPoster" + txt + bg, 400, 520, (g) => {
  g.fillStyle = bg; g.fillRect(0, 0, 400, 520); g.strokeStyle = "rgba(0,0,0,.25)"; g.lineWidth = 12; g.strokeRect(0, 0, 400, 520);
  g.fillStyle = "#fffdf4"; g.textAlign = "center"; g.textBaseline = "middle";
  const words = txt.split(" "); let px = 96; g.font = `800 ${px}px 'Baloo 2', Arial`;
  while (px > 34 && Math.max(...words.map((w) => g.measureText(w).width)) > 340) { px -= 4; g.font = `800 ${px}px 'Baloo 2', Arial`; }
  words.forEach((w, k) => g.fillText(w, 200, 260 + (k - (words.length - 1) / 2) * px * 1.05));
});
const tree3 = (b: Batch, x: number, z: number, s: number, k: number) => {
  cyl(b, col("#8a5a3c"), x, 0, z, 0.24 * s, 0.15 * s, 2.3 * s, 10);
  ball(b, col(["#62ae4c", "#56a447", "#72b853"][k % 3]), x, 3.2 * s, z, 1.5 * s, 0.9);
  ball(b, col(["#56a447", "#72b853", "#62ae4c"][k % 3]), x + 0.8 * s, 2.7 * s, z + 0.3, 0.95 * s, 0.9);
};

/** every prop a described room can use: (batch, x, z, spec). x / z are already absolute */
export const PROP_KIT: Record<string, (b: Batch, x: number, z: number, p: PropSpec) => void> = {
  desk: (b, x, z, p) => desk(b, x, z, p.text ?? "BOSS"),
  table: (b, x, z, p) => { const w = p.w ?? 2, d = p.d ?? 1, h = p.h ?? 0.78; box(b, col(p.color ?? "#b98a5e"), x - w / 2, x + w / 2, h - 0.08, h, z - d / 2, z + d / 2); for (const sx of [-1, 1]) for (const sz of [-1, 1]) box(b, col(p.color2 ?? "#6a432b"), x + sx * (w / 2 - 0.1) - 0.04, x + sx * (w / 2 - 0.1) + 0.04, 0, h - 0.08, z + sz * (d / 2 - 0.1) - 0.04, z + sz * (d / 2 - 0.1) + 0.04); },
  roundtable: (b, x, z, p) => { cyl(b, col(p.color ?? "#fffdf4"), x, 0, z, 0.95, 0.85, 0.78, 22); for (let k = 0; k < 4; k++) { const a = k * 1.57 + 0.4; cyl(b, col("#e8ecf2"), x + Math.cos(a) * 0.55, 0.78, z + Math.sin(a) * 0.55, 0.18, 0.18, 0.03, 14); } },
  chair: (b, x, z, p) => chair(b, x, z, p.color ?? "#2f3b52"),
  tallchair: (b, x, z, p) => chair(b, x, z, p.color ?? "#2b2f3a", true),
  sofa: (b, x, z, p) => { const w = (p.w ?? 5.2) / 2, so = col(p.color ?? "#2f8f8a"), cu = col(p.color2 ?? "#3fa7a1"); box(b, so, x - w, x + w, 0.2, 0.62, z - 0.6, z + 0.6); box(b, so, x - w, x + w, 0.62, 1.55, z - 0.8, z - 0.4); for (const s of [-1, 1]) box(b, so, x + s * w - 0.25, x + s * w + 0.25, 0.2, 1.05, z - 0.8, z + 0.7); box(b, cu, x - w + 0.3, x + w - 0.3, 0.62, 0.8, z - 0.4, z + 0.5); },
  bed: (b, x, z, p) => { box(b, col(p.color2 ?? "#8a5a3c"), x - 1.7, x + 1.7, 0, 0.5, z - 1.9, z + 1.9); box(b, col(p.color2 ?? "#8a5a3c"), x - 1.8, x + 1.8, 0, 1.6, z - 1.9, z - 1.65); box(b, col(p.color ?? "#f08a2c"), x - 1.6, x + 1.6, 0.5, 0.75, z - 1.6, z + 1.8); box(b, col("#fffdf4"), x - 1.3, x + 1.3, 0.75, 0.95, z - 1.55, z - 0.95); },
  counter: (b, x, z, p) => { const w = (p.w ?? 6) / 2, h = p.h ?? 1.05; box(b, col(p.color ?? "#8a5a3c"), x - w, x + w, 0, h, z - 0.45, z + 0.45); box(b, col(p.color2 ?? "#e8ecf2"), x - w - 0.05, x + w + 0.05, h, h + 0.08, z - 0.5, z + 0.5); },
  bookshelf: (b, x, z, p) => { const w = (p.w ?? 2) / 2, h = p.h ?? 4.2; b.add(boxGeoTex(x - w, x + w, 0, h, z - 0.3, z + 0.3), tex("books", books())); },
  cabinet: (b, x, z, p) => { const w = (p.w ?? 2) / 2, h = p.h ?? 2.4; box(b, col(p.color ?? "#fffdf4"), x - w, x + w, 0, h, z - 0.35, z + 0.35); box(b, col(p.color2 ?? "#9aa3b0"), x - 0.03, x + 0.03, 0.2, h - 0.2, z + 0.36, z + 0.4); },
  fridge: (b, x, z, p) => { box(b, col(p.color ?? "#e8ecf2"), x - 0.7, x + 0.7, 0, 3.1, z - 0.6, z + 0.6); box(b, col("#9aa3b0"), x - 0.6, x - 0.5, 1.6, 2.4, z + 0.61, z + 0.7); },
  stove: (b, x, z) => { box(b, col("#2b2f3a"), x - 1.1, x + 1.1, 1.0, 1.08, z - 0.3, z + 0.3); cyl(b, col("#c9ced6"), x - 0.5, 1.08, z, 0.28, 0.28, 0.5); cyl(b, col("#8a5a3c"), x + 0.5, 1.08, z, 0.3, 0.32, 0.18); },
  sink: (b, x, z) => { box(b, col("#c9ced6"), x - 0.7, x + 0.7, 0.98, 1.02, z - 0.3, z + 0.3); cyl(b, col("#c9ced6"), x, 1.0, z - 0.35, 0.04, 0.04, 0.5, 8); },
  plant: (b, x, z, p) => plant(b, x, z, p.size ?? 1.2),
  tree: (b, x, z, p) => tree3(b, x, z, p.size ?? 1, Math.round(x)),
  cubicle: (b, x, z) => cubicle(b, x, z),
  computer: (b, x, z, p) => monitor(b, x, p.y ?? 0.78, z),
  cooler: (b, x, z) => cooler(b, x, z),
  tv: (b, x, z) => { box(b, col("#8a5a3c"), x - 1.5, x + 1.5, 0, 0.7, z - 0.4, z + 0.4); box(b, col("#1c2230"), x - 1.1, x + 1.1, 0.75, 2.05, z - 0.1, z); panel(b, tex("tv", tvTex()), x - 1.04, x + 1.04, 0.81, 1.99, z + 0.01); },
  rug: (b, x, z, p) => { const w = (p.w ?? 6) / 2, d = (p.d ?? 4) / 2; b.add(quad(V(x - w, 0.03, z + d), V(x + w, 0.03, z + d), V(x + w, 0.03, z - d), V(x - w, 0.03, z - d)), p.color ? col(p.color) : tex("rug", rugTex())); },
  lamp: (b, x, z) => { cyl(b, col("#3a3d48"), x, 0, z, 0.05, 0.05, 1.9, 8); cyl(b, col("#ffe9a8"), x, 1.9, z, 0.45, 0.25, 0.5); },
  stage: (b, x, z, p) => { const w = (p.w ?? 10) / 2; box(b, col(p.color ?? "#fff1d6"), x - w, x + w, 0, p.h ?? 0.6, z - 1.2, z + 1.2); box(b, col(p.color2 ?? "#e8b03a"), x - w, x + w, (p.h ?? 0.6) - 0.1, (p.h ?? 0.6) + 0.02, z + 1.14, z + 1.24); },
  pillar: (b, x, z, p) => { cyl(b, col(p.color ?? "#fff1d6"), x, 0, z, 0.14, 0.14, p.h ?? 3.2, 10); for (let k = 0; k < 10; k++) ball(b, col(k % 2 ? "#f08a2c" : "#ffd84a"), x, 0.3 + k * 0.32, z + 0.16, 0.13); },
  board: (b, x, _z, p) => { panel(b, tex("chalk" + (p.text ?? ""), chalkboard(p.text ?? "")), x - 3.4, x + 3.4, 1.4, 4.1, Z0 + 0.06); },
  notice: (b, x, _z, p) => notice(b, x, p.text ?? "NOTICE"),
  poster: (b, x, _z, p) => { const s = p.size ?? 1; panel(b, tex("poster" + p.text + p.color, posterTex(p.text ?? "", p.color ?? "#3f6fb5")), x - 0.8 * s, x + 0.8 * s, 2.2, 2.2 + 2.1 * s, Z0 + 0.06); },
  mirror: (b, x, _z, p) => { box(b, col(p.color ?? "#e8b03a"), x - 0.9, x + 0.9, 1.3, 3.5, Z0 + 0.04, Z0 + 0.12); panel(b, lam("rmMirror", () => ({ color: "#cfe9ff" })), x - 0.78, x + 0.78, 1.42, 3.38, Z0 + 0.13); },
  jars: (b, x, z, p) => { const n = p.n ?? 5; for (let k = 0; k < n; k++) { cyl(b, lam("rmJar", () => ({ color: "#e8ecf2", transparent: true, opacity: 0.7 })), x + (k - (n - 1) / 2) * 0.6, p.y ?? 1.12, z, 0.2, 0.2, 0.5, 14); ball(b, col(["#e8b03a", "#c0353a", "#f08a2c", "#62ae4c", "#d4576b"][k % 5]), x + (k - (n - 1) / 2) * 0.6, (p.y ?? 1.12) + 0.18, z, 0.15); } },
  sacks: (b, x, z, p) => { const n = p.n ?? 3; for (let k = 0; k < n; k++) { cyl(b, col(["#e8dcc0", "#e0c98a", "#d9b56a"][k % 3]), x + k * 0.95, 0, z - (k % 2) * 0.5, 0.42, 0.36, 0.9, 12); cyl(b, col("#fffdf4"), x + k * 0.95, 0.9, z - (k % 2) * 0.5, 0.34, 0.2, 0.15, 12); } },
  bench: (b, x, z, p) => { box(b, col(p.color ?? "#a8724a"), x - 1, x + 1, 0.45, 0.55, z - 0.25, z + 0.25); box(b, col(p.color ?? "#a8724a"), x - 1, x + 1, 0.6, 1.0, z - 0.3, z - 0.22); for (const sx of [-0.85, 0.85]) box(b, col("#3a3d48"), x + sx - 0.05, x + sx + 0.05, 0, 0.45, z - 0.2, z + 0.2); },
  lights: (b, x, z, p) => { for (let k = 0; k <= 26; k++) { const u = k / 26; ball(b, col(k % 3 ? "#ffe9a8" : (p.color ?? "#ffd84a")), x - 12 + u * 24, (p.y ?? 6.2) - Math.sin(u * Math.PI * 3) ** 2 * 0.6, z, 0.08); } },
  box: (b, x, z, p) => { const w = (p.w ?? 1) / 2, d = (p.d ?? 1) / 2, y = p.y ?? 0; box(b, col(p.color ?? "#c9a77c"), x - w, x + w, y, y + (p.h ?? 1), z - d, z + d); },
  cylinder: (b, x, z, p) => cyl(b, col(p.color ?? "#c9a77c"), x, p.y ?? 0, z, p.r ?? 0.4, p.r ?? 0.4, p.h ?? 1, 18),
  ball: (b, x, z, p) => ball(b, col(p.color ?? "#c0353a"), x, p.y ?? (p.r ?? 0.25), z, p.r ?? 0.25),
};

/** build the rooms described in script.json "rooms" at CUSTOM_X0, CUSTOM_X0 + 60, ... (in the order written) */
const buildCustom = (nb: Batch, b: Batch, rooms: Record<string, RoomSpec>) => {
  Object.entries(rooms).forEach(([name, s], k) => {
    const x = CUSTOM_X0 + k * CUSTOM_STEP, key = "rmX" + name, [ft, fs] = floorTex(s);
    if (s.walls === false) {
      nb.add(quad(V(x - 16, 0.02, Z1), V(x + 16, 0.02, Z1), V(x + 16, 0.02, -22), V(x - 16, 0.02, -22), 32 / fs, 32 / fs), tex(key + "floor", ft));
      const r = rng(k * 17 + 3);
      for (let i = 0; i < 14; i++) { const tx = (i % 2 ? 1 : -1) * (7 + r() * 8); tree3(b, x + tx, -9 - r() * 12, 0.9 + r() * 0.5, i); }   // the middle stays clear for the room's props
      for (const sx of [-15, 15]) for (let i = 0; i < 5; i++) tree3(b, x + sx + (r() - 0.5) * 3, -6 + i * 3, 1 + r() * 0.3, i + 3);
      if (s.sign) { for (const sx of [-1.6, 1.6]) box(b, col("#3a3d48"), x + sx - 0.07, x + sx + 0.07, 0, 3.4, -7.4, -7.26); panel(b, tex(key + "sign", posterTex(s.sign, s.signColor ?? "#c0353a")), x - 1.7, x + 1.7, 2.4, 3.6, -7.24); }
    } else {
      shell(nb, b, x, key, ft, W / fs, (Z1 - Z0) / fs, customBack(key, s, 2080, true), customBack(key, s, 1360, false), s.skirt ?? s.lower ?? "#8a5a3c");
    }
    (s.props ?? []).forEach((p) => {
      const f = PROP_KIT[p.name];
      if (f) f(b, x + (p.x ?? 0), p.z ?? -4.5, p);
    });
  });
};

/** build every story set (shadow-free walls in their own batch), plus the rooms this Short describes */
export const buildRooms = (root: THREE.Object3D, word: string, custom: Record<string, RoomSpec> = {}) => {
  const nb = new Batch(), b = new Batch(), S = ROOM_SPOTS;
  workspace(nb, b, S.workspace); cabin(nb, b, S.cabin); livingroom(nb, b, S.livingroom); wedding(nb, b, S.wedding);
  classroom(nb, b, S.classroom, word); kitchen(nb, b, S.kitchen); bedroom(nb, b, S.bedroom); cafe(nb, b, S.cafe); doctor(nb, b, S.doctor); kirana(nb, b, S.kirana);
  buildCustom(nb, b, custom);
  nb.build(root, false); b.build(root);
};
/** x of a place described in script.json "rooms" (undefined if the Short describes no such room) */
export const customSpot = (custom: Record<string, RoomSpec> | undefined, place: string) => {
  const k = Object.keys(custom ?? {}).indexOf(place);
  return k < 0 ? undefined : CUSTOM_X0 + k * CUSTOM_STEP;
};
/** a notice pinned on a set's back wall (script.json cartoon.set {"name": "notice", "text": "NO LEAVE!"}) */
export const notice = (b: Batch, x: number, txt: string) => panel(b, tex("notice" + txt, noticeTex(txt)), x - 1.3, x + 1.3, 1.9, 3.9, Z0 + 0.06);
