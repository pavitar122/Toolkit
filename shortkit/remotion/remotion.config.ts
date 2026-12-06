// Remotion is installed globally (npm install -g, see `shortkit.py doctor`), not in this folder: the bundle resolves the
// compositions' imports (@remotion/google-fonts/..., ...) from the global node_modules too. shortkit.py puts that folder
// on NODE_PATH; run by hand (e.g. `remotion studio` here), `npm root -g` finds it. stills.mjs does the same.
import {execSync} from 'node:child_process';
import path from 'node:path';
import {Config} from '@remotion/cli/config';

const globalModules = (process.env.NODE_PATH || execSync('npm root -g', {encoding: 'utf8'}))
  .split(path.delimiter).map((d) => d.trim()).filter(Boolean);

Config.overrideWebpackConfig((c) => ({
  ...c,
  resolve: {...c.resolve, modules: [...(c.resolve?.modules ?? ['node_modules']), ...globalModules]},
}));
