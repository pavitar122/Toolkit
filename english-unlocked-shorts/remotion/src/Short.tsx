import React, {useLayoutEffect, useRef} from 'react';
import {Audio, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {gsap} from 'gsap';
import {Styles} from './fonts';

// build_short.py writes every prop (<project>/_work/remotion/short_props.json): the scene / caption markup, the page
// CSS (theme colours + pattern) and the whole animation as a list of GSAP tweens keyed to the narrator's word times.
// The tweens go into one paused timeline that is seeked to the current frame, so every frame is exact and
// independent of the frames before it.

export type Tween = {
  m: 'to' | 'from' | 'fromTo' | 'set';
  s: string;                       // CSS selector inside the stage
  v: Record<string, unknown>;      // vars (fromTo: the "from" vars)
  v2?: Record<string, unknown>;    // fromTo: the "to" vars
  t: number;                       // position in seconds
};

export type ShortProps = {
  fps: number;
  duration: number;                // seconds
  css: string;
  scenes: {start: number; end: number; html: string}[];
  captions: string;
  hud: {logo: string; channel: string; wotd: string; word: string};
  tweens: Tween[];
  narration: string;               // file in the public folder
  music: string | null;
};

export const Short: React.FC<ShortProps> = (p) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const root = useRef<HTMLDivElement>(null);
  const tl = useRef<gsap.core.Timeline | null>(null);

  useLayoutEffect(() => {
    const ctx = gsap.context(() => {
      const x = gsap.timeline({paused: true});
      for (const w of p.tweens) {
        if (w.m === 'fromTo') x.fromTo(w.s, w.v, w.v2 ?? {}, w.t);
        else x[w.m](w.s, w.v, w.t);
      }
      x.set({}, {}, p.duration);     // the timeline is at least as long as the video
      tl.current = x;
    }, root);
    return () => {
      tl.current = null;
      ctx.revert();
    };
  }, [p.tweens, p.duration]);

  useLayoutEffect(() => {
    tl.current?.seek(t, false);
  }, [t, p.tweens]);

  return (
    <div id="stage" ref={root}>
      <Styles css={p.css} />
      <div id="bg">
        <div className="blob b1" /><div className="blob b2" /><div className="blob b3" />
        <div className="pattern" /><div className="vignette" />
      </div>
      {p.scenes.map((s, i) => (
        <div key={i} id={`s${i}`} className="scene" style={{visibility: t >= s.start && t < s.end ? 'visible' : 'hidden'}}
          dangerouslySetInnerHTML={{__html: s.html}} />
      ))}
      <div id="hud" className="hud">
        <div id="progress" />
        <div id="pill"><div className="logo">{p.hud.logo}</div><div className="name">{p.hud.channel}</div></div>
        <div id="wotd">★ {p.hud.wotd} ★</div>
        <div id="wordtag"><span>{p.hud.word}</span></div>
      </div>
      <div id="captions" dangerouslySetInnerHTML={{__html: p.captions}} />
      <Audio src={staticFile(p.narration)} />
      {p.music ? <Audio src={staticFile(p.music)} /> : null}
    </div>
  );
};
