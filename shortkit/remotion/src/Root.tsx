import React from 'react';
import {Composition} from 'remotion';
import {Windows, WindowsProps} from './Transitions';

// shortkit.py writes the real props (<project>/_work/remotion_props.json) and passes them with --props.
const fallback: WindowsProps = {fps: 30, width: 1080, height: 1920, durationInFrames: 30, origin: [540, 960], windows: []};

export const RemotionRoot: React.FC = () => (
  <Composition
    id="Windows"
    component={Windows}
    defaultProps={fallback}
    fps={30}
    width={1080}
    height={1920}
    durationInFrames={30}
    calculateMetadata={({props}) => ({
      fps: props.fps,
      width: props.width,
      height: props.height,
      durationInFrames: Math.max(1, props.durationInFrames),
    })}
  />
);
