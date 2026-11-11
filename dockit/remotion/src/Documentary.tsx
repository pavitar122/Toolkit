import React from 'react';
import {AbsoluteFill, Audio, Sequence, interpolate, staticFile} from 'remotion';
import {TYPO, Typography} from './fonts';
import {SceneLayer, SceneProps} from './Scene';
import {BrandBug, Chapter, ProgressBar, Subscribe, Timed} from './Cards';
import {Brand, ChannelIntro} from './Intro';
import {MChapterCard, MFact, MGrade, MTitle, Typed} from './Manuscript';
import {SKIN_NAMES, SkinChapterCard, SkinFact, SkinGrade, SkinName, SkinTitle} from './Skins';
import {DocComment, DocEnd} from './SkinEnd';

type Span = {start: number; frames: number};
export type Sfx = {src: string; at: number; vol: number};

export type DocProps = {
  fps: number;
  width: number;
  height: number;
  durationInFrames: number;
  lang: string;
  style: 'documentary' | 'viral';
  title: string;
  subtitle: string;
  accent: string;
  accent2: string;
  voice: string | null; // starts at frame 0: the silences are part of the track
  music: string | null;
  musicVolume: number;
  speech: [number, number][]; // spans with narration, for ducking the music
  sfx: Sfx[];
  titleCard: Span | null;
  sting: Span | null;
  brand: Brand | null;
  scenes: SceneProps[];
  chapters: Chapter[];
  facts: Timed[];
  subscribe: (Span & {pos?: 'tl' | 'br'})[];
  comment: (Span & {text: string}) | null;
  outro: Span & {text: string};
  progress: boolean;
  skin: 'manuscript' | SkinName;
  titleType?: Typed | null; // manuscript: the subtitle typed on the title page
};

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

export const Documentary: React.FC<DocProps> = (p) => {
  const viral = p.style === 'viral';
  const duck = (f: number) => {
    let v = 0;
    for (const [a, b] of p.speech) v = Math.max(v, interpolate(f, [a - 12, a + 6, b - 6, b + 20], [0, 1, 1, 0], clamp));
    const fadeOut = interpolate(f, [p.durationInFrames - 60, p.durationInFrames], [1, 0], clamp);
    const fadeIn = interpolate(f, [0, 20], [0, 1], clamp);
    // the channel intro (sting) carries its own intro music: the background bed is silent under it
    const s0 = p.sting ? p.sting.start : 0;
    const s1 = p.sting ? p.sting.start + p.sting.frames : 0;
    const intro = p.sting ? interpolate(f, [s0 - 12, s0, s1, s1 + 15], [1, 0, 0, 1], clamp) : 1;
    return p.musicVolume * (1 - 0.68 * v) * fadeOut * fadeIn * intro;
  };
  const ticks = p.chapters.map((c) => c.start);
  const sk = SKIN_NAMES.includes(p.skin as SkinName) ? (p.skin as SkinName) : null;
  return (
    <Typography.Provider value={TYPO[p.lang] ?? TYPO.en}>
      <AbsoluteFill style={{backgroundColor: 'black'}}>
        {p.scenes.map((s, i) => (
          <Sequence key={`s${i}`} from={s.start - s.tdur} durationInFrames={s.end - s.start + s.tdur} layout="none">
            <AbsoluteFill>
              <SceneLayer s={s} index={i} skin={p.skin} accent={p.accent} />
            </AbsoluteFill>
          </Sequence>
        ))}

        {sk ? <SkinGrade skin={sk} accent={p.accent} /> : <MGrade accent={p.accent} />}

        {p.titleCard &&
          (sk ? (
            <Sequence from={p.titleCard.start} durationInFrames={p.titleCard.frames}>
              <SkinTitle skin={sk} title={p.title} subtitle={p.subtitle} brand={p.brand?.name ?? ''} accent={p.accent} len={p.titleCard.frames} sub={p.titleType ?? null} />
            </Sequence>
          ) : (
            <Sequence from={p.titleCard.start} durationInFrames={p.titleCard.frames}>
              <MTitle title={p.title} subtitle={p.subtitle} brand={p.brand?.name ?? ''} accent={p.accent} len={p.titleCard.frames} sub={p.titleType ?? null} />
            </Sequence>
          ))}

        {p.chapters.map((c, i) => (
          <Sequence key={`c${i}`} from={c.start} durationInFrames={c.frames}>
            {sk ? <SkinChapterCard skin={sk} c={c} accent={p.accent} /> : <MChapterCard c={c} accent={p.accent} />}
          </Sequence>
        ))}

        {p.facts.map((f, i) => (
          <Sequence key={`f${i}`} from={f.start} durationInFrames={f.end - f.start}>
            {sk ? <SkinFact skin={sk} f={f} accent={p.accent} /> : <MFact f={f} accent={p.accent} />}
          </Sequence>
        ))}

        {p.subscribe.map((s, i) => (
          <Sequence key={`sub${i}`} from={s.start} durationInFrames={s.frames}>
            <Subscribe len={s.frames} pos={s.pos} />
          </Sequence>
        ))}
        {p.comment && (
          <Sequence from={p.comment.start} durationInFrames={p.comment.frames}>
            <DocComment skin={p.skin} text={p.comment.text} len={p.comment.frames} />
          </Sequence>
        )}

        {p.progress && <ProgressBar total={p.outro.start} ticks={ticks} accent={p.accent} />}
        {p.brand && viral && <BrandBug name={p.brand.name} accent={p.accent} />}

        {p.outro.frames > 0 && (
          <Sequence from={p.outro.start} durationInFrames={p.outro.frames}>
            <DocEnd skin={p.skin} name={p.brand?.name ?? p.title} text={p.outro.text} len={p.outro.frames} />
          </Sequence>
        )}

        {p.sting && p.brand && (
          <Sequence from={p.sting.start} durationInFrames={p.sting.frames}>
            <ChannelIntro brand={p.brand} />
          </Sequence>
        )}

        {p.voice && <Audio src={staticFile(p.voice)} />}
        {p.music && <Audio src={staticFile(p.music)} volume={duck} loop />}
        {p.sfx.map((s, i) => (
          <Sequence key={`fx${i}`} from={Math.max(0, s.at)} durationInFrames={150}>
            <Audio src={staticFile(s.src)} volume={s.vol} />
          </Sequence>
        ))}
      </AbsoluteFill>
    </Typography.Provider>
  );
};
