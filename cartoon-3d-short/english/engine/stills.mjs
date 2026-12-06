// One bundle, many renders (remotion CLI re-bundles - and copies public/ into the temp folder - on every call).
//   node stills.mjs stills <slug> <outDir> <seconds,comma,list> [scale=0.5] [gl=angle]
//   node stills.mjs video  <slug> <out.mp4> [scale=1] [gl=angle] [concurrency=2] [thumbDir|-]
//   node stills.mjs thumbs <slug> <thumbDir> [gl=angle]
// eu_cartoon.py calls it for stills (then joins them into sheet.jpg), render (video + thumbnails) and thumbs.
import path from "node:path";
import fs from "node:fs";
import { bundle } from "@remotion/bundler";
import { renderStill, renderMedia, selectComposition } from "@remotion/renderer";

const [mode, slug, out, ...rest] = process.argv.slice(2);
if (!["stills", "video", "thumbs"].includes(mode) || !slug || !out) {
  console.error("usage: node stills.mjs stills|video|thumbs <slug> <out> ...");
  process.exit(1);
}
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts"), onProgress: () => {} });
const THUMBS = [[1, "thumb_1_word.jpg"], [2, "thumb_2_question.jpg"], [3, "thumb_3_mistake.jpg"], [4, "thumb_4_story.jpg"]];

const thumbs = async (dir, gl) => {
  fs.mkdirSync(dir, { recursive: true });
  for (const [k, name] of THUMBS) {
    const inputProps = { slug, thumb: k }, chromiumOptions = { gl };
    const comp = await selectComposition({ serveUrl, id: "EUThumb", inputProps, chromiumOptions });
    const output = path.join(dir, name);
    await renderStill({ composition: comp, serveUrl, output, frame: 0, inputProps, imageFormat: "jpeg", jpegQuality: 92, chromiumOptions });
    console.log("thumb", output);
  }
};

if (mode === "stills") {
  const [list, scale = "0.5", gl = "angle"] = rest;
  fs.mkdirSync(out, { recursive: true });
  const inputProps = { slug }, chromiumOptions = { gl };
  const comp = await selectComposition({ serveUrl, id: "EUCartoon", inputProps, chromiumOptions });
  for (const s of list.split(",").map(Number).filter((x) => !Number.isNaN(x))) {
    const frame = Math.min(comp.durationInFrames - 1, Math.max(0, Math.round(s * comp.fps)));
    const output = path.join(out, `s_${s.toFixed(1).padStart(5, "0")}.png`);
    await renderStill({ composition: comp, serveUrl, output, frame, inputProps, scale: Number(scale), chromiumOptions });
    console.log("still", output);
  }
} else if (mode === "video") {
  const [scale = "1", gl = "angle", concurrency = "2", thumbDir = "-"] = rest;
  const inputProps = { slug }, chromiumOptions = { gl };
  const comp = await selectComposition({ serveUrl, id: "EUCartoon", inputProps, chromiumOptions });
  let last = -1;
  await renderMedia({
    composition: comp, serveUrl, codec: "h264", crf: 18, outputLocation: out, inputProps, chromiumOptions,
    scale: Number(scale), concurrency: Number(concurrency),
    onProgress: ({ progress }) => { const p = Math.floor(progress * 20); if (p !== last) { last = p; console.log(`render ${p * 5}%`); } },
  });
  console.log("video", out);
  if (thumbDir !== "-") await thumbs(thumbDir, gl);
} else {
  await thumbs(out, rest[0] ?? "angle");
}
