// Remotion is installed globally (npm install -g, see scripts/remotion_env.py), not in this folder: the bundle resolves
// remotion, gsap and @remotion/google-fonts from the global node_modules. render.mjs does the same when it bundles;
// this file is only for running `remotion studio` here by hand.
import {execSync} from 'node:child_process';
import path from 'node:path';
import {Config} from '@remotion/cli/config';

const globalModules = (process.env.NODE_PATH || execSync('npm root -g', {encoding: 'utf8'}))
  .split(path.delimiter).map((d) => d.trim()).filter(Boolean);

Config.overrideWebpackConfig((c) => ({
  ...c,
  resolve: {...c.resolve, modules: [...(c.resolve?.modules ?? ['node_modules']), ...globalModules]},
}));
