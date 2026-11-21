#!/usr/bin/env python3
"""Reference pictures for every theme: assets/themes/<theme>.jpg (4 moments of one Short) and
assets/themes/gallery.jpg (all themes side by side, to pick from).

    python scripts/make_theme_gallery.py                      # bundled sample: "burst into tears" (no TTS calls)
    python scripts/make_theme_gallery.py --project <built project> --script <its script.json> --at 3.0,21,36.8,63
    python scripts/make_theme_gallery.py --only cyber,candy   # just these themes

Default source: assets/examples/sample-cache/burst-into-tears (cached voice + alignment, so no TTS calls).
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(HERE))
from themes import THEMES  # noqa: E402

NPX = "npx.cmd" if sys.platform == "win32" else "npx"


def font(size):
    for f in ("C:/Windows/Fonts/segoeuib.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def snapshot(proj, times):
    r = subprocess.run([NPX, "--yes", "hyperframes", "snapshot", "--at", ",".join(str(t) for t in times)],
                       cwd=proj, capture_output=True, text=True, encoding="utf-8", errors="replace")
    pngs = re.findall(r"(\S+frame-\d+-at-[\d.]+s\.png)", r.stdout)
    if len(pngs) < len(times):
        sys.exit(f"snapshot failed in {proj}:\n{r.stdout[-800:]}\n{r.stderr[-800:]}")
    return [Path(p) for p in pngs[:len(times)]]


def tile(name, frames, desc, w=300):
    h = int(w * 1920 / 1080)
    pad, head = 14, 74
    im = Image.new("RGB", (pad + len(frames) * (w + pad), head + h + pad), (22, 22, 26))
    d = ImageDraw.Draw(im)
    d.text((pad, 10), name, font=font(30), fill=(255, 255, 255))
    d.text((pad, 46), desc, font=font(17), fill=(170, 170, 180))
    for k, f in enumerate(frames):
        fr = Image.open(f).convert("RGB").resize((w, h), Image.LANCZOS)
        im.paste(fr, (pad + k * (w + pad), head))
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=str(SKILL / "assets" / "examples" / "sample-cache" / "burst-into-tears"))
    ap.add_argument("--script", default=str(SKILL / "assets" / "examples" / "sample-cache" / "burst-into-tears" / "script.json"))
    ap.add_argument("--at", default="3.0,21.0,36.8,63.0", help="seconds to capture (hook, a card, an example, ...)")
    ap.add_argument("--only")
    a = ap.parse_args()
    src = Path(a.project).resolve()
    if not (src / "_work" / "alignment.json").exists():
        sys.exit(f"{src} has not been built yet (no _work/alignment.json). Build it once first.")
    times = [float(x) for x in a.at.split(",")]
    names = a.only.split(",") if a.only else list(THEMES)
    out_dir = SKILL / "assets" / "themes"
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.gettempdir()) / "english_unlocked_theme_preview"
    for name in names:
        print(f"== {name}")
        shutil.rmtree(tmp, ignore_errors=True)
        (tmp / "_work").mkdir(parents=True, exist_ok=True)
        shutil.copytree(src / "_work" / "tts", tmp / "_work" / "tts")
        shutil.copy(src / "_work" / "alignment.json", tmp / "_work" / "alignment.json")
        subprocess.run([sys.executable, str(HERE / "build_short.py"), "build", a.script, "--music", "none",
                        "--theme", name, "--out", str(tmp)], check=True, capture_output=True)
        frames = snapshot(tmp, times)
        tile(name, frames, THEMES[name]["desc"]).save(out_dir / f"{name}.jpg", quality=88)
    shutil.rmtree(tmp, ignore_errors=True)

    # one overview: a single frame (the example) per theme, in a grid
    pics = [(n, Image.open(out_dir / f"{n}.jpg")) for n in THEMES if (out_dir / f"{n}.jpg").exists()]
    cols, w = 5, 300
    h = int(w * 1920 / 1080)
    pad, head = 16, 56
    rows = (len(pics) + cols - 1) // cols
    g = Image.new("RGB", (pad + cols * (w + pad), pad + rows * (head + h + pad)), (18, 18, 22))
    d = ImageDraw.Draw(g)
    pick = min(2, len(times) - 1)                                 # the example frame
    for k, (n, im) in enumerate(pics):
        x, y = pad + (k % cols) * (w + pad), pad + (k // cols) * (head + h + pad)
        fr = im.crop((14 + pick * (w + 14), 74, 14 + pick * (w + 14) + w, 74 + h))
        g.paste(fr, (x, y + head))
        d.text((x, y + 8), f"{k + 1}. {n}", font=font(28), fill=(255, 255, 255))
    g.save(out_dir / "gallery.jpg", quality=88)
    print(f"Done -> {out_dir}")


if __name__ == "__main__":
    main()
