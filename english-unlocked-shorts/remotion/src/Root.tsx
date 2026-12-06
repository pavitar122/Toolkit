import React from 'react';
import {Composition} from 'remotion';
import {Short, ShortProps} from './Short';
import {Thumbs, ThumbsProps} from './Thumbs';

// The real props come from build_short.py / thumbs.py (render.mjs passes them); these are only placeholders.
const shortFallback: ShortProps = {
  fps: 30, duration: 1, css: '', scenes: [], captions: '', tweens: [], narration: 'narration.wav', music: null,
  hud: {logo: 'E', channel: 'English Unlocked', wotd: 'WORD OF THE DAY', word: ''},
};
const thumbsFallback: ThumbsProps = {css: '', pages: ['']};

export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="Short"
      component={Short}
      defaultProps={shortFallback}
      fps={30}
      width={1080}
      height={1920}
      durationInFrames={30}
      calculateMetadata={({props}) => ({
        fps: props.fps,
        durationInFrames: Math.max(1, Math.round(props.duration * props.fps)),
      })}
    />
    <Composition
      id="Thumbs"
      component={Thumbs}
      defaultProps={thumbsFallback}
      fps={30}
      width={1080}
      height={1920}
      durationInFrames={1}
      calculateMetadata={({props}) => ({durationInFrames: Math.max(1, props.pages.length)})}
    />
  </>
);
