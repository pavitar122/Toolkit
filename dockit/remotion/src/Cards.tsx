import React from 'react';
import {AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {useTypo} from './fonts';

export type Chapter = {start: number; frames: number; number: string; title: string};
export type Timed = {start: number; end: number; text: string; sub?: string};

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const out3 = Easing.out(Easing.cubic);
export const fadeInOut = (frame: number, len: number, f = 12) =>
  interpolate(frame, [0, f, Math.max(f + 1, len - f), len], [0, 1, 1, 0], clamp);

// ---------------------------------------------------------------- retention: progress bar with chapter ticks
export const ProgressBar: React.FC<{total: number; ticks: number[]; accent: string}> = ({total, ticks, accent}) => {
  const frame = useCurrentFrame();
  const {width} = useVideoConfig();
  return (
    <div style={{position: 'absolute', top: 0, left: 0, width, height: 7, background: 'rgba(255,255,255,0.15)'}}>
      <div style={{width: (frame / total) * width, height: '100%', background: accent, boxShadow: `0 0 12px ${accent}`}} />
      {ticks.map((k, i) => (
        <div key={i} style={{position: 'absolute', top: 0, left: (k / total) * width - 2, width: 4, height: 7, background: frame >= k ? 'white' : 'rgba(255,255,255,0.6)'}} />
      ))}
    </div>
  );
};

// ---------------------------------------------------------------- channel watermark (top-right)
export const BrandBug: React.FC<{name: string; accent: string}> = ({name, accent}) => {
  const t = useTypo();
  return (
    <div
      style={{
        position: 'absolute',
        top: 34,
        right: 44,
        display: 'flex',
        alignItems: 'center',
        gap: 10,
        opacity: 0.85,
        fontFamily: t.serif,
        fontSize: 38,
        color: 'white',
        textShadow: '0 2px 10px rgba(0,0,0,0.9)',
      }}
    >
      <span style={{display: 'inline-flex', width: 42, height: 42, borderRadius: 21, background: accent, color: 'black', justifyContent: 'center', alignItems: 'center', fontFamily: 'Arial', fontWeight: 900, fontSize: 30}}>?</span>
      {name}
    </div>
  );
};

// ---------------------------------------------------------------- subscribe pop-up with a click
const Bell: React.FC<{size: number; ring: number}> = ({size, ring}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" style={{transform: `rotate(${Math.sin(ring * 0.9) * 18 * Math.max(0, 1 - ring / 30)}deg)`}}>
    <path fill="white" d="M12 22a2.5 2.5 0 0 0 2.45-2h-4.9A2.5 2.5 0 0 0 12 22zm7-6V11a7 7 0 0 0-5.5-6.84V3.5a1.5 1.5 0 0 0-3 0v.66A7 7 0 0 0 5 11v5l-2 2v1h18v-1z" />
  </svg>
);

export const Subscribe: React.FC<{len: number; pos?: 'tl' | 'br'}> = ({len, pos = 'tl'}) => {
  const br = pos === 'br'; // bottom-right: over a plate page, clear of the plate and the top-left place stamp
  const t = useTypo();
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame, fps, config: {damping: 12, stiffness: 170}});
  const clicked = frame > 26;
  const press = interpolate(frame, [22, 26, 30], [1, 0.9, 1], clamp);
  const o = interpolate(frame, [len - 8, len], [1, 0], clamp);
  const cx = interpolate(frame, [8, 24], [260, 40], {...clamp, easing: out3});
  return (
    <AbsoluteFill style={{justifyContent: br ? 'flex-end' : 'flex-start', alignItems: br ? 'flex-end' : 'flex-start', padding: br ? '0 200px 120px 0' : '110px 0 0 80px', opacity: o}}>
      <div style={{position: 'relative', transform: `translateX(${(1 - s) * (br ? 600 : -500)}px) scale(${press})`, display: 'flex', alignItems: 'center', gap: 16}}>
        <div style={{background: clicked ? '#606060' : '#e00000', color: 'white', fontFamily: t.bold, fontWeight: 800, fontSize: 44, padding: '10px 34px', borderRadius: 14, boxShadow: '0 8px 30px rgba(0,0,0,0.6)'}}>
          {clicked ? (t.track ? 'SUBSCRIBED' : 'सब्सक्राइब्ड ✓') : t.subscribe}
        </div>
        <div style={{background: 'rgba(0,0,0,0.6)', borderRadius: 40, padding: 10, display: 'flex'}}>
          <Bell size={46} ring={clicked ? frame - 26 : 0} />
        </div>
        <svg width="64" height="64" viewBox="0 0 24 24" style={{position: 'absolute', left: cx, top: 46, opacity: frame < 40 ? 1 : 0}}>
          <path fill="white" stroke="black" strokeWidth="1" d="M4 2l14 10-6 1 3.5 7-2.5 1.2L9.5 14 5 18z" />
        </svg>
      </div>
    </AbsoluteFill>
  );
};
