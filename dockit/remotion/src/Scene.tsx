import React from 'react';
import {AbsoluteFill, Easing, Img, OffthreadVideo, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
import {Note, PageText, Parchment, Plate, Ribbon, Typed} from './Manuscript';
import {SKIN_NAMES, SkinName, SkinNote, SkinPageText, SkinPaper, SkinPlate, SkinRibbon} from './Skins';

export type Move = 'push_in' | 'pull_out' | 'pan_left' | 'pan_right' | 'tilt_up' | 'tilt_down' | 'drift' | 'static';
export type Trans =
  | 'cut'
  | 'fade'
  | 'zoom'
  | 'whip'
  | 'slide'
  | 'blur'
  | 'flash'
  | 'iris'
  | 'glitch'
  | 'burn'
  | 'wipe'
  | 'spin'
  | 'ink'
  | 'page';

export type SceneProps = {
  img?: string;
  clip?: string; // a Flow video clip (mp4) instead of an image
  clipRate?: number; // < 1 slows the clip down to fill a longer scene
  start: number; // frame the scene is fully on screen (first word), on the full timeline
  end: number;
  move: Move;
  focus: [number, number];
  trans: Trans;
  tdur: number; // transition frames, played before `start`
  fx?: string[]; // 'shake' | 'punch'
  // manuscript skin
  layout?: 'full' | 'plate';
  page?: Typed;
  note?: Typed;
};

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = Easing.bezier(0.45, 0, 0.55, 1);
const out3 = Easing.out(Easing.cubic);

// ---------------------------------------------------------------- camera move over the whole scene
const camera = (s: SceneProps, frame: number) => {
  const len = s.end - s.start + s.tdur;
  const t = interpolate(frame, [0, len], [0, 1], {...clamp, easing: ease});
  let scale = 1.08;
  let x = 0;
  let y = 0;
  switch (s.move) {
    case 'push_in':
      scale = interpolate(t, [0, 1], [1.04, 1.2]);
      break;
    case 'pull_out':
      scale = interpolate(t, [0, 1], [1.22, 1.05]);
      break;
    case 'pan_left':
      scale = 1.15;
      x = interpolate(t, [0, 1], [4.5, -4.5]);
      break;
    case 'pan_right':
      scale = 1.15;
      x = interpolate(t, [0, 1], [-4.5, 4.5]);
      break;
    case 'tilt_up':
      scale = 1.15;
      y = interpolate(t, [0, 1], [4.5, -4.5]);
      break;
    case 'tilt_down':
      scale = 1.15;
      y = interpolate(t, [0, 1], [-4.5, 4.5]);
      break;
    case 'drift':
      scale = interpolate(t, [0, 1], [1.08, 1.14]);
      x = interpolate(t, [0, 1], [-1.5, 1.5]);
      y = interpolate(t, [0, 1], [1, -1]);
      break;
    case 'static':
      scale = 1.02;
      break;
  }
  // emphasis: a quick zoom punch and/or a short camera shake right when the scene lands
  const at = frame - s.tdur;
  if (s.fx?.includes('punch')) scale *= 1 + interpolate(at, [0, 3, 12], [0.1, 0.06, 0], clamp);
  if (s.fx?.includes('shake') && at >= 0 && at < 14) {
    const k = (1 - at / 14) * 1.2;
    x += (random(`sx${at}${s.start}`) - 0.5) * 2 * k;
    y += (random(`sy${at}${s.start}`) - 0.5) * 2 * k;
  }
  return {scale, x, y};
};

// ---------------------------------------------------------------- how the incoming scene enters
const enter = (trans: Trans, p: number, frame: number, seed: number, focus: [number, number]) => {
  const st: React.CSSProperties = {};
  let overlay: React.ReactNode = null;
  const q = out3(p);
  switch (trans) {
    case 'cut':
      break;
    case 'fade':
      st.opacity = p;
      break;
    case 'zoom': // zoom-through: the new image rushes in from big and blurred
      st.opacity = Math.min(1, p * 2.2);
      st.transform = `scale(${1.45 - 0.45 * q})`;
      st.filter = `blur(${(1 - q) * 14}px)`;
      break;
    case 'whip': // fast horizontal whip pan with motion blur
      st.transform = `translateX(${(1 - ease(p)) * 105}%)`;
      st.filter = `blur(${Math.sin(p * Math.PI) * 22}px)`;
      break;
    case 'slide':
      st.transform = `translateX(${(1 - q) * 100}%)`;
      st.boxShadow = '-40px 0 60px rgba(0,0,0,0.6)';
      break;
    case 'blur':
      st.opacity = p;
      st.filter = `blur(${(1 - p) * 24}px)`;
      break;
    case 'flash': // white flash peaking on the cut
      st.opacity = p < 0.5 ? 0 : 1;
      overlay = <AbsoluteFill style={{background: 'white', opacity: 1 - Math.abs(2 * p - 1)}} />;
      break;
    case 'iris':
      st.clipPath = `circle(${q * 80}% at ${focus[0] * 100}% ${focus[1] * 100}%)`;
      break;
    case 'wipe':
      st.clipPath = `inset(0 ${(1 - q) * 100}% 0 0)`;
      break;
    case 'spin': // a short rotate-zoom
      st.opacity = Math.min(1, p * 2);
      st.transform = `rotate(${(1 - q) * -12}deg) scale(${1.3 - 0.3 * q})`;
      st.filter = `blur(${(1 - q) * 10}px)`;
      break;
    case 'glitch': {
      // jittering slices and colour split for a few frames
      const on = p < 1;
      const r = random(`g${seed}_${frame}`);
      st.opacity = p < 0.35 ? (r > 0.5 ? 1 : 0) : 1;
      if (on) {
        st.transform = `translateX(${(r - 0.5) * 60 * (1 - p)}px)`;
        st.filter = `hue-rotate(${(r - 0.5) * 120 * (1 - p)}deg) saturate(${1 + (1 - p)})`;
        const top = Math.floor(random(`gt${seed}_${frame}`) * 80);
        overlay = (
          <AbsoluteFill
            style={{
              clipPath: `inset(${top}% 0 ${Math.max(0, 92 - top)}% 0)`,
              background: r > 0.5 ? 'rgba(0,255,255,0.35)' : 'rgba(255,0,80,0.35)',
              mixBlendMode: 'screen',
              opacity: 1 - p,
            }}
          />
        );
      }
      break;
    }
    case 'ink': {
      // an ink blot spreads open from the focus point, with a ragged edge
      const pts = Array.from({length: 56}, (_, i) => {
        const a = (i / 56) * Math.PI * 2;
        const r = q * 135 * (1 + 0.16 * (random(`ink${seed}_${i}`) - 0.5) * 2 + 0.05 * Math.sin(i * 3 + p * 9));
        return `${focus[0] * 100 + Math.cos(a) * r * 0.62}% ${focus[1] * 100 + Math.sin(a) * r}%`;
      });
      st.clipPath = p >= 1 ? undefined : `polygon(${pts.join(',')})`;
      st.filter = `sepia(${(1 - q) * 0.6}) brightness(${0.8 + 0.2 * q})`;
      break;
    }
    case 'page': {
      // a parchment page turns in from the right, with a soft shadow on its edge
      const e = ease(p);
      st.transform = `translateX(${(1 - e) * 100}%)`;
      overlay = (
        <div
          style={{
            position: 'absolute',
            top: 0,
            bottom: 0,
            left: `calc(${(1 - e) * 100}% - 160px)`,
            width: 160,
            background: 'linear-gradient(to right, rgba(20,10,2,0) 0%, rgba(20,10,2,0.55) 100%)',
            opacity: 1 - e,
          }}
        />
      );
      break;
    }
    case 'burn': // warm light leak sweeping across while fading in
      st.opacity = p;
      overlay = (
        <AbsoluteFill
          style={{
            background: `radial-gradient(ellipse at ${20 + 60 * p}% 50%, rgba(255,170,60,0.95) 0%, rgba(255,90,20,0.5) 30%, rgba(0,0,0,0) 65%)`,
            mixBlendMode: 'screen',
            opacity: Math.sin(p * Math.PI),
          }}
        />
      );
      break;
  }
  return {st, overlay};
};

export const SceneLayer: React.FC<{s: SceneProps; index: number; skin?: string; accent?: string}> = ({s, index, skin, accent = '#e0a83a'}) => {
  const frame = useCurrentFrame(); // local: 0 = transition begins, s.tdur = scene fully on
  const p = s.tdur > 0 ? interpolate(frame, [0, s.tdur], [0, 1], clamp) : 1;
  const {scale, x, y} = camera(s, frame);
  const {st, overlay} = enter(s.trans, p, frame, index, s.focus);
  const media: React.CSSProperties = {
    width: '100%',
    height: '100%',
    objectFit: 'cover',
    transformOrigin: `${s.focus[0] * 100}% ${s.focus[1] * 100}%`,
    transform: `translate(${x}%, ${y}%) scale(${scale})`,
  };
  const picture = s.clip ? (
    <OffthreadVideo src={staticFile(s.clip)} muted playbackRate={s.clipRate ?? 1} style={media} />
  ) : (
    <Img src={staticFile(s.img!)} style={media} />
  );
  const sk = SKIN_NAMES.includes(skin as SkinName) ? (skin as SkinName) : null; // null: the manuscript skin
  const plate = s.layout === 'plate';
  // manuscript / skin overlays run on the absolute timeline (the letter times from dockit.py)
  const now = frame + s.start - s.tdur;
  const len = s.end - s.start + s.tdur;
  const o = interpolate(frame, [len - 10, len], [1, 0], clamp);
  if (sk) {
    // noir: a moody colour grade on the picture only (muted colour, deep contrast), so the text keeps its colours
    const pic = sk === 'noir' ? <AbsoluteFill style={{filter: 'saturate(0.78) contrast(1.18) brightness(0.9)'}}>{picture}</AbsoluteFill> : picture;
    return (
      <AbsoluteFill>
        <AbsoluteFill style={{overflow: 'hidden', backgroundColor: sk === 'noir' ? '#050505' : '#1a140c', ...st}}>
          {plate ? (
            <>
              <SkinPaper skin={sk} seed={index + 2} />
              <SkinPlate skin={sk} seed={index}>
                {pic}
              </SkinPlate>
              {s.page && <SkinPageText skin={sk} d={s.page} now={now} accent={accent} o={o} />}
            </>
          ) : (
            <>
              {pic}
              {s.page && <SkinRibbon skin={sk} d={s.page} now={now} accent={accent} o={o} />}
            </>
          )}
          {s.note && <SkinNote skin={sk} d={s.note} now={now} o={o} />}
        </AbsoluteFill>
        {overlay}
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{overflow: 'hidden', backgroundColor: '#1c1006', ...st}}>
        {plate ? (
          <>
            <Parchment seed={index + 2} />
            <Plate accent={accent}>{picture}</Plate>
            {s.page && <PageText d={s.page} now={now} accent={accent} o={o} />}
          </>
        ) : (
          <>
            {picture}
            {s.page && <Ribbon d={s.page} now={now} accent={accent} o={o} />}
          </>
        )}
        {s.note && <Note d={s.note} now={now} o={o} />}
      </AbsoluteFill>
      {overlay}
    </AbsoluteFill>
  );
};
