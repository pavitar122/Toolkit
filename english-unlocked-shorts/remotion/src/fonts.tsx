import React, {useEffect, useState} from 'react';
import {continueRender, delayRender, staticFile} from 'remotion';
import {loadFont} from '@remotion/google-fonts/Poppins';

// Poppins (English display text) from Google Fonts; Baloo 2 (Hindi + English body) is bundled: build_short.py
// copies assets/fonts into the render's public folder, so Hindi (Devanagari) never renders as boxes.
loadFont('normal', {weights: ['600', '800'], subsets: ['latin']});

const DEVANAGARI = 'U+0900-097F, U+1CD0-1CF9, U+200C-200D, U+20A8, U+20B9, U+25CC, U+A830-A839, U+A8E0-A8FF';
const LATIN = 'U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+2000-206F, U+2074, U+20AC, ' +
  'U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD';
const WEIGHTS = [500, 700, 800];

const fontCss = WEIGHTS.flatMap((w) => [
  ['devanagari', DEVANAGARI],
  ['latin', LATIN],
].map(([set, range]) => `@font-face { font-family: "Baloo 2"; font-weight: ${w}; font-style: normal; ` +
  `src: url("${staticFile(`fonts/baloo-2-${set}-${w}-normal.woff2`)}") format("woff2"); unicode-range: ${range}; }`)).join('\n');

/** <style> with the Baloo 2 faces + the page CSS; holds the render until every face is loaded. */
export const Styles: React.FC<{css: string}> = ({css}) => {
  const [handle] = useState(() => delayRender('Baloo 2 fonts'));
  useEffect(() => {
    Promise.all(WEIGHTS.flatMap((w) => [
      document.fonts.load(`${w} 40px "Baloo 2"`, 'अआकि'),
      document.fonts.load(`${w} 40px "Baloo 2"`, 'Aa'),
    ]))
      .then(() => document.fonts.ready)
      .then(() => continueRender(handle))
      .catch(() => continueRender(handle));
  }, [handle]);
  return <style>{fontCss + '\n' + css}</style>;
};
