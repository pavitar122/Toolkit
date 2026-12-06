import React from "react";
import { CalculateMetadataFunction, Composition, staticFile } from "remotion";
import { EUCartoon, EUThumb, Props } from "./eu/EUCartoon";
import type { Data } from "./eu/data";

const load: CalculateMetadataFunction<Props> = async ({ props }) => {
  const r = await fetch(staticFile(`eu/${props.slug}/cartoon.json`));
  if (!r.ok) throw new Error(`public/eu/${props.slug}/cartoon.json not found: run eu_cartoon.py build + stills/render`);
  const data = (await r.json()) as Data;
  return { durationInFrames: Math.max(1, data.frames), fps: data.fps, props: { ...props, data } };
};
const loadThumb: CalculateMetadataFunction<Props> = async (a) => ({ ...(await load(a)), durationInFrames: 1 });

export const Root: React.FC = () => (
  <>
    <Composition id="EUCartoon" component={EUCartoon} width={1080} height={1920} fps={30} durationInFrames={300}
      defaultProps={{ slug: "burst-into-tears" } as Props} calculateMetadata={load} />
    <Composition id="EUThumb" component={EUThumb} width={1080} height={1920} fps={30} durationInFrames={1}
      defaultProps={{ slug: "burst-into-tears", thumb: 1 } as Props} calculateMetadata={loadThumb} />
  </>
);
