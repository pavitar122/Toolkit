import React from 'react';
import {AbsoluteFill, Easing, interpolate, random, useCurrentFrame, useVideoConfig} from 'remotion';
import {MS_FONTS} from './fonts';
import type {Chapter, Timed} from './Cards';

// ================================================================ Itihaas manuscript skin
// Parchment pages, typewritten ink text with key sounds (dockit.py makes the sounds from the same letter times),
// gold marker highlights on the spoken word, scroll chapter cards, ink-written titles and facts.

export type Typed = {chars: string[]; t: number[]; hl?: {a: number; b: number; at: number}[]};

export const INK = '#2e1a0c';
export const INK_SOFT = '#5a3a1e';
export const RED = '#8b2e16';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const out3 = Easing.out(Easing.cubic);
const DEV = ['०', '१', '२', '३', '४', '५', '६', '७', '८', '९'];
export const devDigits = (s: string) => String(parseInt(s, 10) || s).replace(/\d/g, (d) => DEV[+d]);

// ---------------------------------------------------------------- parchment
export const Parchment: React.FC<{dark?: boolean; seed?: number}> = ({dark, seed = 3}) => (
  <AbsoluteFill
    style={{
      background: dark
        ? 'radial-gradient(ellipse at 50% 45%, #5b3a1c 0%, #3a2410 60%, #1c1006 100%)'
        : 'radial-gradient(ellipse at 48% 42%, #f4e6c2 0%, #e8d3a2 45%, #d2b277 78%, #a9824a 100%)',
    }}
  >
    <AbsoluteFill style={{mixBlendMode: 'multiply', opacity: dark ? 0.5 : 0.55}}>
      <svg width="100%" height="100%">
        <filter id={`pfib${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.012 0.09" numOctaves="3" seed={seed} />
          <feColorMatrix values="0 0 0 0 0.55  0 0 0 0 0.4  0 0 0 0 0.22  0 0 0 0.55 0" />
        </filter>
        <filter id={`pspk${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.65" numOctaves="2" seed={seed + 7} />
          <feColorMatrix values="0 0 0 0 0.35  0 0 0 0 0.24  0 0 0 0 0.12  0 0 0 0.9 -0.32" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#pfib${seed})`} />
        <rect width="100%" height="100%" filter={`url(#pspk${seed})`} />
      </svg>
    </AbsoluteFill>
    {/* stains and burnt edges */}
    <AbsoluteFill
      style={{
        background:
          'radial-gradient(circle at 18% 78%, rgba(120,70,20,0.18) 0%, rgba(0,0,0,0) 16%), radial-gradient(circle at 84% 20%, rgba(120,70,20,0.14) 0%, rgba(0,0,0,0) 13%), radial-gradient(ellipse at center, rgba(0,0,0,0) 58%, rgba(70,35,8,0.55) 92%, rgba(30,12,2,0.85) 100%)',
      }}
    />
  </AbsoluteFill>
);

// ---------------------------------------------------------------- ornament: a small lotus / diamond divider
export const Divider: React.FC<{w: number; p: number; color: string}> = ({w, p, color}) => {
  const half = (w / 2 - 34) * p;
  return (
    <svg width={w} height={34} style={{overflow: 'visible'}}>
      <line x1={w / 2 - 34} y1={17} x2={w / 2 - 34 - half} y2={17} stroke={color} strokeWidth={3} strokeLinecap="round" />
      <line x1={w / 2 + 34} y1={17} x2={w / 2 + 34 + half} y2={17} stroke={color} strokeWidth={3} strokeLinecap="round" />
      <g transform={`translate(${w / 2},17) scale(${p})`}>
        <path d="M0,-15 C6,-6 6,6 0,15 C-6,6 -6,-6 0,-15Z" fill={color} />
        <path d="M-24,0 C-14,-8 -6,-6 0,0 C-6,6 -14,8 -24,0Z" fill={color} opacity={0.75} />
        <path d="M24,0 C14,-8 6,-6 0,0 C6,6 14,8 24,0Z" fill={color} opacity={0.75} />
        <circle r={3.5} fill="#f4e6c2" />
      </g>
    </svg>
  );
};

// ---------------------------------------------------------------- typewriter text with highlights
// `now` is on the same clock as `d.t` (absolute frames for scenes, card-relative for cards).
export const TypeText: React.FC<{
  d: Typed;
  now: number;
  accent: string;
  caret?: boolean;
  hlInk?: string;
  mark?: string | null; // marker colour behind a highlight (null: no marker, the word turns `hlInk`)
  under?: string; // underline colour
  caretColor?: string;
}> = ({d, now, accent, caret = true, hlInk, mark, under = RED, caretColor = INK_SOFT}) => {
  const n = d.t.filter((x) => x <= now).length;
  const segs: {a: number; b: number; hl?: {at: number}}[] = [];
  let k = 0;
  for (const h of [...(d.hl ?? [])].sort((x, y) => x.a - y.a)) {
    if (h.a > k) segs.push({a: k, b: h.a});
    segs.push({a: h.a, b: h.b, hl: h});
    k = h.b;
  }
  if (k < d.chars.length) segs.push({a: k, b: d.chars.length});
  const typing = n < d.chars.length || now - (d.t[d.t.length - 1] ?? 0) < 24;
  const blink = Math.floor(now / 8) % 2 === 0;
  const Caret = () =>
    caret && typing && (n < d.chars.length || blink) ? (
      <span style={{borderLeft: `0.07em solid ${caretColor}`, marginRight: '-0.07em', opacity: 0.85}}>{'⁠'}</span>
    ) : null;
  return (
    <>
      {segs.map((s, i) => {
        const vis = d.chars.slice(s.a, Math.min(s.b, n)).join('');
        const hid = d.chars.slice(Math.max(s.a, Math.min(s.b, n)), s.b).join('');
        const here = n >= s.a && n < s.b;
        let style: React.CSSProperties = {};
        if (s.hl) {
          const p = interpolate(now, [s.hl.at, s.hl.at + 9], [0, 100], {...clamp, easing: out3});
          const u = interpolate(now, [s.hl.at + 6, s.hl.at + 16], [0, 100], {...clamp, easing: out3});
          const m = mark === undefined ? `${accent}d9` : mark;
          style = {
            backgroundImage: m ? `linear-gradient(${m}, ${m}), linear-gradient(${under}, ${under})` : `linear-gradient(${under}, ${under})`,
            backgroundSize: m ? `${p}% 58%, ${u}% 0.07em` : `${u}% 0.08em`,
            backgroundPosition: m ? '0 78%, 0 100%' : '0 100%',
            backgroundRepeat: 'no-repeat',
            padding: '0 0.08em',
            margin: '0 -0.08em',
            borderRadius: 6,
            whiteSpace: 'nowrap',
            color: p > 50 ? hlInk ?? INK : undefined,
          };
        }
        return (
          <span key={i} style={style}>
            {vis}
            {here && <Caret />}
            <span style={{opacity: 0}}>{hid}</span>
          </span>
        );
      })}
      {n >= d.chars.length && <Caret />}
    </>
  );
};

// the title-page subheading stays on ONE line (a wrap that comes and goes with the blinking caret flickers):
// a long subheading gets a smaller size instead of a second line
export const subSize = (s: string, base: number) => Math.min(base, Math.floor(3000 / Math.max(1, [...(s || '')].length)));

// ---------------------------------------------------------------- plate: the image as a framed plate on a page
export const Plate: React.FC<{children: React.ReactNode; accent: string}> = ({children, accent}) => (
  <div
    style={{
      position: 'absolute',
      left: 96,
      top: 160,
      width: 1060,
      height: 700,
      transform: 'rotate(-1.1deg)',
      padding: 14,
      background: '#24140a',
      boxShadow: '0 30px 60px rgba(40,20,5,0.55), 0 0 0 2px rgba(0,0,0,0.3)',
    }}
  >
    <div style={{position: 'relative', width: '100%', height: '100%', overflow: 'hidden', outline: `3px solid ${accent}`, outlineOffset: -10}}>
      {children}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 60%, rgba(30,12,2,0.5) 100%)', mixBlendMode: 'multiply'}} />
    </div>
    {/* photo corners */}
    {[
      {left: -8, top: -8, r: 0},
      {right: -8, top: -8, r: 90},
      {right: -8, bottom: -8, r: 180},
      {left: -8, bottom: -8, r: 270},
    ].map((c, i) => (
      <svg key={i} width={54} height={54} style={{position: 'absolute', ...c, transform: `rotate(${c.r}deg)`}}>
        <path d="M0,0 L54,0 L0,54 Z" fill="#c9a35a" stroke="#6b4a1e" strokeWidth={2} />
      </svg>
    ))}
  </div>
);

// ---------------------------------------------------------------- the text page beside a plate
export const PageText: React.FC<{d: Typed; now: number; accent: string; o: number}> = ({d, now, accent, o}) => {
  const start = d.t[0] ?? 0;
  const p = interpolate(now, [start - 10, start + 6], [0, 1], {...clamp, easing: out3});
  return (
    <div style={{position: 'absolute', left: 1225, top: 0, width: 640, height: 1080, display: 'flex', flexDirection: 'column', justifyContent: 'center', opacity: o}}>
      <div style={{fontFamily: MS_FONTS.callig, fontSize: 40, color: RED, opacity: p, marginBottom: 6}}>॥ अभिलेख ॥</div>
      <div style={{opacity: p}}>
        <Divider w={420} p={p} color={accent} />
      </div>
      <div style={{fontFamily: MS_FONTS.ink, fontSize: 70, lineHeight: 1.45, color: INK, marginTop: 22, textShadow: '0 1px 0 rgba(255,240,200,0.4)'}}>
        <TypeText d={d} now={now} accent={accent} />
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- ribbon: page text over a full-screen image
export const Ribbon: React.FC<{d: Typed; now: number; accent: string; o: number}> = ({d, now, accent, o}) => {
  const start = d.t[0] ?? 0;
  const p = interpolate(now, [start - 12, start + 2], [0, 1], {...clamp, easing: out3});
  const jag = Array.from({length: 26}, (_, i) => `${(i / 25) * 100}% ${random(`rt${i}`) * 9}%`).join(',');
  const jagB = Array.from({length: 26}, (_, i) => `${100 - (i / 25) * 100}% ${100 - random(`rb${i}`) * 9}%`).join(',');
  return (
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 92, display: 'flex', justifyContent: 'center', opacity: o}}>
      <div style={{position: 'relative', transform: `scaleX(${p})`, filter: 'drop-shadow(0 14px 22px rgba(0,0,0,0.6))'}}>
        <div style={{position: 'absolute', inset: 0, clipPath: `polygon(${jag},${jagB})`, overflow: 'hidden'}}>
          <Parchment seed={11} />
        </div>
        <div style={{position: 'relative', padding: '26px 70px 30px', fontFamily: MS_FONTS.ink, fontSize: 64, color: INK, whiteSpace: 'nowrap', opacity: p}}>
          <TypeText d={d} now={now} accent={accent} />
        </div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- note: a typed place / date tag
export const Note: React.FC<{d: Typed; now: number; o: number}> = ({d, now, o}) => {
  const start = d.t[0] ?? 0;
  const p = interpolate(now, [start - 10, start], [0, 1], {...clamp, easing: out3});
  return (
    <div style={{position: 'absolute', left: 84, top: 92, transform: `rotate(-1.6deg) translateX(${(1 - p) * -60}px)`, opacity: p * o, filter: 'drop-shadow(0 8px 14px rgba(0,0,0,0.55))'}}>
      <div style={{position: 'relative', overflow: 'hidden'}}>
        <Parchment seed={5} />
        <div style={{position: 'relative', display: 'flex', alignItems: 'center', gap: 16, padding: '12px 30px 12px 22px', fontFamily: MS_FONTS.ink, fontSize: 40, color: INK, whiteSpace: 'nowrap'}}>
          <span style={{width: 14, height: 14, borderRadius: 7, background: RED, boxShadow: '0 0 0 3px rgba(139,46,22,0.25)'}} />
          <span>
            <TypeText d={d} now={now} accent="#e0a83a" />
          </span>
        </div>
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- look over everything: warm grade, frame, grain
export const MGrade: React.FC<{accent: string}> = ({accent}) => {
  const frame = useCurrentFrame();
  const corner = (style: React.CSSProperties, r: number) => (
    <svg width={90} height={90} style={{position: 'absolute', ...style, transform: `rotate(${r}deg)`}}>
      <path d="M8,82 L8,30 Q8,8 30,8 L82,8" fill="none" stroke={accent} strokeWidth={3} />
      <path d="M18,82 L18,36 Q18,18 36,18 L82,18" fill="none" stroke={accent} strokeWidth={1.5} opacity={0.8} />
      <path d="M8,8 m14,14 l7,-7 l7,7 l-7,7 z" fill={accent} />
    </svg>
  );
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <AbsoluteFill style={{background: '#8a5a22', mixBlendMode: 'soft-light', opacity: 0.45}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(40,18,4,0.6) 100%)'}} />
      <AbsoluteFill style={{opacity: 0.08, mixBlendMode: 'overlay'}}>
        <svg width="100%" height="100%">
          <filter id="mgrain">
            <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={Math.floor(random(`mg${frame}`) * 1000)} />
          </filter>
          <rect width="100%" height="100%" filter="url(#mgrain)" />
        </svg>
      </AbsoluteFill>
      <div style={{position: 'absolute', inset: 26, border: `2px solid ${accent}`, opacity: 0.55}} />
      <div style={{position: 'absolute', inset: 36, border: `1px solid ${accent}`, opacity: 0.35}} />
      <div style={{position: 'absolute', inset: 0, opacity: 0.85}}>
        {corner({left: 18, top: 18}, 0)}
        {corner({right: 18, top: 18}, 90)}
        {corner({right: 18, bottom: 18}, 180)}
        {corner({left: 18, bottom: 18}, 270)}
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- ink write-on mask (left to right, soft edge)
const inkMask = (p: number): React.CSSProperties => {
  const e = p * 118 - 9;
  const m = `linear-gradient(to right, black ${e}%, transparent ${e + 9}%)`;
  return {WebkitMaskImage: m, maskImage: m};
};

// ---------------------------------------------------------------- episode title: a title page
export const MTitle: React.FC<{title: string; subtitle: string; brand: string; accent: string; len: number; sub: Typed | null}> = ({title, subtitle, brand, accent, len, sub}) => {
  const frame = useCurrentFrame();
  const o = interpolate(frame, [0, 8, len - 10, len], [0, 1, 1, 0], clamp);
  const p = interpolate(frame, [6, 36], [0, 1], clamp);
  const d = interpolate(frame, [14, 40], [0, 1], {...clamp, easing: out3});
  const zoom = interpolate(frame, [0, len], [1.0, 1.04]);
  return (
    <AbsoluteFill style={{opacity: o}}>
      <Parchment seed={9} />
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', transform: `scale(${zoom})`}}>
        <div style={{fontFamily: MS_FONTS.callig, fontSize: 46, color: RED, opacity: d}}>॥ {brand} प्रस्तुत करता है ॥</div>
        <div style={{fontFamily: MS_FONTS.callig, fontWeight: 700, fontSize: 132, color: INK, lineHeight: 1.35, marginTop: 10, textAlign: 'center', padding: '0 120px', ...inkMask(p)}}>
          {title}
        </div>
        <div style={{margin: '8px 0 18px'}}>
          <Divider w={760} p={d} color={accent} />
        </div>
        <div style={{fontFamily: MS_FONTS.ink, fontSize: subSize(subtitle, 54), color: INK_SOFT, minHeight: 70, whiteSpace: 'nowrap'}}>
          {sub ? <TypeText d={sub} now={frame} accent={accent} /> : subtitle}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- chapter card: a scroll unrolls
export const MChapterCard: React.FC<{c: Chapter & {chars?: string[]; t?: number[]}; accent: string}> = ({c, accent}) => {
  const frame = useCurrentFrame();
  const len = c.frames;
  const W = 1520;
  const open = interpolate(frame, [2, 20], [0, 1], {...clamp, easing: out3});
  const close = interpolate(frame, [len - 12, len], [1, 0], {...clamp, easing: Easing.in(Easing.cubic)});
  const w = 120 + (W - 120) * open * close;
  const dim = interpolate(frame, [0, 8, len - 8, len], [0, 1, 1, 0], clamp);
  const cont = interpolate(frame, [12, 22], [0, 1], clamp) * close;
  const title: Typed = c.chars && c.t ? {chars: c.chars, t: c.t} : {chars: [...c.title], t: [...c.title].map((_, i) => 20 + i)};
  const rod = (x: number) => (
    <div style={{position: 'absolute', left: x - 22, top: -34, width: 44, height: 548, borderRadius: 22, background: 'linear-gradient(to right, #3a200c, #8a5a2a 40%, #5a3414 70%, #2a1608)', boxShadow: '0 10px 30px rgba(0,0,0,0.6)'}}>
      <div style={{position: 'absolute', left: -6, top: -14, width: 56, height: 30, borderRadius: 15, background: accent}} />
      <div style={{position: 'absolute', left: -6, bottom: -14, width: 56, height: 30, borderRadius: 15, background: accent}} />
    </div>
  );
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: 'rgba(18,9,3,0.78)', opacity: dim}} />
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center'}}>
        <div style={{position: 'relative', width: w, height: 480}}>
          <div style={{position: 'absolute', inset: 0, overflow: 'hidden', boxShadow: '0 30px 70px rgba(0,0,0,0.7)'}}>
            <Parchment seed={21} />
          </div>
          <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', opacity: cont, overflow: 'hidden'}}>
            <div style={{fontFamily: MS_FONTS.callig, fontSize: 58, color: RED}}>अध्याय {devDigits(c.number)}</div>
            <div style={{margin: '4px 0 10px'}}>
              <Divider w={560} p={cont} color={accent} />
            </div>
            <div style={{fontFamily: MS_FONTS.ink, fontSize: 96, color: INK, lineHeight: 1.3, textAlign: 'center', padding: '0 110px', whiteSpace: 'nowrap'}}>
              <TypeText d={title} now={frame} accent={accent} />
            </div>
          </AbsoluteFill>
          {rod(0)}
          {rod(w)}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- fact: an ink-written slip
export const MFact: React.FC<{f: Timed; accent: string}> = ({f, accent}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const len = f.end - f.start;
  const drop = interpolate(frame, [0, 10], [0, 1], {...clamp, easing: out3});
  const ink = interpolate(frame, [6, 22], [0, 1], clamp);
  const sub = interpolate(frame, [18, 28], [0, 1], clamp);
  const o = interpolate(frame, [len - 10, len], [1, 0], clamp);
  const wob = Math.sin(frame / fps * 2.2) * 0.4;
  return (
    <div style={{position: 'absolute', right: 110, top: 120, opacity: drop * o, transform: `translateY(${(1 - drop) * -40}px) rotate(${2 + wob}deg)`, filter: 'drop-shadow(0 16px 26px rgba(0,0,0,0.6))'}}>
      <div style={{position: 'relative', overflow: 'hidden', minWidth: 460}}>
        <Parchment seed={31} />
        <div style={{position: 'relative', padding: '24px 46px 28px', textAlign: 'center'}}>
          <div style={{fontFamily: MS_FONTS.callig, fontWeight: 700, fontSize: 104, color: RED, lineHeight: 1.25, whiteSpace: 'nowrap', ...inkMask(ink)}}>{f.text}</div>
          <div style={{display: 'flex', justifyContent: 'center', margin: '2px 0 6px'}}>
            <Divider w={320} p={ink} color={accent} />
          </div>
          {f.sub && <div style={{fontFamily: MS_FONTS.ink, fontSize: 40, color: INK, opacity: sub, whiteSpace: 'nowrap'}}>{f.sub}</div>}
        </div>
      </div>
    </div>
  );
};
