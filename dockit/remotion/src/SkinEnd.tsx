import React from 'react';
import {AbsoluteFill, Easing, interpolate, random, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {MS_FONTS, useTypo} from './fonts';
import {INK, Parchment, RED} from './Manuscript';
import {SkinName, SkinPaper, THEMES} from './Skins';

// ================================================================ the comment question and the end screen in each documentary skin
// (the default black card and black end screen broke the look of the parchment / newsprint / journal / noir videos)

export type DocSkin = 'manuscript' | SkinName;
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const out3 = Easing.out(Easing.cubic);
const look = (skin: DocSkin) =>
  skin === 'manuscript'
    ? {ink: INK, red: RED, body: MS_FONTS.ink, head: MS_FONTS.callig, dark: false}
    : {ink: THEMES[skin].ink, red: THEMES[skin].red, body: THEMES[skin].body, head: THEMES[skin].head, dark: THEMES[skin].dark};
const Paper: React.FC<{skin: DocSkin; seed: number}> = ({skin, seed}) => (skin === 'manuscript' ? <Parchment seed={seed} /> : <SkinPaper skin={skin} seed={seed} />);
const ragged = (seed: string, n = 24, d = 7) => {
  const top = Array.from({length: n + 1}, (_, i) => `${(i / n) * 100}% ${random(`${seed}t${i}`) * d}%`);
  const bot = Array.from({length: n + 1}, (_, i) => `${100 - (i / n) * 100}% ${100 - random(`${seed}b${i}`) * d}%`);
  return `polygon(${[...top, ...bot].join(',')})`;
};

// ---------------------------------------------------------------- "tell us in the comments" slip at the top
// a long question wraps onto balanced lines inside the frame and steps down in size (58px short → 42px very long)
const qSize = (text: string) => {
  const n = [...text].length;
  return n <= 42 ? 58 : n <= 70 ? 52 : n <= 100 ? 46 : 42;
};
export const DocComment: React.FC<{skin: DocSkin; text: string; len: number}> = ({skin, text, len}) => {
  const t = useTypo();
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame, fps, config: {damping: 14, stiffness: 150}});
  const o = interpolate(frame, [len - 10, len], [1, 0], clamp);
  const L = look(skin);
  const body = (
    <div style={{position: 'relative', padding: skin === 'noir' ? '16px 150px 22px' : '18px 58px 24px', textAlign: 'center'}}>
      <div style={{fontFamily: L.body, fontSize: 34, color: L.red, fontWeight: skin === 'expedition' ? 700 : 400}}>
        {skin === 'manuscript' ? `॥ ${t.comment} ॥` : t.comment}
      </div>
      <div
        style={{
          fontFamily: L.body, fontSize: qSize(text), lineHeight: 1.3, color: L.ink, fontWeight: skin === 'expedition' ? 700 : 400,
          maxWidth: skin === 'noir' ? 1420 : 1560, margin: '0 auto', whiteSpace: 'normal', overflowWrap: 'break-word', textWrap: 'balance',
        } as React.CSSProperties}
      >
        {text}
      </div>
      {skin === 'noir' && <div style={{height: 3, width: 160 * s, background: L.red, margin: '10px auto 0'}} />}
    </div>
  );
  return (
    <AbsoluteFill style={{justifyContent: 'flex-start', alignItems: 'center', paddingTop: skin === 'noir' ? 150 : 110, opacity: o}}>
      <div style={{transform: `translateY(${(1 - s) * -160}px) rotate(${skin === 'archive' ? -1 : skin === 'expedition' ? 1.2 : 0}deg)`, filter: skin === 'noir' ? undefined : 'drop-shadow(0 14px 22px rgba(0,0,0,0.55))', position: 'relative'}}>
        {skin === 'noir' ? (
          <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(closest-side, rgba(0,0,0,0.7) 0%, rgba(0,0,0,0.5) 60%, rgba(0,0,0,0) 100%)'}} />
        ) : (
          <div style={{position: 'absolute', inset: 0, overflow: 'hidden', clipPath: ragged(`cm${skin}`, 24, skin === 'expedition' ? 3 : 7)}}>
            {skin === 'expedition' ? <div style={{position: 'absolute', inset: 0, background: 'rgba(236,224,186,0.96)'}} /> : <Paper skin={skin} seed={13} />}
          </div>
        )}
        {skin === 'archive' && <div style={{position: 'absolute', left: 0, top: '12%', bottom: '12%', width: 9, background: L.red}} />}
        {body}
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- end screen on the skin's own page, slots for YouTube elements
export const DocEnd: React.FC<{skin: DocSkin; name: string; text: string; len: number}> = ({skin, name, text, len}) => {
  const t = useTypo();
  const frame = useCurrentFrame();
  const L = look(skin);
  const o = interpolate(frame, [0, 15, len - 15, len], [0, 1, 1, 0], clamp);
  const p = interpolate(frame, [4, 30], [0, 1], {...clamp, easing: out3});
  const drift = interpolate(frame, [0, len], [1, 1.035]);     // a slow push so the page never sits frozen
  const line = L.dark ? 'rgba(255,255,255,0.45)' : `${L.ink}66`;
  const box = (x: number, k: number) => (
    <div
      style={{
        position: 'absolute', left: x, top: 330, width: 640, height: 360, borderRadius: skin === 'noir' ? 0 : 10,
        border: `3px ${skin === 'noir' ? 'solid' : 'dashed'} ${line}`, background: L.dark ? 'rgba(0,0,0,0.35)' : 'rgba(255,255,255,0.18)',
        transform: `translateY(${(1 - p) * 40}px) rotate(${skin === 'manuscript' || skin === 'noir' ? 0 : k ? 1.2 : -1.2}deg)`, opacity: p,
      }}
    />
  );
  return (
    <AbsoluteFill style={{opacity: o}}>
      <AbsoluteFill style={{transform: `scale(${drift})`}}>
        <Paper skin={skin} seed={21} />
      </AbsoluteFill>
      {skin === 'manuscript' && <div style={{position: 'absolute', inset: 34, border: '3px solid #e0a83a88', borderRadius: 4}} />}
      <div style={{position: 'absolute', top: 120, width: '100%', textAlign: 'center', fontFamily: L.head, fontSize: 76, color: L.ink, fontWeight: skin === 'expedition' || skin === 'manuscript' ? 700 : 400, opacity: p}}>
        {text || t.next}
      </div>
      <div style={{position: 'absolute', top: skin === 'manuscript' ? 262 : 240, left: '50%', width: 260 * p, height: 3, marginLeft: -130 * p, background: L.red}} />
      {box(200, 0)}
      {box(1080, 1)}
      <div style={{position: 'absolute', bottom: 110, width: '100%', textAlign: 'center', fontFamily: L.head, fontSize: 64, color: L.red, fontWeight: skin === 'expedition' || skin === 'manuscript' ? 700 : 400}}>{name}</div>
    </AbsoluteFill>
  );
};
