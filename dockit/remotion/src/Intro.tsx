import React from 'react';
import {VoxIntro} from './VoxIntro';

// Channel sting (~5 s), the same for every video of the channel: an explainer-style paper collage of archive photos,
// the name stamped over a highlighter swipe (fits any topic and skin).
export type Brand = {
  name: string;
  latin: string;
  tagline: string;
  accent: string;
  accent2: string;
  art?: string; // folder of the vox collage photos in public/
  reveal?: number; // frame the name appears (the boom)
};

const REVEAL_DEFAULT = 66; // frame the name appears (the boom)

export const ChannelIntro: React.FC<{brand: Brand}> = ({brand: b}) => <VoxIntro b={b} reveal={b.reveal ?? REVEAL_DEFAULT} />;
