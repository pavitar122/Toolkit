// Transition moments of a Short. shortkit renders every shot as a segment (graded, zoomed, watermark under the
// logo) that runs a few frames past its cut. Remotion draws only the transitions: window k = the last shot's tail
// underneath and the new shot coming in over it, `frames` long, starting exactly on the cut (on the word). All
// windows are rendered back to back into one video; shortkit then joins segments and windows frame-exactly with
// ffmpeg and adds captions, title, bar, logo, voice and music in its final pass. No audio here.
import React from 'react';
import {AbsoluteFill, Easing, OffthreadVideo, Sequence, interpolate, random, staticFile, useCurrentFrame} from 'remotion';

export type Trans = {type: string; frames: number; color?: string};
export type Win = {a: string; aFrom: number; b: string; enter: Trans};
export type WindowsProps = {
  fps: number;
  width: number;
  height: number;
  durationInFrames: number;
  origin: [number, number]; // logo centre: zooms and spins pivot here, so the AI watermark stays under the logo
  windows: Win[];
};

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const snap = Easing.bezier(0.22, 1, 0.36, 1); // fast start, soft landing
const whip = Easing.bezier(0.7, 0, 0.3, 1); // slow - very fast - slow
const sweep = Easing.inOut(Easing.cubic); // shapes (iris, wipe) that must be seen growing

type Look = {transform?: string; opacity?: number; filter?: string; clipPath?: string; flash?: number};

// How a picture looks while it comes in (role 'in') or while the new one covers it (role 'out'); p runs 0 -> 1.
export function look(type: string, role: 'in' | 'out', p: number, f: number, seed: string): Look {
  const q = snap(p);
  const peak = Math.sin(Math.PI * p); // 0 at both ends, 1 in the middle
  switch (type) {
    case 'whip_left':
    case 'whip_right':
    case 'whip_up':
    case 'whip_down': {
      const d = type.split('_')[1];
      const axis = d === 'left' || d === 'right' ? 'X' : 'Y';
      const sign = d === 'left' || d === 'up' ? 1 : -1; // the picture travels towards `d`
      const e = whip(p);
      const pos = role === 'in' ? sign * (1 - e) * 100 : -sign * e * 100;
      return {transform: `translate${axis}(${pos.toFixed(2)}%)`, filter: `blur(${(peak * 26).toFixed(1)}px)`};
    }
    case 'zoom_in':
      return role === 'in'
        ? {transform: `scale(${1.55 - 0.55 * q})`, opacity: Math.min(1, p * 2.2), filter: `blur(${((1 - q) * 10).toFixed(1)}px)`}
        : {transform: `scale(${1 + 0.45 * q})`, filter: `blur(${(q * 12).toFixed(1)}px)`};
    case 'zoom_out':
      return role === 'in'
        ? {transform: `scale(${0.72 + 0.28 * q})`, opacity: Math.min(1, p * 1.8)}
        : {transform: `scale(${1 - 0.25 * q})`, opacity: 1 - q * 0.6};
    case 'spin':
      return role === 'in'
        ? {transform: `rotate(${(-14 * (1 - q)).toFixed(2)}deg) scale(${1.45 - 0.45 * q})`, opacity: Math.min(1, p * 2),
           filter: `blur(${((1 - q) * 8).toFixed(1)}px)`}
        : {transform: `rotate(${(12 * q).toFixed(2)}deg) scale(${1 + 0.35 * q})`, filter: `blur(${(q * 8).toFixed(1)}px)`};
    case 'wipe': { // slanted hard wipe, left to right
      if (role === 'out') return {};
      const top = sweep(p) * 150 - 50; // the edge leans: its bottom runs 50 % ahead of its top
      return {clipPath: `polygon(-100% 0%, ${top.toFixed(2)}% 0%, ${(top + 50).toFixed(2)}% 100%, -100% 100%)`};
    }
    case 'iris':
      return role === 'in'
        ? {clipPath: `circle(${(sweep(p) * 125).toFixed(2)}% at 50% 42%)`}
        : {transform: `scale(${1 + 0.08 * q})`};
    case 'blur':
      return role === 'in'
        ? {opacity: q, filter: `blur(${((1 - q) * 22).toFixed(1)}px) brightness(${(1 + (1 - q) * 0.4).toFixed(3)})`}
        : {filter: `blur(${(q * 22).toFixed(1)}px)`};
    case 'glitch': {
      if (role === 'out') {
        return {transform: `translateX(${((random(seed + f) - 0.5) * 60 * (1 - p)).toFixed(1)}px)`};
      }
      const on = p > 0.55 || f % 2 === 0; // flickers between the two pictures, then settles on the new one
      const j = (random(seed + 'x' + f) - 0.5) * 90 * (1 - p);
      return {opacity: on ? 1 : 0, transform: `translateX(${j.toFixed(1)}px) skewX(${(j / 12).toFixed(2)}deg)`,
              filter: `saturate(${1 + 2 * (1 - p)}) contrast(${1 + 0.6 * (1 - p)}) hue-rotate(${(j * 2).toFixed(0)}deg)`};
    }
    case 'flash':
      return role === 'in' ? {flash: Math.pow(1 - p, 1.6)} : {};
    case 'punch': // zoom punch + flash: for big reveals
      return role === 'in' ? {transform: `scale(${1.22 - 0.22 * q})`, flash: Math.pow(1 - p, 2) * 0.85} : {};
    default:
      return {};
  }
}

const Layer: React.FC<{src: string; from: number; st: Look; origin: [number, number]; color?: string}> = (
  {src, from, st, origin, color},
) => (
  <AbsoluteFill style={{overflow: 'hidden'}}>
    <AbsoluteFill style={{transform: st.transform, transformOrigin: `${origin[0]}px ${origin[1]}px`, opacity: st.opacity,
                          filter: st.filter, clipPath: st.clipPath}}>
      <OffthreadVideo src={staticFile(src)} startFrom={from} muted style={{width: '100%', height: '100%'}} />
    </AbsoluteFill>
    {st.flash ? <AbsoluteFill style={{background: color || 'white', opacity: st.flash}} /> : null}
  </AbsoluteFill>
);

const Window: React.FC<{w: Win; origin: [number, number]; k: number}> = ({w, origin, k}) => {
  const f = useCurrentFrame();
  const p = interpolate(f + 1, [0, w.enter.frames], [0, 1], clamp); // the window's last frame is fully the new shot
  return (
    <AbsoluteFill style={{background: 'black'}}>
      <Layer src={w.a} from={w.aFrom} st={look(w.enter.type, 'out', p, f, `w${k}o`)} origin={origin} />
      <Layer src={w.b} from={0} st={look(w.enter.type, 'in', p, f, `w${k}`)} origin={origin} color={w.enter.color} />
    </AbsoluteFill>
  );
};

export const Windows: React.FC<WindowsProps> = ({windows, origin}) => {
  let at = 0;
  return (
    <AbsoluteFill style={{background: 'black'}}>
      {windows.map((w, k) => {
        const from = at;
        at += w.enter.frames;
        return (
          <Sequence key={k} from={from} durationInFrames={w.enter.frames} layout="none">
            <Window w={w} origin={origin} k={k} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
