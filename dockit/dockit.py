"""dockit - image-only documentaries: Google Flow images + hand-made voiceover + Remotion edit.

    python dockit.py doctor   [--install]         check node / ffmpeg / Remotion (global npm install) / MMS + Shruti;
                                                  --install first installs the global Remotion + its Chrome
    python dockit.py new      <folder> --title "..." --skin manuscript|archive|expedition|noir [--pace fast|medium] [--name X]   start a project
    python dockit.py prompts  <project>           write prompts.txt for Google Flow, list missing images
    python dockit.py master   <project>           master_prompt.md for Google Flow's Agent mode (all images + clips)
    python dockit.py assets   <project> [<id> <file>]   take in the Flow downloads from <project>/_flow
    python dockit.py take     <project> <id> [--from DIR]   move the newest downloaded image to images/<id>.<ext>
    python dockit.py grab     <project> [list.txt]  download Flow candidates (`<id> <url>` lines) + review sheets
    python dockit.py pick     <project> <id> b      use candidate b for a scene
    python dockit.py clip     <project> <id> <file|url>   animated Flow clip for a scene -> clips/<id>.mp4
    python dockit.py narration <project>          narration.md: Google AI Studio settings + every chapter's text (you make the voice)
    python dockit.py tts      <project> [--force] take in your recordings _dk/tts/Chapter_<N>.wav (no API) -> voiceover.wav
    python dockit.py timing   <project>           force-align the script to the recordings (MMS) -> timing.md: every
                                                  scene's real start/end + flags (Shruti shows misread scenes)
    python dockit.py voicecheck <project> [--video]   prove the voiceover is clean: peaks, clipping, loudness, chapter seams
    python dockit.py voices   [<project> <name|number>]   list the AI Studio voices / choose the project's voice
    python dockit.py music    --list              royalty-free music library by mood ("music_mood" in documentary.json)
    python dockit.py check    <project>           timing table: every scene, caption and fact
    python dockit.py still    <project> <sec> [<sec> ...]   render single frames to _dk/stills/
    python dockit.py build    <project> [--draft] [--part 0-60]   render <project>/<name>.mp4 (+ .srt, YouTube_upload.txt)
    python dockit.py thumb    <project>           "thumbnails" in documentary.json -> thumbnail_N.jpg (1280x720) + sheet
    python dockit.py meta     <project>           YouTube_upload.txt alone (title options, description, chapters, tags)
    python dockit.py intro    [--brand jigyasa] [--out file.mp4] [--still]   the channel sting on its own

documentary.json (written by `new --skin`; the jigyasa-documentary skill describes every key):
    skin, title, subtitle, accent, image_style, outro, voice {speaker, model, style, speed},
    (word timing is always local: the script is force-aligned to each recording with the MMS aligner;
     `timing` asks Shruti what the voice really says wherever it does not read the script)
    chapters: [{title, scenes: [{id, text, prompt, move, focus, fact: [big, sub]}]}]
"""
import array
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time
import unicodedata
import urllib.error
import urllib.request
import wave

KIT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, KIT)
import musictaste                                      # own copy (kit is self-contained): music by the taste of the script
import mmsalign                                        # own copy (kit is self-contained): script-to-voice word timing (MMS)
REMOTION = os.path.join(KIT, "remotion")
FPS = 30
INTRO = 5.0           # title card seconds
CHAPTER_GAP = 2.4     # silent seconds before each chapter's narration (chapter card shows here)
TAIL = 1.2            # seconds of picture after the last word
OUTRO = 5.0           # end card seconds
FADE = 0.8            # crossfade between images
IMG_EXT = (".png", ".jpg", ".jpeg", ".webp")
MOVES = ("push_in", "pull_out", "pan_left", "pan_right", "tilt_up", "tilt_down", "drift", "static")

# The voiceover is made by hand in Google AI Studio (no API); these only fill the settings table in narration.md.
TTS_MODEL = "gemini-2.5-flash-preview-tts"   # model to pick in AI Studio (gemini-2.5-pro-preview-tts for the best)
TTS_VOICE = "Charon"                         # `dockit.py voices` lists the AI Studio voices
VOICES = {"Charon": "Informative (deep male narrator)", "Algenib": "Gravelly (male)", "Gacrux": "Mature (female)",
          "Iapetus": "Clear (male)", "Orus": "Firm (male)", "Alnilam": "Firm (male)", "Rasalgethi": "Informative (male)",
          "Sadaltager": "Knowledgeable (male)", "Schedar": "Even (male)", "Enceladus": "Breathy (male)",
          "Fenrir": "Excitable (male)", "Puck": "Upbeat (male)", "Umbriel": "Easy-going (male)",
          "Algieba": "Smooth (male)", "Achird": "Friendly (male)", "Zubenelgenubi": "Casual (male)",
          "Sadachbia": "Lively (male)", "Kore": "Firm (female)", "Zephyr": "Bright (female)",
          "Leda": "Youthful (female)", "Aoede": "Breezy (female)", "Callirrhoe": "Easy-going (female)",
          "Autonoe": "Bright (female)", "Despina": "Smooth (female)", "Erinome": "Clear (female)",
          "Laomedeia": "Upbeat (female)", "Achernar": "Soft (female)", "Pulcherrima": "Forward (female)",
          "Vindemiatrix": "Gentle (female)", "Sulafat": "Warm (female)"}


def voice_name(name):
    """An AI Studio voice name, any case -> its proper spelling; None when there is no such voice."""
    return next((v for v in VOICES if v.lower() == str(name).strip().lower()), None)
WPM = {"en": 110, "hi": 140}      # narrator words per minute (measured on Gemini; re-check after `tts`)


# ---------------------------------------------------------------- helpers
def die(msg):
    sys.exit("dockit: " + msg)


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)
    if r.returncode:
        die(f"command failed: {' '.join(map(str, cmd))[:300]}\n{(r.stderr or r.stdout)[-2000:]}")
    return r.stdout


def ffmpeg(*args):
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *args])


def duration(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).strip())


def opt(args, name, default=None):
    return args[args.index(name) + 1] if name in args and args.index(name) + 1 < len(args) else default


def positional(args, flags=("--speaker", "--voice", "--style", "--from", "--model", "--title", "--part", "--brand",
                            "--clip", "--out", "--score", "--lang", "--minutes", "--max-age", "--name", "--pace", "--skin", "--batch")):
    return [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] not in flags)]


def work(proj, *sub):
    d = os.path.join(proj, "_dk", *sub)
    os.makedirs(d, exist_ok=True)
    return d


def load(proj):
    p = os.path.join(proj, "documentary.json")
    if not os.path.exists(p):
        die(f"no documentary.json in {proj}: run `dockit.py new \"{proj}\" --title \"...\"` first")
    try:
        doc = json.load(open(p, encoding="utf-8-sig"))
    except json.JSONDecodeError as e:
        die(f"documentary.json is not valid JSON: {e}")
    ids = set()
    for ci, ch in enumerate(doc.get("chapters", []), 1):
        if not ch.get("scenes"):
            die(f"chapter {ci} has no scenes")
        for s in ch["scenes"]:
            if not s.get("id") or not s.get("text"):
                die(f"chapter {ci}: every scene needs an id and text ({s})")
            if s["id"] in ids:
                die(f"scene id {s['id']} is used twice")
            ids.add(s["id"])
            if s.get("move", "drift") not in MOVES:
                die(f"scene {s['id']}: move must be one of {', '.join(MOVES)}")
    if not ids:
        die("documentary.json has no chapters/scenes")
    if doc.get("brand") and not doc.get("lang"):
        doc["lang"] = (load_brand(doc) or {}).get("lang", "hi")    # Jigyasa: Hindi script, voice and captions
    return doc


def scenes_of(doc):
    return [s for ch in doc["chapters"] for s in ch["scenes"]]


def image_for(proj, sid):
    d = os.path.join(proj, "images")
    for ext in IMG_EXT:
        p = os.path.join(d, sid + ext)
        if os.path.exists(p):
            return p
    return None


def slug(text):
    return re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_") or "documentary"


# ---------------------------------------------------------------- new / prompts / take
TEMPLATE = {
    "title": "THE SUN",
    "subtitle": "THE STAR THAT MADE US",
    "accent": "#ffb347",
    "letterbox": True,
    "image_style": "cinematic photorealistic documentary still, dramatic natural light, rich detail, 16:9, no text, "
                   "no watermark",
    "outro": "THANK YOU FOR WATCHING",
    "voice": {"speaker": TTS_VOICE},
    "chapters": [
        {"title": "CHAPTER TITLE", "scenes": [
            {"id": "s01", "text": "Narration spoken over this image.", "prompt": "what the image shows",
             "move": "push_in", "focus": [0.5, 0.5]},
            {"id": "s02", "text": "Next line of narration.", "prompt": "next image", "move": "drift",
             "fact": ["15 MILLION °C", "temperature at the core"]}]}]}


# "pace" in documentary.json: the narrator's delivery, pauses and scene length together. Measured on the Ancient India
# Itihaas sample (Charon, Hindi). The video's own "voice" style / "voice_speed" / "max_pause" still win.
PACE = {
    "fast": {"style": "इसे एक जोशीले, तेज़ रफ़्तार YouTube डॉक्यूमेंट्री कथावाचक की तरह पढ़ें: फुर्तीला, रोमांचक, साफ़ "
                      "उच्चारण, बिना रुके आगे बढ़ते हुए, चौंकाने वाली बातों पर ज़ोर",
             "speed": 1.0, "max_pause": 0.2, "wpm": 165, "scene_sec": 5.5, "words": "12–16"},
    "medium": {"style": "इसे एक गहरे, शांत और रहस्यमय डॉक्यूमेंट्री कथावाचक की तरह मध्यम गति से पढ़ें: साफ़, असरदार, हर "
                        "चौंकाने वाली बात पर हल्का ज़ोर, बिना जल्दबाज़ी के",
               "speed": 0.95, "max_pause": 0.3, "wpm": 120, "scene_sec": 8, "words": "16–20"},
}
# `new --skin <name>` writes these into documentary.json: the settings tuned on the Itihaas sample, shared by every
# documentary skin, plus each skin's own colours, transitions, music and image style (edit freely per video).
# "music_mood": "auto" picks every track by the taste of the script; "music_bias" nudges it towards the skin's feel
SKIN_BASE = {
    "style": "viral", "captions": False, "chapter_cards": False, "progress": False,
    "bells": False, "transition_volume": 0.6, "chapter_sec": 2.8, "title_sec": 3.4, "outro_sec": 7,
    "subscribe_at": [0.42, 0.7], "music_volume": 0.3,
}
SKIN_SETUP = {
    "manuscript": {"accent": "#e0a83a", "accent2": "#8b2e16",
                   "transition_cycle": ["ink", "page", "burn", "ink", "fade", "page", "blur", "ink"],
                   "music_mood": "auto", "music_bias": {"mystical": 1, "india": .6, "mystery": .5},
                   "image_style": "cinematic photorealistic historical documentary still, warm golden light, rich "
                                  "texture, 16:9, no text, no letters, no watermark"},
    "archive": {"accent": "#ffd400", "accent2": "#b3261e",
                "transition_cycle": ["page", "slide", "wipe", "page", "fade", "slide", "blur", "page"],
                "music_mood": "auto", "music_bias": {"mystery": 1, "playful": .5, "uplift": .4},
                "image_style": "photorealistic archival documentary photograph, natural light, period-accurate "
                               "detail, 16:9, no text, no letters, no watermark"},
    "expedition": {"accent": "#e0a83a", "accent2": "#a8322a",
                   "transition_cycle": ["page", "burn", "ink", "fade", "page", "blur", "burn", "ink"],
                   "music_mood": "auto", "music_bias": {"uplift": 1, "mystical": .7, "calm": .3},
                   "image_style": "cinematic photorealistic travel documentary still, vast landscape, warm sunlight, "
                                  "explorer's view, 16:9, no text, no letters, no watermark"},
    "noir": {"accent": "#d0342c", "accent2": "#d0342c",
             "transition_cycle": ["fade", "blur", "burn", "fade", "flash", "blur", "fade", "burn"],
             "music_mood": "auto", "music_bias": {"tense": 1, "dark": .8, "mystery": .6},
             "image_style": "cinematic neo-noir film still in colour, dramatic low-key lighting, deep shadows, fog, "
                            "moody teal and amber tones, 16:9, no text, no letters, no watermark"},
}


def targets(minutes, lang, style="documentary", gap=None, pace=None, cards=True):
    """Words and images for a film of `minutes` (intro, chapter cards and ending included)."""
    L = dict(LAYOUT[style], **({"gap": float(gap)} if gap else {}))
    chapters = max(3, min(12, round(minutes * (0.7 if style == "viral" else 1)) + 1))
    fixed = L["title"] + L["tail"] + L["outro"] + (L["gap"] if cards else 0.25) * chapters + \
        (STING + 1 if style == "viral" else 0)
    speech = minutes * 60 - fixed
    wpm = WPM.get(lang, 110) if style != "viral" else {"hi": 170, "en": 150}.get(lang, 150)  # viral: measured ~180 x 0.93
    per = 5.5 if style == "viral" else 7
    if pace in PACE:
        wpm, per = PACE[pace]["wpm"], PACE[pace]["scene_sec"]
    if minutes <= 4:                     # a short film: hook + 3-4 chapters is enough
        chapters = min(chapters, 4 if minutes > 2.5 else 3)
    return {"chapters": chapters, "words": int(speech / 60 * wpm), "images": round(speech / per)}


def cmd_new(args):
    pos = positional(args, ("--title", "--lang", "--minutes", "--name", "--brand", "--style", "--pace", "--skin",
                            "--clip-credits"))
    skin = opt(args, "--skin")
    if not pos or skin not in SKIN_SETUP:
        die(f"usage: new <project folder> --title \"...\" --skin {'|'.join(SKINS)} [--name X] [--lang hi] "
            "[--minutes 5] [--pace fast|medium] [--brand jigyasa] [--clip-credits N]")
    proj = os.path.abspath(pos[0])
    os.makedirs(os.path.join(proj, "images"), exist_ok=True)
    p = os.path.join(proj, "documentary.json")
    if os.path.exists(p):
        die(f"{p} already exists")
    brand = opt(args, "--brand")
    lang = opt(args, "--lang", "hi" if brand else "en")
    style = opt(args, "--style", "viral" if brand else "documentary")
    t = dict(TEMPLATE, title=opt(args, "--title", TEMPLATE["title"]), lang=lang, style=style,
             name=slug(opt(args, "--name") or os.path.basename(proj)))
    for k in ("accent", "letterbox"):
        t.pop(k, None)                       # come from the skin
    if brand:
        t["brand"] = brand
        t.pop("voice", None)                 # the brand's voice
        t["comment_question"] = "आपको कौन-सा सच सबसे ज़्यादा चौंकाने वाला लगा?"
        t["chapters"][0:0] = [{"title": "hook", "hook": True, "scenes": [
            {"id": "s00", "text": "सबसे चौंकाने वाली बात, एक-दो लाइनों में, जो दर्शक को रोक ले।",
             "prompt": "the most shocking image of the topic", "move": "push_in"}]}]
    elif lang == "hi":
        t["voice"] = {"speaker": TTS_VOICE, "model": TTS_MODEL}
    pace = opt(args, "--pace")
    if pace:
        if pace not in PACE:
            die(f"--pace must be one of {', '.join(PACE)}")
        t["pace"] = pace
    t.update(SKIN_BASE, skin=skin, **SKIN_SETUP[skin])
    if opt(args, "--minutes"):
        t["minutes"] = float(opt(args, "--minutes"))
    if opt(args, "--clip-credits") is not None:
        t["clip_credits"] = clip_budget(opt(args, "--clip-credits"))
    json.dump(t, open(p, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"-> {p}")
    if opt(args, "--minutes"):
        g = targets(float(opt(args, "--minutes")), lang, t.get("style", style),
                    t.get("chapter_sec") or (load_brand(t) or {}).get("chapter_sec"), t.get("pace"),
                    t.get("chapter_cards", True))
        print(f"target for {opt(args, '--minutes')} min ({lang}{', ' + t['pace'] + ' pace' if t.get('pace') else ''}): "
              f"{g['chapters']} chapters, ~{g['words']} words of narration, ~{g['images']} images"
              + (f" ({PACE[t['pace']]['words']} words per scene)" if t.get("pace") else ""))
    if "clip_credits" in t:
        print(f"clip budget: {t['clip_credits']} credits = up to {t['clip_credits'] // CLIP_CREDITS} clips "
              f"({FLOW_VIDEO_MODEL}, {CLIP_CREDITS} credits each)")
    print(f"write the script into it, then: dockit.py narration \"{proj}\" (you make the voice), then: dockit.py tts "
          f"\"{proj}\", dockit.py timing \"{proj}\", dockit.py master \"{proj}\"")


def cmd_prompts(args):
    proj = os.path.abspath(positional(args)[0])
    doc = load(proj)
    style = doc.get("image_style", "").strip()
    lines, missing = [], []
    for s in scenes_of(doc):
        full = s.get("prompt", s["text"]).strip().rstrip(".") + (f". {style}" if style else "")
        lines.append(f"{s['id']} | {full}")
        if not image_for(proj, s["id"]):
            missing.append(s["id"])
    out = os.path.join(proj, "prompts.txt")
    open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print(f"-> {out}  ({len(lines)} prompts)")
    n = len(lines) - len(missing)
    print(f"images: {n}/{len(lines)} present" + (f"; missing: {' '.join(missing)}" if missing else " - all there"))


def downloads_dir():
    home = os.path.expanduser("~")
    return os.path.join(home, "Downloads")


def cmd_take(args):
    pos = positional(args)
    if len(pos) < 2:
        die("usage: take <project> <scene id> [--from DIR] [--max-age MIN]")
    proj, sid = os.path.abspath(pos[0]), pos[1]
    src = opt(args, "--from", downloads_dir())
    age = float(opt(args, "--max-age", "15")) * 60
    now = time.time()
    cands = [os.path.join(src, f) for f in os.listdir(src) if f.lower().endswith(IMG_EXT)]
    cands = [f for f in cands if now - os.path.getmtime(f) < age]
    if not cands:
        die(f"no image downloaded into {src} in the last {age / 60:.0f} min")
    newest = max(cands, key=os.path.getmtime)
    d = os.path.join(proj, "images")
    os.makedirs(d, exist_ok=True)
    for ext in IMG_EXT:                                  # replace an older take of the same scene
        old = os.path.join(d, sid + ext)
        if os.path.exists(old):
            os.remove(old)
    ext = os.path.splitext(newest)[1].lower()
    dst = os.path.join(d, sid + (".jpg" if ext == ".jpeg" else ext))
    shutil.move(newest, dst)
    print(f"{os.path.basename(newest)} -> {dst}")


FLOW_CDN = "https://flow-content.google/image/"
FONT = r"C\:/Windows/Fonts/arialbd.ttf" if os.name == "nt" else "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def place(src, dst):
    """Copy a Flow image into images/, painting out the Gemini sparkle mark (bottom-right).

    Flow places the 4-pointed Gemini sparkle centred at (0.906 * w, 0.833 * h), spanning
    ~4.4% width × ~7.8% height.  When OpenCV + NumPy are available we build a tight 4-pointed
    astroid mask around that exact centre and run TELEA inpainting (cleanest, no rectangular blur);
    otherwise we fall back to ffmpeg delogo centred on the same coordinates.
    """
    try:
        import cv2
        import numpy as np
        img = cv2.imread(src)
        if img is not None:
            h, w = img.shape[:2]
            cx, cy = w * 0.906, h * 0.833
            rx, ry = w * 0.023, h * 0.041
            yy, xx = np.ogrid[:h, :w]
            mask = ((np.abs((xx - cx) / rx) ** 0.65 + np.abs((yy - cy) / ry) ** 0.65) <= 1.0).astype(np.uint8) * 255
            mask = cv2.dilate(mask, np.ones((5, 5), np.uint8), iterations=1)
            out = cv2.inpaint(img, mask, 5, cv2.INPAINT_TELEA)
            cv2.imwrite(dst, out, [cv2.IMWRITE_JPEG_QUALITY, 95])
            return
    except ImportError:
        pass
    w, h = map(int, run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                         "-of", "csv=p=0", src]).strip().split(",")[:2])
    bw, bh = int(w * 0.050), int(h * 0.088)
    bx = max(0, int(w * 0.906) - bw // 2)
    by = max(0, int(h * 0.833) - bh // 2)
    box = f"delogo=x={bx}:y={by}:w={min(bw, w - bx)}:h={min(bh, h - by)}:show=0"
    ffmpeg("-i", src, "-vf", box, "-q:v", "2", dst)


def cmd_grab(args):
    """grab <project> [list.txt]: list lines are `<id> <image url>` (the url may omit the flow-content prefix).
    Downloads every candidate to _dk/flow/<id>_a.jpg, _b.jpg ..., puts the first in images/ (unless one is there)
    and writes review sheets _dk/flow/sheet_NN.jpg (candidates side by side, labelled)."""
    pos = positional(args)
    proj = os.path.abspath(pos[0])
    lst = pos[1] if len(pos) > 1 else os.path.join(proj, "_dk", "flow", "flow_images.txt")
    fd = work(proj, "flow")
    cands = {}
    for line in open(lst, encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        sid, url = line.split(None, 1)
        url = url.strip()
        cands.setdefault(sid, []).append(url if url.startswith("http") else FLOW_CDN + url)
    order = [s["id"] for s in scenes_of(load(proj))]
    unknown = set(cands) - set(order)
    if unknown:
        die(f"ids not in documentary.json: {' '.join(sorted(unknown))}")
    got = 0
    for sid in order:
        for i, url in enumerate(cands.get(sid, [])):
            out = os.path.join(fd, f"{sid}_{'abcdefgh'[i]}.jpg")
            if os.path.exists(out) and os.path.getsize(out) > 10000:
                continue
            if got:
                time.sleep(random.uniform(1.5, 3.5))    # one file at a time, at a person's pace, not a burst
            try:
                urllib.request.urlretrieve(url, out)
                got += 1
            except Exception as e:
                print(f"  {sid}: download failed ({e}); the signed link may have expired: collect it again in Flow")
        first = os.path.join(fd, f"{sid}_a.jpg")
        if os.path.exists(first) and not image_for(proj, sid):
            os.makedirs(os.path.join(proj, "images"), exist_ok=True)
            place(first, os.path.join(proj, "images", sid + ".jpg"))
    print(f"downloaded {got} file(s); images: {sum(1 for s in order if image_for(proj, s))}/{len(order)}")
    review_sheets(proj, order)


def review_sheets(proj, order):
    """_dk/flow/sheet_NN.jpg: 6 scenes per sheet, each row = that scene's candidates a | b | ..., labelled."""
    fd = work(proj, "flow")
    rows = [s for s in order if os.path.exists(os.path.join(fd, f"{s}_a.jpg"))]
    for n in range(0, len(rows), 6):
        part = rows[n:n + 6]
        ins, fg = [], []
        # Flow runs at x1 (one image per prompt); a re-prompted scene also has b, c ... Only real files are shown.
        tiles = [(sid, c) for sid in part for c in "abcdefgh" if os.path.exists(os.path.join(fd, f"{sid}_{c}.jpg"))]
        cols = 3 if len(tiles) > 6 else 2
        for sid, c in tiles:
            ins += ["-i", os.path.join(fd, f"{sid}_{c}.jpg")]
            k = len(ins) // 2 - 1
            fg.append(f"[{k}:v]scale=480:268,drawtext=fontfile='{FONT}':text='{sid} {c}':x=8:y=8:fontsize=26:fontcolor=white:"
                      f"box=1:boxcolor=black@0.6[v{k}]")
        k = len(ins) // 2
        if k == 1:
            fg[-1] = fg[-1].replace("[v0]", "[out]")
            ffmpeg(*ins, "-filter_complex", fg[0], "-map", "[out]", "-frames:v", "1", "-q:v", "3",
                   os.path.join(fd, f"sheet_{n // 6 + 1:02}.jpg"))
            continue
        layout = "|".join(f"{(i % cols) * 480}_{(i // cols) * 268}" for i in range(k))
        fg.append("".join(f"[v{i}]" for i in range(k)) + f"xstack=inputs={k}:layout={layout}[out]")
        out = os.path.join(fd, f"sheet_{n // 6 + 1:02}.jpg")
        ffmpeg(*ins, "-filter_complex", ";".join(fg), "-map", "[out]", "-frames:v", "1", "-q:v", "3", out)
        print(f"-> {out}")


def place_clip(src, dst):
    """Copy a Flow video clip, painting out the "Made with Veo" badge (bottom-right) and dropping its audio.

    Veo clips carry a small badge anchored ~20 px from the bottom-right corner.  At typical 720p/1080p
    export sizes (max dim < 2000 px) the badge is roughly 80–120 px wide × 36–48 px tall.  We use an
    absolute-pixel box sized to cover the worst case with a 20 px safety pad on each side.
      • < 2000 px (720p / 1080p): badge area ~ 160 × 80 px with 20 px safety pad
      • ≥ 2000 px (2k / 4k):      badge area ~ 240 × 100 px with 24 px safety pad
    """
    w, h = map(int, run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                         "-of", "csv=p=0", src]).strip().split(",")[:2])
    if max(w, h) >= 2000:
        bw, bh, margin_r, margin_b = 288, 120, 20, 20
    else:
        bw, bh, margin_r, margin_b = 180, 80, 16, 16
    bx = max(0, w - margin_r - bw)
    by = max(0, h - margin_b - bh)
    bw = min(bw, w - bx)
    bh = min(bh, h - by)
    box = f"delogo=x={bx}:y={by}:w={bw}:h={bh}:show=0"
    ffmpeg("-i", src, "-vf", box, "-an", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", dst)


def cmd_clip(args):
    """clip <project> <id> <file or Flow video url>: animated Flow clip for a scene -> clips/<id>.mp4 (+ sets "clip")."""
    pos = positional(args)
    if len(pos) < 3:
        die("usage: clip <project> <scene id> <file.mp4 | https://flow-content.google/video/...>")
    proj, sid, src = os.path.abspath(pos[0]), pos[1], pos[2]
    doc = load(proj)
    if sid not in [s["id"] for s in scenes_of(doc)]:
        die(f"no scene {sid} in documentary.json")
    cd = os.path.join(proj, "clips")
    os.makedirs(cd, exist_ok=True)
    raw = os.path.join(work(proj, "flow"), f"{sid}_clip_raw.mp4")
    if src.startswith("http"):
        urllib.request.urlretrieve(src, raw)
    else:
        shutil.copy2(src, raw)
    place_clip(raw, os.path.join(cd, f"{sid}.mp4"))
    p = os.path.join(proj, "documentary.json")
    d = json.load(open(p, encoding="utf-8-sig"))
    for ch in d["chapters"]:
        for s in ch["scenes"]:
            if s["id"] == sid:
                s["clip"] = f"clips/{sid}.mp4"
    json.dump(d, open(p, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"-> {os.path.join(cd, sid + '.mp4')} ({duration(os.path.join(cd, sid + '.mp4')):.1f} s), set on scene {sid}")


def cmd_pick(args):
    """pick <project> <id> <letter>: use candidate b (c, ...) for that scene instead of a."""
    pos = positional(args)
    if len(pos) < 3:
        die("usage: pick <project> <id> <a|b|...>")
    proj, sid, c = os.path.abspath(pos[0]), pos[1], pos[2]
    src = os.path.join(proj, "_dk", "flow", f"{sid}_{c}.jpg")
    if not os.path.exists(src):
        die(f"no candidate {src}")
    old = image_for(proj, sid)
    if old:
        os.remove(old)
    place(src, os.path.join(proj, "images", sid + ".jpg"))
    print(f"{sid} <- candidate {c}")


# ---------------------------------------------------------------- Google Flow Agent: master prompt + asset intake
FLOW_IMAGE_MODEL = "Nano Banana 2.1"
FLOW_VIDEO_MODEL = "Veo 3.1 Lite"     # 8 s, 720p, 10 credits (Veo 3.1 Fast / Quality retire on 5 Dec 2026)
CLIP_CREDITS = 10                     # no cap on the number of clips: the user's credit budget sets it
STILLS_PER_MESSAGE = 20               # one Agent message per batch: big batches get merged, rewritten or half done
CLIPS_PER_MESSAGE = 10                # the same for clips: many clips go in several messages


def clip_budget(v):
    """The user's Flow credit budget for clips ("clip_credits" in documentary.json): a whole number >= 0."""
    try:
        n = int(float(v))
    except (TypeError, ValueError):
        die(f"clip credits must be a number, not {v!r}")
    if n < 0:
        die("clip credits can't be negative")
    return n
VID_EXT = (".mp4", ".mov", ".webm")


def flow_dir(proj):
    """<proj>\\_flow: where the user drops everything downloaded from Flow (files, or the .zip as it is)."""
    d = os.path.join(proj, "_flow")
    os.makedirs(d, exist_ok=True)
    return d


def clip_line(sc, style):
    return (f"{sc['clip_prompt'].strip().rstrip('.')}. {style + '. ' if style else ''}"
            "No dialogue, no voice, no music, no text.")


def cmd_master(args):
    """master <project>: master_prompt.md for Google Flow's Agent mode: every scene image (prompt + image_style,
    named by scene id) and a clip for every scene with "clip_prompt" (Veo 3.1 Lite, 8 s, 10 credits each).
    No cap on the clip count; with "clip_credits" in documentary.json, more clips than that budget buys is an error."""
    proj = os.path.abspath(positional(args)[0])
    doc = load(proj)
    style = doc.get("image_style", "").strip().rstrip(".")
    title = doc.get("name") or slug(doc["title"])
    scenes = scenes_of(doc)
    clips = [sc for sc in scenes if sc.get("clip_prompt")]
    full = lambda sc: sc.get("prompt", sc["text"]).strip().rstrip(".") + (f". {style}." if style else ".")
    credits = len(clips) * CLIP_CREDITS
    budget = doc.get("clip_credits")
    if budget is not None:
        most = clip_budget(budget) // CLIP_CREDITS
        if len(clips) > most:
            die(f"{len(clips)} clips = {credits} credits, over the budget of {budget} credits (up to {most} clips): "
                f"drop clip_prompt from {len(clips) - most} scene(s), or raise \"clip_credits\" in documentary.json "
                "if the user agrees")
    drop = flow_dir(proj)
    tm = {}                                   # the scenes' real timing from `timing` (the transcribed voiceover)
    if os.path.exists(timing_path(proj)):
        tj = json.load(open(timing_path(proj), encoding="utf-8"))
        if tj.get("sig") == [[sc["id"], sc["text"]] for sc in scenes]:
            tm = {r["id"]: r for r in tj["scenes"]}
        else:
            print("  WARN the scenes changed since `timing`: run `dockit.py timing` again so the prompts match the voice")
    elif "--no-timing" not in args:
        print("  WARN no timing yet: run `dockit.py tts` and `dockit.py timing` first so every image matches the voice")
    at = lambda sc: (f"{mmss(tm[sc['id']]['start'])}–{mmss(tm[sc['id']]['end'])}, {tm[sc['id']]['len']:.1f} s"
                     if sc["id"] in tm else "")
    L = [f"# MASTER PROMPT: {doc['title']} — Google Flow Agent",
         f"{len(scenes)} images (16:9, {FLOW_IMAGE_MODEL})" +
         (f" + {len(clips)} clips ({FLOW_VIDEO_MODEL}, 8 s, {credits} credits)" if clips else " · no clips"),
         "", "Paste the blocks below into Flow one at a time, in order; wait until each one is finished before the next.",
         "", "## 0. Set up Flow (once, before pasting)",
         f'1. flow.google.com → **+ New project** → name it "{title}".',
         f"2. Prompt box → Settings: Image defaults **16:9 landscape · 1 output (x1) · {FLOW_IMAGE_MODEL}**.",
         f"   Video defaults **16:9 landscape · 1 output (x1) · {FLOW_VIDEO_MODEL}**. Confirm before generating: **Always**.",
         "3. Turn on **Agent** in the prompt box." + (f" Check credits (avatar): at least **{credits}**." if clips else ""),
         "", "## 1. Agent Instructions (prompt box → Agent Instructions → Add instruction → paste → Done)", "```",
         f"This project makes the footage for one 16:9 Hindi YouTube documentary: {doc['title']}. Rules for every generation:",
         f"- Images: {FLOW_IMAGE_MODEL}, 16:9 landscape, exactly 1 output per prompt."
         + (f" Videos: {FLOW_VIDEO_MODEL} only, 16:9, 8 seconds, 720p, 1 output; never another model, length or count."
            if clips else ""),
         "- Use my prompts exactly as written: do not rewrite, shorten, merge, split or add to them.",
         "- Never add text, captions, titles, letters, logos or watermarks to the media.",
         f"- Look of the whole project: {style or 'cinematic photorealistic documentary still'}.",
         "- Name every asset exactly with the ID written before its prompt (e.g. s07, s07_clip), nothing else in the name.",
         "- If a generation fails or is blocked, tell me its ID and go on with the rest; never substitute on your own.",
         "```", ""]
    if tm:
        L += ["## Timing map (from your transcribed voiceover: each image is on screen exactly while these words are "
              "spoken)", "", "| id | on screen | the voice says |", "|---|---|---|"]
        L += [f"| {sc['id']}{' (+clip)' if sc.get('clip_prompt') else ''} | {at(sc)} | {tm[sc['id']]['heard']} |"
              for sc in scenes if sc["id"] in tm] + [""]
    batches = [scenes[i:i + STILLS_PER_MESSAGE] for i in range(0, len(scenes), STILLS_PER_MESSAGE)]
    for k, part in enumerate(batches, 1):
        L += [f"## {k + 1}. Message {k} — images {part[0]['id']} to {part[-1]['id']} ({len(part)})", "```",
              f"Generate the {len(part)} images below with {FLOW_IMAGE_MODEL}, 16:9 landscape, exactly 1 output each, "
              "one image per ID. Use each prompt exactly as written and name each image with its ID. Put them in the "
              f'collection "{title} stills". When done, list the IDs you made and any that failed.', ""]
        L += [f"{sc['id']}: {full(sc)}" for sc in part] + ["```", ""]
    n = len(batches) + 2
    cbatches = [clips[i:i + CLIPS_PER_MESSAGE] for i in range(0, len(clips), CLIPS_PER_MESSAGE)]
    for k, part in enumerate(cbatches, 1):
        cr = len(part) * CLIP_CREDITS
        what = (f"the {len(part)} clips" if len(cbatches) == 1
                else f"clips {part[0]['id']}_clip to {part[-1]['id']}_clip ({len(part)} of {len(clips)})")
        L += [f"## {n}. Message {len(batches) + k} — {what} ({cr} credits)", "```",
              f"Now make {len(part)} videos with {FLOW_VIDEO_MODEL}, 16:9 landscape, 8 seconds, 720p, exactly 1 output "
              f"each ({CLIP_CREDITS} credits each, {cr} credits total). Do not use any other model, length or output "
              "count. Use each prompt exactly as written, name each video with its ID and put them in the collection "
              f'"{title} clips". No voice, no music, no text in any clip.', ""]
        L += [f"{sc['id']}_clip: {clip_line(sc, style)}" for sc in part] + ["```",
              f"**The approval card must say {len(part)} videos · {FLOW_VIDEO_MODEL} · {cr} credits.** Anything else "
              f'(Omni Flash, Veo Fast, more videos or credits) → Cancel and reply "Use {FLOW_VIDEO_MODEL}, 8 s, 1 output each."',
              ""]
        n += 1
    L += [f"## {n}. Download and hand back",
          f'In Flow open the "{title} stills"' + (f' and "{title} clips"' if clips else "") +
          " collection → Download (or ⋮ at the top right → Download project). Put the files, or the downloaded .zip "
          "as it is, into:", "", f"    {drop}", "",
          "Don't rename or unzip anything; extra images and retries can stay there too. Then say **assets ready**.", "",
          "## Single prompts (only if the Agent skipped or botched an ID: paste it with Agent off, same Settings)"]
    for sc in scenes:
        L += [f"**{sc['id']}**" + (f" ({at(sc)})" if at(sc) else ""), "```", full(sc), "```"]
    for sc in clips:
        L += [f"**{sc['id']}_clip** (Video, {FLOW_VIDEO_MODEL}, 8 s)", "```", clip_line(sc, style), "```"]
    out = os.path.join(proj, "master_prompt.md")
    open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(f"-> {out}\n   {len(scenes)} images in {len(batches)} message(s)"
          + (f", {len(clips)} clips in {len(cbatches)} message(s) = {credits} credits ({FLOW_VIDEO_MODEL})"
             + (f" of a {budget}-credit budget" if budget is not None else "") if clips else ", no clips")
          + (f", timed from the voiceover ({len(tm)} scenes)" if tm else ", NOT timed")
          + f"\n   assets go to: {drop}")


def flow_files(proj):
    """Every image / video in <proj>\\_flow, sub-folders included (a .zip there or in <proj> is unpacked first)."""
    import zipfile
    d = flow_dir(proj)
    for root in (d, proj):
        for z in [f for f in os.listdir(root) if f.lower().endswith(".zip")]:
            dest = os.path.join(d, os.path.splitext(z)[0])
            if not os.path.isdir(dest):
                with zipfile.ZipFile(os.path.join(root, z)) as zf:
                    zf.extractall(dest)
                print(f"unzipped {z}")
    out = []
    for root, _, fs in os.walk(d):
        out += [os.path.join(root, f) for f in fs if f.lower().endswith(IMG_EXT + VID_EXT)]
    return out


def set_clip(proj, sid, rel):
    p = os.path.join(proj, "documentary.json")
    d = json.load(open(p, encoding="utf-8-sig"))
    for ch in d["chapters"]:
        for s in ch["scenes"]:
            if s["id"] == sid:
                s["clip"] = rel
    json.dump(d, open(p, "w", encoding="utf-8"), indent=2, ensure_ascii=False)


def contact_sheet(files, out):
    """Numbered sheet (1, 2, ...) of up to 24 images, 4 per row."""
    ins, fg = [], []
    for k, f in enumerate(files[:24]):
        ins += ["-i", f]
        fg.append(f"[{k}:v]scale=480:268,drawtext=fontfile='{FONT}':text='{k + 1}':x=8:y=8:fontsize=30:"
                  f"fontcolor=white:box=1:boxcolor=black@0.6[v{k}]")
    k = len(ins) // 2
    if k == 1:
        ffmpeg(*ins, "-filter_complex", fg[0].replace("[v0]", "[o]"), "-map", "[o]", "-frames:v", "1", "-q:v", "3", out)
        return
    lay = "|".join(f"{(i % 4) * 480}_{(i // 4) * 268}" for i in range(k))
    fg.append("".join(f"[v{i}]" for i in range(k)) + f"xstack=inputs={k}:layout={lay}:fill=black[o]")
    ffmpeg(*ins, "-filter_complex", ";".join(fg), "-map", "[o]", "-frames:v", "1", "-q:v", "3", out)


def cmd_assets(args):
    """assets <project> [<scene id> <file>]: take in the Flow Agent downloads from <project>\\_flow. A file whose name
    starts with a scene id (s07, s07_..., s07 (1)...) becomes that scene's image (images/<id>.jpg, Flow mark painted
    out; more than one: candidates a, b ... for `pick`, newest = a) or clip (clips/<id>.mp4, "clip" set on the scene).
    With an id and a file: use that file for that scene (for files Flow named by its caption). Then prints what is
    still missing and the files no id matched (with a numbered contact sheet)."""
    pos = positional(args)
    proj = os.path.abspath(pos[0])
    doc = load(proj)
    order = [s["id"] for s in scenes_of(doc)]
    fd = work(proj, "flow")
    os.makedirs(os.path.join(proj, "images"), exist_ok=True)
    os.makedirs(os.path.join(proj, "clips"), exist_ok=True)
    is_vid = lambda f: f.lower().endswith(VID_EXT)

    def take_image(sid, files, replace=False):
        if replace:
            for f in os.listdir(fd):
                if re.fullmatch(rf"{re.escape(sid)}_[a-h]\.jpg", f):
                    os.remove(os.path.join(fd, f))
            if image_for(proj, sid):
                os.remove(image_for(proj, sid))
        for i, src in enumerate(files[:8]):
            ffmpeg("-i", src, "-q:v", "2", os.path.join(fd, f"{sid}_{'abcdefgh'[i]}.jpg"))
        if not image_for(proj, sid):
            place(os.path.join(fd, f"{sid}_a.jpg"), os.path.join(proj, "images", sid + ".jpg"))

    def take_clip(sid, src):
        raw = os.path.join(fd, f"{sid}_clip_raw.mp4")
        shutil.copy2(src, raw)
        place_clip(raw, os.path.join(proj, "clips", f"{sid}.mp4"))
        set_clip(proj, sid, f"clips/{sid}.mp4")

    if len(pos) >= 3:                                   # manual: assets <proj> s07 <file>
        sid, src = pos[1], os.path.abspath(pos[2])
        if sid not in order:
            die(f"no scene {sid} in documentary.json")
        if not os.path.exists(src):
            die(f"no file {src}")
        if is_vid(src):
            take_clip(sid, src)
        else:
            take_image(sid, [src], replace=True)
        open(os.path.join(fd, "assigned.txt"), "a", encoding="utf-8").write(src + "\n")   # no longer "unmatched"
        print(f"{sid} <- {os.path.basename(src)}")
        return
    files = flow_files(proj)
    if not files:
        die(f"no images or videos in {flow_dir(proj)}: download them from Flow into it (the .zip as it is is fine)")
    ids = sorted(order, key=len, reverse=True)          # s1 must not take s10's files
    an = os.path.join(fd, "assigned.txt")
    assigned = set(open(an, encoding="utf-8").read().split("\n")) if os.path.exists(an) else set()
    imgs, vids, loose = {}, {}, []
    for f in sorted(files, key=os.path.getmtime, reverse=True):          # newest first
        base = os.path.basename(f).lower()
        sid = next((i for i in ids if re.match(rf"{re.escape(i.lower())}(?![0-9a-z])", base)), None)
        if not sid:
            if os.path.abspath(f) not in assigned:
                loose.append(f)
        elif is_vid(f):
            vids.setdefault(sid, f)
        else:
            imgs.setdefault(sid, []).append(f)
    new_i = new_c = 0
    for sid in order:
        if sid in imgs and not os.path.exists(os.path.join(fd, f"{sid}_a.jpg")):
            take_image(sid, imgs[sid])
            new_i += 1
        if sid in vids and not os.path.exists(os.path.join(proj, "clips", f"{sid}.mp4")):
            take_clip(sid, vids[sid])
            new_c += 1
    review_sheets(proj, order)
    missing = [s for s in order if not image_for(proj, s)]
    want = [s["id"] for s in scenes_of(load(proj)) if s.get("clip_prompt") and not s.get("clip")]
    print(f"new: {new_i} image(s), {new_c} clip(s); images {len(order) - len(missing)}/{len(order)}")
    if missing:
        print("MISSING images: " + " ".join(missing))
    if want:
        print("MISSING clips: " + " ".join(want))
    if loose:
        still = [f for f in loose if not is_vid(f)]
        sheet = os.path.join(fd, "unmatched_sheet.jpg")
        if still:
            contact_sheet(still, sheet)
        print(f"{len(loose)} file(s) not named by a scene id" + (f" (numbered sheet: {sheet})" if still else "") +
              f"; assign one with: assets \"{proj}\" <id> <file>")
        for k, f in enumerate(loose, 1):
            print(f"  {k}. {os.path.relpath(f, proj)}")


# ---------------------------------------------------------------- voiceover (made by hand in Google AI Studio)
# How the recordings are cleaned and joined (voice_chapter / build_voice), and why:
#  * AI Studio audio is 24 kHz and often peaks at 0 dBFS or above (true peaks of +0.3 .. +3 dBFS were measured).
#    Resampling to 48 kHz and writing 16-bit used to hard-clip those peaks: that is the crackle. The chapter files are
#    now 32-bit float, so nothing can clip until the single limiter at the very end.
#  * every chapter is a separate generation, so each gets one linear gain to the same loudness before they are joined.
#  * the final loudness is ONE static gain + a lookahead limiter. The old single-pass `loudnorm` moved its gain all the
#    time (8 dB swing inside one minute), pumped the noise floor and distorted the peaks.
#  * each chapter keeps a little natural room at both ends and is faded in / out over a few ms, so a seam is never
#    a step from silence into the middle of a word.
VOICE_LUFS = -16.0                       # narration loudness before the limiter ("voice_lufs" in documentary.json / brand)
VOICE_CEIL = 0.79                        # limiter ceiling, linear (-2 dBFS): headroom for music, effects and AAC
VOICE_ATTACK, VOICE_RELEASE = 8, 120     # limiter times in ms


def lufs(path):
    """Integrated loudness (EBU R128) of a file in LUFS, None when it is silent."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = re.findall(r"I:\s+(-?\d+(?:\.\d+)?)\s+LUFS", r.stderr)
    return float(m[-1]) if m else None


def voice_chapter(src, dst, speed=1.0, max_pause=None):
    """One recording -> a clean chapter file: 48 kHz mono 32-bit float (no clipping), DC / rumble removed, pauses
    squeezed to `max_pause`, ends trimmed with 60 ms of natural room kept, 8 ms fade in and 15 ms fade out."""
    squeeze = ""
    if max_pause:
        mp = float(max_pause)
        squeeze = (f"silenceremove=stop_periods=-1:stop_duration={mp:.2f}:stop_threshold=-42dB:"
                   f"stop_silence={mp * 0.85:.2f},")
    trim = "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.06"
    tempo = f"atempo={speed:.3f}," if abs(speed - 1) > 0.005 else ""
    ffmpeg("-i", src, "-af", "aresample=48000,highpass=f=35," + squeeze + trim + ",areverse," + trim + ",areverse," + tempo +
           "afade=t=in:d=0.008,areverse,afade=t=in:d=0.015,areverse",
           "-ac", "1", "-c:a", "pcm_f32le", dst)


def voice_conf(*layers):
    """The voice from the brand / video / command line, later layers winning: {speaker, model, style, speed}.
    One voice for the whole video: every chapter is read with exactly these settings."""
    v = {}
    for layer in layers:
        v.update({k: x for k, x in (layer or {}).items() if x is not None})
    for old in ("stability", "similarity_boost", "similarity", "use_speaker_boost"):   # ElevenLabs settings: unused
        v.pop(old, None)
    if not isinstance(v.get("style"), str):
        v.pop("style", None)
    if str(v.get("model", "")).startswith("eleven"):
        v.pop("model")
    name = voice_name(v.get("speaker") or TTS_VOICE)
    if not name:
        die(f"{v.get('speaker')!r} is not a Gemini voice: `dockit.py voices` lists them "
            f"(set one with dockit.py voices \"<project>\" <name>)")
    v["speaker"] = name
    v.setdefault("model", TTS_MODEL)
    return v


def chapter_text(ch):
    return " ".join(re.sub(r"\s+", " ", s["text"]).strip() for s in ch["scenes"])


AUDIO_EXT = (".wav", ".mp3", ".m4a", ".aac", ".ogg", ".flac", ".opus")
MANUAL_RE = re.compile(r"^(?:chapter|part|ch)[ _-]*0*(\d+)$", re.I)   # Chapter_1.wav, Part 2.mp3, ch_3.wav


def manual_audio(td, n):
    """The user's own recording for each chapter in _dk/tts: {chapter number: path} (Chapter_1.wav, Part_2.mp3 ...;
    never the processed chNN.wav files dockit writes there)."""
    found = {}
    for f in sorted(os.listdir(td)):
        stem, ext = os.path.splitext(f)
        m = MANUAL_RE.match(stem)
        if m and ext.lower() in AUDIO_EXT and not re.fullmatch(r"ch\d\d", stem):
            k = int(m.group(1))
            if 1 <= k <= n:
                found[k] = os.path.join(td, f)
    return found


def tts_settings(doc):
    """The settings the user types into Google AI Studio for every chapter (one voice for the whole video)."""
    brand = load_brand(doc) or {}
    pace = PACE.get(doc.get("pace"), {})
    v = voice_conf(brand.get("voice"), {"style": pace.get("style")}, doc.get("voice"))
    return {"site": "https://aistudio.google.com/generate-speech", "mode": "Single-speaker audio",
            "model": v["model"], "voice": v["speaker"], "temperature": 1.0, "style": v.get("style", "")}


def write_narration(proj, doc, missing=None):
    """<proj>/narration.md: the settings + every chapter's text (style line on top), ready to paste."""
    s = tts_settings(doc)
    td = work(proj, "tts")
    n = len(doc["chapters"])
    lines = [f"# Narration - {doc.get('title', '')}", "",
             "Make the voiceover yourself in Google AI Studio, one chapter at a time, with these settings:", "",
             "| setting | value |", "|---|---|",
             f"| where | {s['site']} |", f"| mode | {s['mode']} |", f"| model | `{s['model']}` |",
             f"| voice | **{s['voice']}** (the same voice for every chapter) |",
             f"| temperature | {s['temperature']} |", "",
             "Paste each block below as it is (the style line is its first line). Listen, and generate a chapter "
             "again if a word is misread or the delivery changes.", "",
             f"**Save each file as `Chapter_<N>.wav` in:** `{td}`", "",
             f"(Chapter_1.wav ... Chapter_{n}.wav; .mp3 / .m4a also work). Then tell Claude **voice ready** "
             f"(or run `dockit.py tts \"{proj}\"`).", ""]
    for i, ch in enumerate(doc["chapters"], 1):
        mark = "  <- still needed" if missing and i in missing else ""
        name = ch.get("title") or ("hook" if ch.get("hook") else "")
        lines += ["---", "", f"## Chapter {i} - {name}  -> `Chapter_{i}.wav`{mark}", "", "```", s["style"], ""]
        lines += [re.sub(r"\s+", " ", sc["text"]).strip() for sc in ch["scenes"]] + ["```", ""]
    p = os.path.join(proj, "narration.md")
    open(p, "w", encoding="utf-8").write("\n".join(lines))
    return p


def cmd_narration(args):
    """narration <project>: writes narration.md (settings + chapter texts) for a voiceover made by hand."""
    proj = os.path.abspath(positional(args)[0])
    doc = load(proj)
    s = tts_settings(doc)
    p = write_narration(proj, doc)
    print(f"-> {p}\n  Google AI Studio: {s['mode']}, model {s['model']}, voice {s['voice']}, "
          f"temperature {s['temperature']}\n  save Chapter_1.wav ... Chapter_{len(doc['chapters'])}.wav in "
          f"{work(proj, 'tts')}, then: dockit.py tts \"{proj}\"")


def cmd_tts(args):
    """tts <project> [--force]: takes in the voiceover the user made by hand (no API): _dk/tts/Chapter_<N>.wav for
    every chapter. Missing chapters -> writes narration.md and stops. Then trims, squeezes pauses, lays out
    voiceover.wav (word timing later: the script force-aligned by the MMS aligner)."""
    proj = os.path.abspath(positional(args)[0])
    doc = load(proj)
    brand = load_brand(doc) or {}
    pace = PACE.get(doc.get("pace"), {})
    speed = float((doc.get("voice") or {}).get("speed")
                  or doc.get("voice_speed", pace.get("speed", brand.get("voice_speed", 1.0))))
    if pace and "max_pause" not in doc:
        doc["max_pause"] = pace["max_pause"]
    td = work(proj, "tts")
    chapters = doc["chapters"]
    texts = [chapter_text(ch) for ch in chapters]
    have = manual_audio(td, len(chapters))
    missing = [i for i in range(1, len(chapters) + 1) if i not in have]
    if missing:
        p = write_narration(proj, doc, missing)
        die(f"voiceover not ready: {len(missing)} of {len(chapters)} chapter file(s) missing in {td}:\n  "
            + ", ".join(f"Chapter_{i}.wav" for i in missing)
            + f"\n  narration + Google AI Studio settings: {p}\n  make those chapters, save them there, run tts again")
    # a chapter whose text changed after its recording was taken in must be recorded again
    memo_p = os.path.join(td, "manual.json")
    memo = json.load(open(memo_p, encoding="utf-8")) if os.path.exists(memo_p) else {}
    stale = [i for i in range(1, len(chapters) + 1)
             if memo.get(str(i)) and memo[str(i)]["text"] != texts[i - 1]
             and abs(memo[str(i)]["mtime"] - os.path.getmtime(have[i])) < 1]
    if stale and "--force" not in args:
        write_narration(proj, doc, stale)
        die("the text of chapter(s) " + ", ".join(map(str, stale)) + " changed since you recorded them: make them "
            "again from narration.md (or run tts with --force to keep the old audio)")
    if not shutil.which("ffmpeg"):
        die("ffmpeg is not on PATH: install ffmpeg and add its bin folder to PATH")
    print(f"voiceover from your {len(chapters)} chapter recording(s) (no API)")
    for i, src in sorted(have.items()):
        clean = os.path.join(td, f"ch{i:02}.wav")       # clean 48 kHz mono float chapter (see voice_chapter)
        # "max_pause" (seconds) in documentary.json: every pause inside the narration is cut down to at most this long
        voice_chapter(src, clean, speed, doc.get("max_pause"))
        print(f"  chapter {i}: {os.path.basename(src)} -> {duration(clean):.1f} s")
        memo[str(i)] = {"text": texts[i - 1], "mtime": os.path.getmtime(src), "file": os.path.basename(src)}
    json.dump(memo, open(memo_p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    voice_track(proj, doc)


def chapter_wavs(proj, doc):
    td = os.path.join(proj, "_dk", "tts")
    ws = [os.path.join(td, f"ch{i:02}.wav") for i in range(1, len(doc["chapters"]) + 1)]
    return ws if all(os.path.exists(w) for w in ws) else None


def voice_track(proj, doc):
    """Records the chapter durations (_dk/tts/chapters.json) and lays voiceover.wav out on the timeline."""
    ws = chapter_wavs(proj, doc)
    if not ws:
        die("voiceover is not made yet: run `dockit.py tts` first")
    json.dump({"durations": [duration(w) for w in ws], "hash": [chapter_text(c) for c in doc["chapters"]]},
              open(os.path.join(proj, "_dk", "tts", "chapters.json"), "w", encoding="utf-8"), indent=1)
    tl = timeline(proj, doc, words=False)
    out = build_voice(proj, doc, tl)
    print(f"-> {out}  (narration {sum(tl['durs']) / 60:.1f} min, video {tl['total'] / 60:.1f} min): listen to it")


def cmd_voices(args):
    """voices [<project> <name | number>] : list the Gemini voices (numbered); with a project, sets that project's
    voice (documentary.json voice.speaker) for every chapter. Hear them in Google AI Studio."""
    numbered = list(VOICES)
    pos = positional(args)
    if len(pos) >= 2:
        proj, pick = os.path.abspath(pos[0]), " ".join(pos[1:])
        p = os.path.join(proj, "documentary.json")
        if not os.path.exists(p):
            die(f"no {p}")
        if pick.isdigit():
            if not 1 <= int(pick) <= len(numbered):
                die(f"pick a number from 1 to {len(numbered)} (`dockit.py voices` lists them)")
            name = numbered[int(pick) - 1]
        else:
            name = voice_name(pick) or die(f"no Gemini voice called {pick!r}: `dockit.py voices` lists them")
        doc = json.load(open(p, encoding="utf-8-sig"))
        doc["voice"] = {**(doc.get("voice") or {}), "speaker": name}
        json.dump(doc, open(p, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
        print(f"voice -> {name}  ({p})\n  then: dockit.py narration \"{proj}\" and record every chapter with that voice")
        return
    for i, v in enumerate(numbered, 1):
        print(f"  {i:2}. {v:<14} {VOICES[v]}" + ("   (default)" if v == TTS_VOICE else ""))
    print('choose: dockit.py voices "<project>" <number or name>   (hear them in Google AI Studio)')


# ---------------------------------------------------------------- music (original, copyright-free)
def find_music(proj):
    for f in sorted(os.listdir(proj)):
        if f.lower().startswith("music") and f.lower().endswith((".mp3", ".wav", ".m4a", ".ogg")):
            return os.path.join(proj, f)
    return None


# ---------------------------------------------------------------- music library (royalty-free, by mood)
MUSIC_LIB = os.path.join(KIT, "assets", "music")      # <mood>/<track>.mp3 + library.json (titles, credits)
XFADE = 4.0                                            # seconds of crossfade between library tracks


def library():
    """library.json without the tracks whose file is gone (a track removed from assets/music is never picked)."""
    p = os.path.join(MUSIC_LIB, "library.json")
    if not os.path.exists(p):
        return None
    lib = json.load(open(p, encoding="utf-8"))
    lib["moods"] = {m: [t for t in ts if os.path.exists(os.path.join(MUSIC_LIB, *t["file"].split("/")))]
                    for m, ts in lib["moods"].items()}
    lib["moods"] = {m: ts for m, ts in lib["moods"].items() if ts}
    return lib


def music_moods(doc):
    """None = every mood folder ("auto", the default); else the mood folders the tracks may come from."""
    m = doc.get("music_mood") or (load_brand(doc) or {}).get("music_mood") or "auto"
    m = [m] if isinstance(m, str) else list(m)
    return None if m == ["auto"] else m


def chapter_spans(proj, doc, tl=None):
    """[(start, end, text)] of each chapter in film time: from the timeline once the voiceover exists, else
    estimated from the word count at the pace's speed (for `music --plan` before TTS)."""
    if tl:
        return [(s, s + d, chapter_text(c)) for s, d, c in zip(tl["starts"], tl["durs"], doc["chapters"])], tl["total"]
    wpm = PACE.get(doc.get("pace"), {}).get("wpm", 140)
    out, t = [], 8.0                                          # roughly where the first chapter starts after the title
    for c in doc["chapters"]:
        d = len(chapter_text(c).split()) / wpm * 60
        out.append((t, t + d, chapter_text(c)))
        t += d + 3
    return out, t + 10


def music_plan(proj, doc, tl=None):
    """Library tracks covering the film, each chosen by the taste of the chapters it plays under (musictaste.plan):
    the music follows the story. "music_mood": "auto" (default) lets every track compete; a list of mood folders
    keeps to those. "music_bias" (from the skin) nudges the taste. Same script -> same music on every rebuild."""
    lib = library()
    if not lib:
        return []
    moods = music_moods(doc)
    for m in moods or []:
        if m not in lib["moods"]:
            die(f"music_mood '{m}' is not in the library: \"auto\" or one of {', '.join(lib['moods'])}")
    spans, total = chapter_spans(proj, doc, tl)
    return musictaste.plan(lib, spans, total, moods, doc.get("music_bias"), XFADE)


def show_music_plan(doc, plan):
    whole = musictaste.taste(" ".join(chapter_text(c) for c in doc["chapters"]))
    print(f"script taste: {musictaste.describe(whole)}   (music_mood: {', '.join(music_moods(doc) or ['auto'])})")
    for tr, folder, sc, start, want in plan:
        print(f"  {mmss(start)}  {folder + '/' + tr['title']:<32} match {sc:.2f}  for: {musictaste.describe(want, 3)}")


def music_bed(proj, doc, tl):
    """One music file for the whole video from the library: the planned tracks crossfaded, loudness-matched.
    The tracks used are listed in _dk/music_tracks.json (the description credits them)."""
    full = music_plan(proj, doc, tl)
    if not full:
        return None
    show_music_plan(doc, full)
    plan = [x[0] for x in full]
    h = hashlib.md5(("gaps3|" + "|".join(t["file"] for t in plan)).encode()).hexdigest()[:10]
    out = os.path.join(work(proj), f"music_{h}.mp3")
    json.dump([{"title": t["title"], "credit": t["credit"], "file": t["file"]} for t in plan],
              open(os.path.join(work(proj), "music_tracks.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    if os.path.exists(out):
        return out
    ins, fg, last = [], "", "[m0]"
    for t in plan:
        ins += ["-i", os.path.join(MUSIC_LIB, *t["file"].split("/"))]
    # library tracks have dead stops (up to 3 s of near-silence inside a track); where nobody is speaking (the title
    # page, a fact) that is an audible hole, so each track's lead-in and inner gaps are squeezed to a short breath
    for k in range(len(plan)):
        fg += (f"[{k}:a]silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_duration=0.45:"
               f"stop_threshold=-38dB:stop_silence=0.25[m{k}];")
    for k in range(1, len(plan)):
        fg += f"{last}[m{k}]acrossfade=d={XFADE}:c1=tri:c2=tri[x{k}];"
        last = f"[x{k}]"
    fg += f"{last}aresample=48000,loudnorm=I=-20:TP=-2,afade=t=in:d=2[o]"
    ffmpeg(*ins, "-filter_complex", fg, "-map", "[o]", "-ac", "2", "-c:a", "libmp3lame", "-b:a", "192k", out)
    return out


def music_credits(proj, doc):
    """Description lines for the library music of this project (none for the user's own music or the original score)."""
    p = os.path.join(proj, "_dk", "music_tracks.json")
    if doc.get("music", True) in (False, "score") or find_music(proj) or not os.path.exists(p) or not library():
        return []
    titles = ", ".join(f'"{t["title"]}"' for t in json.load(open(p, encoding="utf-8")))
    return [f"Music: {titles} by Kevin MacLeod (incompetech.com) · Licensed under Creative Commons: By Attribution 4.0 "
            "License · http://creativecommons.org/licenses/by/4.0/"]


def list_library():
    lib = library()
    if not lib:
        die(f"no music library in {MUSIC_LIB}")
    for mood, tracks in lib["moods"].items():
        mins = sum(int(t["length"].split(":")[0]) * 60 + int(t["length"].split(":")[1]) for t in tracks) / 60
        print(f"  {mood:<8} {len(tracks)} tracks, {mins:4.1f} min: " + ", ".join(t["title"] for t in tracks))
    print(f"  ({lib['source']}, {lib['license']})")


def cmd_music(args):
    """music <project> [--score ambient|mystery] [--fresh]: an original score unless the project has music.*
    music <project> --plan : the library tracks the script's taste picks, chapter by chapter (no rendering)
    music --list : the royalty-free library by mood (documentary.json "music_mood" picks from it)."""
    if "--list" in args:
        return list_library()
    if not positional(args):
        die("usage: music <project> [--score ambient|mystery]   |   music <project> --plan   |   music --list")
    proj = os.path.abspath(positional(args)[0])
    if "--plan" in args:
        doc = load(proj)
        if not library():
            die(f"no music library in {MUSIC_LIB}")
        try:
            tl = timeline(proj, doc, words=False) if chapter_wavs(proj, doc) else None
        except SystemExit:                                   # narration changed since the voiceover: estimate
            tl = None
        print("(timed from the voiceover)" if tl else "(timed from the word count: no voiceover yet)")
        return show_music_plan(doc, music_plan(proj, doc, tl))
    own = find_music(proj)
    if own and "--fresh" not in args:
        return own
    score = opt(args, "--score", "ambient")
    out = os.path.join(proj, "_dk", f"score_{score}.wav")
    if os.path.exists(out) and "--fresh" not in args:
        return out
    work(proj)
    if score == "mystery":
        # suspense pulse in A minor: plucked arpeggio, chord change every 8 s, sub-bass pulse, soft ticking hat
        root = "(0*lt(mod(t,32),8)-4*between(mod(t,32),8,16)+3*between(mod(t,32),16,24)-2*gte(mod(t,32),24))"
        k = "mod(floor(t*4),8)"
        semi = f"(3*eq({k},1)+7*eq({k},2)+10*eq({k},3)+12*eq({k},4)+10*eq({k},5)+7*eq({k},6)+3*eq({k},7))"
        expr = (f"0.16*sin(2*PI*220*pow(2,({root}+{semi})/12)*t)*exp(-mod(t,0.25)*9)"
                f"+0.07*sin(2*PI*110*pow(2,{root}/12)*t)+0.045*sin(2*PI*164.8*pow(2,{root}/12)*t)"
                f"+0.22*sin(2*PI*55*pow(2,{root}/12)*t)*exp(-mod(t,0.5)*5)"
                f"+0.025*(random(0)*2-1)*exp(-mod(t+0.125,0.25)*60)")
        af = "lowpass=f=4000,aecho=0.8:0.5:375|750:0.25|0.15,highpass=f=35,loudnorm=I=-19:TP=-2,afade=t=in:d=2"
    else:
        # slow evolving drone in A minor: root, fifth, octave, tenth, each breathing at its own rate, then a long echo
        tones = [(55, .10, .031, 0), (110, .13, .05, 1), (164.81, .08, .07, 2), (220, .06, .043, 3),
                 (261.63, .04, .09, 4), (329.63, .035, .061, 5), (440, .015, .11, 6)]
        expr = "+".join(f"{a}*sin(2*PI*{f}*t)*(0.55+0.45*sin(2*PI*{r}*t+{p}))" for f, a, r, p in tones)
        af = "lowpass=f=2200,aecho=0.8:0.6:1100|1900:0.35|0.25,highpass=f=40,loudnorm=I=-20:TP=-2,afade=t=in:d=4"
    print(f"making the original {score} score ...", flush=True)
    ffmpeg("-f", "lavfi", "-i", f"aevalsrc='{expr}':s=48000:d=600", "-af", af + ",pan=stereo|c0=c0|c1=c0",
           "-c:a", "pcm_s16le", out)
    return out


# ---------------------------------------------------------------- timing
def weight(text):
    return len(text) + 12 * len(re.findall(r"[.!?;:।]", text)) + 5 * len(re.findall(r",", text))


def chunks(text, limit=78):
    """Caption lines: sentence pieces of at most ~limit characters, split at commas, then evenly by words."""
    out = []
    for sent in re.split(r"(?<=[.!?।])\s+", re.sub(r"\s+", " ", text).strip()):
        if len(sent) <= limit:
            out.append(sent)
            continue
        parts, cur = [], ""
        for piece in re.split(r"(?<=[,;:—])\s+", sent):
            if cur and len(cur) + len(piece) + 1 > limit:
                parts.append(cur)
                cur = piece
            else:
                cur = f"{cur} {piece}".strip()
        parts.append(cur)
        for p in parts:
            words = p.split()
            n = -(-len(p) // limit)
            per = -(-len(words) // n)
            out += [" ".join(words[i:i + per]) for i in range(0, len(words), per)]
    return [c for c in out if c]


# ---------------------------------------------------------------- styles, themes, brands
STING_COLOURS = ("#ff8a00", "#d6001c")   # the channel sting is always the "fire" vox intro (brands/themes/JIGYASA_intro_vox_fire.mp4)
TRANS_SEC = {"cut": 0, "fade": 0.8, "zoom": 0.45, "whip": 0.35, "slide": 0.45, "blur": 0.6, "flash": 0.3,
             "iris": 0.55, "glitch": 0.3, "burn": 0.9, "wipe": 0.45, "spin": 0.5,
             "ink": 0.75, "page": 0.6}      # ink: an ink blot spreads open; page: a parchment page turns over
SKINS = tuple(SKIN_SETUP)    # "skin" in documentary.json: typed page text, notes, plates, own title / fact / grade
LAYOUT = {   # seconds
    "documentary": {"title": 5.0, "gap": 2.4, "tail": 1.2, "outro": 5.0, "lead": 0.15},
    "viral": {"title": 2.6, "gap": 1.8, "tail": 0.8, "outro": 12.0, "lead": 0.12},
}
STING = 5.0          # channel intro length (frames 150 in Intro.tsx)
STING_REVEAL = 66    # frame of the boom inside the sting
SFX_DIR = os.path.join(KIT, "assets", "sfx")


def sting_times(brand):
    """(length s, reveal frame) of the channel sting; a brand can set its own ("sting", "reveal" in seconds)."""
    if not brand:
        return STING, STING_REVEAL
    rv = int(round(float(brand["reveal"]) * FPS)) if brand.get("reveal") else STING_REVEAL
    return float(brand.get("sting", STING)), rv


def load_brand(doc):
    b = doc.get("brand")
    if not b:
        return None
    if isinstance(b, str):
        p = os.path.join(KIT, "brands", f"{b}.json")
        if not os.path.exists(p):
            die(f"brand '{b}' not found: {p}")
        b = json.load(open(p, encoding="utf-8"))
    return b


def look(doc):
    """Everything about the look, from documentary.json, then the brand, then the style defaults."""
    brand = load_brand(doc) or {}
    style = doc.get("style", "viral" if brand else "documentary")
    skin = doc.get("skin") or brand.get("skin")
    if skin not in SKINS:
        die(f'documentary.json needs "skin": one of {", ".join(SKINS)} (got {skin!r})')
    a1, a2 = SKIN_SETUP[skin]["accent"], SKIN_SETUP[skin]["accent2"]
    return {"style": style, "brand": brand or None, "accent": doc.get("accent") or a1,
            "accent2": doc.get("accent2") or a2, "sfx": doc.get("sfx", style == "viral"), "skin": skin,
            "L": dict(LAYOUT[style], **({"gap": float(gap)} if (gap := doc.get("chapter_sec") or brand.get("chapter_sec")) else {}),
                      **({"title": float(doc["title_sec"])} if doc.get("title_sec") else {}),
                      **({"outro": float(doc["outro_sec"])} if doc.get("outro_sec") else {})),
            "cycle": doc.get("transition_cycle") or SKIN_SETUP[skin]["transition_cycle"],
            "chapter_tr": doc.get("chapter_transition") or brand.get("chapter_transition")}


# ---------------------------------------------------------------- sound effects (generated once, original)
SFX_RECIPES = {
    "whoosh": ["-f", "lavfi", "-i", "anoisesrc=d=0.7:c=pink:a=0.9", "-af",
               "highpass=f=300,lowpass=f=5000,afade=t=in:d=0.38:curve=exp,afade=t=out:st=0.38:d=0.32,volume=1.6"],
    "whoosh_soft": ["-f", "lavfi", "-i", "anoisesrc=d=0.9:c=brown:a=0.9", "-af",
                    "highpass=f=150,lowpass=f=2500,afade=t=in:d=0.5:curve=exp,afade=t=out:st=0.5:d=0.4,volume=2"],
    "boom": ["-f", "lavfi", "-i", "aevalsrc='0.95*sin(2*PI*(38+70*exp(-t*14))*t)*exp(-t*2.6)':s=48000:d=2.2",
             "-af", "lowpass=f=900,volume=1.4"],
    "impact": ["-f", "lavfi", "-i",
               "aevalsrc='0.8*sin(2*PI*(60+120*exp(-t*25))*t)*exp(-t*7)+0.25*(random(0)*2-1)*exp(-t*30)':s=48000:d=1",
               "-af", "lowpass=f=3000"],
    "riser": ["-f", "lavfi", "-i",
              "aevalsrc='(t/2.2)*0.5*sin(2*PI*(120*t+90*t*t*t)) + (t/2.2)*0.3*(random(0)*2-1)':s=48000:d=2.2",
              "-af", "highpass=f=200,lowpass=f=6000,afade=t=out:st=2.1:d=0.1"],
    "pop": ["-f", "lavfi", "-i", "aevalsrc='0.8*sin(2*PI*(900-500*t)*t)*exp(-t*35)':s=48000:d=0.25"],
    "ding": ["-f", "lavfi", "-i",
             "aevalsrc='0.4*sin(2*PI*1318*t)*exp(-t*3)+0.3*sin(2*PI*1975*t)*exp(-t*4)':s=48000:d=1.4"],
    "glitch": ["-f", "lavfi", "-i", "anoisesrc=d=0.3:c=white:a=0.6", "-af",
               "acrusher=bits=3:samples=40:mix=1,afade=t=out:st=0.2:d=0.1,volume=0.8"],
    "shimmer": ["-f", "lavfi", "-i",
                "aevalsrc='0.15*(sin(2*PI*2093*t)+sin(2*PI*2637*t)+sin(2*PI*3136*t))*(0.5+0.5*sin(2*PI*9*t))*exp(-t*1.6)':s=48000:d=1.8"],
    # manuscript skin: typewriter keys (3 variants), the carriage bell, paper, scroll, temple bell
    "key1": ["-f", "lavfi", "-i", "aevalsrc='(random(0)*2-1)*exp(-t*200)*0.8+0.45*sin(2*PI*1750*t)*exp(-t*140)"
             "+0.5*sin(2*PI*170*t)*exp(-t*70)':s=48000:d=0.09", "-af", "highpass=f=180,volume=1.2"],
    "key2": ["-f", "lavfi", "-i", "aevalsrc='(random(0)*2-1)*exp(-t*230)*0.8+0.4*sin(2*PI*2150*t)*exp(-t*160)"
             "+0.45*sin(2*PI*205*t)*exp(-t*80)':s=48000:d=0.08", "-af", "highpass=f=180,volume=1.2"],
    "key3": ["-f", "lavfi", "-i", "aevalsrc='(random(0)*2-1)*exp(-t*180)*0.85+0.4*sin(2*PI*1500*t)*exp(-t*130)"
             "+0.55*sin(2*PI*150*t)*exp(-t*60)':s=48000:d=0.1", "-af", "highpass=f=160,volume=1.2"],
    "typebell": ["-f", "lavfi", "-i", "aevalsrc='0.45*sin(2*PI*2900*t)*exp(-t*5)+0.22*sin(2*PI*4350*t)*exp(-t*7)"
                 "+0.1*sin(2*PI*6100*t)*exp(-t*9)':s=48000:d=1.3"],
    "paper": ["-f", "lavfi", "-i", "anoisesrc=d=0.7:c=pink:a=0.8", "-af",
              "bandpass=f=2600:w=3000,tremolo=f=22:d=0.7,afade=t=in:d=0.12,afade=t=out:st=0.25:d=0.45,volume=1.6"],
    "scroll": ["-f", "lavfi", "-i", "anoisesrc=d=1.0:c=brown:a=0.9", "-af",
               "lowpass=f=1800,highpass=f=120,tremolo=f=11:d=0.8,afade=t=in:d=0.1,afade=t=out:st=0.5:d=0.5,volume=2.2"],
    "templebell": ["-f", "lavfi", "-i", "aevalsrc='0.34*sin(2*PI*523*t)*exp(-t*1.1)+0.24*sin(2*PI*1307*t)*exp(-t*1.7)"
                   "+0.15*sin(2*PI*2210*t)*exp(-t*2.4)+0.09*sin(2*PI*3150*t)*exp(-t*3.4)"
                   "+0.2*sin(2*PI*261*t)*exp(-t*0.9)':s=48000:d=3.5", "-af", "aecho=0.8:0.6:120:0.3"],
}


def ensure_sfx():
    os.makedirs(SFX_DIR, exist_ok=True)
    for name, recipe in SFX_RECIPES.items():
        out = os.path.join(SFX_DIR, name + ".wav")
        if not os.path.exists(out):
            ffmpeg(*recipe, "-ac", "2", "-ar", "48000", out)
    return SFX_DIR


VOX_ART = os.path.join(KIT, "brands", "vox")
VOX_CARDS = [3, 10, 15, 20, 25, 30, 35, 42]    # frames on the 93-frame clock, as CARDS / VOX_EVENTS in VoxIntro.tsx
VOX_LABELS = [46, 49, 52, 55, 58, 61]


def vox_sound(reveal_f, length_s):
    """Soundtrack of the vox sting, timed to VoxIntro.tsx: paper slides and taps as the photos land, a rising marimba
    note per photo, label pops, marker squeaks, the sheet sliding up, a stamp thud with a marimba chord on the name,
    typewriter clicks, a pen underline and the paper pulled away. Original, made with numpy. Cached by timing."""
    import numpy as np
    import wave
    out = os.path.join(SFX_DIR, f"vox_{reveal_f}_{int(length_s * 1000)}.wav")
    if os.path.exists(out):
        return out
    sr, k, R = 48000, reveal_f / 93, reveal_f
    n = int(length_s * sr)
    mix = np.zeros(n)
    rng = np.random.default_rng(7)

    def band(x, lo, hi):
        X = np.fft.rfft(x)
        f = np.fft.rfftfreq(len(x), 1 / sr)
        X[(f < lo) | (f > hi)] = 0
        return np.fft.irfft(X, len(x))

    def add(at_f, x, vol):
        i = int(at_f / FPS * sr)
        if 0 <= i < n:
            x = x[: n - i]
            mix[i:i + len(x)] += x * vol

    def tt(d):
        return np.arange(int(d * sr)) / sr

    def slide(d=0.22):
        t = tt(d)
        env = np.minimum(1, t / (d * 0.35)) * np.exp(-np.maximum(0, t - d * 0.35) * 14)
        return band(rng.standard_normal(len(t)), 700, 6500) * env

    def tap():
        t = tt(0.14)
        return np.sin(2 * np.pi * (85 + 90 * np.exp(-t * 60)) * t) * np.exp(-t * 32) + \
            band(rng.standard_normal(len(t)), 1500, 8000) * np.exp(-t * 120) * 0.5

    def marimba(f, d=0.9, decay=7):
        t = tt(d)
        return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 30)
                + 0.12 * np.sin(2 * np.pi * f * 10 * t) * np.exp(-t * 60)) * np.exp(-t * decay) * np.minimum(1, t * 400)

    def pop():
        t = tt(0.09)
        return np.sin(2 * np.pi * (1400 - 4000 * t) * t) * np.exp(-t * 45)

    def squeak(d):
        t = tt(d)
        return band(rng.standard_normal(len(t)), 2200, 7000) * (0.55 + 0.45 * np.sin(2 * np.pi * 17 * t)) * \
            np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.05)

    def click():
        t = tt(0.04)
        return band(rng.standard_normal(len(t)), 1800, 9000) * np.exp(-t * 160) + \
            np.sin(2 * np.pi * 180 * t) * np.exp(-t * 90) * 0.6

    notes = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5, 1174.66, 1318.51]   # C major pentatonic, rising
    for i, c in enumerate(VOX_CARDS):
        add(c * k, slide(), 0.35)
        add((c + 6) * k, tap(), 0.55)
        add((c + 6) * k, marimba(notes[i]), 0.32)
    for lb in VOX_LABELS:
        add(lb * k, pop(), 0.22)
    add(56 * k, squeak(0.33), 0.16)                                 # marker circle
    add(62 * k, squeak(0.2), 0.14)                                  # arrow
    add(66 * k, squeak(0.15), 0.12)
    add(R - 11, slide(0.36), 0.5)                                   # the sheet
    t = tt(0.5)                                                     # the stamp
    add(R, np.sin(2 * np.pi * (55 + 70 * np.exp(-t * 25)) * t) * np.exp(-t * 7), 0.9)
    add(R, tap(), 0.8)
    for j, f in enumerate([261.63, 329.63, 392.0, 523.25, 659.25]):  # C major chord, a little strum
        add(R + j * 0.6, marimba(f, 2.2, 2.4), 0.2)
    add(R + 2, marimba(1046.5, 1.6, 3), 0.1)
    for j in range(7):                                              # J I G Y A S A
        add(R + 8 + 2 * j, click(), 0.3)
    add(R + 16, tap(), 0.6)                                         # rubber stamp
    for j in range(22, 46, 2):                                      # tagline typing
        add(R + j + rng.uniform(-0.4, 0.4), click(), 0.22)
    add(R + 44, squeak(0.33), 0.14)                                 # underline
    add(length_s * FPS - 10, slide(0.35), 0.5)                      # paper pulled away
    room = np.zeros(int(0.35 * sr))                                 # small room so it doesn't sound dry
    for d, g in ((0.023, 0.3), (0.051, 0.22), (0.089, 0.15), (0.143, 0.1), (0.21, 0.06)):
        room[int(d * sr)] = g
    room[0] = 1
    wet = np.fft.irfft(np.fft.rfft(mix, 2 * n) * np.fft.rfft(room, 2 * n), 2 * n)[:n]
    y = wet * np.minimum(1, (n - np.arange(n)) / (0.3 * sr))
    y = y / (np.abs(y).max() + 1e-9) * 0.85
    st = np.stack([y, np.concatenate([np.zeros(12), y[:-12]])], 1)  # a hair of stereo width
    os.makedirs(SFX_DIR, exist_ok=True)
    with wave.open(out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((st * 32767).astype("<i2").tobytes())
    return out


MUSIC_DIR = os.path.join(KIT, "brands", "music")
INTRO_MUSIC = ("Investigations.mp3", '"Investigations" Kevin MacLeod (incompetech.com) · Licensed under Creative Commons: '
                                     'By Attribution 4.0 License · http://creativecommons.org/licenses/by/4.0/')   # (file in brands/music, credit)


def intro_music(brand):
    """(file, credit) of the music under the channel sting: the brand's own ("intro_music", "intro_music_credit";
    "none" for silence) or the default. (None, "") when there is none."""
    own = (brand or {}).get("intro_music")
    if own == "none":
        return None, ""
    if own:
        return (own if os.path.isabs(own) else os.path.join(MUSIC_DIR, own)), brand.get("intro_music_credit", "")
    f = INTRO_MUSIC
    return (os.path.join(MUSIC_DIR, f[0]), f[1]) if os.path.exists(os.path.join(MUSIC_DIR, f[0])) else (None, "")


def with_music(snd, music, reveal_s, length_s):
    """The sting's sound with a music bed under it: the stretch of the track whose strongest beat lands on the
    reveal, faded in and out and kept under the effects. Cached next to the sting."""
    import numpy as np
    import wave
    out = snd[:-4] + f"_m_{slug(os.path.splitext(os.path.basename(music))[0])}.wav"
    if os.path.exists(out) and os.path.getmtime(out) > max(os.path.getmtime(snd), os.path.getmtime(music)):
        return out
    sr, hop = 48000, 480                                               # 100 analysis frames per second

    def decode(p):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        return np.frombuffer(raw, "<f4").reshape(-1, 2).astype(np.float64)

    fx, mu = decode(snd), decode(music)
    n = len(fx)
    mono = mu.mean(1)
    frames = np.lib.stride_tricks.sliding_window_view(mono, 2048)[::hop]
    mag = np.log1p(np.abs(np.fft.rfft(frames * np.hanning(2048), axis=1)))
    flux = np.concatenate([[0], np.maximum(0, np.diff(mag, axis=0)).sum(1)])
    flux = (flux - flux.mean()) / (flux.std() + 1e-9)
    rms = np.sqrt((frames ** 2).mean(1))
    L, R = int(length_s * 100), int(reveal_s * 100)
    best, off = -1e9, 0
    for o in range(100, len(flux) - L - 50):                           # skip the very start of the track
        hit = flux[o + R - 2:o + R + 3].max()
        body = rms[o:o + L].mean() / (rms.mean() + 1e-9)
        score = hit + 1.5 * min(body, 1.2) - 3 * (rms[o:o + 30].mean() < 0.4 * rms.mean())
        if score > best:
            best, off = score, o
    seg = mu[off * hop:off * hop + n]
    seg = np.pad(seg, ((0, n - len(seg)), (0, 0)))
    seg *= 0.06 / (np.sqrt((seg ** 2).mean()) + 1e-9)                  # a bed about 20 dB under the effects
    t = np.arange(n) / sr
    seg *= (np.minimum(1, t / 0.2) * np.minimum(1, (length_s - t) / 0.8))[:, None]
    y = fx + seg
    y /= max(1, np.abs(y).max() / 0.92)
    with wave.open(out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((y * 32767).astype("<i2").tobytes())
    print(f"  intro music: {os.path.basename(music)} from {off / 100:.2f} s (beat on the reveal)")
    return out


# ---------------------------------------------------------------- word timing: MMS forced alignment (+ Shruti check)
def norm(w):
    w = w.lower().replace("\u093c", "").replace("\u0901", "\u0902").replace("\u200d", "").replace("\u200c", "")
    return re.sub(r"[^\w\u0900-\u097f]", "", w).replace("\u0964", "")


MMS_MIN = 0.6          # scene confidence: read correctly ~0.85-0.95, different words ~0.4 (measured)
_MMS_STATE = {}


def script_times(wav, toks, proj):
    """[(start, end, score)] for every script token of one chapter wav: the script force-aligned to the recording
    (MMS, local CPU, cached in _dk/align). Stops with the install command when the aligner cannot run here."""
    if "why" not in _MMS_STATE:
        _MMS_STATE["why"] = mmsalign.available()
    if _MMS_STATE["why"]:
        die(f"word timing needs the MMS aligner: {_MMS_STATE['why']}")
    h = hashlib.md5(open(wav, "rb").read()).hexdigest()[:16]
    th = hashlib.md5(" ".join(toks).encode("utf-8")).hexdigest()[:10]
    cache = os.path.join(work(proj, "align"), f"{h}_mms_{th}.json")
    if os.path.exists(cache):
        return [tuple(x) for x in json.load(open(cache, encoding="utf-8"))["times"]]
    print(f"  word timing: {os.path.basename(wav)} (MMS forced alignment) ...", flush=True)
    try:
        res = mmsalign.align_tokens(wav, toks)
    except Exception as e:  # noqa: BLE001
        die(f"word timing: MMS failed on {os.path.basename(wav)} ({e}): check the recording")
    times = [(s, e, sc) for _, s, e, sc in res]
    json.dump({"engine": "mms", "times": times}, open(cache, "w", encoding="utf-8"))
    conf = sum(t[2] for t in times) / max(1, len(times))
    print(f"  word timing: {os.path.basename(wav)} by MMS ({len(times)} words, confidence {conf:.0%})", flush=True)
    return times


def heard_words(wav, lang, proj):
    """[(word, start, end)] of what the voice really says in one chapter wav: Shruti transcript timed by MMS (the
    kit's word-timing pipeline for a voice that does not read its script), cached in _dk/align. None when Shruti
    cannot run here (cactus-compute missing): the caller then shows the script words only."""
    h = hashlib.md5(open(wav, "rb").read()).hexdigest()[:16]
    cache = os.path.join(work(proj, "align"), f"{h}_{lang}_shruti.json")
    if os.path.exists(cache):
        return [tuple(x) for x in json.load(open(cache, encoding="utf-8"))["words"]]
    if "shruti" not in _MMS_STATE:
        _MMS_STATE["shruti"] = mmsalign.shruti_available()
        if _MMS_STATE["shruti"]:
            print(f"  heard text: Shruti not available ({_MMS_STATE['shruti']})", flush=True)
    if _MMS_STATE["shruti"]:
        return None
    print(f"  heard text: {os.path.basename(wav)} (Shruti) ...", flush=True)
    try:
        r = mmsalign.time_voice(wav, None, lang, log=lambda m: None)
    except Exception as e:  # noqa: BLE001
        print(f"  heard text: Shruti failed on {os.path.basename(wav)} ({e})", flush=True)
        return None
    words = [(w, s, e) for w, s, e, _ in r["words"]]
    json.dump({"engine": "shruti+mms", "words": words}, open(cache, "w", encoding="utf-8"), ensure_ascii=False)
    return words


def chapter_tokens(ch):
    toks, owner = [], []
    for si, sc in enumerate(ch["scenes"]):
        tk = spoken_tokens(sc["text"])
        toks += tk
        owner += [si] * len(tk)
    return toks, owner


def spread(tokens, total):
    """Draft times without a recording: the tokens spread over `total` seconds by length."""
    lens = [len(t) + 2 for t in tokens]
    acc, out = 0.0, []
    for ln in lens:
        d = max(0.05, total) * ln / max(1, sum(lens))
        out.append((acc, acc + d))
        acc += d
    return out


def spoken_tokens(text):
    return [t for t in re.sub(r"\s+", " ", text).strip().split(" ") if t]


def caption_words(cap_text, spoken, spoken_times):
    """Caption tokens (may use digits / *highlight*) timed by aligning them to the spoken tokens of the scene."""
    toks = spoken_tokens(cap_text)
    clean = [t.replace("*", "") for t in toks]
    import difflib
    times = [None] * len(toks)
    a, b = [norm(t) for t in clean], [norm(t) for t in spoken]
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            times[blk.a + k] = spoken_times[blk.b + k]
    s0, s1 = spoken_times[0][0], spoken_times[-1][1]
    i = 0
    while i < len(toks):                       # unmatched (e.g. "1859" for "अठारह सौ उनसठ"): spread between
        if times[i]:
            i += 1
            continue
        j = i
        while j < len(toks) and not times[j]:
            j += 1
        t0 = times[i - 1][1] if i > 0 else s0
        t1 = times[j][0] if j < len(toks) else s1
        step = max(0.04, (t1 - t0) / (j - i))
        for k in range(i, j):
            times[k] = (t0 + step * (k - i), t0 + step * (k - i + 1))
        i = j
    out, inside = [], False                    # *one word* or *several words* get the highlight tag
    for t, c, tm in zip(toks, clean, times):
        core = re.sub(r"[।॥,.!?;:—\"'”’)]+$", "", t)          # "*कंकाल*।" closes the highlight too
        opens, closes = t.startswith("*"), core.endswith("*") and len(core) > 1
        out.append({"w": c, "t": tm[0], "e": tm[1], "hl": inside or opens or bool(re.search(r"\d", c))})
        inside = (inside or opens) and not closes
    return out


def spoken_at(page, spoken, times):
    """For every *highlight* in a page text: the second its first word is spoken in the scene (None: not spoken)."""
    out = []
    for seg in re.findall(r"\*([^*]+)\*", page):
        first = norm(seg.split()[0]) if seg.split() else ""
        hit = None
        if first and not re.search(r"\d", first):
            for w, tm in zip(spoken, times):
                n = norm(w)
                if n and (n == first or (len(first) > 2 and n.startswith(first[:max(3, len(first) - 2)]))):
                    hit = tm[0]
                    break
        out.append(hit)
    return out


def chapter_durs(proj, doc):
    meta = os.path.join(proj, "_dk", "tts", "chapters.json")
    if not os.path.exists(meta):
        die("voiceover is not made yet: run `dockit.py tts` first")
    m = json.load(open(meta, encoding="utf-8"))
    if m["hash"] != [chapter_text(c) for c in doc["chapters"]]:
        die("the narration changed since the voiceover was made: run `dockit.py tts` again")
    return m["durations"]


def pick_transition(style, i, first_of_chapter, after_sting, prev, cycle=None, chapter_tr=None):
    """cycle (documentary.json "transition_cycle") is played in order; chapter_tr ("chapter_transition") opens chapters."""
    if i == 0:
        return "cut" if style == "viral" else "fade"
    if style == "viral" and after_sting:
        return "zoom"
    if first_of_chapter and chapter_tr:
        return chapter_tr
    t = cycle[i % len(cycle)]
    return "fade" if t == prev else t


def timeline(proj, doc, words=True):
    lk = look(doc)
    L, style, brand = lk["L"], lk["style"], lk["brand"]
    durs = chapter_durs(proj, doc)
    chapters = doc["chapters"]
    hook = bool(chapters[0].get("hook"))
    t = 0.0
    starts, cards, front = [], [], {}
    regular = chapters[1:] if hook else chapters
    if hook:
        starts.append(0.4)
        t = 0.4 + durs[0] + 0.5
    if brand:
        front["sting"] = (t, sting_times(brand)[0])
        t += sting_times(brand)[0]
    front["title"] = (t, L["title"])
    t += L["title"]
    cards_on = doc.get("chapter_cards", True)    # false: no chapter cards, one chapter runs straight into the next
    for k, ch in enumerate(regular):
        idx = k + (1 if hook else 0)
        if cards_on:
            cards.append({"start": t, "len": L["gap"], "number": f"{int(ch.get('number') or k + 1):02}", "title": ch["title"]})   # "number" in a chapter: e.g. a countdown
            t += L["gap"]
        elif k:
            t += 0.25                             # a breath between chapters
        starts.append(t)
        t += durs[idx]
    voice_end = t
    outro = voice_end + L["tail"]
    total = outro + L["outro"]

    # words of every chapter, timed
    wavs = chapter_wavs(proj, doc)
    scenes, srt, facts, speech = [], [], [], []
    prev_t = None
    for ci, ch in enumerate(chapters):
        s0, d = starts[ci], durs[ci]
        speech.append((s0, s0 + d))
        toks, owner = chapter_tokens(ch)
        times = [(a, b) for a, b, _ in script_times(wavs[ci], toks, proj)] if words else spread(toks, d)
        block_start = 0.0 if (hook and ci == 0) else (cards[ci - (1 if hook else 0)]["start"] if cards_on else None)
        if not hook and ci == 0 and "title" in front:
            block_start = front["title"][0]          # the first image sits under the title
        if hook and ci == 1:
            block_start = front["title"][0]
        for si, sc in enumerate(ch["scenes"]):
            idx = [k for k, o in enumerate(owner) if o == si]
            st = [times[k] for k in idx]
            first = s0 + st[0][0] - L["lead"]
            start = block_start if si == 0 and block_start is not None else first
            after_sting = brand and si == 0 and (ci == (1 if hook else 0))
            tr = sc.get("transition") or pick_transition(style, len(scenes), si == 0, after_sting, prev_t, lk["cycle"], lk["chapter_tr"])
            if tr not in TRANS_SEC:
                die(f"scene {sc['id']}: transition must be one of {', '.join(TRANS_SEC)}")
            prev_t = tr
            fx = list(sc.get("fx", [])) if isinstance(sc.get("fx", []), list) else [sc["fx"]]
            if style == "viral" and (si == 0 or sc.get("fact")) and "punch" not in fx:
                fx.append("punch")
            scenes.append({"id": sc["id"], "start": start, "move": sc.get("move", "drift"),
                           "focus": sc.get("focus", [0.5, 0.5]), "trans": tr, "fx": fx, "clip": sc.get("clip"),
                           "layout": sc.get("layout", "full"), "page": sc.get("page"), "note": sc.get("note")})
            sp_abs = [(s0 + a, s0 + b) for a, b in st]
            if sc.get("page"):              # manuscript: each *highlight* sweeps on when the narrator says it
                scenes[-1]["page_hl"] = spoken_at(sc["page"], [toks[k] for k in idx], sp_abs)
            # subtitles file (nothing is burned into the picture): sentence-sized lines
            sw = caption_words(sc.get("caption") or sc["text"], [toks[k] for k in idx], sp_abs)
            for sent in chunks(" ".join(w["w"] for w in sw)):
                n = len(sent.split())
                g, sw = sw[:n], sw[n:]
                if g:
                    srt.append({"start": g[0]["t"], "end": g[-1]["e"] + 0.2, "text": sent})
            if sc.get("fact"):
                f = sc["fact"] if isinstance(sc["fact"], list) else [sc["fact"]]
                at = first + 0.35
                if sc.get("fact_at"):
                    hit = [w for w in caption_words(sc.get("caption") or sc["text"], [toks[k] for k in idx], sp_abs)
                           if norm(sc["fact_at"]) in norm(w["w"])]
                    at = hit[0]["t"] if hit else at
                facts.append({"start": at, "end": at + 4.2, "text": f[0], "sub": f[1] if len(f) > 1 else ""})
    for i, s in enumerate(scenes):
        s["end"] = scenes[i + 1]["start"] if i + 1 < len(scenes) else outro
        if hook and front.get("sting") and s["end"] > front["sting"][0] and s["start"] < front["sting"][0]:
            s["end"] = front["sting"][0] + 0.5        # the sting covers the rest
    for i, f in enumerate(facts):
        nxt = [s["start"] - TRANS_SEC[s["trans"]] for s in scenes if s["start"] > f["start"] + 0.5]   # gone before the next transition
        f["end"] = min(f["end"], (nxt[0] if nxt else outro) - 0.15)
    return {"look": lk, "starts": starts, "durs": durs, "front": front, "cards": cards, "scenes": scenes,
            "srt": srt, "facts": facts, "speech": speech, "voice_end": voice_end,
            "outro": outro, "total": total}


def build_voice(proj, doc, tl):
    """voiceover.wav laid out exactly on the timeline: silence, chapter, silence, chapter ...
    Each chapter gets one linear gain to the same loudness (they are separate recordings), then one lookahead limiter
    catches the rare peak. No dynamic loudnorm (it pumped and distorted); no hard clipping anywhere."""
    ws = chapter_wavs(proj, doc)
    target = float(doc.get("voice_lufs", (load_brand(doc) or {}).get("voice_lufs", VOICE_LUFS)))
    ins, fg, cursor, n = [], "", 0.0, 0
    for st, w, d in zip(tl["starts"], ws, tl["durs"]):
        gap = max(0.02, st - cursor)
        have = lufs(w)
        gain = max(-12.0, min(18.0, target - have)) if have is not None else 0.0
        ins += ["-f", "lavfi", "-t", f"{gap:.3f}", "-i", "anullsrc=r=48000:cl=mono", "-i", w]
        fg += f"[{n}:a]aformat=sample_rates=48000:channel_layouts=mono[a{n}];" \
              f"[{n + 1}:a]aresample=48000,volume={gain:.2f}dB,aformat=sample_rates=48000:channel_layouts=mono[a{n + 1}];"
        n += 2
        cursor = st + d
    # the limiter looks ahead VOICE_ATTACK ms, so its output is that late: cut it off again to keep the sync exact
    fg += "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1," \
        f"alimiter=limit={VOICE_CEIL}:attack={VOICE_ATTACK}:release={VOICE_RELEASE}:level=0," \
        f"atrim=start={VOICE_ATTACK / 1000:.3f},asetpts=PTS-STARTPTS[out]"
    out = os.path.join(proj, "voiceover.wav")
    ffmpeg(*ins, "-filter_complex", fg, "-map", "[out]", "-ac", "1", "-c:a", "pcm_s16le", out)
    return out


def cmd_check(args):
    proj = os.path.abspath(positional(args)[0])
    doc = load(proj)
    tl = timeline(proj, doc)
    lk = tl["look"]
    warn = 0
    print(f"look: {lk['style']}, skin {lk['skin']}, no burned-in captions" +
          (f", brand {lk['brand']['latin']}" if lk["brand"] else ""))
    print(f"{'scene':<6} {'start':>7} {'len':>5}  {'move':<10} {'trans':<7} image")
    for s in tl["scenes"]:
        img = s["clip"] or image_for(proj, s["id"])
        ln = s["end"] - s["start"]
        flag = ""
        if not img or (s["clip"] and not os.path.exists(os.path.join(proj, s["clip"]))):
            flag, warn = "  <- MISSING image/clip", warn + 1
        elif ln > 12:
            flag, warn = "  <- long: split the line into two scenes", warn + 1
        elif ln < 1.5:
            flag, warn = "  <- short", warn + 1
        print(f"{s['id']:<6} {s['start']:7.1f} {ln:5.1f}  {s['move']:<10} {s['trans']:<7} "
              f"{os.path.basename(img) if img else '-'}{flag}")
    for f in tl["facts"]:
        if f["end"] - f["start"] < 1.5:
            print(f"WARN fact '{f['text']}' only {f['end'] - f['start']:.1f} s: move it to a longer scene")
            warn += 1
    print(f"\n{len(tl['scenes'])} images, {len(tl['srt'])} subtitle lines, {len(tl['cards'])} chapter cards, "
          f"{len(tl['facts'])} facts, length {tl['total'] / 60:.1f} min" + (f", {warn} warning(s)" if warn else ", OK"))
    return warn


def mmss(s):
    return f"{int(s // 60)}:{s % 60:04.1f}"


def timing_path(proj):
    return os.path.join(proj, "_dk", "timing.json")


def cmd_timing(args):
    """timing <project>: times every chapter recording (script force-aligned by MMS; where the voice does not read the
    script, Shruti writes what it really says) and writes
    timing.md + _dk/timing.json:
    each scene's start / end / length in the final video, the words the voice really says there, and flags (long
    scene to split, short scene to merge, voice differs from the script, clip longer than its scene). Run it after
    `tts`, before `master`, so the Flow prompts are written for the scenes as they are actually timed."""
    proj = os.path.abspath(positional(args)[0])
    doc = load(proj)
    tl = timeline(proj, doc)
    pace = PACE.get(doc.get("pace"), {})
    target = pace.get("scene_sec", 6)
    wavs = chapter_wavs(proj, doc)
    lang = doc.get("lang", "en")
    owner = {}
    for ci, ch in enumerate(doc["chapters"]):
        for sc in ch["scenes"]:
            owner[sc["id"]] = (ci, sc)
    script_w = []                                # per chapter: (script word, start, end, aligner score)
    for ci, ch in enumerate(doc["chapters"]):
        s0 = tl["starts"][ci]
        toks, _ = chapter_tokens(ch)
        script_w.append([(w, s0 + a, s0 + b, sc) for w, (a, b, sc) in zip(toks, script_times(wavs[ci], toks, proj))])
    heard = {}                                   # per chapter, only where needed: what Shruti hears (word, start, end)

    def heard_in(ci, t0, t1):
        if ci not in heard:
            hw = heard_words(wavs[ci], lang, proj)
            heard[ci] = None if hw is None else [(w, tl["starts"][ci] + a, tl["starts"][ci] + b) for w, a, b in hw]
        return None if heard[ci] is None else [w for w, a, b in heard[ci] if t0 <= (a + b) / 2 < t1]

    rows, warn = [], 0
    for i, s in enumerate(tl["scenes"]):
        ci, sc = owner[s["id"]]
        nxt = tl["scenes"][i + 1]["start"] if i + 1 < len(tl["scenes"]) else 1e9
        inside = [x for x in script_w[ci] if s["start"] - 0.3 <= (x[1] + x[2]) / 2 < nxt]
        ln = s["end"] - s["start"]
        # the scene's own words + how sure the aligner is they are said there
        said = [w + ("(?)" if sc_ < 0.3 else "") for w, a, b, sc_ in inside]
        ratio = sum(x[3] for x in inside) / len(inside) if inside else None
        if ratio is not None and ratio < MMS_MIN:    # misread? show what the voice really says (Shruti)
            hw = heard_in(ci, s["start"] - 0.3, nxt)
            if hw:
                said = ["[Shruti hears]"] + hw
        flags = []
        framed = i + 1 < len(tl["scenes"]) and tl["scenes"][i + 1]["start"] == tl["front"].get("title", (None,))[0]
        under_title = s["start"] == tl["front"].get("title", (None,))[0]   # runs on under the sting / title page
        if ln > target * 1.6 and not framed and not under_title:
            flags.append(f"long ({ln:.1f} s): split into two scenes with two images")
        if ln < 2:
            flags.append(f"short ({ln:.1f} s): merge with the scene before or after")
        if ratio is None and not under_title:
            flags.append("no words in this scene: check where it starts")
        elif ratio is not None and ratio < MMS_MIN:
            flags.append(f"voice differs from the script ({ratio:.0%} aligner confidence): "
                         "listen; misread -> re-record the chapter")
        if sc.get("clip_prompt") and ln > 8.5:
            flags.append(f"clip_prompt on a {ln:.1f} s scene: a clip is 8 s, split the scene or drop the clip")
        warn += len(flags)
        rows.append({"id": s["id"], "chapter": ci + 1, "start": round(s["start"], 2), "end": round(s["end"], 2),
                     "len": round(ln, 2), "text": sc["text"], "heard": " ".join(said), "match": None if ratio is None else round(ratio, 2),
                     "flags": flags, "fact_at": sc.get("fact_at"), "clip": bool(sc.get("clip_prompt"))})
    sig = [[sc["id"], sc["text"]] for sc in scenes_of(doc)]
    json.dump({"scenes": rows, "sig": sig, "total": tl["total"]}, open(timing_path(proj), "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)
    lens = [r["len"] for r in rows]
    L = [f"# Timing - {doc.get('title', '')}", "",
         f"Timed from your recordings. Video {mmss(tl['total'])} ({tl['total'] / 60:.1f} min"
         + (f", target {doc['minutes']} min" if doc.get("minutes") else "") + f"), {len(rows)} scenes, "
         f"scene length avg {sum(lens) / len(lens):.1f} s (pace target ~{target} s), min {min(lens):.1f}, "
         f"max {max(lens):.1f}. {warn} flag(s).", "",
         "| scene | ch | start | end | len | the voice says here | flags |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['id']}{' 🎬' if r['clip'] else ''} | {r['chapter']} | {mmss(r['start'])} | {mmss(r['end'])} | "
                 f"{r['len']:.1f} | {r['heard'] or '(no words: under the title / music)'} | "
                 f"{'; '.join(r['flags'])} |")
    out = os.path.join(proj, "timing.md")
    open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(f"{'scene':<6} {'start':>7} {'end':>7} {'len':>5}  flags")
    for r in rows:
        print(f"{r['id']:<6} {mmss(r['start']):>7} {mmss(r['end']):>7} {r['len']:5.1f}  {'; '.join(r['flags'])}")
    print(f"-> {out}\n   video {tl['total'] / 60:.1f} min, {len(rows)} scenes, {warn} flag(s)")


# ---------------------------------------------------------------- render
def public_dir(proj):
    """The project's own Remotion public folder (<proj>\\_dk\\public): a render bundles only this project's assets."""
    return os.path.join(proj, "_dk", "public")


def link_or_copy(src, dst):
    """Hard-link src to dst (instant, no extra disk space on the same drive); copy when linking is not possible."""
    if os.path.exists(dst):
        os.remove(dst)
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


# ---------------------------------------------------------------- manuscript skin: typewriter text + its key sounds
def graphemes(s):
    """Devanagari-aware letters: a base letter with its matras / nukta / virama-joined conjuncts is one keystroke."""
    out = []
    for ch in s:
        if out and (unicodedata.category(ch) in ("Mn", "Mc") or ch in "‌‍" or out[-1].endswith("्")):
            out[-1] += ch
        else:
            out.append(ch)
    return out


def typed(text, start, cps, seed, room=None):
    """(letters without the *stars*, the second each letter appears, [[from, to] letter ranges of each highlight]).
    room: seconds the typing may take at most (it speeds up to fit)."""
    clean, ranges, inside = [], [], False
    for g in graphemes(text):
        if g == "*":
            if inside:
                ranges[-1][1] = len(clean)
            else:
                ranges.append([len(clean), len(clean)])
            inside = not inside
            continue
        clean.append(g)
    if inside:
        ranges[-1][1] = len(clean)
    if room:
        cps = max(cps, len(clean) / max(0.4, room))
    rnd = random.Random(seed)
    t, times = start, []
    for g in clean:
        times.append(t)
        t += (1 / cps) * (0.7 + 0.6 * rnd.random()) * (2.2 if g in "।,—…?:" else 1)
    return clean, times, ranges


_KEYS = {}


def key_samples():
    if not _KEYS:
        d = ensure_sfx()
        for n in ("key1", "key2", "key3", "typebell"):
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(d, n + ".wav"), "-f", "s16le", "-ac", "1",
                                  "-ar", "48000", "-"], capture_output=True).stdout
            _KEYS[n] = array.array("h", raw)
    return _KEYS


def type_track(proj, clicks, bell_at=None):
    """One wav: a typewriter key at every time in `clicks` (seconds from 0), plus an optional carriage bell."""
    h = hashlib.md5(json.dumps([round(c, 3) for c in clicks] + [bell_at]).encode()).hexdigest()[:12]
    out = os.path.join(work(proj, "type"), f"type_{h}.wav")
    if os.path.exists(out):
        return out
    ks, sr = key_samples(), 48000
    buf = array.array("f", bytes(4 * int((max(clicks + [bell_at or 0]) + 1.5) * sr)))
    rnd = random.Random(h)

    def mix(smp, at, v):
        o = int(at * sr)
        n = min(len(smp), len(buf) - o)
        for i in range(n):
            buf[o + i] += smp[i] * v

    for c in clicks:
        mix(ks[rnd.choice(("key1", "key2", "key3"))], c + rnd.uniform(-0.004, 0.004), 0.7 + 0.45 * rnd.random())
    if bell_at is not None:
        mix(ks["typebell"], bell_at, 0.55)
    pcm = array.array("h", (max(-32767, min(32767, int(x))) for x in buf))
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    return out


def stage(proj, doc, tl, music):
    """Link assets into <proj>/_dk/public/proj/<key>/ and write the props; returns the props path."""
    key = hashlib.md5(proj.lower().encode()).hexdigest()[:8]
    pub_rel = f"proj/{doc.get('name') or slug(doc['title'])}_{key}"
    pub = os.path.join(public_dir(proj), *pub_rel.split("/"))
    os.makedirs(os.path.join(pub, "images"), exist_ok=True)

    def put(src, name):
        dst = os.path.join(pub, *name.split("/"))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src) or \
                os.path.getsize(dst) != os.path.getsize(src):
            link_or_copy(src, dst)
        return f"{pub_rel}/{name}"

    lk = tl["look"]
    brand = lk["brand"]
    f = lambda s: int(round(s * FPS))
    scenes = []
    for s in tl["scenes"]:
        item = {"start": f(s["start"]), "end": f(s["end"]), "move": s["move"], "focus": s["focus"],
                "trans": s["trans"], "tdur": f(TRANS_SEC[s["trans"]]), "fx": s["fx"]}
        if s["clip"]:
            src = os.path.join(proj, s["clip"])
            if not os.path.exists(src):
                die(f"clip for {s['id']} is missing: {src}")
            item["clip"] = put(src, "clips/" + os.path.basename(src))
            need = (s["end"] - s["start"]) + TRANS_SEC[s["trans"]]
            item["clipRate"] = round(min(1.0, (duration(src) - 0.1) / max(0.1, need)), 3)   # never runs out
        else:
            img = image_for(proj, s["id"])
            if not img:
                die(f"image for {s['id']} is missing (images/{s['id']}.png): get it from Flow, or run `check`")
            item["img"] = put(img, "images/" + os.path.basename(img))
        item["tdur"] = min(item["tdur"], max(0, item["start"] - (scenes[-1]["start"] if scenes else 0) - 2))
        scenes.append(item)

    noir = lk["skin"] == "noir"
    typing = []                       # (absolute second of the first key, wav) for every typed text
    fr = lambda x: round(x * FPS, 2)

    def type_on(text, start, cps, seed, room, bell=False):
        chars, times, ranges = typed(text, start, cps, seed, room)
        keys = [t for g, t in zip(chars, times) if g.strip()]
        if keys and doc.get("type_sound", False):     # typing is silent unless a video asks for "type_sound": true
            end = times[-1] + 0.18
            typing.append((keys[0], type_track(proj, [k - keys[0] for k in keys], (end - keys[0]) if bell else None)))
        return chars, times, ranges

    covers = [(tl["front"]["title"][0], sum(tl["front"]["title"]))] + [(c["start"], c["start"] + c["len"]) for c in tl["cards"]]
    for i, (s, item) in enumerate(zip(tl["scenes"], scenes)):
        item["layout"] = s["layout"]
        # a scene that starts under the title page / a chapter card: its overlays start when that has cleared
        s0 = max([b for a, b in covers if a <= s["start"] + 0.05 and b > s["start"]] + [s["start"]])
        span = s["end"] - s0
        if s.get("note"):
            ch, tm, _ = type_on(s["note"], s0 + 0.45, 19, f"n{i}", span * 0.35)
            item["note"] = {"chars": ch, "t": [fr(x) for x in tm]}
        if s.get("page"):
            ch, tm, rg = type_on(s["page"], s0 + (0.9 if s.get("note") else 0.35), 15, f"p{i}", span * 0.45, True)
            hl = []
            for (a, b), said in zip(rg, s.get("page_hl") or [None] * len(rg)):
                done = tm[max(a, b - 1)] + 0.2
                hl.append({"a": a, "b": b, "at": fr(max(done, said) if said else done + 0.15)})
            item["page"] = {"chars": ch, "t": [fr(x) for x in tm], "hl": hl}
    mtitle = None
    if doc.get("subtitle"):
        t0 = tl["front"]["title"][0]
        ch, tm, _ = type_on(doc["subtitle"], t0 + 1.0, 17, "title", tl["front"]["title"][1] - 1.6)
        mtitle = {"chars": ch, "t": [fr(x - t0) for x in tm]}
    for k, c in enumerate(tl["cards"]):
        ch, tm, _ = type_on(c["title"], c["start"] + 0.6, 17, f"c{k}", c["len"] - 1.2, True)
        c["chars"], c["t"] = ch, [fr(x - c["start"]) for x in tm]

    sfx = []
    if lk["sfx"]:
        d = ensure_sfx()
        s = lambda name, at, vol: sfx.append({"src": put(os.path.join(d, name + ".wav"), f"sfx/{name}.wav"),
                                              "at": f(at), "vol": vol})
        tv = float(doc.get("transition_volume", 1.0))   # e.g. 0.6: transition sounds at 60 %
        paper_sfx = doc.get("paper_sfx", True)         # "paper_sfx": false: silence paper / crackle sounds (page transitions, facts, title)
        for sc in tl["scenes"][1:]:
            tr = sc["trans"]
            at = sc["start"] - TRANS_SEC[tr]
            if tr in ("whip", "zoom", "slide", "spin", "wipe"):
                s("whoosh", at - 0.1, 0.35 * tv)
            elif tr in ("blur", "iris", "burn"):
                s("whoosh_soft", at - 0.1, 0.35 * tv)
            elif tr == "glitch":
                s("glitch", at, 0.3 * tv)
            elif tr == "flash":
                s("impact", sc["start"] - 0.05, 0.45 * tv)
            elif tr == "ink":
                s("whoosh_soft", at - 0.05, 0.3 * tv)
            elif tr == "page":
                if paper_sfx:
                    s("paper", at - 0.05, 0.5 * tv)
        bells = doc.get("bells", True)          # "bells": false - no bell on chapter cards, facts and the title
        for c in tl["cards"]:          # the scroll unrolls, a temple bell rings, the title is typed
            s("scroll", c["start"] - 0.05, 0.55)
            if bells:
                s("templebell", c["start"] + 0.1, 0.32)
        for x in tl["facts"]:
            if noir:                   # a low hit, no paper
                s("boom", x["start"] - 0.02, 0.28)
            else:
                if paper_sfx:
                    s("paper", x["start"] - 0.05, 0.45)
                if bells:
                    s("typebell", x["start"] + 0.3, 0.16)
        if doc.get("type_sound", False):        # off by default: the text types silently
            for at, wav in typing:
                sfx.append({"src": put(wav, "sfx/type/" + os.path.basename(wav)), "at": f(at), "vol": 0.3})
        if noir:
            s("boom", tl["front"]["title"][0] + 0.2, 0.4)
        else:
            if paper_sfx:
                s("paper", tl["front"]["title"][0], 0.5)
            if bells:
                s("templebell", tl["front"]["title"][0] + 0.15, 0.4)
        if "sting" in tl["front"]:
            st, ln = tl["front"]["sting"]
            rv = sting_times(brand)[1]
            snd = vox_sound(rv, ln)
            mus = intro_music(brand)[0]
            snd = with_music(snd, mus, rv / FPS, ln) if mus else snd
            sfx.append({"src": put(snd, "sfx/" + os.path.basename(snd)), "at": f(st), "vol": 0.9})

    bprops = None
    if brand:
        b1, b2 = STING_COLOURS
        bprops = {"name": brand["name"], "latin": brand.get("latin", ""), "tagline": brand.get("tagline", ""),
                  "accent": b1, "accent2": b2, "reveal": sting_times(brand)[1]}
        for fn in os.listdir(VOX_ART):
            if fn.lower().endswith((".jpg", ".png")):
                put(os.path.join(VOX_ART, fn), "brand/vox/" + fn)
        bprops["art"] = f"{pub_rel}/brand/vox"
    subs = []
    if brand and lk["style"] == "viral":
        speech_len = tl["voice_end"]
        for frac in doc.get("subscribe_at", brand.get("subscribe_at", [])):     # a video can move them
            at = frac * speech_len
            busy = [c for c in tl["cards"] if abs(c["start"] - at) < 3] + \
                   [x for x in tl["facts"] if x["start"] - 1 < at < x["end"]]
            at += 5 if busy else 0
            where = None
            # the pop-up sits top-left: never over a plate, a top-left place stamp, a fact or a cover page
            block = [(x["start"] - 0.5, x["end"] + 0.3) for x in tl["facts"]] + \
                    [(c["start"] - 0.5, c["start"] + c["len"] + 0.3) for c in tl["cards"]] + \
                    [(a, a + b + 0.3) for a, b in tl["front"].values()]
            after = sum(tl["front"]["title"]) + 1.0          # never in the hook
            free = []                                         # (second, "tl" top-left | "br" bottom-right)
            for sc in tl["scenes"]:
                if sc.get("layout") == "plate":
                    pos = "br"                                # on the page below the typed text
                elif sc.get("note") and not noir:
                    continue                                  # the place stamp owns the top-left corner
                else:
                    pos = "tl"
                t = max(sc["start"] + 0.8, after)
                while t + 4.2 <= sc["end"]:
                    if not any(a < t + 4.0 and t < b for a, b in block):
                        free.append((t, pos))
                    t += 0.1
            free = [x for x in free if all(abs(x[0] - u["start"] / FPS) > 12 for u in subs)]
            if free:
                at, where = min(free, key=lambda x: abs(x[0] - at))
            subs.append({"start": f(at), "frames": f(4.0), **({"pos": where} if where else {})})
            if lk["sfx"]:
                s("pop", at, 0.4)
                if doc.get("bells", True):
                    s("ding", at + 26 / FPS, 0.4)
    comment = None
    if doc.get("comment_question"):
        at = tl["outro"] - 7.5
        comment = {"start": f(at), "frames": f(7.0), "text": doc["comment_question"]}
        if lk["sfx"]:
            s("pop", at, 0.4)
    voice = build_voice(proj, doc, tl)
    props = {
        "fps": FPS, "width": 1920, "height": 1080, "durationInFrames": f(tl["total"]),
        "lang": doc.get("lang", "en"), "style": lk["style"],
        "title": doc["title"] if lk["style"] == "viral" else doc["title"].upper(),
        "subtitle": doc.get("subtitle", "") if lk["style"] == "viral" else doc.get("subtitle", "").upper(),
        "accent": lk["accent"], "accent2": lk["accent2"],
        "voice": put(voice, "voiceover.wav"),
        "music": put(music, "music" + os.path.splitext(music)[1]) if music else None,
        "musicVolume": float(doc.get("music_volume", 0.34 if lk["style"] == "viral" else 0.3)),
        "speech": [[f(a), f(b)] for a, b in tl["speech"]], "sfx": sfx,
        "titleCard": {"start": f(tl["front"]["title"][0]), "frames": f(tl["front"]["title"][1])},
        "sting": {"start": f(tl["front"]["sting"][0]), "frames": f(tl["front"]["sting"][1])} if "sting" in tl["front"] else None,
        "brand": bprops, "scenes": scenes,
        "chapters": [{"start": f(c["start"]), "frames": f(c["len"]), "number": c["number"], "title": c["title"],
                      **({"chars": c["chars"], "t": c["t"]} if "chars" in c else {})}
                     for c in tl["cards"]],
        "skin": lk["skin"], "titleType": mtitle,
        "facts": [{"start": f(x["start"]), "end": f(x["end"]), "text": x["text"], "sub": x["sub"]} for x in tl["facts"]],
        "subscribe": subs, "comment": comment,
        "outro": {"start": f(tl["outro"]), "frames": f(tl["total"] - tl["outro"]),
                  "text": doc.get("outro") or (brand or {}).get("outro_text", "")},
        "progress": lk["style"] == "viral" and doc.get("progress", True),   # "progress": false hides the top bar
    }
    pp = os.path.join(proj, "_dk", "props.json")
    json.dump(props, open(pp, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return pp


GL = os.environ.get("DK_GL", "angle")         # Chrome draws with the GPU: ~20 % faster renders on this PC
CONCURRENCY = int(os.environ.get("DK_CONCURRENCY", "3"))   # 3 tabs was fastest on the 2-core / 4-thread laptop


# Remotion is installed globally (npm install -g), not inside the kit, at these exact versions so renders stay the same.
# The kit keeps only the compositions (remotion/src), stills.mjs and remotion.config.ts; node gets the global
# node_modules on NODE_PATH, and Chrome Headless Shell lives with the global renderer.
REMOTION_VERSION = "4.0.530"
REMOTION_PACKAGES = [f"{p}@{REMOTION_VERSION}" for p in ("@remotion/cli", "@remotion/bundler", "@remotion/renderer",
                                                         "@remotion/google-fonts", "remotion")] + \
    ["react@18.3.1", "react-dom@18.3.1"]
_NPM_ROOT = []


def npm_root():
    """The global node_modules folder (`npm root -g`); None when npm is missing."""
    if not _NPM_ROOT:
        r = subprocess.run("npm root -g", shell=True, capture_output=True, text=True) if shutil.which("npm") else None
        _NPM_ROOT.append(r.stdout.strip() if r and r.returncode == 0 and r.stdout.strip() else None)
    return _NPM_ROOT[0]


def remotion_paths():
    g = npm_root() or ""
    renderer = os.path.join(g, "@remotion", "renderer")
    # `remotion browser ensure` run in the renderer's folder keeps Chrome in its node_modules/.remotion (Windows build)
    return {"modules": g, "cli": os.path.join(g, "@remotion", "cli", "remotion-cli.js"), "renderer": renderer,
            "browser": os.path.join(renderer, "node_modules", ".remotion", "chrome-headless-shell", "win64",
                                    "chrome-headless-shell-win64", "chrome-headless-shell.exe")}


def remotion_wrong():
    """The REMOTION_PACKAGES that are not installed globally at exactly that version."""
    wrong = []
    for spec in REMOTION_PACKAGES:
        name, want = spec.rsplit("@", 1)
        try:
            have = json.load(open(os.path.join(npm_root() or "", *name.split("/"), "package.json"), encoding="utf-8"))
        except (OSError, ValueError):
            have = {}
        if have.get("version") != want:
            wrong.append(spec)
    return wrong


def ensure_remotion():
    """Installs the global Remotion (and its Chrome) when missing; returns its paths and the env for node."""
    if not npm_root():
        die("npm is not on PATH: install Node 18+ from nodejs.org")
    p = remotion_paths()
    if remotion_wrong():
        print(f"installing Remotion {REMOTION_VERSION} globally (first run) ...", flush=True)
        subprocess.run("npm install -g --no-audit --no-fund " + " ".join(REMOTION_PACKAGES), shell=True, check=True)
    if not os.path.exists(p["browser"]):
        print("downloading Chrome Headless Shell for Remotion (first run) ...", flush=True)
        subprocess.run(["node", p["cli"], "browser", "ensure"], cwd=p["renderer"], check=True)
        if not os.path.exists(p["browser"]):
            die(f"Chrome Headless Shell is not at {p['browser']}")
    env = dict(os.environ, NODE_PATH=os.pathsep.join(x for x in (p["modules"], os.environ.get("NODE_PATH")) if x))
    return p, env


def remotion(args, public=None):
    p, env = ensure_remotion()
    args = args + ([f"--public-dir={public}"] if public else []) + [f"--gl={GL}", f"--browser-executable={p['browser']}"]
    r = subprocess.run(["node", p["cli"], *args], cwd=REMOTION, env=env)
    if r.returncode:
        die("Remotion render failed (see the output above)")


def stills(jobs, public=None):
    """Render many stills with one bundle and one browser: jobs = [(composition, props.json, frame, out.jpg), ...]."""
    spec = os.path.join(public or REMOTION, "_stills.json")
    os.makedirs(os.path.dirname(spec), exist_ok=True)
    json.dump({"publicDir": public, "jobs": [{"comp": c, "props": p, "frame": f, "out": o, "quality": 92}
                                             for c, p, f, o in jobs]}, open(spec, "w", encoding="utf-8"))
    p, env = ensure_remotion()
    r = subprocess.run(["node", "stills.mjs", spec], cwd=REMOTION, env={**env, "DK_GL": GL, "DK_BROWSER": p["browser"]})
    if r.returncode:
        die("Remotion still failed (see the output above)")


def prepare(proj):
    doc = load(proj)
    if not chapter_wavs(proj, doc):
        die("no voiceover yet: run `dockit.py tts` first")
    tl = timeline(proj, doc)
    style, want, own = tl["look"]["style"], doc.get("music", True), find_music(proj)
    if want is False:
        music = None
    elif own:
        music = own                                             # the user's music.* in the project
    elif want == "score" or not library():
        music = cmd_music([proj, "--score", "mystery" if style == "viral" else "ambient"])
    else:
        music = music_bed(proj, doc, tl)                        # royalty-free library, by the script's taste
    return doc, tl, stage(proj, doc, tl, music)


def cmd_still(args):
    pos = positional(args)
    proj = os.path.abspath(pos[0])
    secs = [float(x) for x in pos[1:]] or [2.5, 10, 30]
    _, _, props = prepare(proj)
    sd = work(proj, "stills")
    stills([("Documentary", props, int(s * FPS), os.path.join(sd, f"still_{s:06.1f}.jpg")) for s in secs],
           public_dir(proj))


def srt_time(s):
    ms = int(round(max(0, s) * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def cmd_build(args):
    proj = os.path.abspath(positional(args)[0])
    doc, tl, props = prepare(proj)
    name = doc.get("name") or slug(doc["title"].title())       # Hindi titles have no Latin letters for a file name
    lang = doc.get("lang", "en")
    part = opt(args, "--part")                                  # e.g. --part 0-60 renders seconds 0..60 only
    out = os.path.join(proj, name + ("_draft" if "--draft" in args else "") + (f"_part" if part else "") + ".mp4")
    # x264 veryfast: ~22 % less render time than the default preset; crf 17 keeps the quality of the old crf 18
    extra = ["--scale=0.5", "--crf=28", "--x264-preset=ultrafast"] if "--draft" in args else \
        ["--crf=17", "--x264-preset=veryfast"]
    if part:
        a, b = (float(x) for x in part.split("-"))
        extra.append(f"--frames={int(a * FPS)}-{min(int(b * FPS), int(tl['total'] * FPS) - 1)}")
    print(f"rendering {tl['total'] / 60:.1f} min, {len(tl['scenes'])} images -> {out}", flush=True)
    t0 = time.time()
    remotion(["render", "src/index.ts", "Documentary", out, f"--props={props}", "--codec=h264",
              "--audio-codec=aac", "--audio-bitrate=256k", f"--concurrency={CONCURRENCY}", *extra], public_dir(proj))
    with open(os.path.join(proj, f"{name}.{lang}.srt"), "w", encoding="utf-8") as fh:
        for i, c in enumerate(tl["srt"], 1):
            end = min(c["end"], tl["srt"][i]["start"] - 0.02) if i < len(tl["srt"]) else c["end"]   # no overlap
            fh.write(f"{i}\n{srt_time(c['start'])} --> {srt_time(end)}\n{c['text']}\n\n")
    cmd_meta([proj], tl)
    d = duration(out)
    loud = subprocess.run(["ffmpeg", "-hide_banner", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", loud)
    peak = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", loud)
    ok = part or abs(d - tl["total"]) < 0.5
    print(f"\n-> {out}\n   length {d:.1f} s (planned {tl['total']:.1f}) {'OK' if ok else 'MISMATCH'}, "
          f"loudness {lufs[-1] if lufs else '?'} LUFS, true peak {peak[-1] if peak else '?'} dBFS, "
          f"render {(time.time() - t0) / 60:.1f} min")
    print(f"   + {name}.{lang}.srt, YouTube_upload.txt (titles, description, tags)")


def cmd_intro(args):
    """intro [--brand jigyasa] [--out file.mp4]
    Renders the channel sting on its own (with its sound), to use in any video."""
    brand = load_brand({"brand": opt(args, "--brand", "jigyasa")})
    a1, a2 = STING_COLOURS
    pub_rel = "proj/_intro"
    pub = os.path.join(REMOTION, "public", "proj", "_intro")
    os.makedirs(pub, exist_ok=True)
    d = ensure_sfx()
    sfx = []
    length, rv = sting_times(brand)
    snd = vox_sound(rv, length)
    mus = intro_music(brand)[0]
    snd = with_music(snd, mus, rv / FPS, length) if mus else snd
    shutil.copy2(snd, os.path.join(pub, "sting.wav"))
    sfx.append({"src": f"{pub_rel}/sting.wav", "at": 0, "vol": 0.9})
    b = {"name": brand["name"], "latin": brand.get("latin", ""), "tagline": brand.get("tagline", ""),
         "accent": a1, "accent2": a2, "reveal": rv}
    shutil.copytree(VOX_ART, os.path.join(pub, "vox"), dirs_exist_ok=True)
    b["art"] = f"{pub_rel}/vox"
    props = os.path.join(pub, "props.json")
    json.dump({"brand": b, "sfx": sfx, "frames": int(round(length * FPS))}, open(props, "w", encoding="utf-8"),
              ensure_ascii=False)
    out = os.path.abspath(opt(args, "--out") or os.path.join(KIT, "brands", "themes", f"{slug(brand.get('latin') or 'brand')}_intro_vox_fire.mp4"))
    if "--still" in args:
        for fr in (40, rv + 12, rv + 60):
            remotion(["still", "src/index.ts", "ChannelIntro", out.replace(".mp4", f"_{fr}.jpg"), f"--props={props}",
                      f"--frame={fr}", "--image-format=jpeg", "--log=error"])
        print(f"-> {out.replace('.mp4', '_*.jpg')}")
        return
    remotion(["render", "src/index.ts", "ChannelIntro", out, f"--props={props}", "--codec=h264", "--crf=16",
              "--audio-codec=aac", "--log=error"])
    print(f"-> {out}")


def cmd_thumb(args):
    """thumb <project> : render every entry of "thumbnails" in documentary.json -> thumbnail_N.jpg (1280x720) + sheet.
    Entry: {"lines": [["सूरज का", "white"], ["खौफनाक", "accent"], ["सच", "box"]], "img": "s13", "img2": "s26",
            "layout": "left|bottom|split", "tag": "सच या झूठ?", "arrow": true, "circle": [x, y, r], "focus": [x, y]}"""
    proj = os.path.abspath(positional(args)[0])
    doc = load(proj)
    lk = look(doc)
    thumbs = doc.get("thumbnails")
    if not thumbs:
        die('no "thumbnails" in documentary.json (see `dockit.py thumb` help in the skill)')
    pub_rel = f"proj/_thumb_{hashlib.md5(proj.lower().encode()).hexdigest()[:8]}"
    pub = os.path.join(public_dir(proj), *pub_rel.split("/"))
    os.makedirs(pub, exist_ok=True)
    outs, jobs = [], []
    for i, t in enumerate(thumbs, 1):
        def staged(sid):
            src = image_for(proj, sid) or (os.path.join(proj, sid) if os.path.exists(os.path.join(proj, sid)) else None)
            if not src:
                die(f"thumbnail {i}: no image {sid}")
            link_or_copy(src, os.path.join(pub, os.path.basename(src)))
            return f"{pub_rel}/{os.path.basename(src)}"
        lines = [{"text": l[0], "color": l[1] if len(l) > 1 else "white"} if isinstance(l, list) else {"text": l}
                 for l in t["lines"]]
        props = {"bg": staged(t["img"]), "layout": t.get("layout", "left"), "lines": lines,
                 "accent": lk["accent"], "accent2": lk["accent2"], "arrow": t.get("arrow", False),
                 "brand": (lk["brand"] or {}).get("name") if t.get("brand", True) else None}
        for k in ("tag", "circle", "focus", "zoom", "pan", "badge", "badgeAt", "inset", "censor", "question",
                  "grade", "shade", "light", "vignette", "accent", "accent2"):
            if t.get(k) is not None:
                props[k] = t[k]
        if t.get("img2"):
            props["bg2"] = staged(t["img2"])
        pp = os.path.join(pub, f"thumb_{i}.json")
        json.dump(props, open(pp, "w", encoding="utf-8"), ensure_ascii=False)
        outs.append(os.path.join(proj, f"thumbnail_{i}.jpg"))
        jobs.append(("Thumbnail", pp, 0, outs[-1]))
    stills(jobs, public_dir(proj))
    ins = sum((["-i", o] for o in outs), [])
    fg = ";".join(f"[{k}:v]scale=640:360,drawtext=fontfile='{FONT}':text='{k + 1}':x=12:y=10:fontsize=40:"
                  f"fontcolor=white:box=1:boxcolor=black@0.7:boxborderw=8[v{k}]" for k in range(len(outs)))
    cols = 2 if len(outs) > 1 else 1
    layout = "|".join(f"{(k % cols) * 640}_{(k // cols) * 360}" for k in range(len(outs)))
    fg += ";" + "".join(f"[v{k}]" for k in range(len(outs))) + f"xstack=inputs={len(outs)}:layout={layout}:fill=black[o]"
    sheet = os.path.join(work(proj), "thumbnails_sheet.jpg")
    ffmpeg(*ins, "-filter_complex", fg, "-map", "[o]", "-frames:v", "1", "-q:v", "3", sheet)
    print(f"-> {sheet}")


def cmd_meta(args, tl=None):
    """meta <project> : YouTube_upload.txt with title options, description (+ chapters), hashtags and tags."""
    proj = os.path.abspath(positional(args)[0])
    doc = load(proj)
    yt = doc.get("youtube", {})
    lang = doc.get("lang", "en")
    if tl is None and chapter_wavs(proj, doc):
        try:
            tl = timeline(proj, doc)
        except SystemExit:
            tl = None
    stamp = lambda s: f"{int(s) // 60}:{int(s) % 60:02}"
    titles = yt.get("titles") or [doc["title"]]
    desc = [yt.get("description") or doc.get("description", "")]
    if tl:
        desc += ["", "⏱️ " + ("अध्याय" if lang == "hi" else "Chapters"), "0:00 " + ("शुरुआत" if lang == "hi" else "Intro")]
        desc += [f"{stamp(c['start'])} {c['title']}" for c in tl["cards"]]
    if yt.get("cta"):
        desc += ["", yt["cta"]]
    desc += ["", "Images: Google Flow · Voice: Google AI Studio · Edited with Remotion"]
    lk = look(doc)
    credit = intro_music(lk["brand"])[1] if lk["brand"] else ""
    if credit:
        desc += ["Intro music: " + credit]
    desc += music_credits(proj, doc)
    tags = yt.get("hashtags") or doc.get("hashtags", [])
    if tags:
        desc += ["", " ".join(tags)]
    text = ["TITLE OPTIONS (pick one, ≤ 70 characters):"] + [f"  {i}. {t}  ({len(t)} chars)" for i, t in enumerate(titles, 1)]
    text += ["", "DESCRIPTION:", "\n".join(desc).strip(), "", "TAGS (YouTube tags box):", ", ".join(yt.get("tags", []))]
    if yt.get("pinned_comment"):
        text += ["", "PINNED COMMENT:", yt["pinned_comment"]]
    out = os.path.join(proj, "YouTube_upload.txt")
    open(out, "w", encoding="utf-8").write("\n".join(text).strip() + "\n")
    open(os.path.join(proj, "YouTube_description.txt"), "w", encoding="utf-8").write("\n".join(desc).strip() + "\n")
    print(f"-> {out}")


# ---------------------------------------------------------------- doctor
def audio_samples(path, sr=48000):
    """Mono float32 samples of a file's audio at `sr` (decoded by ffmpeg)."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def cmd_voicecheck(args):
    """voicecheck <project> [--video]: proves the voiceover joins are clean. Per chapter: the recording's loudness and
    true peak (a hot recording is what used to crackle) and whether the chapter file starts / ends on silence; for
    voiceover.wav: peak, clipped samples, loudness. --video also checks the rendered video's audio for clipping."""
    import numpy as np
    proj = os.path.abspath(positional(args)[0])
    doc = load(proj)
    td = os.path.join(proj, "_dk", "tts")
    problems = []
    have = manual_audio(td, len(doc["chapters"])) if os.path.isdir(td) else {}
    wavs = chapter_wavs(proj, doc)
    if not wavs:
        die("the voiceover is not made yet: run `dockit.py tts` first")
    db = lambda v: 20 * np.log10(max(float(v), 1e-9))
    print("chapter  length   recording: loudness  true peak          chapter file: first / last sample")
    for i, w in enumerate(wavs, 1):
        tp, ld = None, None
        if i in have:
            r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", have[i], "-af", "ebur128=peak=true:framelog=quiet",
                                "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
            lf, pk = re.findall(r"I:\s+(-?\d+(?:\.\d+)?)\s+LUFS", r), re.findall(r"Peak:\s+(-?\d+(?:\.\d+)?)\s+dBFS", r)
            ld, tp = (float(lf[-1]) if lf else None), (float(pk[-1]) if pk else None)
        x = audio_samples(w)
        edge = max(db(abs(x[0])), db(abs(x[-1])))
        try:                                    # 16-bit PCM = made by the old chain (hard-clipped): the new files are float
            wave.open(w).close()
            problems.append(f"chapter {i}: made by the old 16-bit chain (its loud peaks were hard-clipped): run `tts` again")
        except wave.Error:
            pass
        hot = tp is not None and tp > -1.0
        print(f"  {i:>3}   {len(x) / 48000:6.1f} s   {ld if ld is not None else '?':>8} LUFS  "
              f"{(f'{tp:+.1f} dBTP' + ('  HOT' if hot else '')) if tp is not None else '?':<16}"
              f"  {db(abs(x[0])):6.1f} / {db(abs(x[-1])):6.1f} dBFS")
        if edge > -60:
            problems.append(f"chapter {i}: the file starts/ends on sound ({edge:.0f} dBFS): run `tts` again")
    v = os.path.join(proj, "voiceover.wav")
    y = audio_samples(v)
    peak, clipped = float(np.abs(y).max()), int(np.sum(np.abs(y) >= 0.999))
    print(f"voiceover.wav: {lufs(v)} LUFS, peak {db(peak):.1f} dBFS, clipped samples {clipped}, DC {float(y.mean()):+.5f}")
    if clipped:
        problems.append(f"voiceover.wav has {clipped} clipped samples: run `tts` again")
    if peak > 0.9:
        problems.append(f"voiceover.wav peaks at {db(peak):.1f} dBFS (no headroom for music and effects): run `tts` again")
    if "--video" in args:
        name = doc.get("name") or slug(doc["title"].title())
        mp4 = os.path.join(proj, name + ".mp4")
        if not os.path.exists(mp4):
            die(f"{mp4} does not exist yet: run `build` first")
        z = audio_samples(mp4)
        zc = int(np.sum(np.abs(z) >= 0.999))
        print(f"{name}.mp4 audio: peak {db(np.abs(z).max()):.1f} dBFS, clipped samples {zc}")
        if zc:
            problems.append(f"the rendered video clips {zc} samples: lower `music_volume` / `transition_volume` in documentary.json")
    print("\n".join(["voice: OK, clean (no clipping, every chapter edge is silent, enough headroom)"] if not problems else
                    ["voice: PROBLEMS"] + ["  - " + p for p in problems]))


def cmd_doctor(args):
    ok = True

    def line(good, what, fix=""):
        nonlocal ok
        ok &= good
        print(f"  {'OK     ' if good else 'MISSING'}  {what}" + ("" if good else f"  -> {fix}"))
    line(shutil.which("ffmpeg") is not None, "ffmpeg", "install ffmpeg and add it to PATH")
    line(shutil.which("node") is not None, "Node.js", "install Node 18+ from nodejs.org")
    if "--install" in args and shutil.which("node"):
        ensure_remotion()                                       # install.bat: global Remotion + its Chrome
    wrong = remotion_wrong() if npm_root() else REMOTION_PACKAGES
    line(not wrong, f"Remotion {REMOTION_VERSION}, global ({npm_root() or 'npm not found'})",
         "python dockit.py doctor --install  (npm install -g " + " ".join(wrong) + ")")
    rp = remotion_paths()
    line(os.path.exists(rp["browser"]), "Chrome Headless Shell for Remotion",
         f"python dockit.py doctor --install  (or in \"{rp['renderer']}\": remotion browser ensure)")
    print("  (voiceover is made by hand in Google AI Studio: `dockit.py narration`, then `dockit.py tts`; no API key needed)")
    try:
        import numpy  # noqa: F401
        has_numpy = True
    except ImportError:
        has_numpy = False
    line(has_numpy, "numpy (sound of the vox intro)", "python -m pip install numpy")
    why = mmsalign.available()
    line(not why, "MMS aligner (script-to-voice word timing: torch + torchaudio)",
         "python -m pip install torch torchaudio")
    sh = mmsalign.shruti_available()
    print(f"  {'OK  ' if not sh else 'optional'}  cactus-compute (Shruti: `timing` shows what the voice really says "
          "where it does not read the script)" + ("" if not sh else "   -> python -m pip install cactus-compute"))
    print("all good" if ok else "fix the MISSING lines")


COMMANDS = {"doctor": cmd_doctor, "new": cmd_new, "prompts": cmd_prompts, "take": cmd_take, "grab": cmd_grab,
            "pick": cmd_pick, "tts": cmd_tts, "narration": cmd_narration, "voices": cmd_voices, "music": cmd_music, "check": cmd_check,
            "still": cmd_still, "voicecheck": cmd_voicecheck, "build": cmd_build, "intro": cmd_intro, "clip": cmd_clip,
            "thumb": cmd_thumb, "master": cmd_master, "assets": cmd_assets, "meta": cmd_meta, "timing": cmd_timing}

if __name__ == "__main__":
    # Hindi output on any Windows console (Claude Code, Antigravity's PowerShell) without PYTHONIOENCODING, and
    # line by line, so an agent reading a running command's log sees progress as it happens.
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
        except (AttributeError, ValueError):
            pass
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        sys.exit(__doc__)
    if sys.argv[1] not in ("doctor", "voices", "intro", "music") and not positional(sys.argv[2:]):
        sys.exit(__doc__)
    COMMANDS[sys.argv[1]](sys.argv[2:])
