"""shortkit - build YouTube Shorts (English or Hindi) in the house style from a folder of raw AI footage.

    python shortkit.py analyze <project>              probe, contact sheets, scenes, transcript, watermark, music energy
    python shortkit.py caps    <project>              print the caption chunks the config produces
    python shortkit.py build   <project> [--final]    render shots (cached, parallel) + final pass -> Final_Short.mp4
    python shortkit.py verify  <project>              lengths, loudness, frame sheet, logo-over-watermark strips
    python shortkit.py thumb   <project> [--layout <name>] [--frame <s>] [--pos top|middle|bottom]
                                                      Thumbnail.jpg (+ every layout) from the rendered shots
    python shortkit.py styles  [<project>] [--render] list the looks (STYLE_PRESET) and their reference images;
                                                      <project>: every look on its footage; --render: references/
    python shortkit.py music   [<project> [<n|name|auto>]] [--preview]
                                                      list the tracks (--preview: 20 s samples to listen to);
                                                      with a project and a choice, set MUSIC for it
    python shortkit.py tts     <project> [--speaker <voice>] [--style "..."] [--script <file>]
                                                      voiceover from script_hindi.txt / script_english.txt with
                                                      Gemini TTS (free AI Studio key in gemini_key.txt); --voices lists
    python shortkit.py scan    [<folder>]             batch mode: empty folders = topics to make, started Shorts by stage
    python shortkit.py doctor                         check ffmpeg, Python packages and fonts
    python shortkit.py install                        install the kit's skills for Claude Code and Antigravity

Steps: analyze -> write short_config.py -> build (renders, then runs verify and thumb; --final = final pass only,
       --best = slow small-file encode, --no-verify, --no-thumb)
Options for build/analyze:  --logo <file>   --music <n | file | name in assets/music>
            for analyze:    --lang <code|auto> (default: file name / script, else hi)   --retranscribe
                            --voice <word>  pick one of several voiceovers (e.g. --voice hindi)
                            --each          one Short per voiceover: sub-folders short_<lang>, Final_Short_<lang>.mp4
                            --speaker / --style  TTS voice when analyze makes the voiceover from a script
                            --no-script     captions from what Shruti hears instead of the script
A folder holding short_<lang> sub-projects runs caps/build/verify for every language.
Everything that changes per Short lives in <project>/short_config.py (see README.md).
"""
import hashlib, importlib.util, json, math, os, random, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

for _s in (sys.stdout, sys.stderr):              # Hindi etc. in the Windows console
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

KIT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KIT)
import musictaste                                      # own copy (kit is self-contained): music by the taste of the script
import mmsalign                                        # own copy (kit is self-contained): script-to-voice word timing (MMS)
FPS = 30
W, H = 1080, 1920
VIDEO_OVERSCAN = 1.045          # hides black borders of AI clips
OUTRO = 1.3                     # seconds after the voiceover ends
FADE_OUT = 0.7
FONT_FILE = "C\\:/Windows/Fonts/arial.ttf"
FONTS_DIR = "C\\:/Windows/Fonts"
GRADE = "eq=contrast=1.07:saturation=1.1:gamma=0.98,vignette=angle=PI/5"   # colour grade, applied per shot (cached)
# final encode: "fast" is ~3x quicker than "best" and looks the same at this quality (bigger file, YouTube re-encodes)
ENCODE = {"fast": ["-preset", "veryfast", "-crf", "16"], "best": ["-preset", "slow", "-crf", "17"]}
STOP = {"a", "an", "and", "the", "of", "on", "in", "for", "to", "with", "at", "by", "from"}


# ---------------------------------------------------------------- helpers
def run(args, quiet=True, cwd=None):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-y"] + args, cwd=cwd)
    if r.returncode:
        sys.exit(f"ffmpeg failed ({r.returncode}): {' '.join(map(str, args))[:400]}")


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path],
                       capture_output=True, text=True)
    return json.loads(r.stdout)


def decode_audio(path, sr=16000):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr),
                        "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.float32)


def grab_gray(path, t, w, h):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1",
                        "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True)
    a = np.frombuffer(r.stdout, np.uint8)
    return a[: w * h].reshape(h, w).astype(np.float32) if a.size >= w * h else None


def ffpath(p):  # path usable inside a filtergraph
    return p.replace("\\", "/").replace(":", "\\:")


def work_dir(proj):
    d = os.path.join(proj, "_work")
    os.makedirs(d, exist_ok=True)
    return d


LANG_WORDS = {"hindi": "hi", "hin": "hi", "hi": "hi", "english": "en", "eng": "en", "en": "en", "urdu": "ur",
              "tamil": "ta", "telugu": "te", "bengali": "bn", "marathi": "mr", "punjabi": "pa", "gujarati": "gu",
              "spanish": "es", "french": "fr", "german": "de", "arabic": "ar"}


def project_meta(proj):
    """A sub-project (one per voiceover, made by `analyze --each`) has _project.json = {"media": "..", "voice": file,
    "lang": code}: it reads clips/photos/music/logo from the parent folder and keeps its own config and _work."""
    p = os.path.join(proj, "_project.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def subprojects(proj):
    return [os.path.join(proj, d) for d in sorted(os.listdir(proj)) if os.path.isfile(os.path.join(proj, d, "_project.json"))]


def name_lang(f):
    """Language named in a file name (voiceover_hindi.wav -> hi), else None."""
    toks = re.split(r"[^a-z]+", os.path.splitext(os.path.basename(f))[0].lower())
    return next((LANG_WORDS[t] for t in toks if t in LANG_WORDS), None)


def find_files(proj):
    """File names relative to proj (a sub-project's are '..\\name'). voice = every voiceover candidate: audio named
    *voice* / *narrat* / with a language word (voiceover_hindi.wav, english.mp3), else every .wav."""
    meta = project_meta(proj)
    src = os.path.normpath(os.path.join(proj, meta["media"])) if meta else proj
    fs = sorted(f for f in os.listdir(src) if os.path.isfile(os.path.join(src, f)))
    low = {f: f.lower() for f in fs}
    clips = [f for f in fs if low[f].endswith((".mp4", ".mov", ".webm")) and not low[f].startswith("final_short")]
    photos = [f for f in fs if low[f].endswith((".jpg", ".jpeg", ".webp", ".png")) and "logo" not in low[f]]
    aud = [f for f in fs if low[f].endswith((".wav", ".mp3", ".m4a"))]
    voice = [f for f in aud if "voice" in low[f] or "narrat" in low[f] or name_lang(f)]
    if not voice:                      # nothing named like a voiceover: the .wav files are (music is usually .mp3)
        voice = [f for f in aud if low[f].endswith(".wav")]
    music = [f for f in aud if f not in voice]
    logo = [f for f in fs if "logo" in low[f] and low[f].endswith((".png", ".jpg", ".jpeg"))]
    if meta:
        voice = [meta["voice"]]
    pre = (meta["media"] + os.sep) if meta else ""
    return tuple([pre + f for f in lst] for lst in (clips, photos, voice, music, logo))


def pick_voice(proj, voices, prev):
    """One voiceover: --voice <name/word>, else VOICE in short_config.py, else the one analyzed before, else the only
    one. With several and no choice, stop and list them (the agent asks the user)."""
    if len(voices) == 1:
        return voices[0]
    want = cli_opt("--voice") or config_value(proj, "VOICE")
    if not want and prev in voices:
        print(f"  using {prev} as before; also found {', '.join(v for v in voices if v != prev)} "
              "(--voice <word> to switch, --each for one Short per voiceover)")
        return prev
    if want:
        w = want.lower()
        hits = ([v for v in voices if os.path.basename(v).lower() == w]
                or [v for v in voices if w in re.split(r"[^a-z0-9]+", os.path.basename(v).lower())]
                or [v for v in voices if w in os.path.basename(v).lower()])
        if len(hits) == 1:
            return hits[0]
        print(f"--voice {want!r} matches {len(hits)} files")
    lines = [f"  {i}. {v:<40} {float(probe(os.path.join(proj, v))['format']['duration']):6.1f} s"
             + (f"   ({name_lang(v)})" if name_lang(v) else "") for i, v in enumerate(voices, 1)]
    sys.exit(f"found {len(voices)} voiceovers:\n" + "\n".join(lines) + "\n\nchoose (ask the user which):\n"
             f"  analyze \"{proj}\" --voice <word from the name, e.g. hindi>   one Short from that voiceover\n"
             f"  analyze \"{proj}\" --each                                    one Short per voiceover "
             "(sub-folders short_<lang>, output Final_Short_<lang>.mp4 here)")


def make_aliases(names):
    stems = [re.sub(r"_?\d{8,}$", "", os.path.splitext(n)[0]) for n in names]
    toks = [[t for t in re.split(r"[^a-z0-9]+", s.lower()) if t] for s in stems]
    common = {t for t in {t for ts in toks for t in ts} if sum(t in ts for ts in toks) > max(1, len(toks) / 2)}
    out, used = {}, set()
    for n, ts in zip(names, toks):
        keep = [t for t in ts if t not in common and t not in STOP] or ts
        a = "_".join(keep[:2])
        k = 2
        while a in used:
            a = "_".join(keep[:k + 1]) if k < len(keep) else f"{a}{k}"
            k += 1
        used.add(a)
        out[a] = n
    return out


def load_analysis(proj):
    p = os.path.join(proj, "_work", "analysis.json")
    if not os.path.exists(p):
        sys.exit("run `shortkit.py analyze` first")
    return json.load(open(p, encoding="utf-8"))


# Saved looks. STYLE_PRESET in short_config.py picks one; any of these names set in the config wins over the preset.
PRESETS = {
    "classic": dict(THUMB_LAYOUT="collage", CAPTION_MODE="ass", CAP_STYLE="classic", BAR_STYLE="classic", CAP_SIZE=76, MAX_WORDS=3,
                    MAX_CHARS=17),
    # the Shampoo (Hindi) look: gold/ivory Rozha One captions drawn by drawtext (HarfBuzz shapes Devanagari,
    # this ffmpeg's libass cannot), spoken word bright gold x1.2, saffron->red glowing top bar, gold title line 2
    "hindi_royal": dict(THUMB_LAYOUT="poster", CAPTION_MODE="image", CAP_STYLE="royal_gold", BAR_STYLE="saffron_glow", CAP_SIZE=94,
                        MAX_WORDS=4, MAX_CHARS=23, SUBTITLE=""),
    # the same look for English narration
    "royal": dict(THUMB_LAYOUT="poster", CAPTION_MODE="image", CAP_STYLE="royal_gold", BAR_STYLE="saffron_glow", CAP_SIZE=94,
                  MAX_WORDS=3, MAX_CHARS=18),
}
# Content-type looks. All draw captions as images (Devanagari fonts with Latin too), so each one works for English
# and Hindi; HINDI holds the values used when the narration is not English. Reference images: `shortkit.py styles`.
_LOOK = dict(CAPTION_MODE="image", SUBTITLE="", MAX_WORDS=3, MAX_CHARS=18, HINDI=dict(MAX_WORDS=4, MAX_CHARS=23))
PRESETS.update({
    "horror": dict(_LOOK, THUMB_LAYOUT="circle", CAP_STYLE="horror", BAR_STYLE="blood", CAP_SIZE=100, FLASH_COLOR="0x7A0000",
                   GRADE="eq=contrast=1.16:saturation=0.6:gamma=0.92:brightness=-0.02,"
                         "colorbalance=rs=-0.04:bs=0.07:rm=-0.03:bm=0.05,vignette=angle=PI/3.4"),
    "mystery": dict(_LOOK, THUMB_LAYOUT="split", CAP_STYLE="neon", BAR_STYLE="neon_cyan", CAP_SIZE=100,
                    GRADE="eq=contrast=1.1:saturation=0.88:gamma=0.96,"
                          "colorbalance=rs=-0.06:gs=0.01:bs=0.08:rh=-0.03:bh=0.04,vignette=angle=PI/4"),
    "mythology": dict(_LOOK, THUMB_LAYOUT="poster", CAP_STYLE="saffron", BAR_STYLE="diya", CAP_SIZE=96, FLASH_COLOR="0xFFD27A",
                      GRADE="eq=contrast=1.08:saturation=1.18:gamma=0.98,"
                            "colorbalance=rs=0.05:bs=-0.05:rm=0.05:gm=0.02:bm=-0.06,vignette=angle=PI/5"),
    "facts": dict(_LOOK, THUMB_LAYOUT="collage", CAP_STYLE="pop_box", BAR_STYLE="yellow", CAP_SIZE=96,
                  GRADE="eq=contrast=1.1:saturation=1.25,vignette=angle=PI/7"),
    "motivation": dict(_LOOK, THUMB_LAYOUT="split", CAP_STYLE="fire", BAR_STYLE="fire", CAP_SIZE=98,
                       GRADE="eq=contrast=1.15:saturation=1.05:gamma=0.97,"
                             "colorbalance=rs=-0.06:bs=0.07:rh=0.08:gh=0.02:bh=-0.08,vignette=angle=PI/4.5"),
    "story": dict(_LOOK, THUMB_LAYOUT="collage", CAP_STYLE="storybook", BAR_STYLE="rainbow", CAP_SIZE=92, MAX_CHARS=20,
                  GRADE="eq=contrast=1.05:saturation=1.3:gamma=1.03:brightness=0.02,vignette=angle=PI/7"),
    "documentary": dict(_LOOK, THUMB_LAYOUT="panels", CAP_STYLE="clean", BAR_STYLE="white_thin", CAP_SIZE=84, MAX_CHARS=20,
                        HINDI=dict(MAX_WORDS=4, MAX_CHARS=24),
                        GRADE="eq=contrast=1.06:saturation=1.02,vignette=angle=PI/6"),
})
# what each look is for (the skill picks the preset from the topic; `shortkit.py styles` prints this)
PRESET_USE = {
    "classic": "English Shorts: facts, mysteries, history (English only)",
    "royal": "history, kings, heritage, Indian history (gold)",
    "hindi_royal": "the royal look tuned for Hindi (4 words per chunk)",
    "horror": "horror, ghost stories, haunted places, creepy facts, crime",
    "mystery": "unsolved mysteries, conspiracies, space, sci-fi, tech, dark facts",
    "mythology": "gods, devotional, Ramayan / Mahabharat, spiritual, festivals",
    "facts": "amazing facts, science, education, lists, comparisons, quick explainers",
    "motivation": "motivation, success stories, sports, life lessons, quotes",
    "story": "kids, moral stories, fairy tales, animals, cartoons",
    "documentary": "nature, travel, wildlife, biographies, news-style explainers",
}


def project_lang(proj):
    meta = project_meta(proj)
    if meta and meta.get("lang"):
        return meta["lang"]
    p = os.path.join(proj, "_work", "analysis.json")
    return json.load(open(p, encoding="utf-8")).get("lang", "en") if os.path.exists(p) else "en"


def apply_preset(m, preset, lang="en"):
    if preset not in PRESETS:
        sys.exit(f"unknown STYLE_PRESET {preset!r}; choose from {', '.join(PRESETS)}")
    vals = dict(PRESETS[preset])
    hindi = vals.pop("HINDI", {})
    if lang != "en":
        vals.update(hindi)
    for k, v in vals.items():
        if not hasattr(m, k):
            setattr(m, k, v)
    return m


def load_config(proj):
    p = os.path.join(proj, "short_config.py")
    spec = importlib.util.spec_from_file_location("short_config", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return apply_preset(m, getattr(m, "STYLE_PRESET", "classic"), project_lang(proj))


def config_value(proj, name):
    """A simple NAME = "text" / NAME = 3 line from short_config.py without running it (None if absent)."""
    p = os.path.join(proj, "short_config.py")
    if not os.path.exists(p):
        return None
    m = re.search(rf"(?m)^{name}\s*=\s*(?:['\"](.*?)['\"]|(\d+))\s*(?:#.*)?$", open(p, encoding="utf-8").read())
    return (m.group(1) if m.group(1) is not None else m.group(2)) if m else None


def cli_opt(name):
    if name in sys.argv:
        i = sys.argv.index(name)
        return sys.argv[i + 1] if i + 1 < len(sys.argv) else None
    return None


def resolve_asset(proj, value, kind):
    """kind = 'music' | 'logos'.  value: None/'auto' -> project file, else path or file name in assets/<kind>,
    or a number = position in the `shortkit.py music` list."""
    clips, photos, voice, music, logo = find_files(proj)
    if isinstance(value, int) or (isinstance(value, str) and value.isdigit()):
        lib = library(kind)
        n = int(value)
        if not 1 <= n <= len(lib):
            sys.exit(f"{kind} #{n} not found: assets/{kind} has {len(lib)} files (see `shortkit.py music`)")
        return lib[n - 1]
    if value in (None, "", "auto"):
        own = music if kind == "music" else logo
        if own:
            return os.path.join(proj, own[0])
        if kind == "music" and taste_rank(proj):
            ranked = taste_rank(proj)                      # [(score, path, track, folder)] best first
            # rotate through all tracks before repeating: persist used list in _work/music_last.txt
            last_p = os.path.join(work_dir(proj), "music_last.txt")
            used_paths = set()
            if os.path.exists(last_p):
                used_paths = set(open(last_p, encoding="utf-8").read().splitlines())
            candidates = [p for _, p, _, _ in ranked if p not in used_paths]
            if not candidates:                            # all played: reset the rotation
                used_paths = set()
                candidates = [p for _, p, _, _ in ranked]
            # pick randomly among top-scoring candidates (within 15% of best) for variety
            best_score = ranked[0][0]
            top = [p for sc, p, _, _ in ranked if sc >= best_score * 0.85 and p not in used_paths]
            chosen = random.choice(top) if top else candidates[0]
            used_paths.add(chosen)
            open(last_p, "w", encoding="utf-8").write("\n".join(sorted(used_paths)))
            return chosen
        files = library(kind)                              # audio/image files only (skips _previews etc.)
        if files:
            # rotate through all library tracks before repeating
            last_p = os.path.join(work_dir(proj), "music_last.txt") if kind == "music" else None
            used_paths = set()
            if last_p and os.path.exists(last_p):
                used_paths = set(open(last_p, encoding="utf-8").read().splitlines())
            candidates = [f for f in files if f not in used_paths]
            if not candidates:                            # all played: reset
                used_paths = set()
                candidates = list(files)
            chosen = random.choice(candidates)
            if last_p:
                used_paths.add(chosen)
                open(last_p, "w", encoding="utf-8").write("\n".join(sorted(used_paths)))
            return chosen
        sys.exit(f"no {kind} found in project or {os.path.join(KIT, 'assets', kind)}")
    meta = project_meta(proj)
    media = os.path.join(proj, meta["media"], value) if meta else os.path.join(proj, value)
    for cand in (value, os.path.join(proj, value), media, os.path.join(KIT, "assets", kind, value)):
        if os.path.isfile(cand):
            cand = os.path.abspath(cand)
            if kind == "music" and not any(os.path.normcase(cand).startswith(os.path.normcase(os.path.abspath(r)) + os.sep)
                                           for r in (os.path.join(KIT, "assets", "music"), proj,
                                                     os.path.join(proj, meta["media"]) if meta else proj)):
                # only shortkit's own library (or a file in the project): never another kit's music (dockit's)
                sys.exit(f"music must come from {os.path.join(KIT, 'assets', 'music')} or the project folder, "
                         f"not {cand}\n  fix: shortkit.py music \"{proj}\" auto")
            return cand
    sys.exit(f"{kind} file not found: {value}")


def library(kind):
    """Files in assets/<kind>, including mood sub-folders (assets/music/mystery/Lost Frontier.mp3); folders starting
    with _ (e.g. _previews) are skipped."""
    lib = os.path.join(KIT, "assets", kind)
    ext = (".mp3", ".wav", ".m4a") if kind == "music" else (".png", ".jpg", ".jpeg")
    out = []
    for root, dirs, files in os.walk(lib):
        dirs[:] = sorted(d for d in dirs if not d.startswith("_"))
        out += [os.path.join(root, f) for f in sorted(files) if f.lower().endswith(ext)]
    return sorted(out, key=lambda p: os.path.relpath(p, lib).lower())


def script_text(proj):
    """The Short's narration: the script*.txt next to the footage (the one in this project's language first), else
    the voice transcript (_work/transcript.txt)."""
    meta = project_meta(proj)
    src = os.path.normpath(os.path.join(proj, meta["media"])) if meta else proj
    lang = (meta or {}).get("lang")
    cands = []
    for d in dict.fromkeys([proj, src]):
        cands += [os.path.join(d, f) for f in sorted(os.listdir(d))
                  if f.lower().endswith(".txt") and ("script" in f.lower() or "narrat" in f.lower())]
    same = [f for f in cands if lang and name_lang(f) == lang]
    for f in same or cands or [os.path.join(proj, "_work", "transcript.txt")]:
        if os.path.exists(f):
            return open(f, encoding="utf-8").read()
    return ""


def taste_rank(proj):
    """[(score, path, track, folder)] of the music library, best fit for the script's taste first. Never the dockit
    india tracks (banned for Shorts). Empty without a script or library.json."""
    lp = os.path.join(KIT, "assets", "music", "library.json")
    text = script_text(proj)
    if not text.strip() or not os.path.exists(lp):
        return []
    lib = json.load(open(lp, encoding="utf-8"))
    lib = {"moods": {m: [t for t in ts if os.path.exists(os.path.join(KIT, "assets", "music", *t["file"].split("/")))]
                     for m, ts in lib["moods"].items() if m != "india"}}
    # a Short is one track: the hook and the ending weigh as much as the middle
    lines = [l for l in text.splitlines() if l.strip()]
    k = max(1, len(lines) // 4)
    want = musictaste.mix((musictaste.taste(text), .6), (musictaste.taste(" ".join(lines[:k] + lines[-k:])), .4))
    return [(sc, os.path.join(KIT, "assets", "music", *t["file"].split("/")), t, m)
            for sc, m, t in musictaste.rank(want, lib)]


def show_taste(proj):
    r = taste_rank(proj)
    if not r:
        print("no script found for the taste pick (script*.txt next to the footage, or _work/transcript.txt)")
        return
    print(f"script taste: {musictaste.describe(musictaste.taste(script_text(proj)))}")
    for sc, path, t, m in r[:5]:
        print(f"  {m + '/' + t['title']:<32} match {sc:.2f}  ({t.get('feel', '')})")


def cmd_music(args):
    """music                         list assets/music (number, length, loud sections)
       music --preview               ... and write a 20 s sample of each track's loud part to listen to
       music <project>               ... plus the project's own .mp3 files and its current MUSIC choice
       music <project> <n|name|auto> set MUSIC in short_config.py (every language sub-project too); auto = the
                                     library track that fits the script's taste best (it writes that track's name)"""
    preview = "--preview" in args
    args = [a for a in args if not a.startswith("--")]
    proj = os.path.abspath(args[0]) if args else None
    cfgs = [d for d in ([proj] + subprojects(proj) if proj else []) if os.path.exists(os.path.join(d, "short_config.py"))]
    if len(args) >= 2:
        if not cfgs:
            sys.exit("no short_config.py yet: run analyze first (or pass --music to build)")
        for d in cfgs:
            choice = args[1]
            if choice == "auto":
                print(f"== {os.path.relpath(d, proj)}")
                show_taste(d)
            path = resolve_asset(d, choice, "music")
            media = os.path.normpath(os.path.join(d, (project_meta(d) or {"media": "."})["media"]))
            mlib = os.path.join(KIT, "assets", "music")
            if os.path.dirname(path) == media:
                val = json.dumps(os.path.basename(path))                   # file name when resolve_asset finds it
            elif os.path.normcase(os.path.abspath(path)).startswith(os.path.normcase(mlib) + os.sep):
                val = json.dumps(os.path.relpath(path, mlib).replace("\\", "/"))   # "mystery/Lost Frontier.mp3"
            else:
                val = json.dumps(path)
            p = os.path.join(d, "short_config.py")
            txt, n = re.subn(r"(?m)^MUSIC\s*=.*$", lambda _: f"MUSIC = {val}", open(p, encoding="utf-8").read(), count=1)
            if not n:
                txt = f"MUSIC = {val}\n" + txt
            open(p, "w", encoding="utf-8").write(txt)
            print(f"{os.path.relpath(p, proj)}: MUSIC = {val}")
        print(f"apply with: shortkit.py build \"{proj}\" --final")
        return
    lib = library("music")
    pdir = os.path.join(KIT, "assets", "music", "_previews")
    print(f"assets/music ({os.path.join(KIT, 'assets', 'music')}):")
    for i, f in enumerate(lib, 1):
        m = music_profile(f)
        loud = ", ".join(f"{a:.0f}-{b:.0f}s" for a, b in m["loud_sections"] if b - a >= 4)
        print(f"  {i}. {os.path.relpath(f, os.path.join(KIT, 'assets', 'music')).replace(os.sep, '/'):<45} "
              f"{m['dur'] / 60:4.1f} min   loud: {loud}")
        if preview:
            os.makedirs(pdir, exist_ok=True)
            out = os.path.join(pdir, f"{i}_{os.path.splitext(os.path.basename(f))[0]}_preview.mp3")
            if not os.path.exists(out):
                st = max(0.0, min(m["intense_start"] - 4, m["dur"] - 20))
                run(["-ss", f"{st:.1f}", "-t", "20", "-i", f, "-af", "afade=t=in:d=1,afade=t=out:st=18:d=2",
                     "-b:a", "128k", out])
            print(f"       preview: {out}")
    if proj:
        own = find_files(proj)[3]
        if own:
            print("in the project folder (MUSIC = file name, or auto):")
            for f in own:
                print(f"     {os.path.basename(f)}")
        for d in cfgs:
            show_taste(d)
            print(f"current: {os.path.relpath(os.path.join(d, 'short_config.py'), proj)}: MUSIC = "
                  f"{config_value(d, 'MUSIC') or 'auto'}")
    print("\npick one:  shortkit.py music <project> <number | file name | auto>   (or set MUSIC in short_config.py)")


# ---------------------------------------------------------------- watermark (the AI ✦ sparkle)
def box_blur(a, r):
    k = 2 * r + 1
    p = np.pad(a, r, mode="edge")
    c = np.cumsum(np.cumsum(p, 0), 1)
    c = np.pad(c, ((1, 0), (1, 0)))
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)


def highpass(img, r=9):
    return img - box_blur(img, r)


def find_watermark(frames):
    """frames: list of gray arrays of identical size. The sparkle is static and brighter than its surroundings, so a
    low percentile (min for few frames) of the high-passed bottom-right region shows its whole shape."""
    h, w = frames[0].shape
    x0, y0 = int(w * 0.62), int(h * 0.80)
    stack = np.array([highpass(f, max(6, int(w * 0.04)))[y0:, x0:] for f in frames])
    m = np.percentile(stack, 25, axis=0) if len(frames) >= 10 else stack.min(axis=0)
    m = box_blur(m, 2)
    peak = float(m.max())
    iy, ix = np.unravel_index(np.argmax(m), m.shape)
    yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]]
    mask = (m > peak * 0.4) & (np.hypot(yy - iy, xx - ix) < w * 0.06)     # only the blob around the peak
    ys, xs = np.nonzero(mask)
    wt = m[mask]
    cx, cy = float((xs * wt).sum() / wt.sum()) + x0, float((ys * wt).sum() / wt.sum()) + y0
    rad = max(np.ptp(xs), np.ptp(ys)) / 2 + 1
    return [round(cx, 1), round(cy, 1)], round(peak, 2), round(float(rad), 1)


# ---------------------------------------------------------------- analyze
def clip_pass(proj, c, sheet):
    """ONE decode of a clip for everything analyze needs from its frames: black-border crop (cropdetect), the contact
    sheet, 10 grey frames for the watermark and the frame at 1 s for check_watermark.jpg.
    Returns (min_zoom, grey frames, RGB check frame)."""
    p = os.path.join(proj, c["file"])
    fps = 1 if c["dur"] > 20 else 2
    n = int(c["dur"] * fps) + 1
    cols = 6 if n > 12 else min(n, 5)
    last = max(0, int(c["dur"] * c["fps"]) - 1)
    picks = sorted({min(last, round(t * c["fps"])) for t in np.linspace(0.2, c["dur"] - 0.3, 10)})
    chk = min(last, round(1.0 * c["fps"]))
    sel = lambda ns: "select='" + "+".join(f"eq(n\\,{k})" for k in ns) + "'"
    fc = (f"[0:v]split=4[a][b][c][d];[a]cropdetect=limit=24:round=2:reset=0,nullsink;"
          f"[b]fps={fps},scale=180:320,drawtext=fontfile='{FONT_FILE}':text='%{{pts\\:hms}}':x=4:y=4:fontsize=18:"
          f"fontcolor=yellow:box=1:boxcolor=black@0.6,tile={cols}x{math.ceil(n / cols)}:padding=4:color=gray[sh];"
          f"[c]{sel(picks)},format=gray[g];[d]{sel([chk])},format=rgb24[k]")
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-y", "-i", p, "-filter_complex", fc,
                        "-map", "[sh]", "-frames:v", "1", sheet,
                        "-map", "[g]", "-fps_mode", "passthrough", "-f", "rawvideo", "pipe:1",
                        "-map", "[k]", "-fps_mode", "passthrough", "-frames:v", "1", "-f", "rawvideo", sheet + ".rgb"],
                       capture_output=True)
    err = r.stderr.decode("utf-8", "replace")
    if r.returncode:
        sys.exit(f"ffmpeg failed on {c['file']}: {err[-400:]}")
    w, h = c["w"], c["h"]
    a = np.frombuffer(r.stdout, np.uint8)
    grey = [f.astype(np.float32) for f in a[: a.size // (w * h) * w * h].reshape(-1, h, w)]
    rgb = np.fromfile(sheet + ".rgb", np.uint8)
    os.remove(sheet + ".rgb")
    check = Image.fromarray(rgb[: w * h * 3].reshape(h, w, 3)) if rgb.size >= w * h * 3 else None
    crops = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", err)
    min_zoom = 1.0
    if crops:
        cw, ch, _, _ = map(int, crops[-1])
        min_zoom = round(max(1.0, max(w / max(cw, 1), h / max(ch, 1)) / VIDEO_OVERSCAN), 3)
    return min_zoom, grey, check


def cmd_analyze(proj):
    clips, photos, voice, music, logo = find_files(proj)
    if not voice and not project_meta(proj) and find_scripts(proj):
        print("== no voiceover audio, but a script: making it with Gemini TTS (shortkit.py tts)")
        tts_args = [a for i, a in enumerate(sys.argv) if i > 2 and (a in TTS_FLAGS or sys.argv[i - 1] in TTS_FLAGS)]
        cmd_tts([proj] + tts_args)
        clips, photos, voice, music, logo = find_files(proj)
    if not voice:
        sys.exit("no voiceover found: name it e.g. voiceover.wav (or leave exactly one .wav in the folder), "
                 "or save the narration as script_hindi.txt / script_english.txt to have it made by TTS")
    if not project_meta(proj) and len(voice) > 1 and (
            "--each" in sys.argv or (subprojects(proj) and not cli_opt("--voice"))):
        return cmd_each(proj, voice)
    old = os.path.join(proj, "_work", "analysis.json")
    prev = json.load(open(old, encoding="utf-8")) if os.path.exists(old) else {}
    vfile = pick_voice(proj, voice, prev.get("voice", {}).get("file"))
    print(f"== voiceover: {vfile}")
    wd = work_dir(proj)
    A = {"clips": {}, "photos": {}}
    print("== probing")
    for alias, f in make_aliases(clips).items():
        p = os.path.join(proj, f)
        info = probe(p)
        v = next(s for s in info["streams"] if s["codec_type"] == "video")
        num, den = map(int, v["r_frame_rate"].split("/"))
        A["clips"][alias] = {"file": f, "w": v["width"], "h": v["height"], "fps": round(num / den, 3),
                             "dur": float(info["format"]["duration"]), "compilation": "untitled_scene" in f.lower()}
    for alias, f in make_aliases(photos).items():
        im = Image.open(os.path.join(proj, f))
        A["photos"][alias] = {"file": f, "w": im.width, "h": im.height}

    print("== scenes, black borders, contact sheets, watermark (all clips in parallel)")
    def scenes(c):
        try:
            from scenedetect import detect, ContentDetector
            sc = detect(os.path.join(proj, c["file"]), ContentDetector(threshold=27.0))
            return [[round(s.seconds, 2), round(e.seconds, 2)] for s, e in sc] or [[0, round(c["dur"], 2)]]
        except Exception as e:
            print(f"  scenedetect failed on {c['file']}, one scene: {e}")
            return [[0, round(c["dur"], 2)]]
    items = list(A["clips"].items())
    with ThreadPoolExecutor(max(2, os.cpu_count() or 4)) as ex:
        sc_f = [ex.submit(scenes, c) for _, c in items]
        px_f = [ex.submit(clip_pass, proj, c, os.path.join(wd, f"sheet_scenes_{a}.jpg")) for a, c in items]
        checks = {}
        groups = {}
        for (a, c), f1, f2 in zip(items, sc_f, px_f):
            c["scenes"] = f1.result()
            c["min_zoom"], fr, checks[a] = f2.result()
            c["wm"], c["wm_strength"], c["wm_radius"] = find_watermark(fr)
            groups.setdefault(("clip", c["w"], c["h"]), []).extend(fr)
    if A["photos"]:
        tiles = [(a, Image.open(os.path.join(proj, p["file"])).convert("RGB").resize((240, 430))) for a, p in A["photos"].items()]
        cols = min(len(tiles), 4)
        sheet = Image.new("RGB", (cols * 244, math.ceil(len(tiles) / cols) * 460), "gray")
        d = ImageDraw.Draw(sheet)
        for i, (a, t) in enumerate(tiles):
            x, y = i % cols * 244, i // cols * 460
            sheet.paste(t, (x, y))
            d.text((x + 4, y + 434), a, fill="yellow")
        sheet.save(os.path.join(wd, "sheet_photos.jpg"), quality=88)
    pg = {}
    for a, p in A["photos"].items():
        g = np.asarray(Image.open(os.path.join(proj, p["file"])).convert("L"), np.float32)
        pg.setdefault((p["w"], p["h"]), []).append((a, g))
    for (w_, h_), lst in pg.items():
        wm, s, r = find_watermark([g for _, g in lst])       # shared position across same-size photos
        for a, _ in lst:
            A["photos"][a].update(wm=wm, wm_strength=s, wm_radius=r)
    # clips of the same size share one position (more frames = more robust); keep per-file only if it disagrees
    for (k, w_, h_), fr in groups.items():
        wm, s, r = find_watermark(fr)
        for c in A["clips"].values():
            if (c["w"], c["h"]) == (w_, h_) and math.dist(c["wm"], wm) < w_ * 0.02:
                c["wm"], c["wm_radius"] = wm, r
            elif (c["w"], c["h"]) == (w_, h_) and c["wm_strength"] < 0.5 * s:
                # weak detection (bright skin/sky behind the sparkle): trust the shared position instead
                print(f"  {[a for a, x in A['clips'].items() if x is c][0]}: weak watermark ({c['wm_strength']:.0f} vs "
                      f"{s:.0f}) at {c['wm']} -> using shared position {wm}; check check_watermark.jpg")
                c["wm"], c["wm_radius"] = wm, r
    check_watermark_sheet(proj, A, os.path.join(wd, "check_watermark.jpg"), checks)

    print("== logo")
    lp = resolve_asset(proj, cli_opt("--logo"), "logos")
    A["logo"] = prepare_logo(lp, os.path.join(wd, "logo_round.png"), os.path.join(wd, "logo_check.png"))

    vp = os.path.join(proj, vfile)
    st = os.stat(vp)
    sig = [st.st_size, int(st.st_mtime)]
    pv = prev.get("voice", {})
    same = bool(pv) and os.path.basename(pv.get("file", "")) == os.path.basename(vfile) and pv.get("sig", sig) == sig
    if pv and not same:
        print(f"  voiceover changed ({os.path.basename(pv.get('file', '?'))} -> {os.path.basename(vfile)}): new transcript"
              + ("; SHOTS / BREAK_AT / WORD_FIX times in short_config.py belong to the old one - redo them"
                 if os.path.exists(os.path.join(proj, "short_config.py")) else ""))
    plang = prev.get("lang", "en")                     # projects from the old English-only kit stored no language
    lang = cli_opt("--lang") or (project_meta(proj) or {}).get("lang") or (plang if same else None)
    if lang in (None, "", "auto") and name_lang(vfile):
        lang = name_lang(vfile)
        print(f"  language from the file name: {lang}   (--lang <code> to override)")
    if lang in (None, "", "auto"):
        lang = detect_lang(vp, proj)
    A["lang"] = lang
    print(f"== voiceover word timing (lang {lang})")
    A["voice"] = {"file": vfile, "dur": float(probe(vp)["format"]["duration"]), "sig": sig}
    wj = os.path.join(wd, "words.json")
    if os.path.exists(wj) and same and plang == lang and "--retranscribe" not in sys.argv:
        print(r"  reusing _work\words.json (pass --retranscribe to redo)")
        words = json.load(open(wj, encoding="utf-8"))
        sc = None
    else:
        sc = voice_script(proj, vfile)
        text = read_script(sc) if sc and "--no-script" not in sys.argv else None
        if text:
            print(f"  script: {os.path.basename(sc)}")
        try:
            r = mmsalign.time_voice(vp, text, lang, log=lambda m: print(m, flush=True))
        except RuntimeError as e:
            sys.exit(f"word timing failed: {e}"
                     + ("" if text else "\n  or put the narration next to the voiceover as script_<language>.txt "
                                         "(then only the aligner runs)"))
        if r["source"] == "shruti":
            open(os.path.join(wd, "shruti_transcript.txt"), "w", encoding="utf-8").write(r["transcript"] + "\n")
            print(r"  captions = what Shruti heard (_work\shruti_transcript.txt): check the spelling, fix with FIX / WORD_FIX")
            if sc and text:
                print("  (fix the script or the voiceover if the voice really reads the script)")
        for t, sent, c in r["weak"]:
            print(f"  check {t:.1f}s (confidence {c:.0%}): the voice may not say \"{sent}\"")
        if r["weak"]:
            print(f"  {len(r['weak'])} sentence(s) to listen to: misread -> fix the voiceover, or WORD_FIX in short_config.py")
        words = [[w, round(a, 2), round(b, 2)] for w, a, b, _ in r["words"]]
        json.dump(words, open(wj, "w", encoding="utf-8"), indent=0, ensure_ascii=False)
    with open(os.path.join(wd, "transcript.txt"), "w", encoding="utf-8") as f:
        line, t0 = [], None
        for t, a, b in words:
            t0 = a if t0 is None else t0
            line.append(t)
            if t[-1] in ".!?":
                f.write(f"[{t0:6.2f}] {' '.join(line)}\n"); line, t0 = [], None
        if line:
            f.write(f"[{t0:6.2f}] {' '.join(line)}\n")
        f.write("\n# word timings\n" + "\n".join(f"{a:6.2f}-{b:6.2f} {t}" for t, a, b in words) + "\n")

    print("== music energy")
    mp = resolve_asset(proj, cli_opt("--music") or config_value(proj, "MUSIC"), "music")
    A["music"] = music_profile(mp)

    json.dump(A, open(os.path.join(wd, "analysis.json"), "w", encoding="utf-8"), indent=1)
    write_draft_config(proj, A, words)
    print_inventory(A)
    print(f"\nlook at: {wd}\\sheet_*.jpg, check_watermark.jpg, logo_check.png, transcript.txt")


def cmd_each(proj, voices):
    """One sub-project per voiceover: <proj>\\short_<lang>\\ with _project.json (media = the parent folder), its own
    short_config.py and _work, output <proj>\\Final_Short_<lang>.mp4. Then analyze each one."""
    subs = {os.path.basename(s): s for s in subprojects(proj)}
    have = {project_meta(s)["voice"]: s for s in subs.values()}
    for v in voices:
        if v in have:
            continue
        lang = name_lang(v) or detect_lang(os.path.join(proj, v), proj)
        name = f"short_{lang}"
        if name in subs:                                  # two voiceovers in one language: name by file instead
            name = "short_" + re.sub(r"[^A-Za-z0-9]+", "_", os.path.splitext(v)[0]).strip("_").lower()
        sub = os.path.join(proj, name)
        os.makedirs(sub, exist_ok=True)
        json.dump({"media": "..", "voice": v, "lang": lang}, open(os.path.join(sub, "_project.json"), "w",
                                                                    encoding="utf-8"), indent=1)
        subs[name] = sub
        print(f"== sub-project {name}  <- {v} ({lang})")
    for sub in subprojects(proj):
        print(f"\n######## {os.path.basename(sub)}")
        cmd_analyze(sub)
    print("\nnext: write short_config.py in each sub-folder, then run build/verify on this folder (does every language)")


def check_watermark_sheet(proj, A, out, checks):
    """checks = {clip alias: its frame at 1 s} (from clip_pass)."""
    tiles = []
    for kind in ("clips", "photos"):
        for a, c in A[kind].items():
            im = checks.get(a) if kind == "clips" else Image.open(os.path.join(proj, c["file"])).convert("RGB")
            if im is None:
                continue
            x, y = c["wm"]
            s = int(im.width * 0.16)
            crop = im.crop((int(x - s), int(y - s), int(x + s), int(y + s))).resize((220, 220))
            d = ImageDraw.Draw(crop)
            rr = max(6, c["wm_radius"] * 220 / (2 * s) * 1.6)
            d.ellipse((110 - rr, 110 - rr, 110 + rr, 110 + rr), outline="red", width=2)
            d.text((4, 4), a[:28], fill="yellow")
            tiles.append(crop)
    if not tiles:                                          # voice-only project (timings before footage): no sheet
        print("  no clips or photos yet: transcript only (re-run analyze after adding footage)")
        return
    sheet = Image.new("RGB", (min(len(tiles), 5) * 224, math.ceil(len(tiles) / 5) * 224), "gray")
    for i, t in enumerate(tiles):
        sheet.paste(t, (i % 5 * 224, i // 5 * 224))
    sheet.save(out, quality=90)


def prepare_logo(src, out, check):
    """PNG with real transparency -> used as is (already round). Otherwise cut the dark circle out of the
    fake-checkerboard background and save a clean round RGBA PNG."""
    im = Image.open(src)
    has_alpha = im.mode in ("RGBA", "LA") and np.asarray(im.convert("RGBA"))[..., 3].min() < 250
    if has_alpha:
        im = im.convert("RGBA")
        mode = "png-alpha (used as is)"
    else:
        rgb = np.asarray(im.convert("RGB"), np.float32)
        lum = rgb.mean(axis=2)
        dark = lum < 90                                     # checkerboard is light grey/white
        ys, xs = np.nonzero(dark)
        cx, cy = xs.mean(), ys.mean()
        r = math.sqrt(dark.sum() / math.pi) * 0.985          # area -> radius, pull in to lose the anti-aliased edge
        hi = 4
        big = Image.new("L", (im.width * hi, im.height * hi), 0)
        ImageDraw.Draw(big).ellipse(((cx - r) * hi, (cy - r) * hi, (cx + r) * hi, (cy + r) * hi), fill=255)
        mask = big.resize(im.size, Image.LANCZOS)
        im = im.convert("RGBA")
        im.putalpha(mask)
        im = im.crop((int(cx - r), int(cy - r), int(cx + r) + 1, int(cy + r) + 1))
        mode = f"cut circle r={r:.0f}px from {os.path.basename(src)}"
    im.save(out)
    chk = Image.new("RGBA", (im.width * 2 + 30, im.height + 20), (255, 0, 255, 255))   # magenta shows any leftovers
    chk.alpha_composite(im, (10, 10))
    blk = Image.new("RGBA", im.size, (0, 0, 0, 255))
    blk.alpha_composite(im)
    chk.alpha_composite(blk, (im.width + 20, 10))
    chk.save(check)
    return {"src": src, "file": out, "mode": mode}


def detect_lang(path, proj=None):
    """Language of a voiceover: its's script (Devanagari -> hi, else en), else hi (the kit's main
    language). --lang <code> or a language word in the file name (voiceover_english.wav) override it."""
    sc = voice_script(proj, os.path.basename(path)) if proj else None
    if sc:
        lang = script_lang(read_script(sc))
        print(f"  language from {os.path.basename(sc)}: {lang}   (--lang <code> to override)")
        return lang
    print("  language unknown (no script, no language word in the file name): using hi. Pass --lang en for English")
    return "hi"


def music_profile(path):
    sr = 8000
    a = decode_audio(path, sr)
    win = sr // 2
    rms = np.sqrt(np.mean(a[: len(a) // win * win].reshape(-1, win) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms)
    sm = np.convolve(db, np.ones(8) / 8, mode="same")                   # 4 s smoothing
    thr = np.percentile(sm, 80) - 1.0
    # contiguous loud sections, scored by length x loudness above threshold; the best one is "the intense section"
    secs, i = [], 0
    while i < len(sm):
        if sm[i] >= thr:
            j = i
            while j < len(sm) and sm[j] >= thr:
                j += 1
            secs.append((float((j - i) * (sm[i:j] - thr + 1).mean()), i, j))
            i = j
        else:
            i += 1
    secs.sort(reverse=True)
    i = secs[0][1] if secs else 0
    while i > 0 and sm[i - 1] < sm[i] - 0.15:                         # back to where the rise begins
        i -= 1
    return {"file": path, "dur": round(len(a) / sr, 2), "intense_start": round(i * 0.5, 1),
            "loudest": round(float(np.argmax(sm) * 0.5), 1),
            "loud_sections": [[round(s0 * 0.5, 1), round(s1 * 0.5, 1)] for _, s0, s1 in sorted(secs, key=lambda x: x[1])],
            "energy_db_per_2s": [round(float(x), 1) for x in sm[::4]]}


def draft_key(words):
    key, prev_end = [], True
    for t, a, b in words:
        u = re.sub(r"[^\w'-]", "", t).upper()
        if not u:
            continue
        if (t[:1].isupper() and not prev_end) or any(ch.isdigit() for ch in t):
            if u not in key and u.lower() not in STOP:
                key.append(u)
        prev_end = t[-1] in ".!?"
    return key


def write_draft_config(proj, A, words):
    p = os.path.join(proj, "short_config.py")
    inv = inventory_text(A)
    if os.path.exists(p):
        txt = open(p, encoding="utf-8").read()
        txt = txt.split("# ===== INVENTORY")[0].rstrip() + "\n\n" + inv
        open(p, "w", encoding="utf-8").write(txt)
        print("  short_config.py exists - inventory refreshed")
        return
    tpl = open(os.path.join(KIT, "templates", "short_config_template.py"), encoding="utf-8").read()
    tpl = tpl.replace("KEY = []", "KEY = " + json.dumps(draft_key(words), ensure_ascii=False))
    if A.get("lang", "en") != "en":
        tpl = tpl.replace('STYLE_PRESET = "classic"', 'STYLE_PRESET = "hindi_royal"')
    open(p, "w", encoding="utf-8").write(tpl.rstrip() + "\n\n" + inv)
    print("  wrote draft short_config.py")


def inventory_text(A):
    L = ["# ===== INVENTORY (written by analyze; edit above this line) =====",
         f"# voiceover {A['voice']['dur']:.2f}s  -> TOTAL {A['voice']['dur'] + OUTRO:.2f}s",
         f"# music {os.path.basename(A['music']['file'])} {A['music']['dur']}s, intense section starts ~{A['music']['intense_start']}s"
         f" (loudest ~{A['music']['loudest']}s)",
         f"#   loud sections: {A['music'].get('loud_sections')}",
         "# music library (MUSIC = number or name; `shortkit.py music` shows lengths/loud parts): "
         + "  ".join(f"{i}. {os.path.basename(f)}" for i, f in enumerate(library("music"), 1)),
         f"# narration language: {A.get('lang', 'en')}",
         f"# logo: {A['logo']['mode']}", "# CLIPS  alias: file  size  dur  min_zoom  scenes [start-end]"]
    for a, c in A["clips"].items():
        sc = " ".join(f"[{s:.2f}-{e:.2f}]" for s, e in c["scenes"])
        L.append(f"#   {a}: {c['file']}  {c['w']}x{c['h']}  {c['dur']:.2f}s  min_zoom {c['min_zoom']}  {sc}")
    L.append("# PHOTOS alias: file")
    for a, p in A["photos"].items():
        L.append(f"#   {a}: {p['file']}")
    return "\n".join(L) + "\n"


def print_inventory(A):
    print("\n" + inventory_text(A))


def voice_script(proj, vfile):
    """The script a voiceover was read from: the one tts made it from, else a script .txt whose name has the same
    language word (script_hindi.txt for voiceover_hindi.wav), else the only script in the folder. None if none."""
    meta = project_meta(proj)
    media = os.path.normpath(os.path.join(proj, meta["media"])) if meta else proj
    name = os.path.basename(vfile)
    mp = os.path.join(media, "_work", "tts", "made.json")
    rec = json.load(open(mp, encoding="utf-8")).get(name) if os.path.exists(mp) else None
    if isinstance(rec, dict) and os.path.exists(os.path.join(media, rec.get("script", ""))):
        return os.path.join(media, rec["script"])
    scripts = find_scripts(media)
    same = [f for f in scripts if name_lang(f) and name_lang(f) == name_lang(name)]
    pick = same or (scripts if len(scripts) == 1 else [])
    return os.path.join(media, pick[0]) if len(pick) == 1 else None


# ---------------------------------------------------------------- config helpers
def total_len(A):
    return round(A["voice"]["dur"] + OUTRO, 2)


def load_words(proj, cfg):
    raw = json.load(open(os.path.join(proj, "_work", "words.json"), encoding="utf-8"))
    fix = getattr(cfg, "FIX", {})
    drop = set(getattr(cfg, "DROP", []))
    # WORD_FIX = {start_time: "new"}: fix ONE word by its start time (transcript.txt word timings). Same "+X" glue and
    # "A|B" split syntax as FIX; None or "" deletes the word and gives its time to the previous word. Use it when the
    # same misheard spelling stands for different words (common in Hindi), FIX for misspellings that are always wrong.
    wfix = {round(float(k), 2): v for k, v in getattr(cfg, "WORD_FIX", {}).items()}
    hit = set()
    words = []
    for t, a, b in raw:
        k = round(a, 2)
        if k in wfix:
            hit.add(k)
            if not wfix[k]:
                if words:
                    words[-1][2] = b
                continue
            t = wfix[k]
        elif t in drop:
            continue
        else:
            t = fix.get(t, t)
        if t.startswith("+") and words:           # FIX value "+X" glues onto previous word
            words[-1][0] += t[1:].upper(); words[-1][2] = b; continue
        if "|" in t:                               # FIX value "AT|MUKDEN," splits one word into two
            parts = t.split("|"); step = (b - a) / len(parts)
            for k, pt in enumerate(parts):
                words.append([pt.upper(), round(a + k * step, 2), round(a + (k + 1) * step, 2)])
            continue
        words.append([t.upper(), a, b])
    for k in sorted(set(wfix) - hit):
        print(f"WARN WORD_FIX {k}: no transcript word starts at {k:.2f}s (see transcript.txt word timings)")
    return words


def bare(w):
    return re.sub(r"[^\w'\-ऀ-ॿ]", "", w).upper()     # keeps Devanagari vowel signs


def make_chunks(words, cfg):
    br_before = {w.upper() for w in getattr(cfg, "BREAK_BEFORE", [])}
    br_at = [round(x, 2) for x in getattr(cfg, "BREAK_AT", [])]
    maxc = getattr(cfg, "MAX_CHARS", 17)
    chunks, cur = [], []
    for wd in words:
        forced = bare(wd[0]) in br_before or any(abs(wd[1] - x) < 0.02 for x in br_at)
        if cur and (forced or len(" ".join(x[0] for x in cur + [wd])) > maxc):
            chunks.append(cur); cur = []
        cur.append(wd)
        if len(cur) == getattr(cfg, "MAX_WORDS", 3) or wd[0][-1] in ",.!?;:":
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    return chunks


def ts(t):
    t = max(0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def caption_states(chunks, total):
    """(start, end, chunk, index of the highlighted word) for every karaoke step."""
    out = []
    for ci, ch in enumerate(chunks):
        nxt = chunks[ci + 1][0][1] if ci + 1 < len(chunks) else total
        cend = min(nxt, ch[-1][2] + 0.6)
        for wi, wd in enumerate(ch):
            s = wd[1] if wi else ch[0][1]
            e = ch[wi + 1][1] if wi + 1 < len(ch) else cend
            if e > s:
                out.append((s, e, ch, wi))
    return out


def image_captions(cfg):
    """CAPTION_MODE = "image": captions and title drawn by ffmpeg drawtext (HarfBuzz-shaped, needed for
    Devanagari and other complex scripts this libass build cannot shape) and overlaid as a video."""
    return getattr(cfg, "CAPTION_MODE", "ass") == "image"


def build_ass(proj, cfg, A, path):
    total = total_len(A)
    key = {bare(k) for k in cfg.KEY}
    chunks = make_chunks(load_words(proj, cfg), cfg)
    YEL, RED, WHT = "&H0000E5FF&", "&H003B3BFF&", "&H00FFFFFF&"
    y = getattr(cfg, "CAPTION_Y", 1330)
    ev = []
    for s, e, ch, wi in ([] if image_captions(cfg) else caption_states(chunks, total)):
            parts = []
            for wj, w2 in enumerate(ch):
                k = bare(w2[0]) in key
                if wj == wi:
                    parts.append(f"{{\\c{RED if k else YEL}\\fscx112\\fscy112}}{w2[0]}{{\\fscx100\\fscy100}}")
                else:
                    parts.append(f"{{\\c{RED if k else WHT}}}{w2[0]}")
            pop = "{\\fscx70\\fscy70\\t(0,90,\\fscx100\\fscy100)}" if wi == 0 else ""
            ev.append(f"Dialogue: 1,{ts(s)},{ts(e)},Cap,,0,0,0,,{{\\pos(540,{y})}}{pop}" + " ".join(parts))
    l1, l2 = cfg.TITLE
    pop = ("{\\fad(0,250)\\fscx155\\fscy155\\t(0,260,0.5,\\fscx100\\fscy100)}" if hook_fx(cfg)
           else "{\\fad(0,250)\\fscx80\\fscy80\\t(0,150,\\fscx100\\fscy100)}")
    title = [
        f"Dialogue: 2,0:00:00.00,0:00:03.40,Title,,0,0,0,,{pop}"
        f"{l1}\\N{{\\c&H003B3BFF&}}{l2}",
        f"Dialogue: 2,0:00:00.00,0:00:03.40,Sub,,0,0,0,,{{\\fad(200,250)}}{getattr(cfg, 'SUBTITLE', '')}",
    ]
    if image_captions(cfg):
        title = title[1:]
    if not getattr(cfg, "SUBTITLE", ""):              # SUBTITLE = "" -> no subtitle line
        title = [t for t in title if ",Sub," not in t]
    hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Arial Black,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,1,0,1,7,4,5,60,60,0,1
Style: Title,Impact,104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,2,0,1,6,4,8,60,60,230,1
Style: Sub,Arial Black,40,&H00E0E0E0,&H00FFFFFF,&H00000000,&H90000000,1,0,0,0,100,100,3,0,1,4,2,8,60,60,480,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    hdr = (hdr.replace("Cap,Arial Black,76", f"Cap,{getattr(cfg, 'CAP_FONT', 'Arial Black')},{getattr(cfg, 'CAP_SIZE', 76)}")
              .replace("Title,Impact", f"Title,{getattr(cfg, 'TITLE_FONT', 'Impact')}"))
    open(path, "w", encoding="utf-8-sig").write(hdr +"\n".join(title + ev) + "\n")
    return chunks


def cmd_caps(proj):
    A, cfg = load_analysis(proj), load_config(proj)
    chunks = make_chunks(load_words(proj, cfg), cfg)
    key = {bare(k) for k in cfg.KEY}
    for ch in chunks:
        txt = " ".join(f"[{w[0]}]" if bare(w[0]) in key else w[0] for w in ch)
        print(f"{ch[0][1]:6.2f}  {txt}")
    print(f"\n{len(chunks)} chunks   ([X] = red keyword)")


# ---------------------------------------------------------------- shots
def logo_center(cfg):
    return getattr(cfg, "LOGO_CENTER", None)


def geometry(src, kind, cfg, A):
    """Scaled base size (W0,H0), watermark position in it (px,py) and where it lands in the frame (ox,oy)."""
    ov = VIDEO_OVERSCAN if kind == "clip" else 1.0
    s = max(W / src["w"], H / src["h"]) * ov
    W0, H0 = round(src["w"] * s), round(src["h"] * s)
    px, py = src["wm"][0] * s, src["wm"][1] * s
    tx, ty = A["_logo_center"]
    ox = min(max(tx, px - (W0 - W)), px)
    oy = min(max(ty, py - (H0 - H)), py)
    return W0, H0, round(px, 1), round(py, 1), round(ox, 1), round(oy, 1)


def default_logo_center(A):
    """Logo centre = mean of where each source's watermark lands with a centred crop, so one fixed logo covers all."""
    pts = []
    for kind, ov in (("clips", VIDEO_OVERSCAN), ("photos", 1.0)):
        for c in A[kind].values():
            s = max(W / c["w"], H / c["h"]) * ov
            pts.append((c["wm"][0] * s - (c["w"] * s - W) / 2, c["wm"][1] * s - (c["h"] * s - H) / 2))
    return [round(float(np.mean([p[0] for p in pts])), 1), round(float(np.mean([p[1] for p in pts])), 1)]


def expand_shots(cfg, A):
    total = total_len(A)
    out, t = [], 0.0
    for i, sh in enumerate(cfg.SHOTS):
        end, src, ss, sl, z0, z1 = sh[:6]
        fx = sh[6] if len(sh) > 6 else False                # True = flash cut, or a transition name ("iris")
        flash, trans = (False, fx) if isinstance(fx, str) else (bool(fx), None)
        if trans and trans not in TRANSITIONS_ALL + ("flash", "punch", "cut"):
            sys.exit(f"shot {i}: unknown transition {trans!r}; choose from {', '.join(TRANSITIONS_ALL)}, flash, punch, cut")
        flash = flash or trans in ("flash", "punch")
        end = total if (end is None or i == len(cfg.SHOTS) - 1) else end
        out.append(dict(i=i, o0=round(t, 3), o1=round(end, 3), src=src, ss=ss, sl=sl, z0=z0, z1=z1, flash=flash,
                        trans=trans))
        t = end
    return out


def check_shots(shots, A):
    warn, used = [], []
    for s in shots:
        dur = s["o1"] - s["o0"]
        if dur <= 0:
            warn.append(f"shot {s['i']}: non-positive duration"); continue
        if not 0.55 <= dur <= 2.6 and s["i"] not in (0, len(shots) - 1):
            warn.append(f"shot {s['i']}: {dur:.2f}s (aim 0.6-2 s)")
        if s["src"] in A["clips"]:
            c = A["clips"][s["src"]]
            sl = s["sl"] or dur
            a, b = s["ss"], s["ss"] + sl
            if b > c["dur"] + 0.01:
                warn.append(f"shot {s['i']}: {s['src']} {a:.2f}-{b:.2f} runs past clip end {c['dur']:.2f}")
            for sa, sb in c["scenes"]:
                if sb < c["dur"] - 0.05 and a + 0.04 < sb < b - 0.04:
                    warn.append(f"shot {s['i']}: {s['src']} {a:.2f}-{b:.2f} crosses scene cut at {sb:.2f}")
            for j, (u, ua, ub) in enumerate(used):
                if u == s["src"] and min(b, ub) - max(a, ua) > 0.15:
                    warn.append(f"shot {s['i']}: reuses {s['src']} {max(a, ua):.2f}-{min(b, ub):.2f} (also shot {j})")
            used.append((s["src"], a, b))
            if min(s["z0"], s["z1"]) < c.get("min_zoom", 1.0) - 1e-6:
                warn.append(f"shot {s['i']}: zoom below min_zoom {c['min_zoom']}")
            sp = sl / dur
            if sp < 0.5:
                warn.append(f"shot {s['i']}: heavy slow motion x{sp:.2f}")
        elif s["src"] in A["photos"]:
            if any(u == s["src"] for u, _, _ in used):
                warn.append(f"shot {s['i']}: photo {s['src']} used twice")
            used.append((s["src"], 0, 99))
        else:
            warn.append(f"shot {s['i']}: unknown source {s['src']}")
    hook = [s for s in shots if s["o0"] < HOOK_LEN - 0.3]  # the hook: open on moving footage, cut fast
    if A["clips"] and hook:
        if hook[0]["src"] not in A["clips"]:
            warn.append(f"hook: shot 0 is the photo {hook[0]['src']}; open the Short on a video clip")
        stills = [s["i"] for s in hook if s["src"] not in A["clips"]]
        if len(stills) > 1:
            warn.append(f"hook: shots {stills} in the first {HOOK_LEN} s are photos; use clips there")
        for s in hook[:-1] if len(hook) > 1 else []:
            if s["o1"] - s["o0"] > 1.8:
                warn.append(f"hook: shot {s['i']} holds {s['o1'] - s['o0']:.2f}s (cut every 0.8-1.6 s in the hook)")
    if sum(s["flash"] for s in shots) not in range(4, 7):
        warn.append(f"{sum(s['flash'] for s in shots)} flashes (house style ~5)")
    return warn


def shot_frames(s):
    return round(s["o1"] * FPS) - round(s["o0"] * FPS)       # cumulative rounding: no drift against the voice


def shot_cmd(proj, s, cfg, A, out, last, tail=0, rm=False):
    """ffmpeg command for one shot segment. tail > 0 (Remotion transitions): the segment runs `tail` frames past
    its cut so it can stay under the next shot's transition, the zoom holds its end value there. rm: Remotion joins
    the shots, so it draws the flash cuts too."""
    nfr = shot_frames(s)
    dur = round(nfr / FPS, 4)
    ext = tail / FPS
    z0, z1 = s["z0"], s["z1"]
    if s["src"] in A["clips"]:
        c = A["clips"][s["src"]]
        W0, H0, px, py, ox, oy = geometry(c, "clip", cfg, A)
        sl = s["sl"] or dur
        speed = sl / dur
        timing = f"setpts=(PTS-STARTPTS)/{speed:.4f},"
        timing += ("minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1," if speed < 0.85 else "fps=30,")
        sl_all = sl + ext * speed
        if s["ss"] + sl_all + 0.1 > c["dur"]:              # source runs out at the clip end: hold the last frame
            inp = ["-ss", f"{s['ss']:.3f}", "-i", os.path.join(proj, c["file"])]
            timing += f"tpad=stop_mode=clone:stop_duration={dur + ext + 1.0:.2f},"
        else:
            inp = ["-ss", f"{s['ss']:.3f}", "-t", f"{sl_all + 0.1:.3f}", "-i", os.path.join(proj, c["file"])]
    else:
        p = A["photos"][s["src"]]
        W0, H0, px, py, ox, oy = geometry(p, "photo", cfg, A)
        timing = ""
        inp = ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur + ext + 0.1:.3f}", "-i", os.path.join(proj, p["file"])]
    # Ken Burns via perspective (sub-pixel, per frame). The output shows the base-image region of size
    # (W/z, H/z) placed so the watermark (px,py) always lands on (ox,oy) - right under the logo.
    prog = f"min(in/{FPS}/{dur},1)" if tail else f"in/{FPS}/{dur}"
    Z = f"({z0}+({z1}-{z0})*{prog})"
    punch = getattr(cfg, "HOOK_PUNCH", 0.12) if hook_fx(cfg) and s["o0"] < HOOK_LEN - 0.2 else 0
    if punch:                                              # hook cut: starts zoomed in, snaps back in 0.3 s
        Z = f"({Z}+{punch}*pow(max(0,1-in/{FPS}/0.3),2))"
    X0, Y0 = f"({px}-{ox}/{Z})", f"({py}-{oy}/{Z})"
    X1, Y1 = f"({X0}+{W}/{Z})", f"({Y0}+{H}/{Z})"
    vf = (f"{timing}scale={W0}:{H0}:flags=bicubic,setsar=1,"
          f"perspective=x0='{X0}':y0='{Y0}':x1='{X1}':y1='{Y0}':x2='{X0}':y2='{Y1}':x3='{X1}':y3='{Y1}'"
          f":interpolation=cubic:sense=source:eval=frame,scale={W}:{H}:flags=bicubic,setsar=1,"
          f"{getattr(cfg, 'GRADE', GRADE)}")
    if s["flash"] and not (rm and s["i"] > 0):              # Remotion draws the cuts' flashes (rm)
        vf += f",fade=t=in:st=0:d=0.18:color={getattr(cfg, 'FLASH_COLOR', 'white')}"
    if last:
        vf += f",fade=t=out:st={dur - FADE_OUT:.2f}:d={FADE_OUT}"
    vf += ",scale=out_range=tv,format=yuv420p"
    return inp + ["-vf", vf, "-frames:v", str(nfr + tail), "-r", str(FPS), "-an",
                  "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", out]     # intermediate: quick, near-lossless


# ---------------------------------------------------------------- transitions (Remotion)
# TRANSITIONS = "auto" (default): the shots are joined by the globally installed Remotion (remotion/src/Transitions.tsx)
# with a different transition at every cut; "cut": the old hard cuts + ffmpeg flashes (no Remotion);
# a list (["whip_left", "zoom_in", "iris"]): cycle these. A shot's 7th SHOTS value may name its own transition.
TRANSITIONS_ALL = ("whip_left", "zoom_in", "wipe", "spin", "whip_up", "iris", "blur", "zoom_out", "glitch",
                   "whip_right", "whip_down")
HOOK_TRANS = ("whip_left", "zoom_in", "whip_up", "spin", "whip_right")      # fast ones for the first seconds
TRANS_FRAMES = {"whip": 8, "zoom_in": 10, "zoom_out": 10, "spin": 11, "wipe": 10, "iris": 12, "blur": 12,
                "glitch": 7, "flash": 6, "punch": 9}
TAIL = 12                      # extra frames rendered after every shot's cut (the longest transition)
REMOTION_VERSION = "4.0.530"   # the global install dockit uses too (npm install -g)
REMOTION_PACKAGES = [f"{p}@{REMOTION_VERSION}" for p in ("@remotion/cli", "@remotion/bundler", "@remotion/renderer",
                                                         "remotion")] + ["react@18.3.1", "react-dom@18.3.1"]
REMOTION_DIR = os.path.join(KIT, "remotion")
_NPM = []


def remotion_mode(cfg):
    v = getattr(cfg, "TRANSITIONS", "auto")
    return v not in (None, False, "cut", "none")


def remotion_paths():
    """Global Remotion (npm root -g) -> dict(cli, renderer, browser, modules) or None when npm is missing."""
    if not _NPM:
        r = subprocess.run("npm root -g", shell=True, capture_output=True, text=True) if shutil.which("npm") else None
        _NPM.append(r.stdout.strip() if r and r.returncode == 0 and r.stdout.strip() else None)
    g = _NPM[0]
    if not g:
        return None
    rn = os.path.join(g, "@remotion", "renderer")
    return {"modules": g, "cli": os.path.join(g, "@remotion", "cli", "remotion-cli.js"), "renderer": rn,
            "browser": os.path.join(rn, "node_modules", ".remotion", "chrome-headless-shell", "win64",
                                    "chrome-headless-shell-win64", "chrome-headless-shell.exe")}


def remotion_missing():
    """What stops a Remotion render here ('' = ready). Installs the missing global packages / Chrome once."""
    p = remotion_paths()
    if not p:
        return "npm is not on PATH (install Node 18+)"
    wrong = []
    for spec in REMOTION_PACKAGES:
        name, want = spec.rsplit("@", 1)
        try:
            have = json.load(open(os.path.join(p["modules"], *name.split("/"), "package.json"), encoding="utf-8"))
        except (OSError, ValueError):
            have = {}
        if have.get("version") != want:
            wrong.append(spec)
    if wrong:
        print(f"installing Remotion {REMOTION_VERSION} globally (first run): {' '.join(wrong)}", flush=True)
        if subprocess.run("npm install -g --no-audit --no-fund " + " ".join(wrong), shell=True).returncode:
            return "npm install -g failed"
    if not os.path.exists(p["browser"]):
        print("downloading Chrome Headless Shell for Remotion (first run) ...", flush=True)
        subprocess.run(["node", p["cli"], "browser", "ensure"], cwd=p["renderer"])
        if not os.path.exists(p["browser"]):
            return f"Chrome Headless Shell is not at {p['browser']}"
    return ""


def plan_transitions(shots, cfg):
    """One transition per cut -> [None, {type, frames, color}, ...] (shot 0 has none). Flash cuts get punch / flash,
    cuts in the hook fast whips and zooms, the rest cycles TRANSITIONS_ALL (or the config's list), never the same
    twice in a row. A transition takes at most 40 % of the shot it brings in and 60 % of the one it covers."""
    mode = getattr(cfg, "TRANSITIONS", "auto")
    cycle = list(mode) if isinstance(mode, (list, tuple)) else list(TRANSITIONS_ALL)
    color = getattr(cfg, "FLASH_COLOR", "white")
    out, prev, k, h = [None], None, 0, 0
    for a, s in zip(shots, shots[1:]):
        t = s["trans"]
        if not t:
            if s["flash"]:
                t = "flash" if prev == "punch" else "punch"
            elif s["o0"] < HOOK_LEN:
                t = HOOK_TRANS[h % len(HOOK_TRANS)]; h += 1
            else:
                t = cycle[k % len(cycle)]; k += 1
                if t == prev and len(cycle) > 1:
                    t = cycle[k % len(cycle)]; k += 1
        prev = t
        if t == "cut":
            out.append(None); continue
        n = TRANS_FRAMES.get("whip" if t.startswith("whip") else t, 10)
        n = max(4, min(n, TAIL, int(shot_frames(s) * 0.4), int(shot_frames(a) * 0.6)))
        out.append({"type": t, "frames": n, "color": color})
    return out


def render_transitions(proj, cfg, A, shots, segs, trans, total, video):
    """Transitions -> video.mp4 (no audio). Remotion renders only the transition windows, back to back
    (_work/transitions.mp4: window i = shot i-1's tail under shot i coming in, from the cut, trans[i] frames long);
    ffmpeg then joins shot bodies and windows frame-exactly. The windows are re-rendered only when they change."""
    wd = work_dir(proj)
    wins, pieces, off = [], [], 0
    for i, (s, seg) in enumerate(zip(shots, segs)):
        t = trans[i]
        if t:
            wins.append({"a": os.path.basename(segs[i - 1]), "aFrom": shot_frames(shots[i - 1]),
                         "b": os.path.basename(seg), "enter": t})
            pieces.append(("w", off, off + t["frames"]))
            off += t["frames"]
        pieces.append((i, t["frames"] if t else 0, shot_frames(s)))
    props = {"fps": FPS, "width": W, "height": H, "durationInFrames": off,
             "origin": [round(v, 1) for v in A["_logo_center"]], "windows": wins}
    comp = "".join(open(os.path.join(REMOTION_DIR, "src", f), encoding="utf-8").read()
                   for f in sorted(os.listdir(os.path.join(REMOTION_DIR, "src"))))
    key = hashlib.md5((json.dumps(props, sort_keys=True) + comp).encode("utf-8")).hexdigest()
    twin, stamp = os.path.join(wd, "transitions.mp4"), os.path.join(wd, "transitions.txt")
    names = [t["type"] for t in trans if t]
    print(f"transitions: {len(names)} cuts, {off} frames drawn by Remotion - "
          + ", ".join(f"{n} x{names.count(n)}" for n in sorted(set(names))), flush=True)
    if wins and not (os.path.exists(twin) and os.path.exists(stamp) and open(stamp).read() == key):
        pp = os.path.join(wd, "remotion_props.json")
        json.dump(props, open(pp, "w", encoding="utf-8"), indent=1)
        p = remotion_paths()
        env = dict(os.environ, NODE_PATH=os.pathsep.join(x for x in (p["modules"], os.environ.get("NODE_PATH")) if x))
        tmp = os.path.join(wd, "transitions_tmp.mp4")
        r = subprocess.run(["node", p["cli"], "render", "src/index.ts", "Windows", tmp, f"--props={pp}",
                            f"--public-dir={os.path.join(wd, 'seg')}", "--codec=h264", "--crf=14", "--muted",
                            "--gl=angle", f"--browser-executable={p['browser']}", "--log=error"],
                           cwd=REMOTION_DIR, env=env, stdout=subprocess.DEVNULL)
        if r.returncode or not os.path.exists(tmp):
            sys.exit("Remotion render failed (see above). TRANSITIONS = \"cut\" in short_config.py builds without it")
        os.replace(tmp, twin)
        open(stamp, "w").write(key)
    elif wins:
        print("  windows unchanged: reusing _work/transitions.mp4")
    # join: shot 0 body, window 1, shot 1 body (after its window), window 2, ...
    inp, fc, labels = [], [], []
    for i, seg in enumerate(segs):
        inp += ["-i", os.path.relpath(seg, wd)]
    nw = sum(1 for x in pieces if x[0] == "w")
    if nw:
        inp += ["-i", "transitions.mp4"]
        fc.append(f"[{len(segs)}:v]split={nw}" + "".join(f"[tw{k}]" for k in range(nw)))
    k = 0
    for n, (src, a, b) in enumerate(pieces):
        lab = f"[p{n}]"
        if src == "w":
            fc.append(f"[tw{k}]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,format=yuv420p,setsar=1{lab}")
            k += 1
        else:
            fc.append(f"[{src}:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,format=yuv420p,setsar=1{lab}")
        labels.append(lab)
    fc.append("".join(labels) + f"concat=n={len(labels)}:v=1:a=0[v]")
    script = os.path.join(wd, "join_filter.txt")
    open(script, "w", encoding="utf-8").write(";\n".join(fc))
    run(inp + ["-/filter_complex", "join_filter.txt", "-map", "[v]", "-r", str(FPS),
               "-frames:v", str(round(total * FPS)), "-c:v", "libx264", "-preset", "veryfast", "-crf", "14",
               "-pix_fmt", "yuv420p", "video.mp4"], cwd=wd)


# ---------------------------------------------------------------- build
def output_path(proj, cfg):
    """OUTPUT in the config, else Final_Short.mp4; a sub-project writes Final_Short_<lang>.mp4 in the parent."""
    meta = project_meta(proj)
    name = re.sub(r"^short_", "", os.path.basename(os.path.normpath(proj)))
    default = os.path.join(meta["media"], f"Final_Short_{name}.mp4") if meta else "Final_Short.mp4"
    return os.path.normpath(os.path.join(proj, getattr(cfg, "OUTPUT", default)))


def prepare(proj):
    A, cfg = load_analysis(proj), load_config(proj)
    A["_logo_center"] = logo_center(cfg) or default_logo_center(A)
    return A, cfg


def cmd_build(proj):
    A, cfg = prepare(proj)
    wd = work_dir(proj)
    seg = os.path.join(wd, "seg"); os.makedirs(seg, exist_ok=True)
    total = total_len(A)
    shots = expand_shots(cfg, A)
    for w in check_shots(shots, A):
        print("WARN", w)
    rm = remotion_mode(cfg)
    if rm:
        why = remotion_missing()
        if why:
            print(f"WARN transitions need Remotion ({why}): building with hard cuts")
            rm = False
    trans = plan_transitions(shots, cfg) if rm else None
    tails = [TAIL if rm and i + 1 < len(shots) and trans[i + 1] else 0 for i in range(len(shots))]
    segs, jobs = [], []
    for s in shots:
        last = s["i"] == len(shots) - 1
        key = json.dumps(shot_cmd(proj, s, cfg, A, "OUT", last, tails[s["i"]], rm)[:-1])   # cache key = the ffmpeg command
        out = os.path.join(seg, f"s{s['i']:02d}_{hashlib.md5(key.encode()).hexdigest()[:8]}.mp4")
        segs.append(out)
        if not os.path.exists(out):
            jobs.append((s, out, last, tails[s["i"]]))
    if "--final" in sys.argv and jobs:
        print(f"--final: {len(jobs)} shots changed, rendering them anyway")
    keep = set(segs)
    for f in os.listdir(seg):
        if os.path.join(seg, f) not in keep:
            os.remove(os.path.join(seg, f))

    def job(j):
        s, out, last, tail = j
        tmp = out + ".tmp.mp4"
        run(shot_cmd(proj, s, cfg, A, tmp, last, tail, rm))
        os.replace(tmp, out)
        print(f"  shot {s['i']:02d} {s['src']:<22} {s['o1'] - s['o0']:.2f}s done", flush=True)

    def cost(j):                                       # slow motion (minterpolate) is ~5x slower: start those first
        s = j[0]
        slow = s["src"] in A["clips"] and (s["sl"] or 1) / max(0.01, s["o1"] - s["o0"]) < 0.85
        return (s["o1"] - s["o0"]) * (5 if slow else 1)
    jobs.sort(key=cost, reverse=True)
    if jobs:
        print(f"rendering {len(jobs)} of {len(shots)} shots ...", flush=True)
        # 3/4 of the CPU threads: measured fastest on a 4-thread laptop (3 workers 133 s, 2: 182 s, 4: 147 s)
        with ThreadPoolExecutor(min(8, max(2, (os.cpu_count() or 4) * 3 // 4))) as ex:
            list(ex.map(job, jobs))
    video = os.path.join(wd, "video.mp4")
    lst = os.path.join(wd, "list.txt")                  # the shot segments in order (thumb and verify read it too)
    with open(lst, "w", encoding="utf-8") as f:
        f.write("".join(f"file 'seg/{os.path.basename(p)}'\n" for p in segs))
    if rm:
        render_transitions(proj, cfg, A, shots, segs, trans, total, video)
    else:
        run(["-f", "concat", "-safe", "0", "-i", "list.txt", "-c", "copy", "video.mp4"], cwd=wd)
    final_pass(proj, cfg, A, video, total)
    if "--no-verify" not in sys.argv:
        print("\n== verify")
        cmd_verify(proj)
    if "--no-thumb" not in sys.argv:
        print("\n== thumbnail")
        cmd_thumb(proj)


CAP_H, CAP_BASE = 300, 200          # caption strip height and text baseline inside it


def draw_text_png(text, font, size, color, out, w=1400, h=CAP_H, base=CAP_BASE, border=7, bordercolor="black",
                  shadow=True, crop=True):
    """One line of text on a transparent canvas, baseline at `base`, cropped to its width (crop offset in .info)."""
    if not covers(font, text):                       # e.g. Hindi in Impact draws empty boxes: use a font that has it
        alt = next((f for f in GLYPH_FALLBACK if covers(f, text)), font)
        print(f"  note: {os.path.basename(font)} has no glyphs for {text!r}; drawn with {os.path.basename(alt)}")
        font = alt
    tf = out + ".txt"
    open(tf, "w", encoding="utf-8").write(text + " ")   # drawtext clips marks past the last advance (the ं of नहीं)
    bd = f":borderw={border}:bordercolor={bordercolor}" if border else ""
    sh = ":shadowx=4:shadowy=4:shadowcolor=black@0.55" if shadow else ""
    run(["-f", "lavfi", "-i", f"color=c=0x00000000:s={w}x{h},format=rgba", "-vf",
         f"drawtext=fontfile='{ffpath(font)}':textfile='{ffpath(tf)}':expansion=none:fontsize={size}:"
         f"fontcolor={color}{bd}{sh}:x=40:y={base}-ascent", "-frames:v", "1", out])
    os.remove(tf)
    im = Image.open(out).convert("RGBA")
    if not crop:
        return im
    cols = np.nonzero(np.asarray(im)[..., 3].max(axis=0))[0]
    x0 = int(cols[0]) if cols.size else 0
    im = im.crop((x0, 0, int(cols[-1]) + 1, h)) if cols.size else im.crop((0, 0, 1, h))
    im.save(out)
    im.info["x0"] = x0
    return im


def vgrad(h, stops):
    """Vertical RGBA gradient, 1 px wide; stops = [(0..1, (r, g, b, a)), ...]."""
    ys = np.linspace(0, 1, h)
    a = np.stack([np.interp(ys, [s[0] for s in stops], [s[1][c] for s in stops]) for c in range(4)], axis=1)
    return Image.fromarray(a.astype(np.uint8)[:, None, :], "RGBA")


GOLD = [(0.42, (255, 236, 170, 255)), (0.58, (240, 180, 50, 255)), (0.74, (180, 112, 16, 255))]          # keywords
BRIGHT = [(0.40, (255, 252, 210, 255)), (0.56, (255, 222, 0, 255)), (0.74, (255, 150, 0, 255))]         # spoken word
IVORY = [(0.40, (255, 255, 255, 255)), (0.74, (242, 238, 230, 255))]
FONT = lambda f: os.path.join(KIT, "assets", "fonts", f)
WINFONT = lambda f: "C:/Windows/Fonts/" + f
DEVA = re.compile("[\u0900-\u097F]")
GLYPH_FALLBACK = [WINFONT("NirmalaB.ttf"), FONT("RozhaOne-Regular.ttf"), WINFONT("Nirmala.ttf")]
_CMAPS = {}


def covers(font, text):
    """True when the font has a glyph for every visible character of text (unknown font / no fontTools: True)."""
    if font not in _CMAPS:
        try:
            from fontTools.ttLib import TTFont
            _CMAPS[font] = set(TTFont(font, fontNumber=0, lazy=True).getBestCmap())
        except Exception:
            _CMAPS[font] = None
    cm = _CMAPS[font]
    return cm is None or all(ord(c) in cm for c in text if not c.isspace() and c not in "\u200C\u200D")

# Image caption looks (CAP_STYLE). plain / hi (word being spoken) / key (keyword) = "0xRRGGBB" or gradient stops
# [(0..1 of the 300 px caption strip, rgba)]. stroke + stroke_w: outline; shadow: hard drop shadow (flat colours);
# glow: {kind: rgb} soft halo; box: the spoken word sits on a pill of that colour, text in box_text; underline: bar
# under the spoken word; grow: spoken-word scale; gap: word gap x size; line_shadow: blurred shadow under the line;
# upper: ALL CAPS; font_hi: font for Devanagari words; title_font: hook title line 1 (Latin);
# accent: thumbnail glow / badge colour; thumb_tilt: thumbnail headline rotation (degrees).
CAP_STYLES = {
    "classic": dict(font=WINFONT("NirmalaB.ttf"), plain="0xFFFFFF", hi="0xFFE500", key="0xFF3B3B", stroke="black",
                    stroke_w=7, shadow=True, grow=1.12, gap=0.12, title_font=WINFONT("impact.ttf"),
                    accent=(229, 57, 53)),
    "royal_gold": dict(font=FONT("RozhaOne-Regular.ttf"), plain=IVORY, hi=BRIGHT, key=GOLD, stroke="0x2A1500",
                       stroke_w=8, grow=1.2, gap=0.09, line_shadow=True, title_font=WINFONT("impact.ttf"),
                       accent=(255, 170, 40)),
    "horror": dict(font=FONT("Khand-Bold.ttf"), upper=True, stroke="0x000000", stroke_w=8, grow=1.16, gap=0.14,
                   plain=[(0.40, (236, 230, 214, 255)), (0.74, (176, 166, 146, 255))],
                   hi=[(0.40, (255, 255, 255, 255)), (0.74, (255, 205, 196, 255))],
                   key=[(0.40, (255, 52, 40, 255)), (0.74, (128, 0, 0, 255))],
                   glow={"hi": (210, 0, 0), "key": (150, 0, 0)}, line_shadow=True, accent=(190, 0, 0)),
    "neon": dict(font=FONT("Sarpanch-Black.ttf"), font_hi=FONT("Khand-Bold.ttf"), upper=True, stroke="0x00101E",
                 stroke_w=7, grow=1.14, gap=0.12, plain="0xFFFFFF",
                 hi=[(0.40, (225, 255, 255, 255)), (0.74, (0, 238, 255, 255))],
                 key=[(0.40, (255, 236, 140, 255)), (0.74, (255, 168, 0, 255))],
                 glow={"hi": (0, 210, 255)}, accent=(0, 200, 255)),
    "saffron": dict(font=FONT("RozhaOne-Regular.ttf"), font_hi=FONT("Amita-Bold.ttf"), stroke="0x440008", stroke_w=8, grow=1.18, gap=0.1,
                    plain=[(0.40, (255, 253, 240, 255)), (0.74, (255, 236, 200, 255))],
                    hi=[(0.40, (255, 250, 190, 255)), (0.56, (255, 214, 40, 255)), (0.74, (255, 150, 0, 255))],
                    key=[(0.40, (255, 196, 80, 255)), (0.58, (255, 128, 0, 255)), (0.74, (214, 64, 0, 255))],
                    glow={"hi": (255, 150, 0)}, line_shadow=True, accent=(255, 140, 0)),
    "pop_box": dict(font=WINFONT("ariblk.ttf"), font_hi=FONT("Khand-Bold.ttf"), upper=True, stroke="0x000000",
                    stroke_w=8, shadow=True, grow=1.04, gap=0.13, plain="0xFFFFFF", key="0x2BE4FF",
                    hi="0xFFFFFF", box=(255, 214, 0), box_text="0x111111", accent=(255, 214, 0), thumb_tilt=-3),
    "fire": dict(font=WINFONT("impact.ttf"), font_hi=FONT("YatraOne-Regular.ttf"), upper=True, stroke="0x000000",
                 stroke_w=7, grow=1.18, gap=0.12, plain="0xFFFFFF",
                 hi=[(0.40, (255, 255, 255, 255)), (0.74, (255, 236, 200, 255))],
                 key=[(0.40, (255, 226, 60, 255)), (0.58, (255, 140, 0, 255)), (0.74, (235, 50, 0, 255))],
                 glow={"hi": (255, 110, 0)}, line_shadow=True, accent=(255, 100, 0)),
    "storybook": dict(font=FONT("Kalam-Bold.ttf"), stroke="0x3A1670", stroke_w=10, shadow=True, grow=1.16, gap=0.11,
                      plain="0xFFFFFF", hi="0xFFE84A", key="0xFF8AD8", accent=(160, 90, 255), thumb_tilt=-3),
    "clean": dict(font=WINFONT("NirmalaB.ttf"), stroke="0x000000", stroke_w=4, grow=1.06, gap=0.14, line_shadow=True,
                  plain="0xFFFFFF", hi="0xFFFFFF", key="0xFFC107", underline=(255, 193, 7), accent=(255, 193, 7)),
}


def rgba(c, a=255):
    if isinstance(c, str):
        v = int(c[2:], 16)
        return (v >> 16, v >> 8 & 255, v & 255, a)
    return tuple(c[:3]) + (a,)


def style_font(S, text, font=None):
    """An explicit font wins; else the style's Devanagari font for Hindi words, else its font."""
    if font:
        return font
    return S["font_hi"] if S.get("font_hi") and DEVA.search(text) else S["font"]


def word_pad(S, size, kind):
    """Transparent margin caption_word adds on both sides of a glowing word (the line layout takes it off the gap)."""
    return round(size * 0.22) if S.get("glow", {}).get(kind) else 0


def caption_word(text, size, kind, style, font, out, h=CAP_H, base=CAP_BASE, stroke_scale=1.0):
    """kind: 'plain' | 'hi' (word being spoken) | 'key' (always-highlighted keyword). Look: CAP_STYLES[style]."""
    S = CAP_STYLES[style]
    font = style_font(S, text, font)
    if S.get("upper"):
        text = text.upper()
    w = max(1400, round(len(text) * size * 0.95) + 200)
    sw = round(S["stroke_w"] * stroke_scale)
    box = kind == "hi" and S.get("box")
    fill = S["box_text"] if box else S[kind]
    glow = S.get("glow", {}).get(kind)
    under = kind == "hi" and S.get("underline")
    if isinstance(fill, str) and not (box or glow or under):       # flat colour: one drawtext (classic look)
        draw_text_png(text, font, size, fill, out, w=w, h=h, base=base, border=sw, bordercolor=S["stroke"],
                      shadow=S.get("shadow", False))
        return
    # gradient fill through the stroke (royal_gold): stroke-coloured text + outline, fill masked by the glyphs
    st = draw_text_png(text, font, size, S["stroke"], out + ".s.png", w=w, h=h, base=base, border=0 if box else sw,
                       bordercolor=S["stroke"], shadow=False)
    fi = draw_text_png(text, font, size, "0xFFFFFF", out + ".f.png", w=w, h=h, base=base, border=0, shadow=False,
                       crop=False)
    fi = fi.crop((st.info["x0"], 0, st.info["x0"] + st.width, h))
    stops = fill if isinstance(fill, list) else [(0, rgba(fill)), (1, rgba(fill))]
    if (h, base) != (CAP_H, CAP_BASE):           # stops are placed for the caption strip: keep them on the glyphs
        stops = [((base + (p * CAP_H - CAP_BASE) * size / 100) / h, c) for p, c in stops]
    g = vgrad(h, stops).resize(fi.size)
    g.putalpha(ImageChops.multiply(fi.split()[3], g.split()[3]))
    im = st
    im.alpha_composite(g)
    if under:
        y = base + round(size * 0.14)
        ImageDraw.Draw(im).rectangle((0, y, im.width - 1, y + max(6, round(size * 0.08))), fill=rgba(S["underline"]))
    if box:
        px = round(size * 0.2)
        bx = Image.new("RGBA", (im.width + 2 * px, h), (0, 0, 0, 0))
        ImageDraw.Draw(bx).rounded_rectangle((0, base - round(size * 0.92), bx.width - 1, base + round(size * 0.2)),
                                             radius=round(size * 0.16), fill=rgba(S["box"]))
        bx.alpha_composite(im, (px, 0))
        im = bx
    if glow:
        p = word_pad(S, size, kind)
        a = Image.new("L", (im.width + 2 * p, h), 0)
        a.paste(im.split()[3], (p, 0))
        gl = Image.new("RGBA", a.size, (0, 0, 0, 0))
        for r, k in ((size * 0.2, 1.3), (size * 0.07, 1.6)):         # wide soft halo + tight bright core
            halo = Image.new("RGBA", a.size, rgba(glow))
            halo.putalpha(a.filter(ImageFilter.GaussianBlur(r)).point(lambda v, k=k: min(255, int(v * k))))
            gl.alpha_composite(halo)
        gl.alpha_composite(im, (p, 0))
        im = gl
    im.save(out)
    for f in (out + ".s.png", out + ".f.png"):
        os.remove(f)


def compose_line(parts, S, size):
    """parts = [(word image, kind)] -> one caption line (RGBA, CAP_H tall, at most W-80 wide)."""
    gap = round(size * S["gap"])
    pads = [word_pad(S, size, k) for _, k in parts]
    tw = sum(p.width for p, _ in parts) + sum(gap - pads[i] - pads[i + 1] for i in range(len(parts) - 1))
    line = Image.new("RGBA", (tw, CAP_H), (0, 0, 0, 0))
    x = 0
    for i, (p, _) in enumerate(parts):
        line.alpha_composite(p, (x, 0))
        x += p.width + (gap - pads[i] - pads[i + 1] if i + 1 < len(parts) else 0)
    if tw > W - 80:
        line = line.resize((W - 80, round(CAP_H * (W - 80) / tw)), Image.LANCZOS)
    fr = Image.new("RGBA", (W, CAP_H), (0, 0, 0, 0))
    ly = CAP_H - line.height if line.height < CAP_H else 0
    if S.get("line_shadow"):                          # soft drop shadow under the whole line
        sh = Image.new("RGBA", line.size, (0, 0, 0, 255))
        sh.putalpha(line.split()[3].point(lambda v: int(v * 0.6)))
        fr.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)).crop((0, 0, line.width, line.height - 10)),
                           ((W - line.width) // 2 + 2, ly + 10))
    fr.alpha_composite(line, ((W - line.width) // 2, ly))
    return fr


def render_caption_overlay(proj, cfg, A, total):
    """Karaoke captions as a transparent 1080xCAP_H video (caps_overlay.mov) + the hook title as title.png."""
    wd = work_dir(proj)
    cache = os.path.join(wd, "capwords"); os.makedirs(cache, exist_ok=True)
    frames = os.path.join(wd, "capframes"); shutil.rmtree(frames, ignore_errors=True); os.makedirs(frames)
    style = getattr(cfg, "CAP_STYLE", "classic")
    if style not in CAP_STYLES:
        sys.exit(f"unknown CAP_STYLE {style!r}; choose from {', '.join(CAP_STYLES)}")
    S = CAP_STYLES[style]
    font = getattr(cfg, "CAP_FONT_FILE", None)            # None: the style's own font(s)
    size = getattr(cfg, "CAP_SIZE", 80)
    big = round(size * S["grow"])
    key = {bare(k) for k in cfg.KEY}
    chunks = make_chunks(load_words(proj, cfg), cfg)
    states = caption_states(chunks, total)
    spec_of = lambda w2, hi: (w2[0], big if hi else size, "hi" if hi else ("key" if bare(w2[0]) in key else "plain"))

    need = {}
    for s, e, ch, wi in states:
        for wj, w2 in enumerate(ch):
            spec = spec_of(w2, wj == wi)
            need[spec] = os.path.join(cache, hashlib.md5(repr((spec, style, font, S)).encode()).hexdigest()[:12] + ".png")
    todo = [(sp, p) for sp, p in need.items() if not os.path.exists(p)]
    with ThreadPoolExecutor(max(1, (os.cpu_count() or 4))) as ex:
        list(ex.map(lambda j: caption_word(*j[0], style, font, j[1]), todo))
    imgs = {sp: Image.open(p) for sp, p in need.items()}

    blank = os.path.join(frames, "blank.png")
    Image.new("RGBA", (W, CAP_H), (0, 0, 0, 0)).save(blank)
    seq, t = [], 0.0                                     # (png, duration) on the 30 fps grid
    q = lambda x: round(x * FPS) / FPS
    for n, (s, e, ch, wi) in enumerate(states):
        s, e = q(s), q(e)
        if s > t:
            seq.append((blank, s - t))
        specs = [spec_of(w2, wj == wi) for wj, w2 in enumerate(ch)]
        p = os.path.join(frames, f"c{n:04d}.png")
        compose_line([(imgs[sp], sp[2]) for sp in specs], S, size).save(p)
        seq.append((p, e - s)); t = e
    if total > t:
        seq.append((blank, total - t))
    lst = os.path.join(frames, "list.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for p, d in seq:
            f.write(f"file '{os.path.basename(p)}'\nduration {d:.4f}\n")
        f.write(f"file '{os.path.basename(seq[-1][0])}'\n")
    run(["-f", "concat", "-safe", "0", "-i", "list.txt", "-vf", f"fps={FPS},format=rgba", "-t", f"{total:.3f}",
         "-c:v", "qtrle", os.path.join(wd, "caps_overlay.mov")], cwd=frames)
    return os.path.join(wd, "caps_overlay.mov"), render_title(cfg, wd)


def render_title(cfg, wd, layers=None):
    """Hook title -> title.png (1080x480): line 1 white, line 2 red (classic) / gold (royal) / the look's key colour."""
    style = getattr(cfg, "CAP_STYLE", "classic")
    S = CAP_STYLES[style]
    font = getattr(cfg, "CAP_FONT_FILE", None)
    l1, l2 = (re.sub(r"\{[^}]*\}", "", x) for x in cfg.TITLE)
    p1, p2 = os.path.join(wd, "title_l1.png"), os.path.join(wd, "title_l2.png")
    s1, s2 = getattr(cfg, "TITLE_SIZE", 150), getattr(cfg, "TITLE2_SIZE", 112)
    if style in ("classic", "royal_gold"):
        # line 1 is Impact for Latin; a Hindi line 1 gets the look's Devanagari font (Impact has no Devanagari)
        hi1 = bool(DEVA.search(l1)) and not getattr(cfg, "TITLE_FONT_FILE", None)
        f1 = getattr(cfg, "TITLE_FONT_FILE", None) or (font or S["font"] if hi1 else WINFONT("impact.ttf"))
        # Devanagari reads smaller than Impact at the same size and its matras reach higher: bigger, taller canvas
        a = draw_text_png(l1, f1, round(s1 * 1.15) if hi1 else s1, "0xFFFFFF", p1, w=2000,
                          h=300 if hi1 else 260, base=240 if hi1 else 200, border=8)
        if style == "royal_gold":
            caption_word(l2, s2, "hi", style, font or S["font"], p2)
            b = Image.open(p2)
            b = b.crop((0, 60, b.width, CAP_H))            # same baseline (200) as the 260 px line-1 canvas
        else:
            b = draw_text_png(l2, font or S["font"], s2, "0xFF3B3B", p2, w=2000, h=260, base=200, border=8)
        y1, y2 = (-40, 185) if hi1 else (0, 165)           # line-1 baseline stays at 200 in the title canvas
    else:                                                  # the look's own fonts: line 1 plain, line 2 keyword colour
        latin = lambda t: getattr(cfg, "TITLE_FONT_FILE", None) or (S.get("title_font") if not DEVA.search(t) else None)
        caption_word(l1, s1, "plain", style, latin(l1) or font, p1, stroke_scale=1.2)
        caption_word(l2, s2, "key", style, font, p2, stroke_scale=1.2)
        b1 = round(s1 * 1.02)                              # line-1 baseline inside the 480 px title canvas
        a, b = Image.open(p1), Image.open(p2)
        if b1 < CAP_BASE:
            a = a.crop((0, CAP_BASE - b1, a.width, CAP_H))
        y1, y2 = max(0, b1 - CAP_BASE), b1 + round(s2 * 1.12) - CAP_BASE
    ti = Image.new("RGBA", (W, 480), (0, 0, 0, 0))
    for im, y0 in ((a, y1), (b, y2)):
        if im.width > W - 60:
            im = im.resize((W - 60, round(im.height * (W - 60) / im.width)), Image.LANCZOS)
        ti.alpha_composite(im, ((W - im.width) // 2, y0))
        if layers is not None:
            layers.append((im, y0))
    ti.save(os.path.join(wd, "title.png"))
    return os.path.join(wd, "title.png")


# ---------------------------------------------------------------- hook (first HOOK_LEN s)
# HOOK_FX = "punch" (default): every title line slams in (big -> overshoot -> settle, line 2 a beat after line 1)
# over a dark top shade that makes it read on any footage, a slow push while it holds, and every cut in the hook
# gets a punch-in zoom. HOOK_FX = "plain": the old soft fade-in title, no shade, no punch.
HOOK_LEN = 3.4


def hook_fx(cfg):
    return getattr(cfg, "HOOK_FX", "punch") != "plain"


def ease_out_back(x, k=2.2):
    x = min(1.0, max(0.0, x)) - 1
    return 1 + (k + 1) * x ** 3 + k * x ** 2


def render_hook_overlay(cfg, wd, layers):
    """Hook overlay -> hook.mov (1080 x ~TITLE_Y+640, alpha, HOOK_LEN s): dark top shade + the title lines in
    `layers` [(RGBA, y in the 480 px title canvas)] slamming in. layers = [] -> the shade alone (ASS titles)."""
    ty = getattr(cfg, "TITLE_Y", 60)
    hh = (ty + 480 + 160) // 2 * 2
    dark = getattr(cfg, "HOOK_SHADE", 0.62)                 # 0 = no shade
    v = np.linspace(0, 1, hh)
    col = (dark * 255 * (1 - v * v * (3 - 2 * v))).astype(np.float32)   # smoothstep: darkest at the top
    shade = np.zeros((hh, W, 4), np.uint8)
    d = os.path.join(wd, "hookframes"); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    n = round(HOOK_LEN * FPS)
    for f in range(n):
        t = f / FPS
        out = min(1.0, (HOOK_LEN - t) / 0.25)
        shade[..., 3] = (col * min(1.0, t / 0.12) * out).astype(np.uint8)[:, None]
        fr = Image.fromarray(shade, "RGBA")
        for k, (im, y0) in enumerate(layers):
            x = (t - 0.16 * k) / 0.3
            if x <= 0:
                continue
            s = (1 + 0.6 * (1 - ease_out_back(x))) * (1 + 0.04 * t / HOOK_LEN)
            w, h = max(1, round(im.width * s)), max(1, round(im.height * s))
            sim = im.resize((w, h), Image.BILINEAR)
            a = min(1.0, x / 0.3) * out
            if a < 1:
                sim.putalpha(sim.split()[3].point(lambda p: int(p * a)))
            x0, y0_ = round(W / 2 - w / 2), round(ty + y0 + im.height / 2 - h / 2)
            cl, ct = max(0, -x0), max(0, -y0_)                # alpha_composite needs a box inside the frame
            fr.alpha_composite(sim.crop((cl, ct, min(w, W - x0), min(h, hh - y0_))), (x0 + cl, y0_ + ct))
        fr.save(os.path.join(d, f"h{f:04d}.png"), compress_level=1)
    mov = os.path.join(wd, "hook.mov")
    run(["-framerate", str(FPS), "-i", "h%04d.png", "-c:v", "qtrle", "-pix_fmt", "argb", mov], cwd=d)
    return mov


# Progress bars (BAR_STYLE). "classic" is drawn by ffmpeg; the others are a full-width PNG that slides in from the
# left: colour stops left -> right (the right end rides the playhead), height, soft glow, head colour (None = none).
BARS = {
    "saffron_glow": dict(stops=[(255, 170, 40), (255, 50, 0)], h=22, glow=True, head=(255, 255, 255)),
    "blood": dict(stops=[(70, 0, 0), (225, 12, 12)], h=14, glow=True, head=(255, 120, 110)),
    "neon_cyan": dict(stops=[(0, 90, 255), (0, 235, 255)], h=10, glow=True, head=(255, 255, 255)),
    "diya": dict(stops=[(255, 120, 0), (255, 214, 80)], h=16, glow=True, head=(255, 255, 230)),
    "yellow": dict(stops=[(255, 214, 0), (255, 214, 0)], h=16, glow=False, head=(255, 255, 255)),
    "fire": dict(stops=[(255, 40, 0), (255, 140, 0), (255, 220, 60)], h=16, glow=True, head=(255, 255, 255)),
    "rainbow": dict(stops=[(255, 90, 160), (255, 190, 40), (90, 220, 120), (60, 170, 255), (170, 110, 255)], h=18,
                    glow=False, head=(255, 255, 255)),
    "white_thin": dict(stops=[(255, 255, 255), (255, 255, 255)], h=8, glow=False, head=None),
}


def make_bar_png(cfg, wd):
    """BAR_STYLE = "classic" (thin red, drawn by ffmpeg) or a name in BARS (saffron_glow: saffron -> red towards the
    playhead, soft glow, white head)."""
    name = getattr(cfg, "BAR_STYLE", "classic")
    if name == "classic":
        return None
    if name not in BARS:
        sys.exit(f"unknown BAR_STYLE {name!r}; choose from classic, {', '.join(BARS)}")
    B = BARS[name]
    bh, gh = B["h"], 70
    t, xs = np.linspace(0, 1, W), np.linspace(0, 1, len(B["stops"]))
    row = np.stack([np.interp(t, xs, [c[i] for c in B["stops"]]) for i in range(3)] + [np.full(W, 255)],
                   axis=1).astype(np.uint8)
    g = Image.fromarray(np.repeat(row[None], bh, axis=0), "RGBA")
    im = Image.new("RGBA", (W, gh), (0, 0, 0, 0))
    if B["glow"]:
        lay = Image.new("RGBA", (W, gh), (0, 0, 0, 0)); lay.alpha_composite(g, (0, 0))
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(14)))
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5)))
    im.alpha_composite(g, (0, 0))
    if B["head"]:
        ImageDraw.Draw(im).rectangle((W - 4, 0, W - 1, bh - 1), fill=rgba(B["head"]))
    p = os.path.join(wd, "bar.png"); im.save(p)
    return p


def final_pass(proj, cfg, A, video, total):
    wd = work_dir(proj)
    ass = os.path.join(wd, "caps.ass")
    build_ass(proj, cfg, A, ass)
    img = image_captions(cfg)
    if img:
        capvid, titlepng = render_caption_overlay(proj, cfg, A, total)
    fx = hook_fx(cfg)
    if fx:                                                 # image looks: animated title + shade; ASS: shade only
        layers = []
        if img:
            render_title(cfg, wd, layers)
        hookmov = render_hook_overlay(cfg, wd, layers)
    barpng = make_bar_png(cfg, wd)
    barin = (6 if img else 4) + (1 if fx and not img else 0)
    hkin = 5 if img else 4
    logo_src = cli_opt("--logo") or getattr(cfg, "LOGO", "auto")
    if logo_src in (None, "auto") and os.path.exists(os.path.join(wd, "logo_round.png")):
        logo = os.path.join(wd, "logo_round.png")
    else:
        logo = prepare_logo(resolve_asset(proj, logo_src, "logos"), os.path.join(wd, "logo_round.png"),
                            os.path.join(wd, "logo_check.png"))["file"]
    music = resolve_asset(proj, cli_opt("--music") or getattr(cfg, "MUSIC", "auto"), "music")
    mprof = A["music"] if os.path.abspath(A["music"]["file"]) == os.path.abspath(music) else music_profile(music)
    off = getattr(cfg, "MUSIC_OFFSET", "auto")
    if off in (None, "auto"):
        off = max(0.0, mprof["intense_start"] - cfg.CLIMAX)
    vol = getattr(cfg, "MUSIC_VOLUME", 0.42)
    size = getattr(cfg, "LOGO_SIZE", 190)
    cx, cy = A["_logo_center"]
    lx, ly = round(cx - size / 2), round(cy - size / 2)
    voice = os.path.join(proj, A["voice"]["file"])
    final = output_path(proj, cfg)
    print(f"final pass: logo {os.path.basename(logo)} @({lx},{ly}) {size}px | music {os.path.basename(music)} "
          f"from {off:.1f}s vol {vol} | {total:.2f}s", flush=True)
    fc = (
        f"[0:v]setpts=N/{FPS}/TB[g0];"
        + (f"[{hkin}:v]format=rgba,setpts=PTS-STARTPTS[hk];[g0][hk]overlay=x=0:y=0:eof_action=pass:format=auto[g];"
           if fx and not img else "[g0]null[g];") +
        f"[g]subtitles='caps.ass':fontsdir='{FONTS_DIR}'{'[c0]' if img else '[c]'};"
        + (f"[c0][4:v]overlay=x=0:y={getattr(cfg, 'CAPTION_Y', 1330) - CAP_BASE + round(0.35 * getattr(cfg, 'CAP_SIZE', 80))}"
           f":format=auto[c1];" if img else "") +
        (f"[5:v]format=rgba,setpts=PTS-STARTPTS[ti];[c1][ti]overlay=x=0:y=0:eof_action=pass:format=auto[c];"
         if img and fx else
         f"[5:v]format=rgba,fade=t=in:st=0:d=0.15:alpha=1,fade=t=out:st=3.15:d=0.25:alpha=1[ti];"
         f"[c1][ti]overlay=x=0:y={getattr(cfg, 'TITLE_Y', 60)}:enable='lt(t,3.4)':format=auto[c];" if img else "") +
        (f"[{barin}:v]format=rgba[bar];[c][bar]overlay=x='-w+w*t/{total}':y=0:format=auto[pb];" if barpng else
           f"color=c=0xE53935:s={W}x12:r={FPS}:d={total}[bar];"
           f"[c][bar]overlay=x='-w+w*t/{total}':y=0:shortest=1[pb];") +
        f"[1:v]scale={size}:{size}:flags=lanczos,format=rgba[lg];"
        f"[pb][lg]overlay=x={lx}:y={ly}:eof_action=repeat:format=auto,format=yuv420p[v];"
        f"[2:a]aformat=channel_layouts=stereo:sample_rates=48000,volume={getattr(cfg, 'VOICE_GAIN', 1.7)},"
        f"highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,apad,atrim=0:{total},asplit=2[vo][key];"
        f"[3:a]aformat=channel_layouts=stereo:sample_rates=48000,atrim=start={off:.2f},asetpts=PTS-STARTPTS,"
        f"atrim=0:{total},volume={vol},afade=t=in:d=0.4,afade=t=out:st={total - 2.2:.2f}:d=2.2[mus];"
        "[mus][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[duck];"
        f"[vo][duck]amix=inputs=2:duration=longest:normalize=0,atrim=0:{total},"
        "loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    )
    enc = "best" if "--best" in sys.argv else getattr(cfg, "ENCODE", "fast")
    if enc not in ENCODE:
        sys.exit(f"ENCODE = {enc!r}: use one of {', '.join(ENCODE)}")
    tmp = os.path.join(wd, "final_tmp.mp4")
    extra = (["-i", capvid] + (["-i", hookmov] if fx else ["-loop", "1", "-t", "3.5", "-i", titlepng]) if img
             else (["-i", hookmov] if fx else []))
    if barpng:
        extra += ["-loop", "1", "-t", f"{total + 0.5:.2f}", "-i", barpng]
    run(["-reinit_filter", "0", "-i", "video.mp4", "-loop", "1", "-i", logo, "-i", voice, "-stream_loop", "-1", "-i", music]
        + extra + ["-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", str(total),
         "-c:v", "libx264"] + ENCODE[enc] + ["-profile:v", "high", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "final_tmp.mp4"], cwd=wd)
    os.replace(tmp, final)
    json.dump({"music": music, "music_offset": off, "logo": logo, "logo_xy": [lx, ly], "logo_size": size,
               "logo_center": [cx, cy], "total": total}, open(os.path.join(wd, "last_build.json"), "w"), indent=1)
    print("done", final)


# ---------------------------------------------------------------- thumbnail
THUMB_POS = {"top": 440, "middle": 860, "bottom": 1230}     # centre of the headline block (Shorts UI covers the bottom)
# THUMB_LAYOUT: how the frames are arranged (frames used): hero 1, collage 3, split 2, circle 2, panels 3, poster 1
THUMB_LAYOUTS = ("hero", "collage", "split", "circle", "panels", "poster")


def text_block(lines, cfg, wd, tag, width=W - 90, sizes=(170, 205), ribbon=False):
    """Thumbnail headline: every line but the last in the plain colour, the last in the keyword colour (with the
    look's glow) or, with ribbon, plain on a slanted bar of the accent colour; each fitted to `width`, stacked,
    tilted by the look's thumb_tilt. -> RGBA image."""
    style = getattr(cfg, "CAP_STYLE", "classic")
    S = CAP_STYLES[style]
    font = getattr(cfg, "THUMB_FONT_FILE", None) or getattr(cfg, "CAP_FONT_FILE", None)
    lines = [x for x in lines if x]
    ims = []
    for i, text in enumerate(lines):
        last = i == len(lines) - 1
        size = getattr(cfg, "THUMB_SIZE", sizes[1] if last else sizes[0])
        f = font or (S.get("title_font") if not last and not DEVA.search(text) else None)
        out = os.path.join(wd, f"thumb_{tag}_l{i}.png")
        caption_word(text, size, "key" if last and not ribbon else "plain", style, f, out, h=480, base=340,
                     stroke_scale=max(1.0, size / 85))
        im = Image.open(out)
        rows = np.nonzero(np.asarray(im)[..., 3].max(axis=1) > 8)[0]
        im = im.crop((0, int(rows[0]), im.width, int(rows[-1]) + 1)) if rows.size else im
        if last and ribbon:
            sk = 34
            rb = Image.new("RGBA", (im.width + 70 + 2 * sk, im.height + 36), (0, 0, 0, 0))
            ImageDraw.Draw(rb).polygon([(sk, 0), (rb.width, 0), (rb.width - sk, rb.height), (0, rb.height)],
                                       fill=rgba(S.get("accent", (255, 214, 0))))
            rb.alpha_composite(im, ((rb.width - im.width) // 2, 18))
            im = rb
        if im.width > width:
            im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
        ims.append(im)
        os.remove(out)
    gap = 14
    blk = Image.new("RGBA", (max(i.width for i in ims), sum(i.height for i in ims) + gap * (len(ims) - 1)), (0, 0, 0, 0))
    y = 0
    for im in ims:
        blk.alpha_composite(im, ((blk.width - im.width) // 2, y)); y += im.height + gap
    tilt = S.get("thumb_tilt", 0)
    return blk.rotate(tilt, Image.BICUBIC, expand=True) if tilt else blk


def thumb_grade(frame):
    """Punchier than the video grade: contrast, colour, sharpening."""
    from PIL import ImageEnhance
    im = frame.convert("RGB").resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.12)
    im = ImageEnhance.Color(im).enhance(1.15)
    return im.filter(ImageFilter.UnsharpMask(radius=3, percent=80, threshold=2)).convert("RGBA")


def crop_to(im, w, h, cy=0.42, ymax=H, zoom=1.0):
    """A w x h piece of a frame (as large as fits / zoom), centred horizontally and at cy of the height, never
    reaching below ymax (keeps the AI watermark out of insets)."""
    s = min(im.width / w, ymax / h) / zoom
    cw, ch = round(w * s), round(h * s)
    x0 = (im.width - cw) // 2
    y0 = min(max(0, round(im.height * cy - ch / 2)), ymax - ch)
    return im.crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h), Image.LANCZOS)


def card(img, border=14, color=(255, 255, 255), angle=0, radius=26):
    """A photo card: rounded border, soft shadow, rotated."""
    w, h = img.width + 2 * border, img.height + 2 * border
    m = 50                                                   # room for the shadow
    c = Image.new("RGBA", (w + 2 * m, h + 2 * m), (0, 0, 0, 0))
    sh = Image.new("L", c.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((m + 10, m + 16, m + w + 10, m + h + 16), radius=radius, fill=170)
    c.putalpha(sh.filter(ImageFilter.GaussianBlur(16)))
    ImageDraw.Draw(c).rounded_rectangle((m, m, m + w - 1, m + h - 1), radius=radius, fill=rgba(color))
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, img.width - 1, img.height - 1), radius=max(4, radius - border), fill=255)
    pic = img.convert("RGBA")
    pic.putalpha(mask)
    c.alpha_composite(pic, (m + border, m + border))
    return c.rotate(angle, Image.BICUBIC, expand=True) if angle else c


def glow_line(im, pts, color, width):
    """A glowing accent line (split seam)."""
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).line(pts, fill=rgba(color), width=width)
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(width * 1.5)))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(width * 0.5)))
    ImageDraw.Draw(im).line(pts, fill=(255, 255, 255, 255), width=max(3, width // 3))


def arrow(im, start, tip, color=(255, 40, 40), sw=34, hw=96, hl=90):
    """A fat arrow with a white outline from start to tip."""
    sx, sy, tx, ty = *start, *tip
    L = math.hypot(tx - sx, ty - sy)
    ux, uy = (tx - sx) / L, (ty - sy) / L
    nx, ny = -uy, ux
    def poly(e):
        hx, hy = tx - ux * (hl - e), ty - uy * (hl - e)
        a, b = sw / 2 + e, hw / 2 + e
        return [(sx - ux * e + nx * a, sy - uy * e + ny * a), (hx + nx * a, hy + ny * a), (hx + nx * b, hy + ny * b),
                (tx + ux * e * 1.6, ty + uy * e * 1.6), (hx - nx * b, hy - ny * b), (hx - nx * a, hy - ny * a),
                (sx - ux * e - nx * a, sy - uy * e - ny * a)]
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.polygon(poly(8), fill=(255, 255, 255, 255))
    d.polygon(poly(0), fill=rgba(color))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh.putalpha(lay.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v: v * 0.6))
    im.alpha_composite(sh, (8, 10))
    im.alpha_composite(lay)


def layout_base(layout, fr, acc, wm_y):
    """The picture part of a thumbnail. fr = graded 1080x1920 RGBA frames (best first, at least one).
    -> (image, headline centre y, darken behind the headline, ribbon headline)"""
    f = lambda i: fr[i % len(fr)]
    ymax = max(800, wm_y - 80)
    if layout == "hero":
        return f(0).copy(), None, True, False
    if layout == "collage":                       # hero frame + two tilted photo cards
        im = f(0).copy()
        for i, (x, y, a) in enumerate(((20, 1150, 7), (560, 1230, -6))):
            c = card(crop_to(f(i + 1), 420, 540, cy=0.4, ymax=ymax, zoom=1.35), angle=a)
            im.alpha_composite(c, (x, y))
        return im, None, True, False
    if layout == "split":                         # two frames, slanted glowing seam, headline on the seam
        im = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        im.alpha_composite(crop_to(f(1), W, 1040, cy=0.45, ymax=ymax), (0, H - 1040))
        top = crop_to(f(0), W, 1060, cy=0.36, ymax=ymax)
        m = Image.new("L", (W, 1060), 0)
        ImageDraw.Draw(m).polygon([(0, 0), (W, 0), (W, 900), (0, 1060)], fill=255)
        top.putalpha(m)
        im.alpha_composite(top)
        glow_line(im, [(-10, 1062), (W + 10, 898)], acc, 16)
        return im, 980, True, False
    if layout == "circle":                        # blurred background, zoomed circle inset, arrow
        im = f(1).filter(ImageFilter.GaussianBlur(10))
        im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 110)))
        d, cx, cy = 760, W // 2, 1130
        pic = crop_to(f(0), d, d, cy=0.36, ymax=ymax, zoom=1.7)
        mk = Image.new("L", (d, d), 0)
        ImageDraw.Draw(mk).ellipse((0, 0, d - 1, d - 1), fill=255)
        pic.putalpha(mk)
        ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ring).ellipse((cx - d // 2 - 18, cy - d // 2 - 18, cx + d // 2 + 18, cy + d // 2 + 18),
                                     fill=rgba(acc))
        im.alpha_composite(ring.filter(ImageFilter.GaussianBlur(30)))
        im.alpha_composite(ring)
        im.alpha_composite(pic, (cx - d // 2, cy - d // 2))
        r = d // 2 + 30
        arrow(im, (1000, 640), (round(cx + r * 0.68), round(cy - r * 0.74)))
        return im, 420, False, False
    if layout == "panels":                        # three vertical strips, ribbon headline across the middle
        g, pw = 14, (W - 28) // 3
        im = Image.new("RGBA", (W, H), rgba(acc))
        for i in range(3):
            im.alpha_composite(crop_to(f(i), pw, H, cy=0.45, ymax=ymax), (i * (pw + g), 0))
        return im, 900, True, True
    if layout == "poster":                        # framed photo on a blurred, tinted backdrop
        im = f(0).resize((W // 8, H // 8)).resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
        tint = Image.new("RGBA", (W, H), rgba(acc, 0))
        tint.putalpha(Image.fromarray(np.linspace(40, 150, H)[:, None].repeat(W, 1).astype(np.uint8)))
        im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 120)))
        im.alpha_composite(tint)
        c = card(crop_to(f(0), 920, 1180, cy=0.42, ymax=ymax), border=12, color=acc, radius=34)
        im.alpha_composite(c, ((W - c.width) // 2, 660))
        return im, 360, False, True
    sys.exit(f"unknown THUMB_LAYOUT {layout!r}; choose from {', '.join(THUMB_LAYOUTS)}")


def remove_watermark(frame, wm, r=64):
    """Paint the AI watermark out of a frame (the thumbnail has no logo over it)."""
    import cv2
    a = np.asarray(frame.convert("RGB").resize((W, H), Image.LANCZOS)).copy()
    m = np.zeros((H, W), np.uint8)
    cv2.circle(m, (round(wm[0]), round(wm[1])), r, 255, -1)
    return Image.fromarray(cv2.inpaint(a, m, 9, cv2.INPAINT_TELEA))


def make_thumb(frames, cfg, lines, wd, tag, badge="", pos=None, logo=None, layout="hero", wm_y=H - 190, wm=None):
    """A 1080x1920 thumbnail from clean frames (best first): the layout's picture, dark band + accent glow behind a
    big headline in the look's colours, optional badge pill. wm = watermark point: painted out of the frames;
    logo = (png, xy, size) only with THUMB_LOGO = True."""
    S = CAP_STYLES[getattr(cfg, "CAP_STYLE", "classic")]
    acc = S.get("accent", (255, 214, 0))
    fr = [thumb_grade(remove_watermark(x, wm) if wm else x) for x in frames]
    im, yc, band, ribbon = layout_base(layout, fr, acc, wm_y)
    if yc is None or (pos and layout in ("hero", "collage", "panels")):
        yc = THUMB_POS.get(pos or "top", THUMB_POS["top"])
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    shade = 0.5 * np.clip((ys - 1480) / 440, 0, 1)                      # Shorts title / channel row
    shade += 0.45 * np.clip(np.hypot((xs - W / 2) / (W * 0.62), (ys - H * 0.5) / (H * 0.6)) - 0.55, 0, 1)
    if band:
        shade += 0.6 * np.exp(-((ys - yc) / 430) ** 2)                  # dark band behind the headline
    dark = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dark.putalpha(Image.fromarray((np.clip(shade, 0, 0.85) * 255).astype(np.uint8)))
    im.alpha_composite(dark)
    glow = Image.new("RGBA", (W, H), rgba(acc, 0))
    ga = Image.new("L", (W, H), 0)
    ImageDraw.Draw(ga).ellipse((60, yc - 260, W - 60, yc + 260), fill=90)
    glow.putalpha(ga.filter(ImageFilter.GaussianBlur(110)))
    im.alpha_composite(glow)
    blk = text_block(lines, cfg, wd, tag, ribbon=ribbon)
    by = max(40, yc - blk.height // 2)
    if badge:                                                          # pill above the headline
        bc = rgba(acc)
        dark_txt = 0.299 * bc[0] + 0.587 * bc[1] + 0.114 * bc[2] > 150
        t = draw_text_png(badge, style_font(S, badge), 64, "0x111111" if dark_txt else "0xFFFFFF",
                          os.path.join(wd, f"thumb_{tag}_badge.png"), w=1600, h=140, base=100, border=0, shadow=False)
        rows = np.nonzero(np.asarray(t)[..., 3].max(axis=1))[0]
        t = t.crop((0, int(rows[0]), t.width, int(rows[-1]) + 1)) if rows.size else t
        pill = Image.new("RGBA", (t.width + 64, t.height + 40), (0, 0, 0, 0))
        ImageDraw.Draw(pill).rounded_rectangle((0, 0, pill.width - 1, pill.height - 1), radius=pill.height // 2, fill=bc)
        pill.alpha_composite(t, (32, 20))
        pill = pill.rotate(S.get("thumb_tilt", 0), Image.BICUBIC, expand=True)
        py = max(30, by - pill.height - 26)
        im.alpha_composite(pill, ((W - pill.width) // 2, py))
        by = max(by, py + pill.height + 26)
        os.remove(os.path.join(wd, f"thumb_{tag}_badge.png"))
    im.alpha_composite(blk, ((W - blk.width) // 2, by))
    if logo:
        path, (lx, ly), size = logo
        im.alpha_composite(Image.open(path).convert("RGBA").resize((size, size), Image.LANCZOS), (lx, ly))
    return im.convert("RGB")


def save_jpg(im, path):
    """JPEG under YouTube's 2 MB thumbnail limit."""
    for q in (93, 88, 82, 75):
        im.save(path, quality=q, optimize=True)
        if os.path.getsize(path) < 2_000_000:
            return path
    return path


def frame_score(a):
    """Thumbnail appeal of a small RGB frame: sharp, contrasty, colourful, detail in the centre, not too dark."""
    f = a.astype(np.float32)
    g = f.mean(axis=2)
    lap = np.abs(4 * g[1:-1, 1:-1] - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:])
    h, w = lap.shape
    centre = lap[int(h * 0.18):int(h * 0.7), int(w * 0.2):int(w * 0.8)].mean() / (lap.mean() + 1e-3)
    rg, yb = f[..., 0] - f[..., 1], 0.5 * (f[..., 0] + f[..., 1]) - f[..., 2]
    colour = np.hypot(rg.std(), yb.std()) + 0.3 * np.hypot(rg.mean(), yb.mean())
    light = -abs(g.mean() - 115) / 40
    return dict(sharp=float(lap.mean()), contrast=float(g.std()), colour=float(colour), centre=float(centre),
                light=float(light))


def grab_rgb(path, t, w, h):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{max(0, t):.3f}", "-i", path, "-frames:v", "1",
                        "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    a = np.frombuffer(r.stdout, np.uint8)
    return a[: w * h * 3].reshape(h, w, 3) if a.size >= w * h * 3 else None


def thumb_path(proj, cfg):
    base, _ = os.path.splitext(output_path(proj, cfg))
    d, n = os.path.split(base)
    return os.path.join(d, n.replace("Final_Short", "Thumbnail") if "Final_Short" in n else n + "_thumbnail") + ".jpg"


def cmd_thumb(proj):
    """Thumbnail.jpg next to Final_Short.mp4, from the cleanest, most striking frames of the rendered shots (no
    captions on them), in every layout (_work/thumb_<layout>.jpg + thumb_options.jpg); THUMB_LAYOUT picks the one
    copied to Thumbnail.jpg. Config: THUMB_TEXT, THUMB_LAYOUT, THUMB_FRAMES, THUMB_POS, THUMB_BADGE, THUMB_LOGO,
    THUMB_DIR (a folder, relative to the project, that also gets every layout + the chosen thumbnail).
    --layout <name>, --frame <seconds> (main frame), --pos top|middle|bottom."""
    A, cfg = prepare(proj)
    wd = work_dir(proj)
    shots = expand_shots(cfg, A)
    lst = os.path.join(wd, "list.txt")
    segs = ([os.path.join(wd, ln.split("'")[1]) for ln in open(lst, encoding="utf-8") if ln.startswith("file")]
            if os.path.exists(lst) else [])
    if len(segs) != len(shots) or not all(os.path.exists(s) for s in segs):
        sys.exit("thumb needs the rendered shots of the current SHOTS: run build first")
    cands = []                                         # (shot index, time inside the shot)
    for s in shots:
        d = s["o1"] - s["o0"]
        last = s["i"] == len(shots) - 1
        for f in ((0.15, 0.35) if last else (0.4, 0.7)):   # skip the flash at the start and the final fade
            cands.append((s["i"], d * f))
    with ThreadPoolExecutor(max(2, (os.cpu_count() or 4))) as ex:
        smalls = list(ex.map(lambda c: grab_rgb(segs[c[0]], c[1], 216, 384), cands))
    rows = [(c, frame_score(a)) for c, a in zip(cands, smalls) if a is not None]
    if not rows:
        sys.exit("could not read frames from the rendered shots")
    z = {k: np.array([r[1][k] for r in rows]) for k in rows[0][1]}
    z = {k: np.argsort(np.argsort(v)) / max(1, len(v) - 1) for k, v in z.items()}   # ranks: dust/particles can't win
    wts = dict(sharp=0.2, contrast=0.25, colour=0.2, centre=0.15, light=0.2)
    score = sum(wts[k] * z[k] for k in wts)
    # main frame = the opening shot (house style: the strongest close-up), the best-scoring other shots after it
    best, seen = [(0, max(0.25, (shots[0]["o1"] - shots[0]["o0"]) * 0.5))], {0}
    for i in np.argsort(-score):
        c = rows[i][0]
        if c[0] not in seen:
            best.append(c); seen.add(c[0])
        if len(best) == 3:
            break
    at = lambda t: next(((s["i"], t - s["o0"]) for s in shots if s["o0"] <= t < s["o1"]),
                        (shots[-1]["i"], shots[-1]["o1"] - shots[-1]["o0"] - FADE_OUT - 0.1))
    pins = [float(x) for x in getattr(cfg, "THUMB_FRAMES", None) or []]
    one = cli_opt("--frame") or getattr(cfg, "THUMB_FRAME", None)
    if one is not None:
        pins = [float(one)] + pins[1:]
    if pins:                                           # moments of the video chosen by hand, best frames after them
        best = [at(t) for t in pins] + [b for b in best if b[0] not in {at(t)[0] for t in pins}]
        best = best[:3]
    frames = []
    for n, (si, t) in enumerate(best, 1):
        png = os.path.join(wd, f"thumb_frame_{n}.png")
        run(["-ss", f"{t:.3f}", "-i", segs[si], "-frames:v", "1", png])
        frames.append(Image.open(png).convert("RGB"))
        os.remove(png)
    lines = getattr(cfg, "THUMB_TEXT", None) or cfg.TITLE
    lines = (lines,) if isinstance(lines, str) else tuple(lines)
    lb = os.path.join(wd, "last_build.json")
    logo, wm = None, A["_logo_center"]
    if os.path.exists(lb):
        j = json.load(open(lb, encoding="utf-8"))
        wm = j.get("logo_center", wm)
        if getattr(cfg, "THUMB_LOGO", False) and os.path.exists(j.get("logo", "")):
            logo = (j["logo"], j["logo_xy"], j["logo_size"])
    lay = cli_opt("--layout") or getattr(cfg, "THUMB_LAYOUT", "collage")
    if lay not in THUMB_LAYOUTS:
        sys.exit(f"THUMB_LAYOUT {lay!r}: choose from {', '.join(THUMB_LAYOUTS)}")
    pos = cli_opt("--pos") or getattr(cfg, "THUMB_POS", None)
    opts = {}
    for name in THUMB_LAYOUTS:
        im = make_thumb(frames, cfg, lines, wd, name, getattr(cfg, "THUMB_BADGE", ""), pos, logo, name, wm[1], wm)
        opts[name] = save_jpg(im, os.path.join(wd, f"thumb_{name}.jpg"))
    gallery([(Image.open(p), name + ("  <- Thumbnail" if name == lay else ""), f"--layout {name}")
             for name, p in opts.items()], os.path.join(wd, "thumb_options.jpg"), cols=6, tw=270)
    out = thumb_path(proj, cfg)
    shutil.copyfile(opts[lay], out)
    used = ", ".join(f"{shots[si]['src']} @{shots[si]['o0'] + t:.1f}s" for si, t in best)
    print(f"thumbnail {out}  (layout {lay}; frames {used}; text {' / '.join(lines)})\n"
          f"  all layouts: {os.path.join(wd, 'thumb_options.jpg')}  (thumb --layout <name>)")
    tdir = getattr(cfg, "THUMB_DIR", None)            # keep every layout of this look in its own folder
    if tdir:
        tdir = tdir if os.path.isabs(tdir) else os.path.join(proj, tdir)
        os.makedirs(tdir, exist_ok=True)
        for name, p in opts.items():
            shutil.copyfile(p, os.path.join(tdir, f"thumb_{name}.jpg"))
        shutil.copyfile(os.path.join(wd, "thumb_options.jpg"), os.path.join(tdir, "thumb_options.jpg"))
        shutil.copyfile(opts[lay], os.path.join(tdir, os.path.basename(out)))
        print(f"  thumbnail folder: {tdir}  ({len(opts)} layouts + thumb_options.jpg + {os.path.basename(out)})")


# ---------------------------------------------------------------- style references
# sample texts for the reference images: preset -> {lang: (title, caption [(word, kind)], thumbnail text, badge)}
STYLE_SAMPLES = {
    "classic": {"en": (("KULDHARA", "THE VANISHED VILLAGE"), [("IN", "plain"), ("1825,", "key"), ("VANISHED", "hi")],
                       ("GONE IN", "ONE NIGHT"), "")},
    "royal": {"en": (("MUGHAL", "THE LAST EMPEROR"), [("IN", "plain"), ("1857,", "key"), ("DELHI", "hi")],
                     ("THE LAST", "EMPEROR"), "TRUE STORY")},
    "hindi_royal": {"hi": (("SHAMPOO", "शैम्पू का असली राज़"), [("साके", "key"), ("दीन", "key"), ("ने", "plain"),
                                                               ("बनाया", "hi")], ("SHAMPOO", "भारत की देन"), "सच्ची कहानी")},
    "horror": {"en": (("THE HAUNTED", "WELL"), [("NOBODY", "plain"), ("CAME", "hi"), ("BACK", "key")],
                      ("DON'T GO", "INSIDE"), "TRUE STORY"),
               "hi": (("BHANGARH", "रात का सच"), [("उस", "plain"), ("रात", "key"), ("कोई", "hi"), ("नहीं", "plain")],
                      ("मत जाना", "अंदर!"), "सच्ची घटना")},
    "mystery": {"en": (("THE BERMUDA", "TRIANGLE"), [("SHIPS", "plain"), ("VANISHED", "hi"), ("1945", "key")],
                       ("WHERE DID", "THEY GO?"), "UNSOLVED"),
                "hi": (("BERMUDA", "गायब जहाज़"), [("1945", "key"), ("में", "plain"), ("जहाज़", "hi"), ("गायब", "key")],
                       ("कहाँ गए", "ये जहाज़?"), "अनसुलझा रहस्य")},
    "mythology": {"en": (("HANUMAN", "THE GREAT LEAP"), [("HANUMAN", "key"), ("LEAPT", "hi"), ("ACROSS", "plain")],
                         ("HANUMAN'S", "GREAT LEAP"), "RAMAYAN"),
                  "hi": (("HANUMAN", "समुद्र की छलांग"), [("हनुमान", "key"), ("जी", "plain"), ("ने", "plain"),
                                                          ("छलांग", "hi")], ("हनुमान जी की", "महा छलांग"), "रामायण")},
    "facts": {"en": (("YOUR BRAIN", "IS ON FIRE"), [("YOUR", "plain"), ("BRAIN", "hi"), ("USES", "plain"),
                                                    ("20%", "key")], ("YOUR BRAIN", "USES 20%"), "FACT #7"),
              "hi": (("BRAIN", "दिमाग के राज़"), [("आपका", "plain"), ("दिमाग", "hi"), ("20%", "key"), ("ऊर्जा", "plain")],
                     ("दिमाग का", "20% राज़"), "रोचक तथ्य")},
    "motivation": {"en": (("NEVER", "GIVE UP"), [("HE", "plain"), ("FAILED", "hi"), ("1000", "key"), ("TIMES", "plain")],
                          ("FAILED 1000", "TIMES"), "REAL STORY"),
                   "hi": (("NEVER GIVE UP", "हार मत मानो"), [("उसने", "plain"), ("1000", "key"), ("बार", "plain"),
                                                              ("हारा", "hi")], ("1000 बार हारा", "फिर भी जीता"), "सच्ची कहानी")},
    "story": {"en": (("THE CLEVER", "LITTLE FOX"), [("the", "plain"), ("clever", "key"), ("fox", "hi"),
                                                    ("smiled", "plain")], ("THE CLEVER", "FOX"), "MORAL STORY"),
              "hi": (("CLEVER FOX", "चालाक लोमड़ी"), [("चालाक", "key"), ("लोमड़ी", "hi"), ("मुस्कुराई", "plain")],
                     ("चालाक", "लोमड़ी"), "नैतिक कहानी")},
    "documentary": {"en": (("THE AMAZON", "LUNGS OF THE EARTH"), [("THE", "plain"), ("AMAZON", "key"),
                                                                   ("BREATHES", "hi")], ("THE AMAZON", "IS DYING"), ""),
                    "hi": (("AMAZON", "धरती के फेफड़े"), [("अमेज़न", "key"), ("का", "plain"), ("जंगल", "hi"),
                                                        ("साँस", "plain")], ("अमेज़न", "खतरे में"), "")},
}
REF_DIR = os.path.join(KIT, "references")


def graded_bg(src, grade, out):
    run(["-i", src, "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},{grade}",
         "-frames:v", "1", out])
    return Image.open(out).convert("RGBA")


def style_frame(bg, preset, lang, title, caption, wd, tag):
    """One frame of a look (title, half-filled progress bar, a caption line with a keyword and the spoken word)."""
    import types
    cfg = apply_preset(types.SimpleNamespace(STYLE_PRESET=preset, TITLE=title, KEY=[]), preset, lang)
    if not hasattr(cfg, "CAP_STYLE"):
        cfg.CAP_STYLE = "classic"
    S = CAP_STYLES[cfg.CAP_STYLE]
    im = graded_bg(bg, getattr(cfg, "GRADE", GRADE), os.path.join(wd, f"{tag}_bg.png"))
    bar = make_bar_png(cfg, wd)
    if bar:
        im.alpha_composite(Image.open(bar).crop((round(W * 0.45), 0, W, 70)), (0, 0))   # 55 % played
    else:
        ImageDraw.Draw(im).rectangle((0, 0, round(W * 0.55), 11), fill=(229, 57, 53, 255))
    tp = render_title(cfg, wd)
    im.alpha_composite(Image.open(tp), (0, getattr(cfg, "TITLE_Y", 60)))
    size = getattr(cfg, "CAP_SIZE", 80)
    parts = []
    for i, (word, kind) in enumerate(caption):
        p = os.path.join(wd, f"{tag}_w{i}.png")
        caption_word(word, round(size * S["grow"]) if kind == "hi" else size, kind, cfg.CAP_STYLE, None, p)
        parts.append((Image.open(p), kind))
    line = compose_line(parts, S, size)
    im.alpha_composite(line, (0, getattr(cfg, "CAPTION_Y", 1330) - CAP_BASE + round(0.35 * size)))
    for f in os.listdir(wd):
        if f.startswith(tag + "_") or f.startswith("title_l") or f in ("bar.png",):
            os.remove(os.path.join(wd, f))
    return im.convert("RGB"), cfg


def gallery(tiles, out, cols=5, tw=324):
    """tiles = [(image, label, sublabel)] -> one labelled contact sheet."""
    from PIL import ImageFont
    th = round(tw * 16 / 9)
    rows = math.ceil(len(tiles) / cols)
    sheet = Image.new("RGB", (cols * (tw + 12) + 12, rows * (th + 78) + 12), (16, 16, 18))
    d = ImageDraw.Draw(sheet)
    try:
        f1, f2 = ImageFont.truetype(WINFONT("ariblk.ttf"), 22), ImageFont.truetype(WINFONT("arial.ttf"), 15)
    except OSError:
        f1 = f2 = ImageFont.load_default()
    for i, (im, label, sub) in enumerate(tiles):
        x, y = 12 + i % cols * (tw + 12), 12 + i // cols * (th + 78)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x, y + th + 6), label, font=f1, fill=(255, 255, 255))
        d.text((x, y + th + 36), sub[:44], font=f2, fill=(170, 170, 170))
        d.text((x, y + th + 54), sub[44:88], font=f2, fill=(170, 170, 170))
    sheet.save(out, quality=88)


def cmd_styles(args):
    """styles                       list the looks (STYLE_PRESET), what each is for, and the reference images
       styles --render [--bg img]   re-render references/ (every look in English and Hindi + thumbnails)
       styles <project>             every look on the project's own footage, title and captions
                                    -> <project>/_work/style_previews.jpg"""
    def ref(preset, lang, kind="styles"):
        return os.path.join(REF_DIR, kind, f"{preset}_{lang}.jpg")
    proj = next((a for a in args if not a.startswith("--") and os.path.isdir(a)), None)
    if "--render" not in args and not proj:
        print("looks (STYLE_PRESET = ...)  - reference images in", REF_DIR)
        for p in PRESETS:
            pr = dict(PRESETS[p])
            langs = [l for l in ("en", "hi") if os.path.exists(ref(p, l))]
            print(f"  {p:<12} {PRESET_USE.get(p, ''):<72} captions {pr.get('CAP_STYLE', 'classic'):<10} "
                  f"bar {pr.get('BAR_STYLE', 'classic'):<12} thumb {pr.get('THUMB_LAYOUT', ''):<8} "
                  f"refs: {', '.join(langs) or '-'}")
        for g in ("style_gallery_en.jpg", "style_gallery_hi.jpg", "thumbnail_gallery.jpg", "thumbnail_layouts_en.jpg",
                  "thumbnail_layouts_hi.jpg"):
            if os.path.exists(os.path.join(REF_DIR, g)):
                print("  ", os.path.join(REF_DIR, g))
        return
    if proj:                                          # the looks on this project's footage
        proj = os.path.abspath(proj)
        A, wd = load_analysis(proj), work_dir(proj)
        lang = project_lang(proj)
        cfgp = os.path.join(proj, "short_config.py")
        cfg = load_config(proj) if os.path.exists(cfgp) else None
        src = (os.path.join(proj, next(iter(A["photos"].values()))["file"]) if A["photos"] else None)
        if not src:
            c = next(iter(A["clips"].values()))
            src = os.path.join(wd, "style_bg.png")
            run(["-ss", f"{c['dur'] / 2:.2f}", "-i", os.path.join(proj, c["file"]), "-frames:v", "1", src])
        bg = cli_opt("--bg") or src
        title = tuple(cfg.TITLE) if cfg and getattr(cfg, "TITLE", None) else ("YOUR TITLE", "GOES HERE")
        key = {bare(k) for k in (cfg.KEY if cfg else [])}
        chunks = make_chunks(load_words(proj, cfg), cfg) if cfg else []
        words = chunks[min(1, len(chunks) - 1)] if chunks else None
        tiles = []
        tmp = os.path.join(wd, "styleprev"); os.makedirs(tmp, exist_ok=True)
        for p in PRESETS:
            if p == "classic" and lang != "en":
                continue
            samp = STYLE_SAMPLES.get(p, {}).get(lang) or next(iter(STYLE_SAMPLES.get(p, {}).values()), None)
            cap = ([(w[0], "hi" if i == 1 else ("key" if bare(w[0]) in key else "plain")) for i, w in enumerate(words)]
                   if words else samp[1])
            im, _ = style_frame(bg, p, lang, title, cap, tmp, p)
            tiles.append((im, p, PRESET_USE.get(p, "")))
        shutil.rmtree(tmp, ignore_errors=True)
        out = os.path.join(wd, "style_previews.jpg")
        gallery(tiles, out)
        print("style previews", out)
        return
    bg = cli_opt("--bg") or os.path.join(REF_DIR, "_bg.jpg")
    if not os.path.exists(bg):
        sys.exit(f"no background image {bg}: give one with --bg <image>")
    bgs = [bg] + [f for f in (os.path.join(REF_DIR, "_bg2.jpg"), os.path.join(REF_DIR, "_bg3.jpg")) if os.path.exists(f)]
    tmp = os.path.join(REF_DIR, "_tmp"); os.makedirs(tmp, exist_ok=True)
    for kind in ("styles", "thumbnails"):
        os.makedirs(os.path.join(REF_DIR, kind), exist_ok=True)
    tiles = {"en": [], "hi": []}
    thumbs = []
    for p, by_lang in STYLE_SAMPLES.items():
        for lang, (title, cap, ttext, badge) in by_lang.items():
            im, cfg = style_frame(bg, p, lang, title, cap, tmp, f"{p}_{lang}")
            save_jpg(im.resize((720, 1280), Image.LANCZOS), ref(p, lang))
            tiles[lang].append((im, p, PRESET_USE.get(p, "")))
            frames = [graded_bg(b, getattr(cfg, "GRADE", GRADE), os.path.join(tmp, f"tb{i}.png"))
                      for i, b in enumerate(bgs)]
            th = make_thumb(frames, cfg, ttext, tmp, f"{p}_{lang}", badge, layout=cfg.THUMB_LAYOUT)
            save_jpg(th.resize((720, 1280), Image.LANCZOS), ref(p, lang, "thumbnails"))
            thumbs.append((th, f"{p} ({lang})", f"layout {cfg.THUMB_LAYOUT}: {PRESET_USE.get(p, '')}"))
            if (p, lang) in (("mystery", "en"), ("mythology", "hi")):     # every layout in one look
                lays = []
                for lay in THUMB_LAYOUTS:
                    t = make_thumb(frames, cfg, ttext, tmp, f"{p}_{lang}_{lay}", badge, layout=lay)
                    lays.append((t, lay, f"THUMB_LAYOUT = \"{lay}\""))
                    if lang == "en":
                        save_jpg(t.resize((720, 1280), Image.LANCZOS),
                                 os.path.join(REF_DIR, "thumbnails", f"layout_{lay}.jpg"))
                gallery(lays, os.path.join(REF_DIR, f"thumbnail_layouts_{lang}.jpg"), cols=6, tw=270)
            print(f"  {p} {lang}", flush=True)
    for lang in ("en", "hi"):
        gallery(tiles[lang], os.path.join(REF_DIR, f"style_gallery_{lang}.jpg"))
    gallery(thumbs, os.path.join(REF_DIR, "thumbnail_gallery.jpg"), cols=6, tw=270)
    shutil.rmtree(tmp, ignore_errors=True)
    print("reference images in", REF_DIR)


# ---------------------------------------------------------------- verify
def cmd_verify(proj):
    A, cfg = prepare(proj)
    wd = work_dir(proj)
    lb = json.load(open(os.path.join(wd, "last_build.json"), encoding="utf-8"))
    final = output_path(proj, cfg)
    total = lb["total"]
    ok = True
    info = probe(final)
    fd = float(info["format"]["duration"])
    vs = next(s for s in info["streams"] if s["codec_type"] == "video")
    au = next(s for s in info["streams"] if s["codec_type"] == "audio")
    vd, ad = float(vs.get("duration", fd)), float(au.get("duration", fd))
    print(f"duration file {fd:.3f}  video {vd:.3f}  audio {ad:.3f}  target {total:.3f}")
    if max(abs(fd - total), abs(vd - total), abs(ad - total)) > 0.08:
        ok = False; print("  FAIL lengths differ")
    print(f"video {vs['width']}x{vs['height']} {vs['r_frame_rate']} {vs['pix_fmt']} {vs['codec_name']}  "
          f"audio {au['codec_name']} {au['sample_rate']}Hz {int(au.get('bit_rate', 0)) // 1000}k")
    if (vs["width"], vs["height"], vs["r_frame_rate"]) != (W, H, "30/1"):
        ok = False; print("  FAIL video format")
    cx, cy = lb["logo_center"]
    box = 300
    x0, y0 = int(cx - box / 2), int(cy - box / 2)
    x0, y0 = min(max(0, x0), W - box), min(max(0, y0), H - box)
    n = 12
    corner = f"fps=2,crop={box}:{box}:{x0}:{y0},scale=150:150"
    sheet = f"select='not(mod(n\\,{int(total * FPS / n)}))',scale=270:480,tile=6x2:padding=4"

    def strip(src, with_sheet):                      # one decode per video: corner strip (+ the frame sheet)
        fc = f"[0:v]split[a][b];[a]{corner}[c];[b]{sheet}[s]" if with_sheet else f"[0:v]{corner}[c]"
        out = ["-map", "[s]", "-frames:v", "1", "-y", os.path.join(wd, "verify_sheet.jpg")] if with_sheet else []
        return subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", src, "-filter_complex", fc, "-map", "[c]",
                               "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"] + out, capture_output=True).stdout
    ex = ThreadPoolExecutor(3)                       # loudness + the two videos decode at the same time
    loud = ex.submit(subprocess.run, ["ffmpeg", "-nostdin", "-hide_banner", "-i", final, "-vn", "-af",
                                      "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    strips = {"pre": ex.submit(strip, os.path.join(wd, "video.mp4"), False), "final": ex.submit(strip, final, True)}
    r = loud.result()
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])
    tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)[-1])
    print(f"loudness {I:.1f} LUFS  true peak {tp:.1f} dBTP")
    if abs(I + 14) > 1.0 or tp > -1.0:
        ok = False; print("  FAIL loudness")
    vlen = float(probe(os.path.join(wd, "video.mp4"))["format"]["duration"])
    print(f"concatenated shots {vlen:.3f}s")
    if abs(vlen - total) > 0.05:
        ok = False; print("  FAIL shot timeline does not match the voiceover length")
    # geometry: every source's watermark must land inside the logo
    rad = lb["logo_size"] / 2
    worst = 0
    for kind, key in (("clip", "clips"), ("photo", "photos")):
        for a, c in A[key].items():
            _, _, _, _, ox, oy = geometry(c, kind, cfg, A)
            sc = max(W / c["w"], H / c["h"]) * (VIDEO_OVERSCAN if kind == "clip" else 1.0) * 1.15   # at max zoom
            d = math.dist((ox, oy), (cx, cy)) + c["wm_radius"] * sc
            worst = max(worst, d)
            if d > rad * 0.9:
                ok = False; print(f"  FAIL watermark of {a} reaches {d:.0f}px from logo centre (logo r={rad:.0f})")
    print(f"watermark worst-case reach {worst:.0f}px inside logo radius {rad:.0f}px")
    # corner strips (decoded above, the frame sheet with them)
    rx, ry = cx - x0, cy - y0
    cols = 12
    for k, name, ring in (("pre", "verify_corner_prelogo.jpg", True), ("final", "verify_corner_final.jpg", False)):
        fr = np.frombuffer(strips[k].result(), np.uint8).reshape(-1, 150, 150, 3)          # 2 fps
        sheet = Image.new("RGB", (cols * 152, math.ceil(len(fr) / cols) * 152), "black")
        k = 150 / box
        for i, f in enumerate(fr):
            t = Image.fromarray(f)
            if ring:
                ImageDraw.Draw(t).ellipse(((rx - rad) * k, (ry - rad) * k, (rx + rad) * k, (ry + rad) * k),
                                          outline="lime", width=2)
            sheet.paste(t, (i % cols * 152, i // cols * 152))
        sheet.save(os.path.join(wd, name), quality=88)
    print(f"look at {wd}\\verify_sheet.jpg, verify_corner_prelogo.jpg (sparkle inside green ring), verify_corner_final.jpg")
    print("ALL CHECKS PASSED" if ok else "SOME CHECKS FAILED")


# ---------------------------------------------------------------- voiceover (Gemini TTS, Google AI Studio free tier)
TTS_API = "https://generativelanguage.googleapis.com/v1beta"
TTS_MODELS = ["gemini-3.8-flash-tts", "gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts"]  # tried in order
TTS_VOICES = {"Bodi": "Default for Shorts (gemini-3.8-flash-tts)", "Charon": "Informative", "Algenib": "Gravelly", "Gacrux": "Mature", "Orus": "Firm", "Kore": "Firm",
              "Alnilam": "Firm", "Iapetus": "Clear", "Erinome": "Clear", "Rasalgethi": "Informative",
              "Sadaltager": "Knowledgeable", "Schedar": "Even", "Enceladus": "Breathy", "Fenrir": "Excitable",
              "Puck": "Upbeat", "Zephyr": "Bright", "Autonoe": "Bright", "Leda": "Youthful", "Aoede": "Breezy",
              "Callirrhoe": "Easy-going", "Umbriel": "Easy-going", "Algieba": "Smooth", "Despina": "Smooth",
              "Laomedeia": "Upbeat", "Achernar": "Soft", "Pulcherrima": "Forward", "Achird": "Friendly",
              "Zubenelgenubi": "Casual", "Vindemiatrix": "Gentle", "Sadachbia": "Lively", "Sulafat": "Warm"}
TTS_VOICE = "Bodi"
TTS_STYLE = {"en": "a gripping YouTube Shorts storyteller: deep, confident, cinematic documentary voice, energetic "
                   "but clear, slightly fast pace, dramatic pauses at the key moments",
             "hi": "a gripping YouTube Shorts storyteller in natural Hindi (Hindustani) pronunciation: deep, confident, "
                   "cinematic documentary voice, energetic but clear, slightly fast pace, dramatic pauses at the key "
                   "moments"}
TTS_FLAGS = ("--speaker", "--style", "--model")     # tts options analyze passes on when it makes the voiceover
TTS_CHUNK = 1500                # characters per request; a Short's script is usually one request
TTS_MINUTE_WAITS = 6            # per-minute 429s waited out before a model is taken as out for the day
LANG_NAMES = {code: word for word, code in LANG_WORDS.items() if len(word) > 3}   # hi -> hindi, en -> english


def gemini_key():
    p = os.path.join(KIT, "gemini_key.txt")
    k = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    for f in (p, p + ".txt"):                          # Notepad with hidden extensions saves gemini_key.txt.txt
        if not k and os.path.exists(f):
            k = open(f, encoding="utf-8-sig").read().strip()
    if not k:
        sys.exit(f"no Gemini API key: make a free one at https://aistudio.google.com/apikey and paste it into {p}"
                 " (or set GEMINI_API_KEY)")
    return k


def find_scripts(proj):
    """Voiceover scripts in the project: .txt files named *script* / *voice* / *narrat* or with a language word."""
    fs = sorted(f for f in os.listdir(proj) if f.lower().endswith(".txt") and os.path.isfile(os.path.join(proj, f)))
    return [f for f in fs if any(w in f.lower() for w in ("script", "voice", "narrat")) or name_lang(f)]


def read_script(path):
    """Script text: '#' lines are notes (not spoken), blank lines separate paragraphs."""
    lines = [l.rstrip() for l in open(path, encoding="utf-8-sig") if not l.lstrip().startswith("#")]
    paras = re.split(r"\n\s*\n", "\n".join(lines))
    return "\n\n".join(re.sub(r"\s+", " ", p).strip() for p in paras if p.strip())


def script_lang(text):
    return "hi" if len(re.findall(r"[ऀ-ॿ]", text)) > len(re.findall(r"[A-Za-z]", text)) else "en"


def split_script(text, n=TTS_CHUNK):
    parts, cur = [], ""
    for s in re.split(r"(?<=[.!?।॥])\s+|\n\s*\n", text):
        s = s.strip()
        if not s:
            continue
        if cur and len(cur) + len(s) + 1 > n:
            parts.append(cur)
            cur = s
        else:
            cur = f"{cur} {s}".strip()
    return parts + ([cur] if cur else [])


def tts_request(api, model, text, voice, style):
    """(url, body) for the newer Interactions API or the classic generateContent API."""
    if api == "interactions":
        return f"{TTS_API}/interactions", {
            "model": model,
            "input": [{"type": "user_input", "content": [{"type": "text", "text": text, "annotations": [
                {"type": "speech_metadata", "style": style}]}]}],
            "response_format": {"type": "audio"},
            "generation_config": {"speech_config": [{"voice": voice}]}}
    return f"{TTS_API}/models/{model}:generateContent", {
        "contents": [{"parts": [{"text": f"Read this aloud as {style}:\n\n{text}"}]}],
        "generationConfig": {"responseModalities": ["AUDIO"],
                             "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}


def http_post(url, body, key):
    import urllib.error, urllib.request
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json",
                                                                  "x-goog-api-key": key})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return 200, json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode("utf-8", "replace"))
        except Exception:
            return e.code, {}
    except urllib.error.URLError as e:
        sys.exit(f"cannot reach Google ({e.reason}): check the internet connection")


def find_audio(resp):
    """(bytes, mime) of the last audio part anywhere in the response (both APIs), else None."""
    import base64
    found = []

    def walk(o):
        if isinstance(o, dict):
            mime = str(o.get("mimeType") or o.get("mime_type") or "")
            if isinstance(o.get("data"), str) and len(o["data"]) > 100 and ("audio" in mime or o.get("type") == "audio"):
                found.append((base64.b64decode(o["data"]), mime))
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(resp)
    return found[-1] if found else None


def save_tts_wav(data, mime, out):
    if data[:4] == b"RIFF":
        open(out, "wb").write(data)
        return
    import wave                                            # headerless L16 PCM (16-bit LE mono)
    m = re.search(r"rate=(\d+)", mime)
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(int(m.group(1)) if m else 24000)
        w.writeframes(data)


def tts_chunk(text, voice, style, key, models, out, state):
    """One request -> out.wav. Falls back over models/APIs (free-tier quota is per model) and waits on rate limits.
    state['ok'] remembers the (model, api) that worked so later chunks go straight there."""
    import time
    tries = ([state["ok"]] if state.get("ok") else []) + [(m, a) for m in models for a in (
        ("generate", "interactions") if "2.5" in m else ("interactions", "generate")) if (m, a) != state.get("ok")]
    why = []
    for model, api in tries:
        if model in state.setdefault("dead", set()):
            continue
        url, body = tts_request(api, model, text, voice, style)
        for attempt in range(TTS_MINUTE_WAITS + 1):
            code, resp = http_post(url, body, key)
            err = resp.get("error", {}) if isinstance(resp, dict) else {}
            msg = str(err.get("message", ""))[:300]
            if code == 200:
                audio = find_audio(resp)
                if audio:
                    save_tts_wav(*audio, out)
                    state["ok"] = (model, api)
                    return model
                msg = "no audio in the reply"
                if attempt < 1:
                    continue
                break
            if code in (401, 403) or "API key" in msg:
                sys.exit(f"Gemini refused the API key ({code}): {msg}\n-> check gemini_key.txt / GEMINI_API_KEY")
            if code == 429:
                daily = "per day" in msg.lower() or "PerDay" in json.dumps(err) or "limit: 0" in msg
                wait = re.search(r'"retryDelay":\s*"(\d+)', json.dumps(err))
                # a per-minute limit is waited out (Google says how long); only the daily quota moves on to the next
                # model, so the day's requests on this model are all used
                if not daily and attempt < TTS_MINUTE_WAITS:
                    s = max(int(wait.group(1)) + 2 if wait else 0, 20 * (attempt + 1))
                    print(f"    {model}: rate limit, waiting {s} s", flush=True)
                    time.sleep(s)
                    continue
                state["dead"].add(model)              # free quota used up for today: try the next model
            break
        why.append(f"{model} ({api}): {code} {msg}")
    hint = (f"\n-> the voice {voice} exists only on some models (Bodi: gemini-3.8-flash-tts); --speaker Algenib "
            "works on all of them" if any("voice" in w.lower() for w in why) else "")
    sys.exit("text-to-speech failed:\n  " + "\n  ".join(why) +
             "\n-> free-tier quota resets daily; --model <id> picks another model" + hint)


def cmd_tts(args):
    """tts <project> [--script f.txt] [--speaker Charon] [--style "..."] [--model id] [--fresh] [--force]
       tts --voices                  list the prebuilt voices
    Reads script_hindi.txt / script_english.txt (any .txt named *script*/*voice* or with a language word; the
    language is read from the text) and writes voiceover_<language>.wav next to it, ready for analyze."""
    if "--voices" in args:
        for i, (v, d) in enumerate(TTS_VOICES.items(), 1):
            print(f"  {i:2}. {v:<14} {d}" + ("   (default)" if v == TTS_VOICE else ""))
        return
    opt = lambda n: args[args.index(n) + 1] if n in args and args.index(n) + 1 < len(args) else None
    flags = TTS_FLAGS + ("--script", "--lang")
    pos = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] not in flags)]
    if not pos:
        sys.exit(cmd_tts.__doc__)
    proj = os.path.abspath(pos[0])
    scripts = [opt("--script")] if opt("--script") else find_scripts(proj)
    if not scripts:
        sys.exit(f"no script in {proj}: save the voiceover text as script_hindi.txt / script_english.txt there")
    voice = opt("--speaker") or TTS_VOICE
    voice = next((v for v in TTS_VOICES if v.lower() == voice.lower()), voice)
    models = [opt("--model")] if opt("--model") else TTS_MODELS
    key = None                                          # asked for only when something is not cached
    td = os.path.join(work_dir(proj), "tts")
    os.makedirs(td, exist_ok=True)
    made_p = os.path.join(td, "made.json")
    made = json.load(open(made_p, encoding="utf-8")) if os.path.exists(made_p) else {}
    state = {}
    for sc in scripts:
        path = sc if os.path.isabs(sc) else os.path.join(proj, sc)
        if not os.path.isfile(path):
            sys.exit(f"script not found: {sc}")
        text = read_script(path)
        if not text:
            sys.exit(f"{sc} is empty")
        lang = opt("--lang") or script_lang(text)
        style = opt("--style") or TTS_STYLE.get(lang, TTS_STYLE["en"])
        out = os.path.join(proj, f"voiceover_{LANG_NAMES.get(lang, lang)}.wav")
        name = os.path.basename(out)
        rec = made.get(name)
        rec = rec.get("md5") if isinstance(rec, dict) else rec          # older made.json kept only the md5
        if os.path.exists(out) and rec != hashlib.md5(open(out, "rb").read()).hexdigest() and "--force" not in args:
            sys.exit(f"{name} exists and was not made by tts (a real recording?): move it away or pass --force")
        parts = split_script(text)
        print(f"{os.path.basename(path)}: {lang}, {len(text)} chars, {len(parts)} request(s), voice {voice}", flush=True)
        wavs = []
        for i, part in enumerate(parts, 1):
            h = hashlib.md5(f"{voice}|{style}|{part}".encode()).hexdigest()[:16]
            w = os.path.join(td, f"{h}.wav")
            if os.path.exists(w) and "--fresh" not in args:
                print(f"  [{i}/{len(parts)}] cached", flush=True)
            else:
                print(f"  [{i}/{len(parts)}] generating ...", flush=True)
                key = key or gemini_key()
                print(f"  [{i}/{len(parts)}] done with {tts_chunk(part, voice, style, key, models, w, state)}", flush=True)
            wavs.append(w)
        # join the parts with a short breath, trim silence at both ends, 48 kHz mono 16-bit
        ins = sum((["-i", w] for w in wavs), [])
        gap = "aevalsrc=0:s=24000:d=0.35"
        fg = "".join(f"[{i}:a]aresample=24000,aformat=channel_layouts=mono[a{i}];" for i in range(len(wavs)))
        seq = "".join(f"[a{i}]" + (f"[g{i}]" if i < len(wavs) - 1 else "") for i in range(len(wavs)))
        fg += "".join(f"{gap}[g{i}];" for i in range(len(wavs) - 1))
        fg += (f"{seq}concat=n={2 * len(wavs) - 1}:v=0:a=1,silenceremove=start_periods=1:start_threshold=-50dB,"
               "areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
               "apad=pad_dur=0.15,aresample=48000[out]")
        run(ins + ["-filter_complex", fg, "-map", "[out]", "-c:a", "pcm_s16le", out])
        made[name] = {"md5": hashlib.md5(open(out, "rb").read()).hexdigest(), "script": os.path.relpath(path, proj)}
        json.dump(made, open(made_p, "w", encoding="utf-8"), indent=1)
        dur = float(probe(out)["format"]["duration"])
        print(f"  -> {out}  ({dur:.1f} s)")
    if sys.argv[1:2] != ["analyze"]:                    # analyze carries on by itself
        print("listen to it; then: python shortkit.py analyze \"" + proj + "\"" +
              (" --each" if len(scripts) > 1 else ""))


# ---------------------------------------------------------------- setup
def cmd_doctor():
    """Check everything shortkit needs; prints one line per item and how to fix what is missing."""
    ok = True

    def line(good, what, fix=""):
        nonlocal ok
        ok &= good
        print(f"  {'OK  ' if good else 'MISSING'}  {what}" + ("" if good else f"   -> {fix}"))

    print(f"shortkit at {KIT}")
    for exe in ("ffmpeg", "ffprobe"):
        line(bool(shutil.which(exe)), exe, "install ffmpeg (gyan.dev full build) and add its bin folder to PATH")
    if shutil.which("ffmpeg"):
        v = subprocess.run(["ffmpeg", "-hide_banner", "-version"], capture_output=True, text=True).stdout
        line("--enable-libharfbuzz" in v, "ffmpeg with libharfbuzz (Hindi captions)", "use the gyan.dev *full* build")
        line("--enable-libass" in v, "ffmpeg with libass (English captions)", "use the gyan.dev *full* build")
    for mod, pip in (("numpy", "numpy"), ("PIL", "pillow"),
                     ("scenedetect", "scenedetect"), ("torchaudio", "torch torchaudio")):
        line(importlib.util.find_spec(mod) is not None, f"python package {pip}", f"python -m pip install {pip}")
    for f in ("impact.ttf", "ariblk.ttf", "arial.ttf", "NirmalaB.ttf"):
        line(os.path.exists(os.path.join("C:/Windows/Fonts", f)), f"Windows font {f}", "install the font")
    for f in sorted({S[k] for S in CAP_STYLES.values() for k in ("font", "font_hi", "title_font") if S.get(k)}):
        line(os.path.exists(f), f"font {os.path.relpath(f, KIT) if f.startswith(KIT) else f}",
             "copy it back into assets/fonts" if f.startswith(KIT) else "install the font")
    rp = remotion_paths()
    rok = bool(rp) and os.path.exists(rp["cli"]) and os.path.exists(rp["browser"])
    print(f"  {'OK  ' if rok else 'optional'}  Remotion {REMOTION_VERSION} (global) for transitions"
          + ("" if rok else "   -> installed by the first build (needs Node 18+ / npm); TRANSITIONS = \"cut\" builds without"))
    has_sh = importlib.util.find_spec("cactus") is not None
    print(f"  {'OK  ' if has_sh else 'optional'}  cactus-compute (Shruti transcriber for a voiceover without a script)"
          + ("" if has_sh else "   -> python -m pip install cactus-compute"))
    line(bool(library("music")), f"{len(library('music'))} tracks in assets/music", "drop .mp3 files into assets/music")
    line(bool(library("logos")), "logo in assets/logos", "put your logo PNG into assets/logos")
    has_key = bool(os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
                   or any(os.path.exists(os.path.join(KIT, f)) for f in ("gemini_key.txt", "gemini_key.txt.txt")))
    print(f"  {'OK  ' if has_key else 'optional'}  Gemini API key for `tts` voiceovers" +
          ("" if has_key else "   -> free key from https://aistudio.google.com/apikey into gemini_key.txt"))
    print("READY" if ok else "fix the MISSING lines above")


SKILL_TARGETS = [("Claude Code", os.path.join("~", ".claude", "skills")),
                 ("Antigravity", os.path.join("~", ".gemini", "config", "skills"))]
ANTIGRAVITY_NOTE = os.path.join(KIT, "antigravity_note.md")   # tool mapping appended to Antigravity copies
OLD_AG_MARK = ".installed-by-toolkit-antigravity"      # marker of the retired Flowkit-era Antigravity installs
OLD_SKILLS = ("make-short", "make-short-hindi", "warrior-flow-promt", "angrezi-adda-word-explainer")   # retired skills; install removes only its own copies
SKILL_MARK = "<!-- installed by shortkit install -->"


def folder_skills():
    """Extra skills kept as folders in <kit>/skill/<name>/ (SKILL.md + references/), e.g. jigyasa-facts-short."""
    sd = os.path.join(KIT, "skill")
    return sorted(n for n in os.listdir(sd) if os.path.exists(os.path.join(sd, n, "SKILL.md")))


def install_folder_skill(app, base, name):
    """Copy <kit>/skill/<name>/ to <base>/<name>/ with {KIT} filled in every .md (Antigravity copies also get the
    tool mapping from <kit>/antigravity_note.md). A copy that was not made by install (hand-copied earlier) is
    moved to <kit>/_old_skills first; our own earlier install is replaced."""
    dst = os.path.join(base, name)
    sk = os.path.join(dst, "SKILL.md")
    ours = (os.path.exists(sk) and SKILL_MARK in open(sk, encoding="utf-8").read()) or \
        os.path.exists(os.path.join(dst, OLD_AG_MARK))
    if os.path.isdir(dst) and not ours:
        bak = os.path.join(KIT, "_old_skills", app.replace(" ", "_"), name)
        shutil.rmtree(bak, ignore_errors=True)
        shutil.move(dst, bak)
        print(f"  {app}: moved old skill {name} -> {bak}")
    shutil.rmtree(dst, ignore_errors=True)
    src_dir = os.path.join(KIT, "skill", name)
    for root, _, files in os.walk(src_dir):
        out = os.path.join(dst, os.path.relpath(root, src_dir))
        os.makedirs(out, exist_ok=True)
        for f in files:
            if not f.endswith(".md"):
                shutil.copy2(os.path.join(root, f), out)
                continue
            t = open(os.path.join(root, f), encoding="utf-8").read().replace("{KIT}", KIT)
            if f == "SKILL.md" and root == src_dir:
                if app == "Antigravity" and os.path.exists(ANTIGRAVITY_NOTE):
                    t = t.rstrip() + "\n" + open(ANTIGRAVITY_NOTE, encoding="utf-8").read().rstrip()
                t = t.rstrip() + "\n\n" + SKILL_MARK + "\n"
            open(os.path.join(out, f), "w", encoding="utf-8").write(t)
    print(f"  {app}: installed {sk}")


def cmd_install():
    """Install the kit's folder skills (skill/<name>/, i.e. jigyasa-facts-short) for Claude Code and Antigravity with
    this kit's path filled in. Our own copies of retired skills (OLD_SKILLS) are removed. Re-run after moving the kit."""
    for app, base in SKILL_TARGETS:
        base = os.path.expanduser(base)
        if not os.path.isdir(os.path.dirname(base)):
            print(f"  {app}: not installed ({os.path.dirname(base)} missing), skipped")
            continue
        for name in folder_skills():
            install_folder_skill(app, base, name)
    for base in [b for _, b in SKILL_TARGETS]:     # retired skills: remove only our own copies
        for name in OLD_SKILLS:
            sk = os.path.join(os.path.expanduser(base), name, "SKILL.md")
            if os.path.exists(sk) and SKILL_MARK in open(sk, encoding="utf-8").read():
                shutil.rmtree(os.path.dirname(sk))
                print(f"  removed retired skill {os.path.dirname(sk)}")
    print("done. Open a new Claude Code or Antigravity chat and type /jigyasa-facts-short (or: make a Jigyasa Short about Kuldhara)")
    print("      or /jigyasa-promo-short (or: promo Short for Kailash mountain from D:\\Jigyasa\\Kailash\\_dk\\flow)")


# ---------------------------------------------------------------- scan (batch mode of jigyasa-facts-short)
JUNK = {"desktop.ini", "thumbs.db", ".ds_store"}        # dropped in by Windows / macOS: the folder still counts as empty
NOT_TOPICS = {"short", "thumbnails", "images", "clips", "audio", "music", "assets", "output", "out", "node_modules"}
ARCHIVE = re.compile(r"(uplo\w*d\w*|done|published|archive|old)$", re.I)       # groups of finished Shorts ("Uploded" too)
MEDIA = {"image": (".jpg", ".jpeg", ".png", ".webp"), "clip": (".mp4", ".mov", ".webm"), "zip": (".zip",)}


def folder_topic(name):
    """The topic a folder is named for: "02. Point_Nemo" -> "Point Nemo"; "1857 Revolt" and "7 Wonders" stay whole."""
    name = re.sub(r"^(?:\d{1,2}\s*[.)]\s*(?=\D)|\d{1,2}\s*[-_]\s+|0\d+[-_])", "", name)
    return re.sub(r"\s+", " ", name.replace("_", " ")).strip()


def short_stage(d, names):
    """None when the folder is not a facts Short project, else (stage, note). names = its entries in lower case."""
    short, flow = os.path.join(d, "short"), os.path.join(d, "_flow")
    if "_inv" in names:                                                        # a promo Short
        return None
    started = "master_prompt.md" in names or "_flow" in names or os.path.exists(os.path.join(short, "script_hindi.txt"))
    if not started and not (names <= {"short", "_flow"} and not any(f for _, _, f in os.walk(d))):
        return None
    ls = {p: [f.lower() for f in os.listdir(p)] if os.path.isdir(p) else [] for p in (d, short, flow)}
    if any(f.startswith("final_short") and f.endswith(".mp4") for f in ls[d] + ls[short]):
        return "done", ""
    if "master_prompt.md" not in names:
        return "script", "master_prompt.md not written yet"
    files = [f for p in (d, short) for f in ls[p] if not f.startswith(("thumbnail", "final_short"))]
    if os.path.isdir(flow):
        files += [f.lower() for _, _, fs in os.walk(flow) for f in fs]
    n = {k: sum(f.endswith(ext) for f in files) for k, ext in MEDIA.items()}
    if not any(n.values()):
        return "waiting", f"put the Flow downloads in {flow}"
    return "ready", ", ".join(f"{v} {k}(s)" for k, v in n.items() if v)


def cmd_scan(args):
    """Read-only. Every empty folder under <folder> is a topic to make; Shorts already started are listed by stage.
    Only folders that hold nothing but folders (groups) are searched, so no project's insides are ever picked up."""
    root = os.path.abspath(args[0] if args else ".")
    if not os.path.isdir(root):
        sys.exit(f"Not a folder: {root}")
    found = {k: [] for k in ("make", "script", "ready", "waiting", "done", "skipped")}

    def walk(d):
        try:
            items = sorted((e for e in os.scandir(d) if e.name.lower() not in JUNK), key=lambda e: e.name.lower())
            names = {e.name.lower() for e in items}
            topic = folder_topic(os.path.basename(d))
            if d != root and not items:
                if re.match(r"new folder\b", topic, re.I):
                    found["skipped"].append((d, "still has the default name: rename it to a topic"))
                elif not any(c.isalpha() for c in topic):
                    found["skipped"].append((d, "the name is not a topic"))
                else:
                    found["make"].append((topic, d, ""))
                return
            stage = short_stage(d, names) if items else None
        except OSError as e:
            found["skipped"].append((d, f"cannot be read ({e.strerror})"))
            return
        if stage:
            found[stage[0]].append((topic, d, stage[1]))
            return
        if d != root and any(not e.is_dir() or e.name[0] in "._$" for e in items):
            return                                                             # holds files or working folders
        for e in items:
            if not e.is_dir() or e.is_symlink() or e.name[0] in "._$" or e.name.lower() in NOT_TOPICS \
                    or os.path.normcase(os.path.realpath(e.path)) != os.path.normcase(
                        os.path.join(os.path.realpath(d), e.name)):            # junctions
                continue
            if ARCHIVE.match(e.name):
                found["skipped"].append((e.path, "archive of finished Shorts, not searched"))
            else:
                walk(e.path)

    walk(root)
    print(f"Folder: {root}")
    for key, head in (("make", "TO MAKE: empty folders, the name is the topic"),
                      ("script", "UNFINISHED PHASE 1: continue, keep what is there"),
                      ("ready", "ASSETS IN: edit these (phase 2)"),
                      ("waiting", "WAITING FOR ASSETS: the user still has to make them in Flow"),
                      ("done", "DONE: leave alone")):
        if found[key]:
            print(f"\n{head} ({len(found[key])})")
            for topic, d, note in found[key]:
                print(f"  {topic}  -> {d}" + (f"  [{note}]" if note else ""))
    if found["skipped"]:
        print(f"\nSKIPPED ({len(found['skipped'])})")
        for d, why in found["skipped"]:
            print(f"  {d}: {why}")
    if not any(found[k] for k in ("make", "script", "ready", "waiting")):
        print("\nNothing to make: create one empty folder per topic, named for it.")
    if found["make"]:
        print(f"\nFlow credits for the new topics: {len(found['make'])} x 50 = {len(found['make']) * 50}")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] in ("doctor", "install"):
        {"doctor": cmd_doctor, "install": cmd_install}[sys.argv[1]](); sys.exit()
    if len(sys.argv) >= 2 and sys.argv[1] == "music":
        cmd_music(sys.argv[2:]); sys.exit()
    if len(sys.argv) >= 2 and sys.argv[1] == "tts":
        cmd_tts(sys.argv[2:]); sys.exit()
    if len(sys.argv) >= 2 and sys.argv[1] == "scan":
        cmd_scan(sys.argv[2:]); sys.exit()
    if len(sys.argv) >= 2 and sys.argv[1] == "styles":
        cmd_styles(sys.argv[2:]); sys.exit()
    if len(sys.argv) < 3 or sys.argv[1] not in ("analyze", "caps", "build", "verify", "thumb"):
        sys.exit(__doc__)
    cmd, proj = sys.argv[1], os.path.abspath(sys.argv[2])
    fn = {"analyze": cmd_analyze, "caps": cmd_caps, "build": cmd_build, "verify": cmd_verify, "thumb": cmd_thumb}[cmd]
    subs = subprojects(proj)
    if cmd != "analyze" and subs and not os.path.exists(os.path.join(proj, "short_config.py")):
        failed = []
        for sub in subs:                                  # parent of language sub-projects: do every language
            print(f"\n######## {os.path.basename(sub)}", flush=True)
            try:
                fn(sub)
            except SystemExit as e:                       # one language failing must not stop the others
                if e.code not in (None, 0):
                    print(e.code if isinstance(e.code, str) else f"exit {e.code}")
                    failed.append(os.path.basename(sub))
            except Exception:
                import traceback
                traceback.print_exc()
                failed.append(os.path.basename(sub))
        if failed:
            sys.exit(f"\nFAILED in: {', '.join(failed)}")
    else:
        fn(proj)
