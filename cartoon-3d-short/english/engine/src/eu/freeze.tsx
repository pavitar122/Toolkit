// The "aha" moment of a story Short, kept deliberately quiet (no rings, arrows or badges on screen): the picture
// rewinds to the story moment where the word happened (a light cool tint while it runs back), freezes there,
// the surroundings dim softly and the camera creeps into the character's face while the word card speaks.
// The 3D picture itself is posed at sceneTime() (data.ts), so the rewind really plays the story backwards.
import React from "react";
import { AbsoluteFill } from "remotion";
import type { Data } from "./data";
import { freezeAt, smooth } from "./data";
import { faceOnScreen } from "./acting";

/** zoom + transform-origin for the picture during a freeze (the face stays put on screen while it grows) */
export const freezeView = (data: Data, t: number) => {
  const fz = freezeAt(data, t);
  if (!fz || !fz.seg.replay) return null;
  const spot = faceOnScreen(data, fz.seg.replay.t, fz.seg.replay.spot);
  const zoom = 1 + 0.14 * smooth(fz.held / 1.1) + 0.012 * fz.held;   // ease in, then keep creeping (no frozen frames)
  return { fz, spot, zoom };
};

export const FreezeFx: React.FC<{ data: Data; t: number }> = ({ data, t }) => {
  const v = freezeView(data, t);
  if (!v) return null;
  const { fz, spot, zoom } = v;
  if (fz.rewind < 1) // rewind: a light cool tint + faint tape lines, nothing else
    return (
      <AbsoluteFill style={{ pointerEvents: "none" }}>
        <AbsoluteFill style={{ background: "rgba(40,70,140,.12)", mixBlendMode: "multiply" }} />
      </AbsoluteFill>
    );
  const k = fz.held, r = spot.r * zoom, dim = 0.45 * smooth(k / 0.4);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: `radial-gradient(circle at ${spot.x}px ${spot.y}px, transparent ${r * 1.1}px, rgba(24,14,30,${dim}) ${r * 1.9}px)` }} />
    </AbsoluteFill>
  );
};
