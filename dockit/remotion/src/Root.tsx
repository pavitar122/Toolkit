import React from 'react';
import {Audio, Composition, Sequence, staticFile} from 'remotion';
import {Documentary, DocProps} from './Documentary';
import {Brand, ChannelIntro} from './Intro';
import {Thumbnail, ThumbProps} from './Thumbnail';
import {ChannelBanner, ChannelArtProps, ShortsBanner, ShortsBannerProps, ShortsWatermark} from './ChannelArt';

// dockit.py writes the real props (public/proj/.../props.json) and passes them with --props.
const fallback: DocProps = {
  fps: 30,
  width: 1920,
  height: 1080,
  durationInFrames: 150,
  lang: 'en',
  style: 'viral',
  title: 'DOCUMENTARY',
  subtitle: '',
  accent: '#ffb347',
  accent2: '#e8202a',
  voice: null,
  music: null,
  musicVolume: 0.3,
  speech: [],
  sfx: [],
  titleCard: {start: 0, frames: 150},
  sting: null,
  brand: null,
  scenes: [],
  chapters: [],
  facts: [],
  subscribe: [],
  comment: null,
  outro: {start: 150, frames: 0, text: ''},
  progress: false,
  skin: 'manuscript',
};

type IntroProps = {brand: Brand; sfx: {src: string; at: number; vol: number}[]; frames?: number};
const IntroWithSound: React.FC<IntroProps> = ({brand, sfx}) => (
  <>
    <ChannelIntro brand={brand} />
    {sfx.map((s, i) => (
      <Sequence key={i} from={s.at}>
        <Audio src={staticFile(s.src)} volume={s.vol} />
      </Sequence>
    ))}
  </>
);

export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="Documentary"
      component={Documentary}
      defaultProps={fallback}
      fps={30}
      width={1920}
      height={1080}
      durationInFrames={150}
      calculateMetadata={({props}) => ({durationInFrames: props.durationInFrames, fps: props.fps, width: props.width, height: props.height})}
    />
    <Composition
      id="ChannelIntro"
      component={IntroWithSound}
      defaultProps={{
        brand: {name: 'जिज्ञासा', latin: 'JIGYASA', tagline: 'दुनिया के चौंकाने वाले सच', accent: '#ffc400', accent2: '#e8202a'} as Brand,
        sfx: [],
      }}
      fps={30}
      width={1920}
      height={1080}
      durationInFrames={150}
      calculateMetadata={({props}) => ({durationInFrames: props.frames ?? 150})}
    />
    <Composition
      id="ChannelBanner"
      component={ChannelBanner}
      defaultProps={{art: '', name: 'जिज्ञासा', latin: 'JIGYASA', tagline: 'दुनिया के चौंकाने वाले सच', accent: '#ffc400', accent2: '#e8202a'} as ChannelArtProps}
      fps={30}
      width={2560}
      height={1440}
      durationInFrames={1}
    />
    <Composition
      id="ShortsBanner"
      component={ShortsBanner}
      defaultProps={{art: '', name: 'जिज्ञासा', tag: 'SHORTS', tagline: '60 सेकंड में दुनिया के रहस्य', topics: ['रहस्य', 'इतिहास', 'विज्ञान', 'रोचक तथ्य'], accent: '#ffc400', accent2: '#e8202a'} as ShortsBannerProps}
      fps={30}
      width={2560}
      height={1440}
      durationInFrames={1}
    />
    <Composition id="ShortsWatermark" component={ShortsWatermark} defaultProps={{accent: '#ffc400'}} fps={30} width={300} height={300} durationInFrames={1} />
    <Composition
      id="Thumbnail"
      component={Thumbnail}
      defaultProps={{bg: '', layout: 'left', lines: [{text: 'जिज्ञासा'}], accent: '#ffc400', accent2: '#e8202a'} as ThumbProps}
      fps={30}
      width={1280}
      height={720}
      durationInFrames={1}
    />
  </>
);
