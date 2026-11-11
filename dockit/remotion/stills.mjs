// Renders many stills with ONE bundle and ONE browser (the CLI's `remotion still` re-bundles every call).
//   node stills.mjs <spec.json>
//   spec: {"publicDir": "<dir or null>", "jobs": [{"comp": "Documentary", "props": "<props.json>", "frame": 60,
//          "out": "<file.jpg>", "quality": 90}, ...]}
import fs from 'node:fs';
import path from 'node:path';
import {bundle} from '@remotion/bundler';
import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';

const spec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const chromiumOptions = {gl: process.env.DK_GL || 'angle'};
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), publicDir: spec.publicDir || null});
const browser = await openBrowser('chrome', {chromiumOptions});
const comps = new Map();
try {
  for (const j of spec.jobs) {
    const inputProps = JSON.parse(fs.readFileSync(j.props, 'utf8'));
    const key = j.comp + '|' + j.props;
    if (!comps.has(key)) {
      comps.set(key, await selectComposition({serveUrl, id: j.comp, inputProps, puppeteerInstance: browser, chromiumOptions}));
    }
    await renderStill({composition: comps.get(key), serveUrl, output: j.out, inputProps, frame: j.frame || 0,
                       imageFormat: 'jpeg', jpegQuality: j.quality || 90, puppeteerInstance: browser, chromiumOptions,
                       overwrite: true});
    console.log('-> ' + j.out);
  }
} finally {
  await browser.close({silent: true});
  fs.rmSync(serveUrl, {recursive: true, force: true});   // bundles hold a copy of the public folder
}
