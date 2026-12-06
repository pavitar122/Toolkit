// English Unlocked Short in the cartoon-3d-short look. Layers (back to front):
//   1. three.js town (stage.ts) posed per frame from the narration timeline (acting.ts), with the bridge short's post
//      chain: ink pass -> lens blur pre + main -> bloom (emissive only) -> NEUTRAL tone map -> colour grade, MSAA 4
//   2. cartoon teaching cards (cards.tsx): sticker cards with plum ink that pop in on the narrator's words
//   3. karaoke captions (word by word, MMS-aligned)
//   4. narration + ducked music bed
import React, { useEffect, useMemo, useState } from "react";
import * as THREE from "three";
import { AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { EffectComposer } from "@react-three/postprocessing";
import { BlendFunction, BloomEffect, ToneMappingEffect, ToneMappingMode } from "postprocessing";
import { InkPass, noInkFallback } from "../look/ink";
import { LensBlur } from "../look/lensblur";
import { GradeEffect, GRADES, GRADE_STRENGTH, gradeFor } from "../look/grade";
import { Stage } from "./stage";
import { camAt, posesAt, fxAt } from "./acting";
import type { CamOverride } from "./acting";
import { ThumbArt, thumbMoments } from "./thumbs";
import { Cards, Hud, FontFaces, explainCover } from "./cards";
import { Captions } from "./captions";
import { FreezeFx, freezeView } from "./freeze";
import { sceneTime } from "./data";
import type { Data } from "./data";

export type Props = { slug: string; data?: Data; thumb?: number };

const makeBloom = () => {
  const b = new BloomEffect({ blendFunction: BlendFunction.ADD, intensity: 0.5, luminanceThreshold: 1.0, luminanceSmoothing: 0.2, mipmapBlur: true, levels: 6, radius: 0.6 });
  const mip = b.mipmapBlurPass, setSize = mip.setSize.bind(mip);
  mip.setSize = (w: number, h: number) => setSize(Math.round((1920 * w) / Math.max(h, 1)), 1920);
  return b;
};

/** fonts must be loaded before Canvas2D draws text into effect cards / blackboards */
const useFonts = () => {
  const [ok, setOk] = useState(false);
  const [h] = useState(() => delayRender("fonts"));
  useEffect(() => {
    const faces = [500, 700, 800].flatMap((w) => ["latin", "devanagari"].map((s) =>
      new FontFace("Baloo 2", `url(${staticFile(`fonts/baloo-2-${s}-${w}-normal.woff2`)}) format("woff2")`, { weight: String(w) })))
      .concat(new FontFace("Kalam", `url(${staticFile("fonts/Kalam-Bold.ttf")}) format("truetype")`, { weight: "100 900" }));
    Promise.all(faces.map((f) => f.load().then((x) => { (document.fonts as unknown as { add: (f: FontFace) => void }).add(x); }).catch(() => null)))
      .then(() => { setOk(true); continueRender(h); });
  }, [h]);
  return ok;
};

const Inner: React.FC<{ data: Data; t: number; hideSay?: boolean; ov?: CamOverride }> = ({ data, t, hideSay, ov }) => {
  const { camera, scene } = useThree();
  const stage = useMemo(() => new Stage(data), [data]);
  const fx = useMemo(() => ({
    ink: new InkPass(scene, camera as THREE.PerspectiveCamera),
    lens: new LensBlur({ maxCoC: 24, nearScale: 1.2 }),
    bloom: makeBloom(),
    tone: new ToneMappingEffect({ mode: ToneMappingMode.NEUTRAL }),
    grade: new GradeEffect(GRADES.day, GRADE_STRENGTH.day),
  }), [camera, scene]);
  useEffect(() => () => fx.ink.dispose(), [fx]);
  const post = useMemo(() => (
    <EffectComposer multisampling={4}>
      <primitive object={fx.ink} dispose={null} />
      <primitive object={fx.lens.pre} dispose={null} />
      <primitive object={fx.lens.main} dispose={null} />
      <primitive object={fx.bloom} dispose={null} />
      <primitive object={fx.tone} dispose={null} />
      <primitive object={fx.grade} dispose={null} />
    </EffectComposer>
  ), [fx]);
  const c = camAt(data, t, ov);
  const fxs = fxAt(data, c.i, t, c.x).filter((d) => !(hideSay && d.kind === "speech"));
  stage.update(c, posesAt(data, c.i, t, c.x, c.pos.x), fxs, camera as THREE.PerspectiveCamera, scene, t);
  noInkFallback(stage.root);
  fx.lens.focus = Math.max(0.3, c.focus);
  fx.lens.cInf = c.cInf;
  gradeFor(fx.grade, c.light);
  return (<><primitive object={stage.root} dispose={null} />{post}</>);
};

export const Scene: React.FC<{ data: Data; t: number; hideSay?: boolean; ov?: CamOverride }> = ({ data, t, hideSay, ov }) => (
  <AbsoluteFill>
    <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false, stencil: false, powerPreference: "high-performance", toneMappingExposure: 1.0 }}
      camera={{ fov: 40, near: 0.2, far: 1500 }}>
      <Inner data={data} t={t} hideSay={hideSay} ov={ov} />
    </ThreeCanvas>
  </AbsoluteFill>
);

export const EUCartoon: React.FC<Props> = ({ data, slug }) => {
  const f = useCurrentFrame();
  const fonts = useFonts();
  if (!data || !fonts) return null;
  const t = f / data.fps;
  const cover = explainCover(data, t);
  const fv = freezeView(data, t);   // freeze segment: the story picture rewinds, holds, and creeps into the face
  return (
    <AbsoluteFill style={{ background: "#b8d0ec" }}>
      <FontFaces />
      {/* the one full-screen explain page blurs + dims the picture behind it */}
      <AbsoluteFill style={cover > 0 ? { filter: `blur(${12 * cover}px) brightness(${1 - 0.35 * cover})` } : undefined}>
        <AbsoluteFill style={fv ? { transform: `scale(${fv.zoom})`, transformOrigin: `${fv.spot.x}px ${fv.spot.y}px`, filter: fv.fz.rewind < 1 ? "saturate(.7)" : "saturate(.9)" } : undefined}>
          <Scene data={data} t={sceneTime(data, t)} hideSay={!!fv && t >= (fv.fz.seg.cues.reveal ?? 1e9) - 0.15} />
        </AbsoluteFill>
        <FreezeFx data={data} t={t} />
      </AbsoluteFill>
      <Cards data={data} t={t} />
      <Hud data={data} t={t} />
      <Captions data={data} t={t} />
      <Audio src={staticFile(`eu/${slug}/narration.wav`)} />
      {data.music && <Audio src={staticFile(`eu/${slug}/music_bed.mp3`)} />}
    </AbsoluteFill>
  );
};

/** thumbnails (4 high-CTR designs, thumbs.tsx): 1 word + face, 2 curiosity, 3 wrong vs right, 4 before / after split */
export const EUThumb: React.FC<Props> = ({ data, thumb = 1 }) => {
  const fonts = useFonts();
  if (!data || !fonts) return null;
  const mo = thumbMoments(data);
  return (
    <AbsoluteFill style={{ background: "#b8d0ec" }}>
      <FontFaces />
      <ThumbArt data={data} kind={thumb} mo={mo} scene={(m, faceY, dist) => <Scene data={data} t={m.t} ov={{ member: m.member, faceY, dist }} />} />
    </AbsoluteFill>
  );
};
