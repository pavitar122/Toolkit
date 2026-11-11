import React, {useLayoutEffect, useRef, useState} from 'react';
import {AbsoluteFill, Img, continueRender, delayRender, staticFile} from 'remotion';
import {TYPO} from './fonts';

// YouTube thumbnail, 1280x720, rendered as a still.
//   left   : subject on the right, 2-3 huge lines on the left, red arrow pointing at the subject
//   bottom : full image, one giant line across the bottom + tag above it
//   split  : two images side by side ("vs" / before-after), text across the middle
export type ThumbLine = {text: string; color?: 'white' | 'accent' | 'box'};
export type ThumbProps = {
  bg: string;
  bg2?: string;
  layout: 'left' | 'bottom' | 'split';
  lines: ThumbLine[];
  tag?: string; // small label, e.g. "सच या झूठ?"
  brand?: string;
  accent: string;
  accent2: string;
  arrow?: boolean | [number, number, number]; // true, or [x, y, rotation] of the arrow
  circle?: [number, number, number]; // x, y, r in px: a red ring around the subject
  focus?: [number, number]; // image crop focus 0..1
  zoom?: number;
  // clickbait extras
  pan?: [number, number]; // px: slide the image (with zoom > 1) so the subject sits clear of the text
  badge?: string; // a tilted sticker, e.g. "सच्ची घटना"
  badgeAt?: [number, number]; // its centre in px (default top-left / top-right by layout)
  inset?: {at: [number, number, number]; src: [number, number]; zoom?: number}; // magnifier: circle (x, y, r) showing image point src (0..1) zoomed
  censor?: [number, number, number, number]; // x, y, w, h: a blurred "???" box over a hidden detail
  question?: boolean | [number, number, number]; // a giant "?" (x, y, size)
  // optional look overrides (default = the old look)
  grade?: [number, number, number]; // brightness, saturation, contrast of the picture (default 1.05, 1.35, 1.15)
  shade?: number; // 0..1 strength of the dark gradient behind the text (default 1)
  light?: [number, number, number]; // x, y, r px: a warm glow behind the subject so it pops off the background
  vignette?: number; // 0..1 edge darkening (default 1)
};

const hi = TYPO.hi;

const Arrow: React.FC<{x: number; y: number; rot: number; color: string}> = ({x, y, rot, color}) => (
  <svg width="260" height="170" viewBox="0 0 260 170" style={{position: 'absolute', left: x, top: y, transform: `rotate(${rot}deg)`, filter: 'drop-shadow(0 6px 10px rgba(0,0,0,0.7))'}}>
    <path d="M10 95 C 70 60, 130 50, 185 62 L 178 30 L 250 85 L 170 132 L 176 98 C 125 88, 70 95, 18 118 Z" fill={color} stroke="white" strokeWidth="7" strokeLinejoin="round" />
  </svg>
);

const Line: React.FC<{l: ThumbLine; size: number; accent: string; accent2: string; align: 'left' | 'center'}> = ({l, size, accent, accent2, align}) => {
  const box = l.color === 'box';
  return (
    <div style={{textAlign: align, lineHeight: 1.02}}>
      <span
        style={{
          display: 'inline-block',
          fontFamily: hi.bold,
          fontWeight: 800,
          fontSize: size,
          color: box ? 'white' : l.color === 'accent' ? accent : 'white',
          background: box ? accent2 : 'transparent',
          padding: box ? '0 22px 4px' : 0,
          borderRadius: box ? 14 : 0,
          rotate: box ? '-2deg' : '0deg',
          WebkitTextStroke: box ? '0px' : `${Math.round(size / 9)}px black`,
          paintOrder: 'stroke fill',
          textShadow: box ? '0 8px 0 rgba(0,0,0,0.5)' : '0 10px 18px rgba(0,0,0,0.6)',
          boxShadow: box ? '0 10px 0 rgba(0,0,0,0.45)' : 'none',
        }}
      >
        {l.text}
      </span>
    </div>
  );
};

export const Thumbnail: React.FC<ThumbProps> = (p) => {
  const f = p.focus ?? [0.6, 0.5];
  const pan = p.pan ?? [0, 0];
  const g = p.grade ?? [1.05, 1.35, 1.15];
  const sh = p.shade ?? 1;
  const vg = p.vignette ?? 1;
  const img = (src: string, style: React.CSSProperties = {}) => (
    <Img
      src={staticFile(src)}
      style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: `${f[0] * 100}% ${f[1] * 100}%`, transform: `translate(${pan[0]}px, ${pan[1]}px) scale(${p.zoom ?? 1.08})`, filter: `saturate(${g[1]}) contrast(${g[2]}) brightness(${g[0]})`, ...style}}
    />
  );
  // Text as big as it fits: every line is measured at 100px once the fonts are in, then all lines get the size at
  // which the widest one fills the column (and all of them fit the height), like a hand-made YouTube thumbnail.
  const left = p.layout === 'left';
  const colW = left ? 640 : 1200;
  const colH = left ? 600 : 400;
  const cap = left ? 230 : 210;
  const probe = useRef<(HTMLDivElement | null)[]>([]);
  const [size, setSize] = useState<number | null>(null);
  const [handle] = useState(() => delayRender('fit thumbnail text'));
  useLayoutEffect(() => {
    document.fonts.ready.then(() => {
      const w = Math.max(1, ...probe.current.map((r) => (r ? r.getBoundingClientRect().width : 0)));
      const byHeight = (colH - (p.tag ? 70 : 0)) / (p.lines.length * 1.06);
      setSize(Math.floor(Math.min(cap, byHeight, (100 * colW) / w)));
      continueRender(handle);
    });
  }, []);
  return (
    <AbsoluteFill style={{background: 'black', overflow: 'hidden'}}>
      <div style={{position: 'absolute', left: -5000, top: 0, visibility: 'hidden'}}>
        {p.lines.map((l, i) => (
          <div key={i} ref={(r) => (probe.current[i] = r)} style={{display: 'inline-block'}}>
            <Line l={l} size={100} accent={p.accent} accent2={p.accent2} align="left" />
          </div>
        ))}
      </div>
      {p.layout === 'split' && p.bg2 ? (
        <AbsoluteFill style={{flexDirection: 'row'}}>
          <div style={{width: '50%', height: '100%', overflow: 'hidden'}}>{img(p.bg)}</div>
          <div style={{width: '50%', height: '100%', overflow: 'hidden'}}>{img(p.bg2)}</div>
          <div style={{position: 'absolute', left: 'calc(50% - 6px)', top: 0, width: 12, height: '100%', background: p.accent, boxShadow: '0 0 20px black'}} />
        </AbsoluteFill>
      ) : (
        <AbsoluteFill>{img(p.bg)}</AbsoluteFill>
      )}

      {/* readability: darken where the text sits, keep the subject bright */}
      {p.light && <AbsoluteFill style={{background: `radial-gradient(circle at ${p.light[0]}px ${p.light[1]}px, rgba(255,190,90,0.55) 0px, rgba(255,150,60,0.18) ${p.light[2] * 0.6}px, rgba(0,0,0,0) ${p.light[2]}px)`, mixBlendMode: 'screen'}} />}
      {p.layout === 'left' && <AbsoluteFill style={{background: `linear-gradient(90deg, rgba(0,0,0,${0.85 * sh}) 0%, rgba(0,0,0,${0.55 * sh}) 38%, rgba(0,0,0,0) 62%)`}} />}
      {p.layout !== 'left' && <AbsoluteFill style={{background: `linear-gradient(0deg, rgba(0,0,0,${0.85 * sh}) 0%, rgba(0,0,0,${0.25 * sh}) 45%, rgba(0,0,0,0) 65%)`}} />}
      <AbsoluteFill style={{boxShadow: `inset 0 0 160px rgba(0,0,0,${0.75 * vg})`}} />

      {p.question && (() => {
        const [qx, qy, qs] = Array.isArray(p.question) ? p.question : p.layout === 'left' ? [1010, 40, 520] : [960, 0, 460];
        return (
          <div style={{position: 'absolute', left: qx, top: qy, fontFamily: 'Arial Black, Arial', fontWeight: 900, fontSize: qs, lineHeight: 1, color: p.accent, WebkitTextStroke: `${Math.round(qs / 26)}px black`, paintOrder: 'stroke fill', rotate: '12deg', textShadow: '0 18px 30px rgba(0,0,0,0.7)', opacity: 0.95}}>?</div>
        );
      })()}

      {p.censor && (
        <div style={{position: 'absolute', left: p.censor[0], top: p.censor[1], width: p.censor[2], height: p.censor[3], overflow: 'hidden', border: `8px solid ${p.accent2}`, borderRadius: 16, boxShadow: '0 0 0 4px white, 0 12px 30px rgba(0,0,0,0.7)'}}>
          {/* a blurred copy of the same picture, lined up with it (backdrop-filter does not render in stills) */}
          <div style={{position: 'absolute', left: -p.censor[0] - 8, top: -p.censor[1] - 8, width: 1280, height: 720}}>{img(p.bg, {filter: 'blur(20px) brightness(0.75) saturate(1.2)'})}</div>
          <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Arial Black, Arial', fontWeight: 900, fontSize: Math.min(p.censor[2], p.censor[3]) * 0.55, color: 'white', WebkitTextStroke: '6px black', paintOrder: 'stroke fill'}}>???</div>
        </div>
      )}

      {p.inset && (() => {
        const [ix, iy, r] = p.inset.at;
        const z = p.inset.zoom ?? 2.6;
        const W = 1280 * z;
        const H = 720 * z;
        return (
          <div style={{position: 'absolute', left: ix - r, top: iy - r, width: r * 2, height: r * 2, borderRadius: 18, rotate: '3deg', overflow: 'hidden', border: '10px solid white', boxShadow: '0 16px 40px rgba(0,0,0,0.8)'}}>
            <Img src={staticFile(p.bg)} style={{position: 'absolute', width: W, height: H, left: r - p.inset.src[0] * W, top: r - p.inset.src[1] * H, objectFit: 'cover', filter: 'saturate(1.4) contrast(1.2) brightness(1.1)'}} />
          </div>
        );
      })()}

      {p.circle && (
        <div
          style={{
            position: 'absolute',
            left: p.circle[0] - p.circle[2],
            top: p.circle[1] - p.circle[2],
            width: p.circle[2] * 2,
            height: p.circle[2] * 2,
            borderRadius: '50%',
            border: `12px solid ${p.accent2}`,
            boxShadow: '0 0 0 5px white, 0 0 30px rgba(0,0,0,0.8)',
          }}
        />
      )}

      {p.layout === 'left' && (
        <div style={{position: 'absolute', left: 40, top: 0, bottom: 0, width: colW + 40, display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: 0}}>
          {p.tag && (
            <div style={{alignSelf: 'flex-start', background: p.accent, color: 'black', fontFamily: hi.bold, fontWeight: 800, fontSize: 50, padding: '0 20px', borderRadius: 10, marginBottom: 8}}>{p.tag}</div>
          )}
          {p.lines.map((l, i) => (
            <Line key={i} l={l} size={size ?? 100} accent={p.accent} accent2={p.accent2} align="left" />
          ))}
        </div>
      )}
      {p.layout !== 'left' && (
        <div style={{position: 'absolute', left: 30, right: 30, bottom: 34, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 2}}>
          {p.tag && (
            <div style={{background: p.accent, color: 'black', fontFamily: hi.bold, fontWeight: 800, fontSize: 46, padding: '0 20px', borderRadius: 10, marginBottom: 8, rotate: '-2deg'}}>{p.tag}</div>
          )}
          {p.lines.map((l, i) => (
            <Line key={i} l={l} size={size ?? 100} accent={p.accent} accent2={p.accent2} align="center" />
          ))}
        </div>
      )}

      {Array.isArray(p.arrow) && <Arrow x={p.arrow[0]} y={p.arrow[1]} rot={p.arrow[2]} color={p.accent2} />}
      {p.arrow === true && p.layout === 'left' && <Arrow x={690} y={300} rot={-8} color={p.accent2} />}
      {p.arrow === true && p.layout !== 'left' && <Arrow x={880} y={110} rot={150} color={p.accent2} />}

      {p.badge && (() => {
        const [bx, by] = p.badgeAt ?? (p.layout === 'left' ? [1120, 600] : [150, 110]);
        const pts = Array.from({length: 28}, (_, i) => {
          const a = (i / 28) * Math.PI * 2;
          const rr = i % 2 ? 0.82 : 1;
          return `${50 + Math.cos(a) * 50 * rr},${50 + Math.sin(a) * 50 * rr}`;
        }).join(' ');
        return (
          <div style={{position: 'absolute', left: bx - 120, top: by - 120, width: 240, height: 240, rotate: '-12deg', filter: 'drop-shadow(0 10px 16px rgba(0,0,0,0.7))'}}>
            <svg viewBox="0 0 100 100" width={240} height={240} style={{position: 'absolute'}}>
              <polygon points={pts} fill={p.accent2} stroke="white" strokeWidth={3} />
            </svg>
            <div style={{position: 'absolute', inset: 30, display: 'flex', alignItems: 'center', justifyContent: 'center', textAlign: 'center', fontFamily: hi.bold, fontWeight: 800, fontSize: p.badge.length > 7 ? 40 : 52, lineHeight: 1.05, color: 'white'}}>{p.badge}</div>
          </div>
        );
      })()}

      {p.brand && (
        <div style={{position: 'absolute', top: 22, right: 26, display: 'flex', alignItems: 'center', gap: 8, background: 'rgba(0,0,0,0.6)', padding: '2px 14px 4px 6px', borderRadius: 30}}>
          <span style={{display: 'inline-flex', width: 40, height: 40, borderRadius: 20, background: p.accent, color: 'black', justifyContent: 'center', alignItems: 'center', fontFamily: 'Arial', fontWeight: 900, fontSize: 28}}>?</span>
          <span style={{fontFamily: hi.serif, fontSize: 36, color: 'white'}}>{p.brand}</span>
        </div>
      )}
    </AbsoluteFill>
  );
};
