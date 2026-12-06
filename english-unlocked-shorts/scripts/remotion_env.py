"""Remotion for English Unlocked Shorts: the global install it needs, the render's public folder, and the render call.

Remotion (+ React, GSAP, @remotion/google-fonts) is installed globally with npm (same versions shortkit / dockit use),
not inside this skill. ensure() installs whatever is missing once, plus Remotion's Chrome Headless Shell.
All renders go through remotion/render.mjs: one bundle per call, then the video and/or stills.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
REMOTION_DIR = SKILL / "remotion"
REMOTION_VERSION = "4.0.530"
PACKAGES = [f"{p}@{REMOTION_VERSION}" for p in ("@remotion/cli", "@remotion/bundler", "@remotion/renderer",
                                                "@remotion/google-fonts", "remotion")] + \
           ["react@18.3.1", "react-dom@18.3.1", "gsap@3.12.5"]
CRF = {"draft": 26, "standard": 20, "high": 16}
_ROOT = []


def npm_root():
    if not _ROOT:
        r = subprocess.run("npm root -g", shell=True, capture_output=True, text=True) if shutil.which("npm") else None
        _ROOT.append(r.stdout.strip() if r and r.returncode == 0 and r.stdout.strip() else None)
    return _ROOT[0]


def browser_path(root):
    shell = Path(root) / "@remotion" / "renderer" / "node_modules" / ".remotion" / "chrome-headless-shell"
    if sys.platform == "win32":
        return shell / "win64" / "chrome-headless-shell-win64" / "chrome-headless-shell.exe"
    hits = list(shell.glob("*/chrome-headless-shell-*/chrome-headless-shell")) if shell.exists() else []
    return hits[0] if hits else shell / "missing"


def ensure():
    """Install the missing global packages / Chrome once. Exits with a clear message when it can't."""
    root = npm_root()
    if not root:
        sys.exit("npm is not on PATH: install Node.js 18+ (Remotion renders the video).")
    wrong = []
    for spec in PACKAGES:
        name, want = spec.rsplit("@", 1)
        try:
            have = json.loads((Path(root, *name.split("/")) / "package.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            have = {}
        if have.get("version") != want:
            wrong.append(spec)
    if wrong:
        print(f"[remotion] installing globally (first run): {' '.join(wrong)}", flush=True)
        if subprocess.run("npm install -g --no-audit --no-fund " + " ".join(wrong), shell=True).returncode:
            sys.exit("npm install -g failed (see above)")
    br = browser_path(root)
    if not br.exists():
        print("[remotion] downloading Chrome Headless Shell (first run) ...", flush=True)
        subprocess.run(["node", str(Path(root) / "@remotion" / "cli" / "remotion-cli.js"), "browser", "ensure"],
                       cwd=str(Path(root) / "@remotion" / "renderer"))
        br = browser_path(root)
    return root, (str(br) if br.exists() else None)


def public_dir(proj, files=()):
    """<proj>/_work/remotion/public: the bundled fonts + the given files (narration, music bed). Only this small folder
    is copied into the bundle, never the whole project (renders, caches)."""
    pub = Path(proj) / "_work" / "remotion" / "public"
    pub.mkdir(parents=True, exist_ok=True)
    shutil.copytree(SKILL / "assets" / "fonts", pub / "fonts", dirs_exist_ok=True)
    for f in files:
        if f:
            shutil.copy2(f, pub / Path(f).name)
    return pub


def write_props(proj, name, props):
    p = Path(proj) / "_work" / "remotion" / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(props, ensure_ascii=False), encoding="utf-8")
    return p


def render(proj, jobs, pub=None, check=True):
    """Run remotion/render.mjs on `jobs` (see its header). Returns True on success."""
    root, browser = ensure()
    proj = Path(proj)
    spec = {"publicDir": str(pub or public_dir(proj)), "browser": browser, "gl": "angle", "jobs": jobs}
    jf = proj / "_work" / "remotion" / "job.json"
    jf.parent.mkdir(parents=True, exist_ok=True)
    jf.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
    env = dict(os.environ, REMOTION_MODULES=root,
               NODE_PATH=os.pathsep.join(x for x in (root, os.environ.get("NODE_PATH")) if x))
    r = subprocess.run(["node", str(REMOTION_DIR / "render.mjs"), str(jf)], cwd=str(REMOTION_DIR), env=env)
    if r.returncode and check:
        sys.exit("Remotion render failed (see above)")
    return r.returncode == 0
