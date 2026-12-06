#!/usr/bin/env python3
"""Thumbnails for a English Unlocked Short, in the same theme as the video (colours, background pattern, fonts).

    python thumbs.py <script.json> [--theme neon] [--out <project folder>]

Writes 4 vertical 1080x1920 JPGs into <project>/thumbnails/:
  1_word.jpg      the word / phrase huge, its Hindi meaning underneath
  2_question.jpg  "X का सही मतलब?" question hook with a giant question mark
  3_mistake.jpg   the common mistake: wrong (crossed) vs right
  4_card.jpg      study card: word, pronunciation, meaning, one example sentence (phrases: literal vs real)
plus all.jpg (the four side by side, to compare). Text comes from the script's display fields; override any of it
with an optional "thumbnail" object in script.json: {"title", "meaning", "question", "mistake_title", "tagline"}.
Rendered with HyperFrames (same fonts as the video), so Hindi never shows as boxes.
"""
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(HERE))
import themes  # noqa: E402

NPX = "npx.cmd" if sys.platform == "win32" else "npx"
NAMES = ["1_word", "2_question", "3_mistake", "4_card"]


def esc(s):
    return html.escape(s or "", quote=True)


def rich(s):
    return esc(s).replace("&lt;b&gt;", "<b>").replace("&lt;/b&gt;", "</b>")


def plain(s):
    return re.sub(r"<[^>]+>", "", s or "").strip()


def seg_of(script, typ):
    return next((s.get("display", {}) for s in script["segments"] if s["type"] == typ), {})


def data(script):
    """Everything the thumbnails show, from the script (overridable by script["thumbnail"])."""
    word = script["word"]
    phrase = script.get("kind") == "phrase" or len(word.split()) > 1
    o = script.get("thumbnail", {})
    lit, mean, intro, mk = seg_of(script, "literal"), seg_of(script, "meaning"), seg_of(script, "intro"), seg_of(script, "mistake")
    ex = next((s.get("display", {}) for s in script["segments"] if s["type"] == "example"), {})
    meaning = o.get("meaning") or plain(lit.get("real")) or mean.get("meaning_hi") or ""
    return dict(
        word=o.get("title") or word, phrase=phrase, meaning=meaning, pron=intro.get("pron", ""),
        pos=mean.get("pos", ""), literal=plain(lit.get("literal")), real=plain(lit.get("real")),
        question=rich(o["question"]) if o.get("question") else f"<b>{esc(word.upper())}</b> का सही मतलब?",
        mistake_title=o.get("mistake_title") or "ये गलती मत करना!",
        tagline=o.get("tagline") or ("1 मिनट में phrase सीखो" if phrase else "1 मिनट में नया word सीखो"),
        wrong=mk.get("wrong", ""), wrong_word=mk.get("wrong_word", ""), right=mk.get("right", ""),
        right_word=mk.get("right_word", ""), ex_en=ex.get("en", ""), ex_mark=ex.get("mark"),
        channel=script.get("channel", "English Unlocked"))


def big_size(text, width=960, cap=250, lines_h=760):
    words = text.split() or [text]
    size = min(cap, int(width / (max(len(w) for w in words) * 0.66)))
    if len(words) > 1:
        size = min(size, int(lines_h / (min(3, len(words)) * 1.04)))
    return size


def stacked(text, size, cls="grad"):
    return "".join(f'<span class="ln {cls}" style="font-size:{size}px">{esc(w)}</span>' for w in text.upper().split())


def hl(sentence, word, mark=None):
    if mark:
        pat = re.escape(mark)
    elif len(word.split()) == 1:
        pat = re.escape(word) + r"\w*"
    else:
        pat = r"\s+".join(re.escape(w[:max(3, len(w) - 2)]) + r"\w*" for w in word.split())
    out, last = [], 0
    for m in re.finditer(pat, sentence, flags=re.I):
        out += [esc(sentence[last:m.start()]), f"<mark>{esc(m.group(0))}</mark>"]
        last = m.end()
    return "".join(out + [esc(sentence[last:])])


def swap(sentence, w, tag):
    return esc(sentence).replace(esc(w), f"<{tag}>{esc(w)}</{tag}>", 1) if w else esc(sentence)


def variants(d):
    kind = "PHRASE" if d["phrase"] else "WORD"
    w = d["word"]
    v = []
    # 1 - the word huge + meaning
    s = big_size(w)
    v.append(f'''<div class="kick">{kind} OF THE DAY</div>
      <div class="stack">{stacked(w, s)}</div>
      <div class="arrow">▼</div>
      <div class="mean-chip">{esc(d["meaning"])}</div>
      <div class="tag">{esc(d["tagline"])}</div>''')
    # 2 - question hook
    v.append(f'''<div class="qmark">?</div>
      <div class="kick">{kind} OF THE DAY</div>
      <div class="question">{d["question"]}</div>
      <div class="hint">सोचो… फिर देखो 👀</div>''')
    # 3 - common mistake (falls back to the meaning card when the script has none)
    if d["wrong"] and d["right"]:
        v.append(f'''<div class="warn">⚠ {esc(d["mistake_title"])}</div>
      <div class="mk bad"><div class="ico">✕</div><div class="txt">{swap(d["wrong"], d["wrong_word"], "s")}</div></div>
      <div class="mk good"><div class="ico">✓</div><div class="txt">{swap(d["right"], d["right_word"], "b")}</div></div>
      <div class="tag">{esc(w)} - सही इस्तेमाल</div>''')
    else:
        v.append(f'''<div class="kick">{kind} OF THE DAY</div>
      <div class="stack">{stacked(w, big_size(w, cap=200), "solid")}</div>
      <div class="mean-chip">{esc(d["meaning"])}</div>''')
    # 4 - study card
    if d["literal"] and d["real"]:
        middle = (f'<div class="row no"><span>शब्दशः</span>{esc(d["literal"])}</div>'
                  f'<div class="row yes"><span>असली मतलब</span>{esc(d["real"])}</div>')
    else:
        middle = (f'<div class="pron">🔊 {esc(d["pron"])}</div>' if d["pron"] else "") + \
                 (f'<div class="pos">{esc(d["pos"])}</div>' if d["pos"] else "") + \
                 f'<div class="mean-big">{esc(d["meaning"])}</div>'
    ex = f'<div class="ex">“{hl(d["ex_en"], w, d["ex_mark"])}”</div>' if d["ex_en"] else ""
    v.append(f'''<div class="kick hi">{esc(d["tagline"])}</div>
      <div class="card">
        <div class="card-word grad" style="font-size:{min(150, big_size(w, width=820, cap=150, lines_h=330))}px">{esc(w.lower())}</div>
        {middle}{ex}
      </div>''')
    return v


CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { width: 1080px; height: 1920px; background: #000; overflow: hidden; }
body { font-family: "Baloo 2", "Poppins", sans-serif; color: var(--text); }
#stage { position: relative; width: 1080px; height: 1920px; overflow: hidden; }
#bg { position: absolute; inset: 0; background: linear-gradient(165deg, var(--bg1) 0%, var(--bg2) 55%, var(--bg3) 100%); overflow: hidden; }
#bg .blob { position: absolute; border-radius: 50%; filter: blur(90px); opacity: var(--blob-op); }
#bg .b1 { width: 820px; height: 820px; left: -260px; top: 80px; background: var(--accent2); }
#bg .b2 { width: 760px; height: 760px; right: -280px; top: 760px; background: var(--accent); opacity: calc(var(--blob-op) * .6); }
#bg .b3 { width: 700px; height: 700px; left: 160px; bottom: -260px; background: var(--blob3); }
#bg .pattern { position: absolute; inset: 0; }
__PATTERN_CSS__
#bg .vignette { position: absolute; inset: 0; background: radial-gradient(ellipse at center, transparent 45%, var(--vignette) 100%); }
.t { position: absolute; inset: 0; }
.pill { position: absolute; left: 50%; top: 150px; transform: translateX(-50%); display: flex; align-items: center; gap: 16px; white-space: nowrap;
  padding: 10px 34px 10px 12px; border-radius: 999px; background: var(--card); border: 1.5px solid var(--card-border); }
.pill .logo { width: 62px; height: 62px; border-radius: 50%; background: linear-gradient(135deg, var(--accent), var(--accent2)); color: var(--ink);
  font-weight: 800; font-size: 40px; display: flex; align-items: center; justify-content: center; }
.pill .name { font-family: "Poppins", sans-serif; font-size: 36px; font-weight: 800; letter-spacing: 5px; text-transform: uppercase; }
.body { position: absolute; left: 0; right: 0; top: 260px; bottom: 300px; display: flex; flex-direction: column; align-items: center;
  justify-content: center; gap: 34px; padding: 0 60px; text-align: center; }
.grad { background: linear-gradient(90deg, var(--accent), var(--grad-mid) 55%, var(--accent2)); -webkit-background-clip: text; background-clip: text; color: transparent;
  padding: .32em .14em; margin: -.32em -.14em; }  /* keep Hindi reph/matras inside the painted gradient */
.solid { color: var(--text); }
.kick { font-family: "Poppins", sans-serif; font-weight: 800; font-size: 40px; letter-spacing: 8px; color: var(--ink); background: var(--accent);
  padding: 8px 30px 10px; border-radius: 14px; box-shadow: 0 12px 40px var(--shadow); white-space: nowrap; }
.kick.hi { font-family: "Baloo 2", sans-serif; letter-spacing: 0; font-size: 50px; padding: 8px 32px 2px; }
.stack { display: flex; flex-direction: column; align-items: center; line-height: .98; }
.ln { font-family: "Poppins", sans-serif; font-weight: 800; letter-spacing: 2px; white-space: nowrap; filter: drop-shadow(0 12px 34px var(--shadow)); }
.arrow { font-size: 60px; color: var(--accent2); line-height: 1; }
.mean-chip { font-size: 96px; font-weight: 800; line-height: 1.15; color: var(--text); padding: 18px 50px 10px; border-radius: 34px;
  background: var(--card); border: 3px solid var(--accent2); box-shadow: 0 20px 60px var(--shadow); text-wrap: balance; max-width: 980px; }
.tag { font-size: 52px; font-weight: 700; color: var(--accent2); text-shadow: var(--tshadow); }
.qmark { position: absolute; right: -60px; top: 380px; font-family: "Poppins", sans-serif; font-weight: 800; font-size: 1300px; line-height: 1;
  color: var(--accent); opacity: .16; transform: rotate(12deg); }
.question { font-size: 128px; font-weight: 800; line-height: 1.12; color: var(--text); text-shadow: var(--tshadow); text-wrap: balance; }
.question b { display: block; font-family: "Poppins", sans-serif; color: var(--accent); font-size: 1.08em; letter-spacing: 2px; line-height: 1.05;
  margin-bottom: 14px; text-wrap: balance; }
.hint { font-size: 60px; font-weight: 700; color: var(--accent2); }
.warn { font-size: 84px; font-weight: 800; color: #fff; background: var(--bad); padding: 14px 44px 6px; border-radius: 26px; transform: rotate(-2deg);
  box-shadow: 0 18px 50px var(--shadow); }
.mk { width: 980px; padding: 40px 44px; display: flex; align-items: center; gap: 30px; text-align: left; border-radius: 40px; }
.mk .ico { flex: 0 0 120px; height: 120px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 80px; font-weight: 800; color: #fff; }
.mk .txt { font-family: "Poppins", sans-serif; font-weight: 800; font-size: 68px; line-height: 1.15; }
.mk.bad { background: var(--bad-bg); border: 4px solid var(--bad); }
.mk.bad .ico { background: var(--bad); }
.mk.bad s { text-decoration-thickness: 9px; text-decoration-color: var(--bad); color: var(--bad); }
.mk.good { background: var(--good-bg); border: 4px solid var(--good); box-shadow: 0 0 70px var(--good-bg); }
.mk.good .ico { background: var(--good); }
.mk.good b { color: var(--good); }
.card { width: 980px; padding: 60px 56px; display: flex; flex-direction: column; align-items: center; gap: 26px; border-radius: var(--radius);
  background: var(--card); border: 2px solid var(--card-border); box-shadow: 0 30px 90px var(--shadow); }
.card-word { font-family: "Poppins", sans-serif; font-weight: 800; line-height: 1.04; text-wrap: balance; }
.pron { font-size: 70px; font-weight: 800; color: var(--accent); }
.pos { font-size: 44px; font-weight: 700; color: var(--ink); background: var(--accent2); padding: 6px 30px 2px; border-radius: 999px; }
.mean-big { font-size: 100px; font-weight: 800; line-height: 1.15; color: var(--text); text-wrap: balance; }
.row { width: 100%; padding: 22px 30px 14px; border-radius: 26px; font-size: 62px; font-weight: 800; line-height: 1.2; text-align: left; }
.row span { display: block; font-size: 32px; letter-spacing: 1px; opacity: .85; }
.row.no { background: var(--bad-bg); border: 3px dashed var(--bad); }
.row.no span { color: var(--bad); }
.row.yes { background: var(--good-bg); border: 3px solid var(--good); }
.row.yes span { color: var(--good); }
.ex { font-family: "Poppins", sans-serif; font-weight: 800; font-size: 54px; line-height: 1.25; color: var(--muted); text-wrap: balance; }
.ex mark { color: var(--accent); background: transparent; box-shadow: inset 0 -8px 0 var(--accent); padding: 0 6px; }
.foot { position: absolute; left: 0; right: 0; bottom: 210px; text-align: center; font-family: "Poppins", sans-serif; font-weight: 800;
  font-size: 34px; letter-spacing: 6px; color: var(--muted); text-transform: uppercase; }
"""


def page(d, theme):
    font_css = (SKILL / "assets" / "template.html").read_text(encoding="utf-8")
    font_css = "\n".join(l for l in font_css.splitlines() if l.startswith("@font-face"))
    pat_css, _ = themes.pattern(theme)
    clips = []
    for i, body in enumerate(variants(d)):
        clips.append(f'''  <div id="t{i}" class="clip t" data-start="{i}" data-duration="1" data-track-index="1">
    <div class="pill"><div class="logo">{(d["channel"].strip()[:1] or "V").upper()}</div><div class="name">{esc(d["channel"])}</div></div>
    <div class="body">
      {body}
    </div>
    <div class="foot">{esc(d["channel"])}</div>
  </div>''')
    n = len(clips)
    return f'''<!doctype html>
<html lang="hi"><head><meta charset="utf-8"><title>thumbnails</title>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@600;800&display=swap" rel="stylesheet">
<style>
{font_css}
:root {{
{themes.theme_vars(theme)}
}}
{CSS.replace("__PATTERN_CSS__", pat_css)}
</style></head>
<body>
<div id="stage" data-composition-id="thumbs" data-start="0" data-width="1080" data-height="1920" data-fps="30" data-duration="{n}">
  <div id="bg" class="clip" data-start="0" data-duration="{n}" data-track-index="0">
    <div class="blob b1"></div><div class="blob b2"></div><div class="blob b3"></div><div class="pattern"></div><div class="vignette"></div>
  </div>
{chr(10).join(clips)}
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
  <script>
    window.__timelines = window.__timelines || {{}};
    const tl = gsap.timeline({{ paused: true }});
    tl.set({{}}, {{}}, {n});
    window.__timelines["thumbs"] = tl;
  </script>
</div>
</body></html>'''


def make(script, theme, proj):
    """Render the 4 thumbnails into <proj>/thumbnails/. Returns the list of JPG paths."""
    proj = Path(proj)
    wd = proj / "_work" / "thumbs"
    shutil.rmtree(wd, ignore_errors=True)                # Windows may keep a lock on it: reuse what is left
    wd.mkdir(parents=True, exist_ok=True)
    shutil.copytree(SKILL / "assets" / "fonts", wd / "fonts", dirs_exist_ok=True)
    (wd / "hyperframes.json").write_text(json.dumps({"paths": {"blocks": "compositions", "assets": "assets"}}), encoding="utf-8")
    (wd / "meta.json").write_text(json.dumps({"id": "thumbs", "name": "thumbs"}), encoding="utf-8")
    d = data(script)
    (wd / "index.html").write_text(page(d, theme), encoding="utf-8")
    print(f"[thumbs] rendering {len(NAMES)} thumbnails ({theme}) ...", flush=True)
    r = subprocess.run([NPX, "--yes", "hyperframes", "snapshot", "--at", "0.5,1.5,2.5,3.5"], cwd=wd,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    pngs = re.findall(r"(\S+frame-\d+-at-[\d.]+s\.png)", r.stdout)[:4]
    if len(pngs) < 4:
        print(f"!! thumbnail snapshot failed:\n{r.stdout[-600:]}\n{r.stderr[-600:]}", file=sys.stderr)
        return []
    out = proj / "thumbnails"
    out.mkdir(exist_ok=True)
    files = []
    try:
        from PIL import Image
        ims = []
        for name, p in zip(NAMES, pngs):
            im = Image.open(p).convert("RGB")
            f = out / f"{name}.jpg"
            im.save(f, quality=92)
            files.append(f)
            ims.append(im.resize((360, 640), Image.LANCZOS))
        sheet = Image.new("RGB", (4 * 360 + 5 * 16, 640 + 32), (18, 18, 22))
        for k, im in enumerate(ims):
            sheet.paste(im, (16 + k * 376, 16))
        sheet.save(out / "all.jpg", quality=88)
    except ImportError:                                  # no Pillow: keep the PNGs
        for name, p in zip(NAMES, pngs):
            f = out / f"{name}.png"
            shutil.copy(p, f)
            files.append(f)
    shutil.rmtree(wd, ignore_errors=True)
    print(f"[thumbs] -> {out}  ({', '.join(f.name for f in files)}{', all.jpg' if (out / 'all.jpg').exists() else ''})")
    return files


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("--theme")
    ap.add_argument("--out")
    a = ap.parse_args()
    sc = json.loads(Path(a.script).read_text(encoding="utf-8"))
    proj = Path(a.out) if a.out else Path(a.script).resolve().parent
    saved = proj / "_work" / "build.json"
    theme = a.theme or (json.loads(saved.read_text(encoding="utf-8")).get("theme") if saved.exists() else None) or "neon"
    make(sc, theme, proj)
