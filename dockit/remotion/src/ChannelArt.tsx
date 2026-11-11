import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {loadFont as loadElite} from '@remotion/google-fonts/SpecialElite';
import {TYPO} from './fonts';

// Channel banner (2560x1440): Flow collage art + the name, set in the vox intro's type.
// Everything that must be read sits in YouTube's safe area (the centre 1546x423, visible on every device).
const {fontFamily: ELITE} = loadElite('normal', {weights: ['400'], subsets: ['latin']});

export type ChannelArtProps = {art: string; name: string; latin: string; tagline: string; accent: string; accent2: string};

export const ChannelBanner: React.FC<ChannelArtProps> = ({art, name, latin, tagline, accent, accent2}) => (
  <AbsoluteFill style={{background: '#efe6d3'}}>
    <Img src={staticFile(art)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center'}}>
      <div style={{textAlign: 'center', marginTop: -10}}>
        <div style={{position: 'relative', display: 'inline-block', transform: 'rotate(-1.5deg)'}}>
          <div style={{position: 'absolute', left: -50, right: -50, top: '48%', height: '40%', background: accent, opacity: 0.9, mixBlendMode: 'multiply', transform: 'skewX(-10deg)', borderRadius: '18px 50px 22px 36px'}} />
          <div style={{position: 'relative', fontFamily: TYPO.hi.serif, fontSize: 210, lineHeight: 1.1, color: '#171512'}}>{name}</div>
        </div>
        <div style={{fontFamily: ELITE, fontSize: 58, letterSpacing: 24, paddingLeft: 24, color: '#171512', marginTop: 4}}>{latin}</div>
        <div style={{position: 'relative', display: 'inline-block', fontFamily: TYPO.hi.sans, fontWeight: 700, fontSize: 52, color: '#171512', marginTop: 6}}>
          {tagline}
          <svg width="100%" height={26} viewBox="0 0 600 26" preserveAspectRatio="none" style={{position: 'absolute', left: 0, bottom: -16}}>
            <path d="M5 16 Q150 4 300 14 T595 10" fill="none" stroke={accent2} strokeWidth={7} strokeLinecap="round" />
          </svg>
        </div>
      </div>
    </AbsoluteFill>
  </AbsoluteFill>
);

// Shorts channel banner (2560x1440): dark Flow art + the yellow "?" badge, name, SHORTS tag and tagline.
// All text sits in the centre 1546x423 (x 507-2053, y 508-931) that every device shows. `guides` draws the safe areas.
export type ShortsBannerProps = {
  art: string; name: string; tag: string; tagline: string; topics: string[];
  accent: string; accent2: string; guides?: boolean;
};

export const ShortsBanner: React.FC<ShortsBannerProps> = ({art, name, tag, tagline, topics, accent, accent2, guides}) => (
  <AbsoluteFill style={{background: '#07090f'}}>
    {art ? <Img src={staticFile(art)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /> : null}
    {/* legibility: soft dark pool behind the text, gentle top/bottom fade */}
    <AbsoluteFill style={{background: 'radial-gradient(ellipse 900px 330px at 50% 50%, rgba(4,6,12,0.78) 0%, rgba(4,6,12,0.55) 45%, rgba(4,6,12,0) 100%)'}} />
    <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.35) 0%, rgba(0,0,0,0) 30%, rgba(0,0,0,0) 70%, rgba(0,0,0,0.35) 100%)'}} />
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center'}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 56}}>
        {/* the channel's yellow question-mark badge */}
        <div style={{width: 250, height: 250, borderRadius: '50%', background: accent, border: '12px solid #fff',
          boxShadow: `0 0 70px ${accent}88, 0 12px 40px rgba(0,0,0,0.6)`, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0}}>
          <div style={{fontFamily: TYPO.hi.latinBold, fontSize: 190, lineHeight: 1, color: '#111', marginTop: 8}}>?</div>
        </div>
        <div style={{display: 'flex', flexDirection: 'column', alignItems: 'flex-start'}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 30}}>
            <div style={{fontFamily: TYPO.hi.serif, fontSize: 178, lineHeight: 1.12, color: accent,
              textShadow: '0 6px 24px rgba(0,0,0,0.85), 0 0 50px rgba(255,196,0,0.25)'}}>{name}</div>
            <div style={{fontFamily: TYPO.hi.latinBold, fontSize: 76, letterSpacing: 6, color: '#fff', background: accent2,
              padding: '6px 26px 2px', borderRadius: 14, transform: 'rotate(-3deg)', marginTop: 18,
              boxShadow: '0 8px 24px rgba(0,0,0,0.55)'}}>{tag}</div>
          </div>
          <div style={{position: 'relative', fontFamily: TYPO.hi.bold, fontWeight: 800, fontSize: 64, lineHeight: 1.25,
            color: '#fff', marginTop: -6, textShadow: '0 4px 16px rgba(0,0,0,0.9)'}}>
            {tagline}
            <svg width="100%" height={22} viewBox="0 0 600 22" preserveAspectRatio="none" style={{position: 'absolute', left: 0, bottom: -12}}>
              <path d="M4 14 Q150 4 300 12 T596 8" fill="none" stroke={accent} strokeWidth={6} strokeLinecap="round" />
            </svg>
          </div>
          <div style={{fontFamily: TYPO.hi.sans, fontWeight: 600, fontSize: 40, color: 'rgba(255,255,255,0.82)', marginTop: 26,
            textShadow: '0 3px 12px rgba(0,0,0,0.9)'}}>
            {topics.join('   •   ')}
          </div>
        </div>
      </div>
    </AbsoluteFill>
    {guides ? (
      <AbsoluteFill>
        <div style={{position: 'absolute', left: 0, right: 0, top: 508, height: 423, border: '4px dashed #0f0'}} />
        <div style={{position: 'absolute', left: 507, width: 1546, top: 508, height: 423, border: '4px solid #f0f'}} />
      </AbsoluteFill>
    ) : null}
  </AbsoluteFill>
);

// Video watermark (shown bottom-right on every video; YouTube adds a Subscribe button on hover). Transparent PNG.
export const ShortsWatermark: React.FC<{accent: string}> = ({accent}) => (
  <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', background: 'transparent'}}>
    <div style={{width: 272, height: 272, borderRadius: '50%', background: accent, border: '14px solid #fff', boxSizing: 'border-box',
      display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
      <div style={{fontFamily: TYPO.hi.latinBold, fontSize: 200, lineHeight: 1, color: '#111', marginTop: 10}}>?</div>
    </div>
  </AbsoluteFill>
);
