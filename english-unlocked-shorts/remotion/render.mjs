// One bundle, many renders (the remotion CLI re-bundles - and copies the public folder - on every call).
//   node render.mjs <job.json>
// job.json (written by scripts/remotion_env.py):
//   {"publicDir": "...", "browser": "...|null", "gl": "angle",
//    "jobs": [{"kind": "video", "comp": "Short", "props": "<props.json>", "out": "<x.mp4>", "crf": 16},
//             {"kind": "stills", "comp": "Thumbs", "props": "<props.json>", "stills": [[0, "<a.png>"], [1, "<b.png>"]]}]}
// Remotion, React and GSAP are installed globally (npm install -g): they are loaded from `npm root -g`.
import path from 'node:path';
import fs from 'node:fs';
import {execSync} from 'node:child_process';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const globalModules = (process.env.REMOTION_MODULES || execSync('npm root -g', {encoding: 'utf8'})).trim();
const require = createRequire(path.join(globalModules, '_.js'));
const {bundle} = require('@remotion/bundler');
const {renderMedia, renderStill, selectComposition} = require('@remotion/renderer');

const spec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const serveUrl = await bundle({
  entryPoint: path.join(here, 'src', 'index.ts'),
  publicDir: spec.publicDir,
  onProgress: () => {},
  webpackOverride: (c) => ({
    ...c,
    resolve: {...c.resolve, modules: [...(c.resolve?.modules ?? ['node_modules']), globalModules]},
  }),
});
const chromiumOptions = {gl: spec.gl || 'angle'};
const browserExecutable = spec.browser || null;

for (const job of spec.jobs) {
  const inputProps = JSON.parse(fs.readFileSync(job.props, 'utf8'));
  const composition = await selectComposition({serveUrl, id: job.comp, inputProps, chromiumOptions, browserExecutable});
  if (job.kind === 'video') {
    let last = -1;
    await renderMedia({
      composition, serveUrl, inputProps, chromiumOptions, browserExecutable,
      codec: 'h264', crf: job.crf ?? 16, pixelFormat: 'yuv420p', audioCodec: 'aac', audioBitrate: '192k',
      outputLocation: job.out,
      onProgress: ({progress}) => {
        const p = Math.floor(progress * 10);
        if (p !== last) { last = p; console.log(`[render] ${p * 10}%`); }
      },
    });
    console.log(`[render] video -> ${job.out}`);
  } else {
    for (const [frame, output] of job.stills) {
      const jpeg = /\.jpe?g$/i.test(output);
      await renderStill({
        composition, serveUrl, inputProps, chromiumOptions, browserExecutable, output,
        frame: Math.min(composition.durationInFrames - 1, Math.max(0, frame)),
        imageFormat: jpeg ? 'jpeg' : 'png', ...(jpeg ? {jpegQuality: 92} : {}),
      });
      console.log(`[still] ${output}`);
    }
  }
}
