import React from 'react';
import {loadFont as loadSerif} from '@remotion/google-fonts/CormorantGaramond';
import {loadFont as loadSans} from '@remotion/google-fonts/Inter';
import {loadFont as loadAnton} from '@remotion/google-fonts/Anton';
import {loadFont as loadMontserrat} from '@remotion/google-fonts/Montserrat';
import {loadFont as loadRozha} from '@remotion/google-fonts/RozhaOne';
import {loadFont as loadMukta} from '@remotion/google-fonts/Mukta';
import {loadFont as loadBaloo} from '@remotion/google-fonts/Baloo2';
import {loadFont as loadTiro} from '@remotion/google-fonts/TiroDevanagariHindi';
import {loadFont as loadAmita} from '@remotion/google-fonts/Amita';
import {loadFont as loadKalam} from '@remotion/google-fonts/Kalam';

// manuscript skin: Tiro (printed / typewritten ink), Amita (calligraphy titles), Kalam (hand-written notes)
export const MS_FONTS = {
  ink: loadTiro('normal', {weights: ['400'], subsets: ['devanagari', 'latin']}).fontFamily,
  callig: loadAmita('normal', {weights: ['400', '700'], subsets: ['devanagari', 'latin']}).fontFamily,
  hand: loadKalam('normal', {weights: ['400', '700'], subsets: ['devanagari', 'latin']}).fontFamily,
};

const {fontFamily: SERIF} = loadSerif('normal', {weights: ['500', '700'], subsets: ['latin']});
const {fontFamily: SANS} = loadSans('normal', {weights: ['400', '600'], subsets: ['latin']});
const {fontFamily: ANTON} = loadAnton('normal', {weights: ['400'], subsets: ['latin']});
const {fontFamily: MONT} = loadMontserrat('normal', {weights: ['800', '900'], subsets: ['latin']});
const {fontFamily: ROZHA} = loadRozha('normal', {weights: ['400'], subsets: ['devanagari', 'latin']});
const {fontFamily: MUKTA} = loadMukta('normal', {weights: ['400', '600', '700'], subsets: ['devanagari', 'latin']});
const {fontFamily: BALOO} = loadBaloo('normal', {weights: ['700', '800'], subsets: ['devanagari', 'latin']});

// Fonts and labels per language and style. Devanagari breaks apart with letter-spacing, so track = 0 for Hindi.
export type Typo = {
  serif: string; // titles
  sans: string; // small labels, subtitles
  bold: string; // viral captions, numbers, cards
  latinBold: string; // big Latin display (channel name, numbers)
  track: number;
  chapter: string;
  subscribe: string;
  comment: string;
  next: string;
};

export const TYPO: Record<string, Typo> = {
  en: {
    serif: SERIF,
    sans: SANS,
    bold: MONT,
    latinBold: ANTON,
    track: 1,
    chapter: 'CHAPTER',
    subscribe: 'SUBSCRIBE',
    comment: 'Tell us in the comments',
    next: 'See you in the next video',
  },
  hi: {
    serif: ROZHA,
    sans: MUKTA,
    bold: BALOO,
    latinBold: ANTON,
    track: 0,
    chapter: 'अध्याय',
    subscribe: 'सब्सक्राइब करें',
    comment: 'कमेंट में ज़रूर बताइए',
    next: 'मिलते हैं अगले वीडियो में',
  },
};

export const Typography = React.createContext<Typo>(TYPO.en);
export const useTypo = () => React.useContext(Typography);
