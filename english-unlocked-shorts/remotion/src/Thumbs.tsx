import React from 'react';
import {useCurrentFrame} from 'remotion';
import {Styles} from './fonts';

// thumbs.py writes the props (<project>/_work/remotion/thumbs_props.json): one page of markup per thumbnail,
// frame k = thumbnail k (rendered as stills).
export type ThumbsProps = {css: string; pages: string[]};

export const Thumbs: React.FC<ThumbsProps> = ({css, pages}) => {
  const frame = useCurrentFrame();
  return (
    <div id="stage">
      <Styles css={css} />
      <div id="bg">
        <div className="blob b1" /><div className="blob b2" /><div className="blob b3" />
        <div className="pattern" /><div className="vignette" />
      </div>
      <div className="t" dangerouslySetInnerHTML={{__html: pages[Math.min(frame, pages.length - 1)] ?? ''}} />
    </div>
  );
};
