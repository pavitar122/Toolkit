import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, random, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {loadFont as loadElite} from '@remotion/google-fonts/SpecialElite';
import {loadFont as loadMarker} from '@remotion/google-fonts/PermanentMarker';
import {loadFont as loadKalam} from '@remotion/google-fonts/Kalam';
import {TYPO} from './fonts';
import type {Brand} from './Intro';

// "vox" sting: an explainer-channel paper collage, the same for every topic and theme.
//   cut-out archive photos (space, history, nature, science, India, mystery) slap onto cream paper with tape and labels,
//   a marker circles the Earth, the camera pushes in, a torn sheet slides up and the name is stamped on it
//   over a highlighter swipe. Photos stay black and white; the theme gives the highlighter (accent) and the ink (accent2).
// Animated on twos with a little per-step jitter, like stop motion. Art: brands/vox (public domain, see CREDITS.txt).
// Timings are for a reveal at frame 93 and scale with b.reveal; dockit.py vox_sound() uses the same table.
const {fontFamily: ELITE} = loadElite('normal', {weights: ['400'], subsets: ['latin']});
const {fontFamily: MARKER} = loadMarker('normal', {weights: ['400'], subsets: ['latin']});
const {fontFamily: KALAM} = loadKalam('normal', {weights: ['700'], subsets: ['devanagari', 'latin']});

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const back = Easing.out(Easing.back(1.5));
const INK = '#171512';
const PAPER = '#efe6d3';
const step = (f: number) => Math.floor(f / 2) * 2; // on twos

type Card = {src: string; x: number; y: number; w: number; rot: number; at: number; from: [number, number]; label?: string; labelAt?: number; kind?: 'sheet' | 'cutout'};
const CARDS: Card[] = [
  {src: 'map.jpg', x: 960, y: 560, w: 1560, rot: -2.5, at: 3, from: [0, 1100], kind: 'sheet'},
  {src: 'pyramid.jpg', x: 400, y: 300, w: 560, rot: -7, at: 10, from: [-1100, -100], label: 'इतिहास', labelAt: 46},
  {src: 'wave.jpg', x: 1520, y: 290, w: 540, rot: 6, at: 15, from: [1100, -200], label: 'प्रकृति', labelAt: 49},
  {src: 'skeleton.jpg', x: 260, y: 790, w: 270, rot: 5, at: 20, from: [-700, 700], label: 'विज्ञान', labelAt: 52},
  {src: 'taj.jpg', x: 1600, y: 800, w: 470, rot: -5, at: 25, from: [900, 800], label: 'भारत', labelAt: 55},
  {src: 'titanic.jpg', x: 690, y: 850, w: 440, rot: 3, at: 30, from: [0, 900], label: 'रहस्य', labelAt: 58},
  {src: 'moon.jpg', x: 1180, y: 830, w: 300, rot: -3, at: 35, from: [300, 900], label: 'अंतरिक्ष', labelAt: 61},
  {src: 'earth.png', x: 960, y: 470, w: 380, rot: 0, at: 42, from: [0, 0], kind: 'cutout'},
];
export const VOX_EVENTS = {marker: 56, arrow: 62, scribble: 66, push: 60, sheet: -11}; // sheet: relative to the reveal

const PaperGrain: React.FC<{id: string; tone?: number}> = ({id, tone = 0.22}) => (
  <svg width="100%" height="100%" style={{position: 'absolute', inset: 0, mixBlendMode: 'multiply', opacity: tone}}>
    <filter id={id}>
      <feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves={3} seed={4} />
      <feColorMatrix values="0 0 0 0 0.35  0 0 0 0 0.3  0 0 0 0 0.22  0 0 0 1.1 -0.35" />
    </filter>
    <rect width="100%" height="100%" filter={`url(#${id})`} />
  </svg>
);

const Tape: React.FC<{seed: string; w?: number; style?: React.CSSProperties}> = ({seed, w = 140, style}) => {
  const zig = (side: 'l' | 'r') =>
    new Array(7)
      .fill(0)
      .map((_, i) => `${side === 'l' ? (i % 2 ? 4 : 0) : i % 2 ? 96 : 100}% ${(i / 6) * 100}%`)
      .join(', ');
  return (
    <div
      style={{
        position: 'absolute',
        width: w,
        height: 40,
        background: 'rgba(238,228,196,0.78)',
        boxShadow: '0 1px 3px rgba(0,0,0,0.18)',
        clipPath: `polygon(${zig('l')}, ${zig('r').split(', ').reverse().join(', ')})`,
        transform: `rotate(${(random(seed) - 0.5) * 24}deg)`,
        ...style,
      }}
    />
  );
};

const Label: React.FC<{text: string; t: number; accent: string; seed: string}> = ({text, t, accent, seed}) => {
  if (t < 0) return null;
  const s = t < 2 ? 0.6 : t < 4 ? 1.12 : 1;
  return (
    <div
      style={{
        position: 'absolute',
        left: '50%',
        bottom: -44,
        transform: `translateX(-50%) rotate(${(random(seed) - 0.5) * 8}deg) scale(${s})`,
        background: '#fffdf6',
        padding: '2px 22px 0',
        boxShadow: '0 6px 10px rgba(0,0,0,0.3)',
        whiteSpace: 'nowrap',
      }}
    >
      <span style={{fontFamily: TYPO.hi.bold, fontWeight: 800, fontSize: 46, color: INK, backgroundImage: `linear-gradient(transparent 52%, ${accent} 52%, ${accent} 88%, transparent 88%)`, padding: '0 6px'}}>{text}</span>
    </div>
  );
};

const CardView: React.FC<{c: Card; i: number; frame: number; jit: (s: string, a: number) => number; art: string; accent: string}> = ({c, i, frame, jit, art, accent}) => {
  const f = step(frame);
  if (f < c.at) return null;
  const src = staticFile(`${art}/${c.src}`);
  const p = c.kind === 'cutout' ? 1 : interpolate(f, [c.at, c.at + 8], [0, 1], {...clamp, easing: back});
  const pop = c.kind === 'cutout' ? (f - c.at < 2 ? 0.5 : f - c.at < 4 ? 1.15 : 1) : 1;
  const x = c.x + c.from[0] * (1 - p) + jit(`x${i}`, 1.5);
  const y = c.y + c.from[1] * (1 - p) + jit(`y${i}`, 1.5);
  const rot = c.rot + (1 - p) * 10 * (i % 2 ? 1 : -1) + jit(`r${i}`, 0.4);
  const photo = 'grayscale(1) contrast(1.35) brightness(1.06)';
  if (c.kind === 'cutout') {
    return (
      <div style={{position: 'absolute', left: x - c.w / 2, top: y - c.w / 2, width: c.w, height: c.w, transform: `rotate(${rot}deg) scale(${pop})`}}>
        <div style={{position: 'absolute', inset: 0, filter: 'drop-shadow(5px 0 0 #fff) drop-shadow(-5px 0 0 #fff) drop-shadow(0 5px 0 #fff) drop-shadow(0 -5px 0 #fff) drop-shadow(0 20px 18px rgba(0,0,0,0.45))'}}>
          <Img src={src} style={{width: '100%', height: '100%', filter: photo}} />
          {/* duotone: the Earth takes the theme colour */}
          <div style={{position: 'absolute', inset: 0, background: accent, mixBlendMode: 'color', WebkitMaskImage: `url(${src})`, WebkitMaskSize: '100% 100%'}} />
        </div>
      </div>
    );
  }
  const sheet = c.kind === 'sheet';
  return (
    <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%, -50%) rotate(${rot}deg)`}}>
      <div style={{position: 'relative', padding: sheet ? 0 : 12, background: '#fbf8f0', boxShadow: sheet ? '0 10px 30px rgba(0,0,0,0.25)' : '0 16px 26px rgba(0,0,0,0.38), 0 2px 4px rgba(0,0,0,0.3)'}}>
        <Img src={src} style={{display: 'block', width: c.w, filter: sheet ? 'sepia(0.55) contrast(1.05) brightness(1.02)' : photo, opacity: sheet ? 0.55 : 1}} />
        {!sheet && (
          <>
            <div style={{position: 'absolute', inset: 12, backgroundImage: 'radial-gradient(circle, rgba(0,0,0,0.6) 1.3px, transparent 2px)', backgroundSize: '7px 7px', mixBlendMode: 'multiply', opacity: 0.32}} />
            <div style={{position: 'absolute', inset: 12, background: '#e6d6b4', mixBlendMode: 'multiply', opacity: 0.4}} />
          </>
        )}
        <Tape seed={`t${i}`} style={{left: '50%', top: -18, marginLeft: -70}} />
        {sheet && <Tape seed={`u${i}`} style={{right: -40, bottom: 30}} />}
        {c.label && <Label text={c.label} t={frame - (c.labelAt ?? 0)} accent={accent} seed={`l${i}`} />}
      </div>
    </div>
  );
};

// hand-drawn loop: an ellipse that wobbles and overshoots, like a marker circle
const loopPath = (cx: number, cy: number, rx: number, ry: number) => {
  const pts: string[] = [];
  for (let i = 0; i <= 64; i++) {
    const a = -2.2 + (i / 64) * Math.PI * 2.25;
    const w = 1 + (random(`m${i >> 3}`) - 0.5) * 0.08 + i * 0.0015;
    pts.push(`${i ? 'L' : 'M'}${(cx + Math.cos(a) * rx * w).toFixed(1)} ${(cy + Math.sin(a) * ry * w).toFixed(1)}`);
  }
  return pts.join(' ');
};

export const VoxIntro: React.FC<{b: Brand; reveal: number}> = ({b, reveal: R}) => {
  const frame = useCurrentFrame();
  const {durationInFrames: len} = useVideoConfig();
  const k = R / 93;
  const F = step(frame) / k; // collage time, on the 93-frame clock
  const jit = (s: string, a: number) => (random(`${s}-${Math.floor(frame / 3)}`) - 0.5) * 2 * a;
  const A = b.accent;
  const A2 = b.accent2;
  const art = b.art ?? 'vox';
  const E = VOX_EVENTS;

  const marker = interpolate(F, [E.marker, E.marker + 10], [0, 1], clamp);
  const arrow = interpolate(F, [E.arrow, E.arrow + 6], [0, 1], clamp);
  const push = interpolate(F, [E.push, R / k], [0, 1], {...clamp, easing: Easing.in(Easing.quad)});
  const cam = 1 + 0.55 * push;
  const sheetY = interpolate(step(frame), [R + E.sheet, R - 2], [1150, 0], {...clamp, easing: back});
  const t = frame - R;
  const stamp = t < 0 ? 0 : t < 2 ? 1.3 : t < 4 ? 0.95 : 1;
  const hl = interpolate(t, [1, 8], [0, 1], {...clamp, easing: Easing.out(Easing.quad)});
  const latin = Math.max(0, Math.floor((t - 8) / 2));
  // type by whole letters (consonant + matra), never half a Devanagari cluster
  const seg = React.useMemo(() => {
    const Seg = (Intl as unknown as {Segmenter: new (l: string, o: object) => {segment: (s: string) => Iterable<{segment: string}>}}).Segmenter;
    return Array.from(new Seg('hi', {granularity: 'grapheme'}).segment(b.tagline), (s) => s.segment);
  }, [b.tagline]);
  const typed = seg.slice(0, Math.max(0, Math.floor((t - 22) / 1.2))).join('');
  const rubber = t < 16 ? 0 : t < 18 ? 1.6 : t < 20 ? 0.92 : 1;
  const under = interpolate(t, [44, 54], [0, 1], clamp);
  const out = interpolate(step(frame), [len - 9, len - 1], [0, 1], {...clamp, easing: Easing.in(Easing.cubic)});

  // torn top edge of the sheet
  const torn = React.useMemo(() => {
    const p: string[] = ['0% 100%'];
    for (let i = 0; i <= 48; i++) p.push(`${(i / 48) * 100}% ${18 + random(`tn${i}`) * 26}px`);
    p.push('100% 100%');
    return `polygon(${p.join(', ')})`;
  }, []);

  return (
    <AbsoluteFill style={{background: '#000'}}>
      <AbsoluteFill style={{transform: `translateX(${-2100 * out}px) rotate(${-4 * out}deg)`}}>
        {/* paper desk */}
        <AbsoluteFill
          style={{
            background: PAPER,
            backgroundImage: 'linear-gradient(rgba(40,90,120,0.07) 2px, transparent 2px), linear-gradient(90deg, rgba(40,90,120,0.07) 2px, transparent 2px)',
            backgroundSize: '64px 64px',
          }}
        />
        <AbsoluteFill style={{transform: `scale(${cam})`, transformOrigin: '960px 470px'}}>
          {CARDS.map((c, i) => (
            <CardView key={c.src} c={c} i={i} frame={step(frame) / k} jit={jit} art={art} accent={A} />
          ))}
          <svg width={1920} height={1080} style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
            <path d={loopPath(960, 470, 270, 250)} fill="none" stroke={A2} strokeWidth={13} strokeLinecap="round" pathLength={1} strokeDasharray={`${marker} 1`} opacity={marker > 0 ? 0.92 : 0} />
            <path d="M1300 250 Q1250 330 1205 380 M1205 380 L1212 338 M1205 380 L1246 368" fill="none" stroke={A2} strokeWidth={11} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={`${arrow} 1`} opacity={arrow > 0 ? 0.92 : 0} />
          </svg>
          {F >= E.scribble && (
            <div style={{position: 'absolute', left: 1290, top: 120, transform: `rotate(${10 + jit('q', 1.5)}deg) scale(${F - E.scribble < 2 ? 1.3 : 1})`, color: A2, fontFamily: KALAM, fontWeight: 700, fontSize: 92, lineHeight: 1}}>
              क्यों?
            </div>
          )}
          {F >= E.scribble + 3 && (
            <div style={{position: 'absolute', left: 520, top: 520, transform: `rotate(${-12 + jit('w', 1.5)}deg)`, color: A2, fontFamily: KALAM, fontWeight: 700, fontSize: 80, lineHeight: 1}}>
              कैसे?
            </div>
          )}
        </AbsoluteFill>
        <PaperGrain id="g1" />

        {/* torn sheet with the name */}
        <AbsoluteFill style={{transform: `translateY(${sheetY + jit('sy', t >= 0 ? 0.8 : 0)}px)`, filter: 'drop-shadow(0 -14px 22px rgba(0,0,0,0.35))'}}>
          <AbsoluteFill style={{top: 70, clipPath: torn, background: '#fffdf8'}} />
          <AbsoluteFill style={{top: 78, clipPath: torn, background: '#f6efe0'}}>
            <PaperGrain id="g2" tone={0.18} />
          </AbsoluteFill>
        </AbsoluteFill>

        {t >= 0 && (
          <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', transform: `translate(${jit('nx', 1.2)}px, ${30 + jit('ny', 1.2)}px)`}}>
            <div style={{position: 'relative', textAlign: 'center'}}>
              <div style={{position: 'relative', display: 'inline-block', transform: `rotate(-1.5deg) scale(${stamp})`}}>
                {/* highlighter swipe */}
                <div style={{position: 'absolute', left: -40, top: '46%', height: '42%', width: `calc(${hl} * (100% + 80px))`, background: A, opacity: 0.88, mixBlendMode: 'multiply', transform: 'skewX(-10deg) rotate(-1deg)', borderRadius: '14px 40px 18px 30px'}} />
                <div style={{position: 'relative', fontFamily: TYPO.hi.serif, fontSize: 250, lineHeight: 1.12, color: INK, textShadow: '0 2px 0 rgba(0,0,0,0.15)'}}>{b.name}</div>
              </div>
              <div style={{fontFamily: ELITE, fontSize: 66, letterSpacing: 22, paddingLeft: 22, color: INK, marginTop: 6, minHeight: 80}}>{b.latin.slice(0, latin)}</div>
              <div style={{position: 'relative', display: 'inline-block', fontFamily: TYPO.hi.sans, fontWeight: 600, fontSize: 56, color: INK, minHeight: 76}}>
                {typed}
                <svg width="100%" height={30} viewBox="0 0 600 30" preserveAspectRatio="none" style={{position: 'absolute', left: 0, bottom: -18, overflow: 'visible'}}>
                  <path d="M5 18 Q150 6 300 16 T595 12" fill="none" stroke={A2} strokeWidth={7} strokeLinecap="round" pathLength={1} strokeDasharray={`${under} 1`} opacity={under > 0 ? 1 : 0} />
                </svg>
              </div>
              {/* rubber stamp */}
              {rubber > 0 && (
                <div
                  style={{
                    position: 'absolute',
                    right: -190,
                    top: -40,
                    width: 170,
                    height: 170,
                    borderRadius: '50%',
                    border: `8px solid ${A2}`,
                    boxShadow: `inset 0 0 0 6px #f6efe0, inset 0 0 0 10px ${A2}`,
                    display: 'flex',
                    justifyContent: 'center',
                    alignItems: 'center',
                    color: A2,
                    fontFamily: MARKER,
                    fontSize: 110,
                    transform: `rotate(14deg) scale(${rubber})`,
                    opacity: 0.85,
                    mixBlendMode: 'multiply',
                  }}
                >
                  ?
                </div>
              )}
            </div>
          </AbsoluteFill>
        )}
        <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 60%, rgba(60,40,10,0.35) 100%)'}} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
