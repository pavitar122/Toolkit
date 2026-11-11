import React from 'react';
import {AbsoluteFill, Easing, interpolate, random, useCurrentFrame, useVideoConfig} from 'remotion';
import {MS_FONTS, TYPO} from './fonts';
import {TypeText, Typed, devDigits, subSize} from './Manuscript';
import type {Chapter, Timed} from './Cards';

// ================================================================ documentary skins beside the manuscript one
// archive    : newspaper clippings on newsprint, yellow highlighter, tape, headline fact boxes
// expedition : an explorer's journal on old map paper, polaroids, hand-written notes on tape
// noir       : moody colour cinema (muted, teal shadows, warm light), letterbox, heavy grain, white typed stamps, red highlight words
// Each skin uses the same scene keys as manuscript (layout "plate", page, note, fact) and the same letter timing.

export type SkinName = 'archive' | 'expedition' | 'noir';
export const SKIN_NAMES: SkinName[] = ['archive', 'expedition', 'noir'];
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const out3 = Easing.out(Easing.cubic);
const hi = TYPO.hi;

type Theme = {
  ink: string; // text on paper
  soft: string; // secondary text
  red: string; // underline / accent ink
  mark: string | null; // highlighter colour (null: the word turns red instead)
  body: string; // typed text font
  head: string; // headline font
  dark: boolean; // light text on a dark page
};
export const THEMES: Record<SkinName, Theme> = {
  archive: {ink: '#1d1b18', soft: '#4a4640', red: '#b3261e', mark: '#ffe14dd9', body: MS_FONTS.ink, head: hi.serif, dark: false},
  expedition: {ink: '#2b2116', soft: '#5b4630', red: '#a8322a', mark: '#f2c14ecc', body: MS_FONTS.hand, head: MS_FONTS.hand, dark: false},
  noir: {ink: '#f2efe8', soft: '#b9b4aa', red: '#d0342c', mark: null, body: MS_FONTS.ink, head: hi.serif, dark: true},
};

// ---------------------------------------------------------------- paper / page background
export const SkinPaper: React.FC<{skin: SkinName; seed?: number}> = ({skin, seed = 3}) => {
  if (skin === 'noir')
    return (
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, #2a2a2c 0%, #121213 60%, #050505 100%)'}}>
        <AbsoluteFill style={{opacity: 0.18, mixBlendMode: 'screen'}}>
          <svg width="100%" height="100%">
            <filter id={`nz${seed}`}>
              <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed={seed} />
              <feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 0.6 -0.25" />
            </filter>
            <rect width="100%" height="100%" filter={`url(#nz${seed})`} />
          </svg>
        </AbsoluteFill>
      </AbsoluteFill>
    );
  if (skin === 'archive')
    return (
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 40%, #f3eee2 0%, #e7dfcc 60%, #cfc4a8 100%)'}}>
        <AbsoluteFill style={{mixBlendMode: 'multiply', opacity: 0.45}}>
          <svg width="100%" height="100%">
            <filter id={`np${seed}`}>
              <feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves="2" seed={seed} />
              <feColorMatrix values="0 0 0 0 0.4  0 0 0 0 0.38  0 0 0 0 0.33  0 0 0 0.7 -0.2" />
            </filter>
            <rect width="100%" height="100%" filter={`url(#np${seed})`} />
          </svg>
        </AbsoluteFill>
        {/* halftone dots and a fold crease */}
        <AbsoluteFill style={{backgroundImage: 'radial-gradient(rgba(60,55,45,0.10) 1px, transparent 1.4px)', backgroundSize: '7px 7px'}} />
        <div style={{position: 'absolute', top: 0, bottom: 0, left: '52%', width: 3, background: 'linear-gradient(to right, rgba(0,0,0,0.08), rgba(255,255,255,0.4), rgba(0,0,0,0.05))'}} />
        <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 62%, rgba(80,70,50,0.35) 100%)'}} />
      </AbsoluteFill>
    );
  // expedition: old map paper with a lat/long grid and contour-like stains
  return (
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 45% 40%, #efe0b8 0%, #e2cc96 55%, #c3a266 100%)'}}>
      <AbsoluteFill style={{mixBlendMode: 'multiply', opacity: 0.5}}>
        <svg width="100%" height="100%">
          <filter id={`mp${seed}`}>
            <feTurbulence type="fractalNoise" baseFrequency="0.006" numOctaves="3" seed={seed} />
            <feComponentTransfer>
              <feFuncA type="discrete" tableValues="0 0.35 0 0.35 0 0.35 0 0.35 0" />
            </feComponentTransfer>
            <feColorMatrix values="0 0 0 0 0.45  0 0 0 0 0.33  0 0 0 0 0.18  0 0 0 0.5 0" />
          </filter>
          <rect width="100%" height="100%" filter={`url(#mp${seed})`} />
        </svg>
      </AbsoluteFill>
      <AbsoluteFill
        style={{
          backgroundImage: 'linear-gradient(rgba(90,60,25,0.16) 1.5px, transparent 1.5px), linear-gradient(90deg, rgba(90,60,25,0.16) 1.5px, transparent 1.5px)',
          backgroundSize: '160px 160px',
        }}
      />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 58%, rgba(80,45,10,0.5) 100%)'}} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- bits: tape, torn edge, compass
const Tape: React.FC<{x: number; y: number; w?: number; rot: number}> = ({x, y, w = 170, rot}) => (
  <div style={{position: 'absolute', left: x, top: y, width: w, height: 46, background: 'rgba(236,226,190,0.78)', transform: `rotate(${rot}deg)`, boxShadow: '0 2px 6px rgba(0,0,0,0.25)', clipPath: 'polygon(0 6%, 4% 0, 9% 8%, 14% 0, 100% 0, 100% 94%, 95% 100%, 90% 92%, 85% 100%, 0 100%)'}} />
);
const torn = (seed: string, n = 30, depth = 2.2) =>
  `polygon(0 0, 100% 0, 100% ${100 - depth}%, ${Array.from({length: n}, (_, i) => `${100 - ((i + 1) / n) * 100}% ${100 - random(`${seed}${i}`) * depth * 2}%`).join(', ')})`;

export const Compass: React.FC<{size: number; rot: number; color: string}> = ({size, rot, color}) => (
  <svg width={size} height={size} viewBox="-50 -50 100 100" style={{transform: `rotate(${rot}deg)`}}>
    <circle r={46} fill="none" stroke={color} strokeWidth={1.5} opacity={0.8} />
    <circle r={38} fill="none" stroke={color} strokeWidth={0.8} opacity={0.6} strokeDasharray="2 3" />
    <path d="M0,-44 L7,0 L0,44 L-7,0 Z" fill={color} opacity={0.85} />
    <path d="M-44,0 L0,6 L44,0 L0,-6 Z" fill={color} opacity={0.55} />
    <path d="M0,-44 L7,0 L-7,0 Z" fill="#a8322a" />
    <text y={-30} textAnchor="middle" fontSize={11} fill={color} fontFamily="Georgia" transform="translate(0,-18)">N</text>
  </svg>
);

// ---------------------------------------------------------------- plate: how the image sits on a page
export const SkinPlate: React.FC<{skin: SkinName; children: React.ReactNode; seed: number}> = ({skin, children, seed}) => {
  if (skin === 'noir')
    return (
      <div style={{position: 'absolute', left: 80, top: 190, width: 1080, height: 700, outline: '2px solid rgba(255,255,255,0.75)', outlineOffset: 10, overflow: 'hidden', boxShadow: '0 30px 80px rgba(0,0,0,0.9)'}}>
        {children}
      </div>
    );
  if (skin === 'archive')
    return (
      <div style={{position: 'absolute', left: 90, top: 140, width: 1080, transform: 'rotate(-1.8deg)', filter: 'drop-shadow(0 22px 30px rgba(40,30,10,0.45))'}}>
        <div style={{background: '#f6f1e4', padding: '18px 18px 30px', clipPath: torn(`ac${seed}`)}}>
          <div style={{position: 'relative', width: '100%', height: 680, overflow: 'hidden', filter: 'grayscale(0.35) sepia(0.15) contrast(1.05)'}}>{children}</div>
          <div style={{display: 'flex', gap: 10, marginTop: 14}}>
            {[0.92, 0.7, 0.85].map((w, i) => (
              <div key={i} style={{height: 9, width: `${w * 30}%`, background: 'rgba(40,36,30,0.22)', borderRadius: 3}} />
            ))}
          </div>
        </div>
        <Tape x={-40} y={-18} rot={-28} />
        <Tape x={930} y={-14} rot={22} />
      </div>
    );
  // expedition: a polaroid taped into the journal
  return (
    <div style={{position: 'absolute', left: 110, top: 120, width: 1020, transform: 'rotate(1.6deg)', filter: 'drop-shadow(0 24px 30px rgba(50,30,5,0.45))'}}>
      <div style={{background: '#fbf8f0', padding: '22px 22px 86px'}}>
        <div style={{position: 'relative', width: '100%', height: 640, overflow: 'hidden', filter: 'sepia(0.12) saturate(0.95)'}}>{children}</div>
      </div>
      <Tape x={420} y={-24} w={200} rot={-3} />
    </div>
  );
};

// ---------------------------------------------------------------- the text page beside a plate
export const SkinPageText: React.FC<{skin: SkinName; d: Typed; now: number; accent: string; o: number}> = ({skin, d, now, accent, o}) => {
  const th = THEMES[skin];
  const start = d.t[0] ?? 0;
  const p = interpolate(now, [start - 10, start + 6], [0, 1], {...clamp, easing: out3});
  const header = skin === 'archive' ? 'समाचार' : skin === 'expedition' ? 'डायरी से' : 'फ़ाइल';
  return (
    <div style={{position: 'absolute', left: 1228, top: 0, width: 620, height: 1080, display: 'flex', flexDirection: 'column', justifyContent: 'center', opacity: o}}>
      <div style={{opacity: p, display: 'flex', alignItems: 'center', gap: 14, marginBottom: 14}}>
        <div style={{fontFamily: skin === 'archive' ? hi.serif : th.body, fontSize: 38, color: th.red, letterSpacing: 0}}>{header}</div>
        <div style={{flex: 1, height: skin === 'archive' ? 6 : 2, borderTop: skin === 'archive' ? `2px solid ${th.ink}` : undefined, borderBottom: `2px ${skin === 'expedition' ? 'dashed' : 'solid'} ${skin === 'noir' ? th.red : th.ink}`, transform: `scaleX(${p})`, transformOrigin: 'left'}} />
      </div>
      <div style={{fontFamily: th.body, fontSize: skin === 'expedition' ? 74 : 70, lineHeight: 1.45, color: th.ink, fontWeight: skin === 'expedition' ? 700 : 400}}>
        <TypeText d={d} now={now} accent={accent} mark={th.mark} under={th.red} hlInk={skin === 'noir' ? th.red : th.ink} caretColor={th.soft} />
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- ribbon: page text over a full-screen image
export const SkinRibbon: React.FC<{skin: SkinName; d: Typed; now: number; accent: string; o: number}> = ({skin, d, now, accent, o}) => {
  const th = THEMES[skin];
  const start = d.t[0] ?? 0;
  const p = interpolate(now, [start - 12, start + 2], [0, 1], {...clamp, easing: out3});
  const text = (
    <TypeText d={d} now={now} accent={accent} mark={th.mark} under={th.red} hlInk={skin === 'noir' ? th.red : th.ink} caretColor={th.soft} />
  );
  if (skin === 'noir')
    return (
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 150, textAlign: 'center', opacity: o * p}}>
        {/* a soft dark band behind the words: white type stays readable over bright sand, sky or fire */}
        <div style={{display: 'inline-block', padding: '18px 170px 24px', background: 'radial-gradient(closest-side, rgba(0,0,0,0.66) 0%, rgba(0,0,0,0.5) 62%, rgba(0,0,0,0) 100%)', fontFamily: th.body, fontSize: 66, color: th.ink, textShadow: '0 4px 18px rgba(0,0,0,0.95), 0 0 2px black', whiteSpace: 'nowrap'}}>{text}</div>
      </div>
    );
  return (
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 92, display: 'flex', justifyContent: 'center', opacity: o}}>
      <div style={{position: 'relative', transform: `scaleX(${p}) rotate(${skin === 'archive' ? -1 : 0.8}deg)`, filter: 'drop-shadow(0 14px 22px rgba(0,0,0,0.6))'}}>
        <div style={{position: 'absolute', inset: 0, overflow: 'hidden', clipPath: skin === 'archive' ? torn('rb', 26, 6) : undefined}}>
          {skin === 'expedition' ? <div style={{position: 'absolute', inset: 0, background: 'rgba(236,224,186,0.94)'}} /> : <SkinPaper skin={skin} seed={11} />}
        </div>
        <div style={{position: 'relative', padding: '22px 64px 28px', fontFamily: th.body, fontSize: 62, fontWeight: skin === 'expedition' ? 700 : 400, color: th.ink, whiteSpace: 'nowrap', opacity: p}}>{text}</div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- note: dateline / tape note / noir stamp
export const SkinNote: React.FC<{skin: SkinName; d: Typed; now: number; o: number}> = ({skin, d, now, o}) => {
  const th = THEMES[skin];
  const start = d.t[0] ?? 0;
  const p = interpolate(now, [start - 10, start], [0, 1], {...clamp, easing: out3});
  const text = <TypeText d={d} now={now} accent="#e0a83a" mark={null} under={th.red} caretColor={th.soft} />;
  if (skin === 'noir')
    return (
      <div style={{position: 'absolute', left: 60, bottom: 104, padding: '12px 120px 16px 36px', background: 'linear-gradient(90deg, rgba(0,0,0,0.62) 0%, rgba(0,0,0,0.45) 60%, rgba(0,0,0,0) 100%)', opacity: p * o}}>
        <div style={{fontFamily: th.body, fontSize: 42, color: th.ink, textShadow: '0 2px 10px rgba(0,0,0,0.95)', whiteSpace: 'nowrap'}}>{text}</div>
        <div style={{height: 3, width: 140 * p, background: th.red, marginTop: 6}} />
      </div>
    );
  if (skin === 'expedition')
    return (
      <div style={{position: 'absolute', left: 80, top: 86, transform: `rotate(-2.4deg) translateY(${(1 - p) * -30}px)`, opacity: p * o, filter: 'drop-shadow(0 6px 10px rgba(0,0,0,0.45))'}}>
        <div style={{background: 'rgba(236,224,186,0.95)', padding: '8px 34px 10px', clipPath: 'polygon(0 8%, 3% 0, 7% 9%, 12% 0, 100% 0, 98% 50%, 100% 100%, 5% 100%, 0 92%)', fontFamily: th.body, fontWeight: 700, fontSize: 44, color: th.ink, whiteSpace: 'nowrap'}}>
          {text}
        </div>
      </div>
    );
  return (
    <div style={{position: 'absolute', left: 84, top: 92, transform: `rotate(-1.2deg) translateX(${(1 - p) * -60}px)`, opacity: p * o, filter: 'drop-shadow(0 8px 14px rgba(0,0,0,0.5))'}}>
      <div style={{position: 'relative', overflow: 'hidden', clipPath: torn('nt', 20, 8)}}>
        <SkinPaper skin="archive" seed={5} />
        <div style={{position: 'relative', borderLeft: `8px solid ${th.red}`, padding: '10px 28px 16px 18px', fontFamily: hi.serif, fontSize: 40, color: th.ink, whiteSpace: 'nowrap'}}>{text}</div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- look over everything
export const SkinGrade: React.FC<{skin: SkinName; accent: string}> = ({skin, accent}) => {
  const frame = useCurrentFrame();
  const {height} = useVideoConfig();
  const grain = (o: number) => (
    <AbsoluteFill style={{opacity: o, mixBlendMode: 'overlay'}}>
      <svg width="100%" height="100%">
        <filter id={`sg${skin}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={Math.floor(random(`sg${frame}`) * 1000)} />
        </filter>
        <rect width="100%" height="100%" filter={`url(#sg${skin})`} />
      </svg>
    </AbsoluteFill>
  );
  if (skin === 'noir') {
    const bar = Math.round(height * 0.085);
    const flick = 0.04 * (random(`fl${Math.floor(frame / 2)}`) - 0.5);
    return (
      <AbsoluteFill style={{pointerEvents: 'none'}}>
        {/* teal shadows, warm highlights: the cinematic colour look */}
        <AbsoluteFill style={{background: '#0f3a44', mixBlendMode: 'soft-light', opacity: 0.55}} />
        <AbsoluteFill style={{background: 'radial-gradient(ellipse at 55% 35%, rgba(255,170,90,0.22) 0%, rgba(0,0,0,0) 55%)', mixBlendMode: 'soft-light'}} />
        <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 40%, rgba(0,0,0,0.78) 100%)'}} />
        <AbsoluteFill style={{background: flick > 0 ? 'white' : 'black', opacity: Math.abs(flick)}} />
        {grain(0.16)}
        <div style={{position: 'absolute', top: 0, left: 0, right: 0, height: bar, background: 'black'}} />
        <div style={{position: 'absolute', bottom: 0, left: 0, right: 0, height: bar, background: 'black'}} />
      </AbsoluteFill>
    );
  }
  if (skin === 'archive')
    return (
      <AbsoluteFill style={{pointerEvents: 'none'}}>
        <AbsoluteFill style={{background: '#808080', mixBlendMode: 'saturation', opacity: 0.22}} />
        <AbsoluteFill style={{background: '#efe3c4', mixBlendMode: 'multiply', opacity: 0.18}} />
        <AbsoluteFill style={{backgroundImage: 'radial-gradient(rgba(0,0,0,0.12) 1px, transparent 1.5px)', backgroundSize: '6px 6px', mixBlendMode: 'multiply', opacity: 0.5}} />
        <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 60%, rgba(30,25,15,0.45) 100%)'}} />
        {grain(0.07)}
      </AbsoluteFill>
    );
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <AbsoluteFill style={{background: '#9a6a2a', mixBlendMode: 'soft-light', opacity: 0.4}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(50,28,5,0.55) 100%)'}} />
      {grain(0.08)}
      <div style={{position: 'absolute', inset: 24, border: '2px dashed rgba(230,205,150,0.55)'}} />
      <div style={{position: 'absolute', right: 40, bottom: 34, opacity: 0.7}}>
        <Compass size={120} rot={Math.sin(frame / 90) * 8} color="#f0dca8" />
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- the episode title page
export const SkinTitle: React.FC<{skin: SkinName; title: string; subtitle: string; brand: string; accent: string; len: number; sub: Typed | null}> = ({skin, title, subtitle, brand, accent, len, sub}) => {
  const th = THEMES[skin];
  const frame = useCurrentFrame();
  const o = interpolate(frame, [0, 8, len - 10, len], [0, 1, 1, 0], clamp);
  const p = interpolate(frame, [6, 30], [0, 1], {...clamp, easing: out3});
  const zoom = interpolate(frame, [0, len], [1.0, 1.045]);
  const subText = sub ? <TypeText d={sub} now={frame} accent={accent} mark={null} under={th.red} caretColor={th.soft} /> : subtitle;
  const mask = (q: number): React.CSSProperties => {
    const e = q * 118 - 9;
    const m = `linear-gradient(to right, black ${e}%, transparent ${e + 9}%)`;
    return {WebkitMaskImage: m, maskImage: m};
  };
  if (skin === 'archive')
    return (
      <AbsoluteFill style={{opacity: o}}>
        <SkinPaper skin="archive" seed={9} />
        <AbsoluteFill style={{padding: '70px 120px', transform: `scale(${zoom})`}}>
          <div style={{textAlign: 'center', fontFamily: hi.serif, fontSize: 92, color: th.ink, borderBottom: `3px solid ${th.ink}`, paddingBottom: 6}}>{brand} समाचार</div>
          <div style={{display: 'flex', justifyContent: 'space-between', borderBottom: `8px double ${th.ink}`, padding: '6px 4px', fontFamily: th.body, fontSize: 30, color: th.soft}}>
            <span>विशेष अंक</span>
            <span>इतिहास के पन्नों से</span>
            <span>मूल्य: एक जिज्ञासा</span>
          </div>
          <div style={{fontFamily: hi.serif, fontSize: 128, lineHeight: 1.2, color: th.ink, textAlign: 'center', marginTop: 40, transform: `scale(${0.9 + 0.1 * p})`, opacity: p}}>{title}</div>
          <div style={{height: 10, width: `${p * 60}%`, background: th.red, margin: '14px auto 18px'}} />
          <div style={{fontFamily: th.body, fontSize: subSize(subtitle, 52), color: th.soft, textAlign: 'center', minHeight: 70, whiteSpace: 'nowrap'}}>{subText}</div>
          <div style={{display: 'flex', gap: 40, marginTop: 40, opacity: 0.6}}>
            {[0, 1, 2].map((c) => (
              <div key={c} style={{flex: 1, display: 'flex', flexDirection: 'column', gap: 12}}>
                {Array.from({length: 6}, (_, i) => (
                  <div key={i} style={{height: 10, width: `${70 + random(`col${c}${i}`) * 30}%`, background: 'rgba(30,27,22,0.25)', borderRadius: 3}} />
                ))}
              </div>
            ))}
          </div>
        </AbsoluteFill>
      </AbsoluteFill>
    );
  if (skin === 'expedition') {
    // the title is sized by its length and wraps to at most two balanced lines, with room around it
    const size = Math.round(Math.min(128, Math.max(84, 2750 / Math.max(1, [...title].length))));
    const pencil = interpolate(frame, [16, 34], [0, 1], {...clamp, easing: out3});
    return (
      <AbsoluteFill style={{opacity: o}}>
        <SkinPaper skin="expedition" seed={9} />
        <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', transform: `scale(${zoom})`, paddingBottom: 150}}>
          <div style={{fontFamily: th.body, fontWeight: 700, fontSize: 42, color: th.red, opacity: p, marginBottom: 6}}>{brand} की खोज-यात्रा</div>
          <div style={{fontFamily: th.head, fontWeight: 700, fontSize: size, color: th.ink, lineHeight: 1.22, textAlign: 'center', maxWidth: 1380, padding: '0 40px', textWrap: 'balance', ...mask(p)} as React.CSSProperties}>{title}</div>
          <svg width={720} height={26} style={{marginTop: 4}}>
            <path d="M10,16 C160,6 300,22 420,12 S640,18 710,10" fill="none" stroke={th.red} strokeWidth={5} strokeLinecap="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - pencil} />
          </svg>
          <div style={{fontFamily: th.body, fontWeight: 700, fontSize: subSize(subtitle, 50), color: th.soft, marginTop: 12, minHeight: 66, textAlign: 'center', whiteSpace: 'nowrap'}}>{subText}</div>
        </AbsoluteFill>
        <div style={{position: 'absolute', left: 90, top: 70, opacity: 0.75}}>
          <Compass size={190} rot={interpolate(frame, [0, len], [-30, 10])} color="#5b4630" />
        </div>
      </AbsoluteFill>
    );
  }
  // noir
  const red = interpolate(frame, [22, 34], [0, 1], clamp);
  return (
    <AbsoluteFill style={{opacity: o, background: 'black'}}>
      <SkinPaper skin="noir" seed={9} />
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', transform: `scale(${zoom})`}}>
        <div style={{fontFamily: th.body, fontSize: 36, color: th.soft, opacity: p}}>{brand} प्रस्तुत करता है</div>
        <div style={{fontFamily: th.head, fontSize: 132, color: th.ink, lineHeight: 1.25, textAlign: 'center', padding: '0 140px', marginTop: 8, ...mask(p)}}>{title}</div>
        <div style={{height: 4, width: 520 * red, background: th.red, margin: '18px 0 22px'}} />
        <div style={{fontFamily: th.body, fontSize: subSize(subtitle, 48), color: th.soft, minHeight: 66, whiteSpace: 'nowrap'}}>{subText}</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- facts
export const SkinFact: React.FC<{skin: SkinName; f: Timed; accent: string}> = ({skin, f}) => {
  const th = THEMES[skin];
  const frame = useCurrentFrame();
  const len = f.end - f.start;
  const drop = interpolate(frame, [0, 10], [0, 1], {...clamp, easing: out3});
  const sub = interpolate(frame, [12, 22], [0, 1], clamp);
  const o = interpolate(frame, [len - 10, len], [1, 0], clamp);
  if (skin === 'noir') {
    const line = interpolate(frame, [4, 16], [0, 1], {...clamp, easing: out3});
    return (
      <div style={{position: 'absolute', right: 70, top: 210, padding: '40px 60px 50px 160px', textAlign: 'right', opacity: drop * o, background: 'radial-gradient(closest-side at 62% 50%, rgba(0,0,0,0.6) 0%, rgba(0,0,0,0.38) 55%, rgba(0,0,0,0) 100%)'}}>
        <div style={{fontFamily: th.head, fontSize: 150, color: th.ink, lineHeight: 1.1, textShadow: '0 8px 30px rgba(0,0,0,0.95)', transform: `translateY(${(1 - drop) * 20}px)`, whiteSpace: 'nowrap'}}>{f.text}</div>
        <div style={{height: 5, width: 380 * line, background: th.red, marginLeft: 'auto', margin: '6px 0 10px auto'}} />
        {f.sub && <div style={{fontFamily: th.body, fontSize: 44, color: th.soft, opacity: sub, textShadow: '0 4px 14px rgba(0,0,0,0.95)', whiteSpace: 'nowrap'}}>{f.sub}</div>}
      </div>
    );
  }
  if (skin === 'expedition')
    return (
      <div style={{position: 'absolute', right: 120, top: 110, opacity: drop * o, transform: `translateY(${(1 - drop) * -40}px) rotate(${3 + Math.sin(frame / 20) * 0.4}deg)`, filter: 'drop-shadow(0 16px 22px rgba(0,0,0,0.55))'}}>
        <div style={{background: '#f6e27a', padding: '26px 44px 30px', minWidth: 380, textAlign: 'center', boxShadow: 'inset 0 -14px 20px rgba(160,130,20,0.18)'}}>
          <div style={{fontFamily: th.head, fontWeight: 700, fontSize: 104, color: th.ink, lineHeight: 1.15, whiteSpace: 'nowrap'}}>{f.text}</div>
          {f.sub && <div style={{fontFamily: th.body, fontWeight: 700, fontSize: 42, color: th.soft, opacity: sub, whiteSpace: 'nowrap'}}>{f.sub}</div>}
        </div>
        <Tape x={140} y={-22} w={150} rot={-4} />
      </div>
    );
  // archive: a headline clipping
  return (
    <div style={{position: 'absolute', right: 110, top: 120, opacity: drop * o, transform: `translateY(${(1 - drop) * -40}px) rotate(2.2deg)`, filter: 'drop-shadow(0 16px 26px rgba(0,0,0,0.6))'}}>
      <div style={{position: 'relative', overflow: 'hidden', clipPath: torn('fc', 26, 4)}}>
        <SkinPaper skin="archive" seed={31} />
        <div style={{position: 'relative', padding: '18px 44px 34px', textAlign: 'center', minWidth: 440}}>
          <div style={{fontFamily: th.body, fontSize: 26, color: th.red, borderBottom: `2px solid ${th.ink}`, paddingBottom: 4, marginBottom: 6}}>ताज़ा खुलासा</div>
          <div style={{fontFamily: th.head, fontSize: 108, color: th.ink, lineHeight: 1.2, whiteSpace: 'nowrap'}}>{f.text}</div>
          {f.sub && (
            <div style={{fontFamily: th.body, fontSize: 40, color: th.ink, opacity: sub, whiteSpace: 'nowrap', background: `linear-gradient(${th.mark}, ${th.mark}) no-repeat 0 80% / ${sub * 100}% 55%`}}>{f.sub}</div>
          )}
        </div>
      </div>
      <Tape x={-30} y={-16} w={130} rot={-24} />
    </div>
  );
};

// ---------------------------------------------------------------- chapter card (only when "chapter_cards": true)
export const SkinChapterCard: React.FC<{skin: SkinName; c: Chapter & {chars?: string[]; t?: number[]}; accent: string}> = ({skin, c, accent}) => {
  const th = THEMES[skin];
  const frame = useCurrentFrame();
  const len = c.frames;
  const o = interpolate(frame, [0, 8, len - 10, len], [0, 1, 1, 0], clamp);
  const p = interpolate(frame, [2, 18], [0, 1], {...clamp, easing: out3});
  const title: Typed = c.chars && c.t ? {chars: c.chars, t: c.t} : {chars: [...c.title], t: [...c.title].map((_, i) => 18 + i)};
  return (
    <AbsoluteFill style={{opacity: o}}>
      <AbsoluteFill style={{background: skin === 'noir' ? 'rgba(0,0,0,0.88)' : 'rgba(20,14,6,0.6)'}} />
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center'}}>
        <div style={{position: 'relative', width: 1400, padding: '50px 60px', transform: `scale(${0.94 + 0.06 * p}) rotate(${skin === 'noir' ? 0 : -1}deg)`, textAlign: 'center'}}>
          {skin !== 'noir' && (
            <div style={{position: 'absolute', inset: 0, overflow: 'hidden', clipPath: skin === 'archive' ? torn('cc', 30, 3) : undefined, boxShadow: '0 30px 60px rgba(0,0,0,0.6)'}}>
              <SkinPaper skin={skin} seed={21} />
            </div>
          )}
          <div style={{position: 'relative', fontFamily: skin === 'archive' ? hi.serif : th.body, fontSize: 52, color: th.red}}>अध्याय {devDigits(c.number)}</div>
          <div style={{position: 'relative', height: 3, width: `${p * 40}%`, background: skin === 'noir' ? th.red : th.ink, margin: '10px auto 16px'}} />
          <div style={{position: 'relative', fontFamily: skin === 'archive' ? hi.serif : th.body, fontWeight: skin === 'expedition' ? 700 : 400, fontSize: 92, color: th.ink, lineHeight: 1.3, whiteSpace: 'nowrap'}}>
            <TypeText d={title} now={frame} accent={accent} mark={null} caretColor={th.soft} />
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
