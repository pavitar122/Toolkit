// Renders many stills with ONE bundle and ONE browser (the CLI's `remotion still` re-bundles every call).
//   node stills.mjs <spec.json>
//   spec: {"publicDir": "<dir or null>", "jobs": [{"comp": "Documentary", "props": "<props.json>", "frame": 60,
//          "out": "<file.jpg>", "quality": 90}, ...]}
// Remotion is installed globally (npm install -g, see `dockit.py doctor`): dockit.py puts the global node_modules on
// NODE_PATH (run by hand, `npm root -g` finds it) and passes Chrome in DK_BROWSER; the bundle resolves the
// compositions' imports from the global node_modules too, as remotion.config.ts does for the CLI.
import fs from 'node:fs';
import path from 'node:path';
import {execSync} from 'node:child_process';
import {createRequire} from 'node:module';

const globalModules = (process.env.NODE_PATH || execSync('npm root -g', {encoding: 'utf8'}))
  .split(path.delimiter).map((d) => d.trim()).filter(Boolean);
const home = globalModules.find((d) => fs.existsSync(path.join(d, '@remotion', 'bundler'))) || globalModules[0];
const require = createRequire(path.join(home, 'dockit-stills.cjs'));
const {bundle} = require('@remotion/bundler');
const {openBrowser, renderStill, selectComposition} = require('@remotion/renderer');
const webpackOverride = (c) => ({...c, resolve: {...c.resolve, modules: [...(c.resolve?.modules ?? ['node_modules']), ...globalModules]}});
const browserExecutable = process.env.DK_BROWSER || null;

const spec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const chromiumOptions = {gl: process.env.DK_GL || 'angle'};
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), publicDir: spec.publicDir || null, webpackOverride});
const browser = await openBrowser('chrome', {browserExecutable, chromiumOptions});
const comps = new Map();
try {
  for (const j of spec.jobs) {
    const inputProps = JSON.parse(fs.readFileSync(j.props, 'utf8'));
    const key = j.comp + '|' + j.props;
    if (!comps.has(key)) {
      comps.set(key, await selectComposition({serveUrl, id: j.comp, inputProps, puppeteerInstance: browser, browserExecutable,
                                              chromiumOptions}));
    }
    await renderStill({composition: comps.get(key), serveUrl, output: j.out, inputProps, frame: j.frame || 0,
                       imageFormat: 'jpeg', jpegQuality: j.quality || 90, puppeteerInstance: browser, browserExecutable,
                       chromiumOptions, overwrite: true});
    console.log('-> ' + j.out);
  }
} finally {
  await browser.close({silent: true});
  fs.rmSync(serveUrl, {recursive: true, force: true});   // bundles hold a copy of the public folder
}
