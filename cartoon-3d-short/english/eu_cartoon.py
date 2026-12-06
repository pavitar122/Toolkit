#!/usr/bin/env python3
"""English Unlocked in the cartoon-3d-short look: Hinglish word / phrase Shorts with bean-head cartoon characters
acting out every example in a painted 3D town, rendered with three.js inside Remotion.

    python eu_cartoon.py setup                                   # once: ONE shared Remotion + three.js engine (not in your folders)
    python eu_cartoon.py music                                   # list background tracks (English Unlocked library)
    python eu_cartoon.py scan [<folder>]                         # batch: empty folders = words / phrases still to make
    python eu_cartoon.py build script.json --music 3             # voice + timing + timeline (+ --render, --dry = no TTS)
    python eu_cartoon.py stills [<short folder>] --at segments   # PNG checks -> _work/stills/sheet.jpg
    python eu_cartoon.py render [<short folder>]                 # <slug>.mp4 + thumb_1..4.jpg
    python eu_cartoon.py thumbs [<short folder>]                 # the 4 thumbnails only

Folders: a short lives in ONE folder: script.json, <slug>.mp4, thumb_*.jpg and _work/ (TTS + alignment cache, voice,
timeline, music bed, stills). Run it inside a folder named for the word ("Obvious") and that folder is the short;
otherwise <slug>/ is made next to the script. The engine and Remotion's temp files live in one shared engine folder
(%LOCALAPPDATA%/cartoon-3d-short/engine, or CARTOON_ENGINE / --engine) and the temp files are deleted after each run.

The voice and its timing are made EXACTLY like English Unlocked, by this skill's own copy of that pipeline in
english/voice/: Gemini TTS from the Google AI Studio key in <this skill>/.env -> trim -> MMS forced
alignment of the script to the voice (every word timed) -> pacing pass (fast Hindi talk, slow English examples,
dramatic beats) -> karaoke caption lines -> music bed ducked under the voice. Only the picture is different.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent          # <cartoon skill>/english
SKILL = HERE.parent                              # <cartoon skill>
ENGINE_SRC = HERE / "engine"
BRIDGE = SKILL / "resources" / "bridge"
# world / look modules shared with the bridge short (copied into the engine on setup, never edited there)
LOOK_FILES = ["toon.ts", "ink.ts", "lensblur.ts", "grade.ts", "shade.ts", "lights.ts", "paint.ts", "cardshade.ts", "build.ts"]
# build.ts reads the street level D0 from the bridge story.ts: the English stage stands on y = 0
STORY_SHIM = "// shim for build.ts (bridge story constants it needs)\nexport const D0 = 0;\n"
NPM = "npm.cmd" if os.name == "nt" else "npm"
FPS = 30


# The English Unlocked voice pipeline (Gemini TTS, MMS timing, pacing, captions, music bed) is this skill's OWN copy
# in english/voice/ (scripts/ + assets/), so this skill never needs another skill installed.
EU = HERE / "voice"
sys.path.insert(0, str(EU / "scripts"))
import build_short as eu  # noqa: E402  (own copy of the English Unlocked pipeline, used as a library)


def run(cmd, cwd=None, check=True, env=None):
    print("$", " ".join(str(c) for c in cmd))
    return subprocess.run([str(c) for c in cmd], cwd=cwd, check=check, env=env)


def engine_dir(a):
    """ONE shared engine for every short (node_modules installed once), never inside the user's folders."""
    if getattr(a, "engine", None):
        return Path(a.engine).resolve()
    if os.environ.get("CARTOON_ENGINE"):
        return Path(os.environ["CARTOON_ENGINE"]).resolve()
    base = Path(os.environ["LOCALAPPDATA"]) if os.name == "nt" and os.environ.get("LOCALAPPDATA") else Path.home() / ".cache"
    return base / "cartoon-3d-short" / "engine"


def engine_tmp(eng):
    return eng / ".tmp"


def clean_tmp(eng):
    """Remotion copies public/ into the temp folder on every bundle and never deletes it (60+ GB seen): the engine's
    own .tmp folder is emptied before and after every run."""
    tmp = engine_tmp(eng)
    if tmp.exists():
        for x in tmp.iterdir():
            shutil.rmtree(x, ignore_errors=True) if x.is_dir() else x.unlink(missing_ok=True)


def render_env(eng):
    env = dict(os.environ)
    tmp = engine_tmp(eng)
    tmp.mkdir(parents=True, exist_ok=True)
    env["TEMP"] = env["TMP"] = env["TMPDIR"] = str(tmp)
    return env


def node(eng, args):
    """run the one-bundle renderer (engine/stills.mjs) with temp files kept in the engine and cleaned up after"""
    clean_tmp(eng)
    try:
        run(["node", "stills.mjs", *args], cwd=eng, env=render_env(eng))
    finally:
        clean_tmp(eng)


def work_dir(proj):
    return proj / "_work"


def short_file(proj, name):
    """a build output: _work/<name> (old layout: next to script.json)"""
    w = work_dir(proj) / name
    return w if w.exists() or not (proj / name).exists() else proj / name


def project_dir(script_path, slug, out=None):
    """where a short lives: --out, else the script's own folder when it is named for the word or is not the current
    folder, else <cwd>/<slug> (so "Obvious/script.json" never becomes "Obvious/obvious/")"""
    if out:
        return Path(out).resolve()
    parent = script_path.parent
    if eu.slug(parent.name) == slug or parent != Path.cwd().resolve():
        return parent
    return Path.cwd().resolve() / slug


# ------------------------------------------------------------------ setup
def setup(a):
    eng = engine_dir(a)
    eng.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ENGINE_SRC, eng, dirs_exist_ok=True, ignore=shutil.ignore_patterns("node_modules", "public"))
    copy_look(eng)
    (eng / "public" / "eu").mkdir(parents=True, exist_ok=True)
    shutil.copytree(EU / "assets" / "fonts", eng / "public" / "fonts", dirs_exist_ok=True)
    if not (eng / "node_modules" / "remotion").exists() or a.reinstall:
        run([NPM, "install", "--no-audit", "--no-fund"], cwd=eng)
    run([sys.executable, EU / "scripts" / "fetch_music.py", EU], check=False)   # music tracks are not in git
    print(f"\nEngine ready: {eng}")


def copy_look(eng):
    look = eng / "src" / "look"
    look.mkdir(parents=True, exist_ok=True)
    for f in LOOK_FILES:
        shutil.copy2(BRIDGE / f, look / f)
    (look / "story.ts").write_text(STORY_SHIM, encoding="utf-8")


def ensure_engine(a):
    eng = engine_dir(a)
    if not (eng / "node_modules" / "remotion").exists():
        setup(a)
    else:  # refresh the source (cheap) so skill edits always reach the render
        shutil.copytree(ENGINE_SRC, eng, dirs_exist_ok=True, ignore=shutil.ignore_patterns("node_modules", "public"))
        copy_look(eng)
        shutil.copytree(EU / "assets" / "fonts", eng / "public" / "fonts", dirs_exist_ok=True)
    return eng


# ------------------------------------------------------------------ cues
def strip(s):
    return re.sub(r"<[^>]+>", "", s or "")


def first_or(*vals):
    return next((v for v in vals if v is not None), None)


def seg_cues(s, word, channel, phrase):
    """Times (s) of the spoken words each card / character reaction waits for. Same rules as english-unlocked-shorts
    scene_js, so the cards land on the same words."""
    d, t = s["seg"].get("display", {}), s["seg"]["type"]
    cue, cue_seq = eu.cue, eu.cue_seq
    a = s["start"]
    c = {"start": a}
    if t == "hook":
        c["sub"] = s["shown"][1]["s"] if len(s["shown"]) > 1 else a + .6
    elif t == "intro":
        c["reveal"] = cue(s, d.get("word", word), after=s["start"] + 1.0, fallback=a + 1.2)
        c["when"] = cue(s, d.get("when_cue", "जब"), after=c["reveal"], fallback=c["reveal"] + 1.0) if phrase else \
            cue(s, d.get("pron", ""), after=c["reveal"], fallback=c["reveal"] + 1.0)
    elif t == "meaning":
        c["m"] = first_or(cue(s, "means"), cue(s, "meaning"), cue(s, "मतलब"), cue(s, d.get("meaning_hi", ""), fallback=a + 1.5))
    elif t == "example":
        q = next((w["s"] for w in s["shown"] if w["quote"]), a + .6)
        qe = max((w["e"] for w in s["shown"] if w["quote"]), default=q + 2)
        c["q"] = q
        c["hit"] = cue(s, d.get("mark") or word, after=q, fallback=q + 1.0)
        c["qe"] = qe
        c["hi"] = first_or(cue(s, "means", after=qe - .05), cue(s, "meaning", after=qe - .05),
                           cue(s, "मतलब", after=qe - .05), cue(s, "यानी", after=qe - .05), qe + .2)
    elif t == "mistake":
        c["wrong"] = cue(s, d.get("wrong", ""), fallback=a + 1.2)
        c["galat"] = first_or(cue(s, "wrong", after=c["wrong"]), cue(s, "गलत", after=c["wrong"]), c["wrong"] + 1.4)
        c["right"] = cue(s, d.get("right_cue") or d.get("right_word", ""), after=c["galat"] + .1, fallback=c["galat"] + 1.2)
        c["note"] = cue(s, strip(d.get("note", "")), after=c["right"] + .1, fallback=c["right"] + 1.2)
    elif t == "literal":
        lit = cue(s, d.get("literal_cue") or d.get("literal", ""), fallback=a + .6)
        c["lit"] = lit
        c["real"] = first_or(cue(s, d.get("real_cue") or "real", after=lit + .3), cue(s, "actually", after=lit + .3),
                             cue(s, "असल", after=lit + .3), cue(s, "means", after=lit + .3),
                             cue(s, "मतलब", after=lit + .3), cue(s, strip(d.get("real", "")), after=lit + .3), lit + 2.0)
    elif t == "usage":
        prev, forms = a + .3, []
        for f in d.get("forms", []):
            prev = cue(s, f, after=prev + .05, fallback=prev + .5)
            forms.append(prev)
        c["forms"] = forms
        c["note"] = cue(s, strip(d.get("note", "")), after=prev + .2, fallback=prev + 1.0)
    elif t == "synonyms":
        prev, items = a, []
        for it in d.get("items", []):
            prev = cue(s, it, after=prev + .05, fallback=prev + .6)
            items.append(prev)
        c["items"] = items
    elif t == "story":
        hit = first_or(cue_seq(s, d.get("mark") or word), cue(s, d.get("mark") or word))
        if hit is not None:
            c["hit"] = hit
    elif t == "freeze":
        w = d.get("word", word)
        c["reveal"] = first_or(cue_seq(s, w), cue(s, w, after=a + 0.3), a + 1.2)
        c["m"] = first_or(cue(s, "मतलब", after=c["reveal"] + .05), cue(s, "यानी", after=c["reveal"] + .05),
                          cue(s, "means", after=c["reveal"] + .05), cue(s, d.get("meaning_hi", ""), after=c["reveal"] + .05),
                          c["reveal"] + 1.2)
        if d.get("simple"):
            c["simple"] = cue(s, strip(d["simple"]), after=c["m"] + .3, fallback=c["m"] + .9)
    elif t == "quiz":
        c["q"] = a
        prev, opts, oc = a + .3, [], d.get("opt_cues") or []
        for k, o in enumerate(d.get("options", [])):
            want = oc[k] if k < len(oc) else o
            seq = cue_seq(s, want)
            prev = first_or(seq if seq is not None and seq >= prev else None, cue(s, want, after=prev), prev + .8)
            opts.append(prev)
            prev += .05
        c["opts"] = opts
        c["right"] = quiz_answer(d)
        last = opts[-1] if opts else a + 2
        right_txt = d["options"][c["right"]] if d.get("options") else ""
        c["ans"] = first_or(cue(s, d.get("answer_cue") or "जवाब", after=last + .1), cue(s, right_txt, after=last + .3), last + 2.0)
        if d.get("why"):
            c["why"] = first_or(cue(s, d.get("why_cue") or "क्योंकि", after=c["ans"]), c["ans"] + .8)
    elif t == "outro":
        c["brand"] = cue_seq(s, channel, fallback=cue(s, "subscribe", fallback=a + 1.0))
        c["sub"] = cue(s, "subscribe", fallback=c["brand"] + .6)
        if d.get("comment"):
            c["cm"] = cue(s, d.get("comment_cue") or "comment", fallback=a + .3)
    return {k: (round(v, 3) if isinstance(v, float) else [round(x, 3) for x in v] if isinstance(v, list) else v)
            for k, v in c.items()}


def quiz_answer(d):
    """index of the right option: "answer" may be 0/1/2, "A"/"B"/"C", or the option text"""
    a, opts = d.get("answer", 0), d.get("options", [])
    if isinstance(a, int):
        return max(0, min(len(opts) - 1, a)) if opts else 0
    a = str(a).strip()
    if len(a) == 1 and a.upper() in "ABC":
        return "ABC".index(a.upper())
    low = [o.lower() for o in opts]
    return low.index(a.lower()) if a.lower() in low else 0


def resolve_replays(data, segs):
    """freeze segments: which story moment to rewind to and hold (cartoon: replay = segment id, at = spoken word / cue
    / seconds, spot = who or cast index). Default: the last story segment before it, at the moment the word is said
    there or its last reaction, spotlight on the person reacting then."""
    S = data["segments"]
    ids = [x["id"] for x in S]
    for fi, f in enumerate(S):
        if f["type"] != "freeze":
            continue
        cart = f.get("cartoon") or {}
        if cart.get("replay") in ids:
            ti = ids.index(cart["replay"])
        else:
            ti = next((j for j in range(fi - 1, -1, -1) if S[j]["type"] == "story"), None)
            if ti is None:
                ti = next((j for j in range(fi - 1, -1, -1) if S[j]["type"] == "hook"), None)
        if ti is None:
            print(f"!! [{f['id']}] freeze has no story segment before it: add a 'story' segment or cartoon.replay")
            continue
        T, Ts = S[ti], segs[ti]
        at, t_at = cart.get("at"), None
        if isinstance(at, (int, float)):
            t_at = T["start"] + float(at)
        elif at in T["cues"] and isinstance(T["cues"][at], (int, float)):
            t_at = T["cues"][at]
        elif at:
            t_at = word_time(Ts, at, T["start"])
            if t_at is None:
                print(f"!! [{f['id']}] freeze 'at' word '{at}' is not spoken in '{T['id']}': using its last reaction")
        reacts = [(r["t"], k) for k, m in enumerate((T.get("cartoon") or {}).get("cast", [])) for r in m.get("react", [])
                  if r.get("fx") or r.get("expr") or r.get("say")]
        if t_at is None:
            t_at = T["cues"].get("hit") or (max(reacts)[0] if reacts else T["end"] - 0.4)
        hold = min(T["scene"][1] - 0.05, t_at + float(cart.get("hold_after", 0.5)))
        cast = (T.get("cartoon") or {}).get("cast", [])
        spot = cart.get("spot")
        if isinstance(spot, str):
            spot = next((k for k, m in enumerate(cast) if m.get("who") == spot or m.get("name") == spot), 0)
        elif not isinstance(spot, int):
            near = [(abs(t - t_at), k) for t, k in reacts if t <= hold + 0.05]
            spot = min(near)[1] if near else 0
        prev = S[fi - 1]["scene"][1] - 0.04 if fi else hold
        f["replay"] = {"seg": ti, "t": round(hold, 3), "from": round(max(hold, prev), 3), "spot": int(spot)}


def word_time(s, on, after):
    """Time of spoken word `on` (several words = that run of words) at or after `after`: exact match first, then
    english-unlocked-shorts' fuzzy cue (any ending)."""
    want = [eu.norm(w) for w in str(on).split() if eu.norm(w)]
    toks = s["shown"]
    for k in range(len(toks) - len(want) + 1):
        if want and toks[k]["s"] >= after - 0.01 and all(eu.norm(toks[k + j]["tok"]) == want[j] for j in range(len(want))):
            return toks[k]["s"]
    return eu.cue(s, str(on), after=after, fallback=None)


def resolve_acting(s, cues):
    """Characters' reactions keyed to spoken words: cartoon.cast[i].react = [{"on": "<word>", "expr": .., "fx": ..}].
    `on` is a spoken word (searched after the member's previous reaction), a card cue name (e.g. "hit", "galat",
    "right", "real") or a number of seconds after the segment start. Unresolved words are reported."""
    cart = json.loads(json.dumps(s["seg"].get("cartoon") or {}))

    def when(on, prev):
        if isinstance(on, (int, float)):  # seconds after the cut to this scene (0 = from its first frame)
            return s.get("scene_start", s["start"]) + float(on)
        if on in cues and isinstance(cues[on], (int, float)):
            return cues[on]
        t = word_time(s, on or "", prev)
        if t is None:
            print(f"!! [{s['seg']['id']}] cartoon cue '{on}' is not spoken in this segment: placed 0.8 s after the previous one")
            return prev + .8
        return t

    sid = s["seg"]["id"]
    for member in cart.get("cast", []):
        for r in member.get("react", []):
            if r.get("say"):
                print(f"!! [{sid}] say '{r['say']}' is not drawn (no speech bubbles: the captions show every line)")
            if r.get("fx") and r["fx"] not in ("tears", "crumbs"):
                print(f"!! [{sid}] fx '{r['fx']}' is not drawn (only tears / crumbs on a face): show it with the face, a prop or the card")
    if cart.get("fx"):
        print(f"!! [{sid}] cartoon.fx is not drawn (no free-floating effects)")
    for member in cart.get("cast", []):
        prev = s["start"]
        for r in member.get("react", []):
            r["t"] = round(when(r.get("on"), prev) + float(r.get("delay", 0)), 3)
            prev = r["t"] + 0.01
    for r in cart.get("fx", []):
        r["t"] = round(when(r.get("on"), s["start"]) + float(r.get("delay", 0)), 3)
    return cart


def caption_lines(chunks):
    """Same karaoke lines and on/off times as english-unlocked-shorts captions_html_js."""
    out = []
    for ci, ch in enumerate(chunks):
        start = max(0.0, ch[0]["s"] - 0.06)
        nxt = chunks[ci + 1][0]["s"] - 0.06 if ci + 1 < len(chunks) else None
        end = ch[-1]["e"] + 0.35
        if nxt is not None and (nxt - ch[-1]["e"] < 0.8 or end > nxt):
            end = nxt - 0.005
        words = []
        for wi, w in enumerate(ch):
            nx = ch[wi + 1]["s"] if wi + 1 < len(ch) else w["e"]
            words.append(dict(t=w["tok"], s=round(w["s"], 3), e=round(max(w["s"] + 0.1, min(w["e"], nx)), 3),
                              q=bool(w["quote"]), k=bool(w["emph"])))
        out.append(dict(s=round(start, 3), e=round(end, 3), w=words))
    return out


# ------------------------------------------------------------------ build
def tts_args(a):
    return types.SimpleNamespace(voice=a.voice, tts_model=a.tts_model, api_pause=a.api_pause, force_tts=a.force_tts,
                                 split_tts=a.split_tts)


def build(a):
    eu.need("ffmpeg")
    script_path = Path(a.script).resolve()
    script = json.loads(script_path.read_text(encoding="utf-8"))
    word = script["word"]
    slug = eu.slug(word)
    proj = project_dir(script_path, slug, a.out)
    proj.mkdir(parents=True, exist_ok=True)
    work = work_dir(proj)
    work.mkdir(parents=True, exist_ok=True)
    if script_path.parent != proj:
        shutil.copy2(script_path, proj / "script.json")
    ta = tts_args(a)

    # ---- voice + timing: the English Unlocked pipeline (english/voice/) ----
    mode = a.pace or script.get("pace", "dynamic")
    if a.dry:  # no TTS: guessed word times + a silent narration, to check the story / cards / acting for free
        tts_tokens, segs = eu.script_tokens(script, word)
        total = dry_timing(segs)
        eu.write_pcm(work / "narration.wav", eu.np.zeros(int(total * eu.RATE), dtype=eu.np.int16))
        engine, n_runs = "dry", 0
        print(f"\nDRY RUN (no voice): estimated {total:.1f}s. Times are guesses: check the story and the cards, then build without --dry.")
    else:
        raw = eu.raw_narration(script, ta, work)
        tts_tokens, segs = eu.script_tokens(script, word)
        timed, engine = eu.cached_alignment(raw, tts_tokens, work, ta)
        segs = eu.map_said_to_shown(segs, timed)
        total, n_runs = eu.pace(raw, segs, script, mode, float(script.get("tempo", 1.0)), work / "narration.wav")
        print(f"\nNarration: paced '{mode}' {total:.1f}s ({n_runs} phrases, aligner: {engine})")
    segs = eu.timings(segs, total)
    if total < 55 or total > 100:
        print("!! Length is outside 60-90 s: add/remove an example or trim text, then rebuild.")
    if engine not in ("mms", "dry"):
        print("!! Captions are not MMS-aligned (engine=%s): fix the aligner setup for exact timing." % engine)

    chunks = eu.build_caption_chunks(segs)
    music_file = eu.resolve_music(a.music)
    music = eu.make_music_bed(music_file, work / "narration.wav", total, a.music_volume, work) if music_file and not a.dry else None

    channel = script.get("channel", "English Unlocked")
    phrase = eu.is_phrase(script)
    data = dict(
        fps=FPS, total=round(total, 3), frames=int(round(total * FPS)), word=word, slug=slug,
        kind="phrase" if phrase else "word", channel=channel, light=script.get("light", "day"),
        music=bool(music), thumbnail=script.get("thumbnail", {}), town=script.get("town", {}), rooms=script.get("rooms", {}),
        format="story" if any(x["type"] in ("story", "freeze") for x in script["segments"]) else "lesson",
        segments=[], captions=caption_lines(chunks))
    for i, s in enumerate(segs):
        cues = seg_cues(s, word, channel, phrase)
        data["segments"].append(dict(
            id=s["seg"]["id"], type=s["seg"]["type"], display=s["seg"].get("display", {}),
            cartoon=resolve_acting(s, cues), cues=cues,
            start=round(s["start"], 3), end=round(s["end"], 3),
            scene=[round(s["scene_start"], 3), round(s["scene_end"], 3)],
            words=[[w["tok"], round(w["s"], 3), round(w["e"], 3)] for w in s["shown"]]))
    resolve_replays(data, segs)
    check_story(script, data)
    if script.get("recipe") or script.get("town"):
        print(f"[story] recipe: {script.get('recipe', '-')}, town: {script.get('town') or 'from the word'}")
    (work / "sfx.wav").unlink(missing_ok=True)       # older builds made a sound-effects track: not used any more
    if not music:
        (work / "music_bed.mp3").unlink(missing_ok=True)
    (work / "cartoon.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    (work / "build.json").write_text(json.dumps({"script": str(script_path), "music": a.music, "pace": mode}),
                                     encoding="utf-8")
    print(f"Short folder: {proj}")
    if a.render:
        render(a, proj)
    else:
        where = "" if proj == Path.cwd().resolve() else f' "{proj}"'
        print(f"\nNext: python \"{Path(__file__)}\" stills{where} --at segments   then   render{where}")


def dry_timing(segs):
    """word times without a voice (~what the paced TTS gives): Hindi talk ~3.3 words/s, English quotes slower,
    designed pauses at punctuation, 1.7 s thinking time after a quiz question. Returns the total length."""
    t = eu.LEAD_IN
    closers = "\"\u201d'\u2019)"
    for s in segs:
        typ = s["seg"]["type"]
        for k, w in enumerate(s["shown"]):
            n = len(eu.norm(w["tok"])) or 1
            d = (0.12 + 0.052 * n) * (1.25 if w["quote"] else 1.0)
            w["s"], w["e"] = round(t, 3), round(t + d, 3)
            t += d
            end = w["tok"].rstrip(closers)[-1:]
            if k == len(s["shown"]) - 1:
                t += float(s["seg"].get("pause_after") or 0.45)
            elif typ == "quiz" and end == "?" and not any(x["tok"].rstrip(closers).endswith("?") for x in s["shown"][k + 1:]):
                t += 1.7
            elif end in eu.END_P:
                t += 0.36
            elif w["tok"].endswith(("\u2014", ":")):
                t += 0.4
            elif end in eu.MID_P:
                t += 0.17
            else:
                t += 0.03
    return round(t + eu.TAIL, 3)


STORY_TYPES = ("story", "freeze", "quiz")


# every place the engine has (engine/src/eu/stage.ts SPOTS + rooms.ts ROOM_SPOTS) and the props a described room can use
# (rooms.ts PROP_KIT): keep in step with the engine
PLACES = ["street", "square", "park", "river", "market", "school", "home", "office", "station", "chai", "busstop", "ground",
          "library", "clinic", "sweets", "workspace", "cabin", "livingroom", "wedding", "classroom", "kitchen", "bedroom",
          "cafe", "doctor", "kirana"]
PROP_KIT = ["desk", "table", "roundtable", "chair", "tallchair", "sofa", "bed", "counter", "bookshelf", "cabinet", "fridge",
            "stove", "sink", "plant", "tree", "cubicle", "computer", "cooler", "tv", "rug", "lamp", "stage", "pillar", "board",
            "notice", "poster", "mirror", "jars", "sacks", "bench", "lights", "box", "cylinder", "ball"]


def check_story(script, data):
    """story-format sanity: the order that teaches (story -> freeze -> examples -> quiz -> outro) and lengths"""
    types = [x["type"] for x in script["segments"]]
    if not any(t in STORY_TYPES for t in types):
        return
    if "freeze" in types and "story" in types and types.index("freeze") < types.index("story"):
        print("!! 'freeze' comes before any 'story' segment: the freeze rewinds to the story, put the story first.")
    if "story" in types and "freeze" not in types:
        print("!! story segments but no 'freeze': the viewer never gets the 'this is the word' moment. Add one.")
    for s in data["segments"]:
        n = s["end"] - s["start"]
        if s["type"] == "story" and n > 11:
            print(f"!! [{s['id']}] story beat is {n:.1f}s: split it (one action per beat, 4-9 s) so the picture keeps moving.")
        if s["type"] == "hook" and n > 7.0:
            print(f"!! [{s['id']}] hook is {n:.1f}s: cut it to one stake line + one curiosity line (3-5 s).")
        if s["type"] == "story" and not any(m.get("react") or m.get("enter") for m in (s.get("cartoon") or {}).get("cast", [])):
            print(f"!! [{s['id']}] nothing happens on screen in this story beat: add a reaction, a walk-in or a prop change.")
        if s["type"] == "quiz" and len(s["display"].get("options", [])) < 2:
            print(f"!! [{s['id']}] quiz needs 2-3 options.")
    # the bridge formula and the reference sheets: escalation, variety of angles, places and faces
    segs = script["segments"]
    n_story = types.count("story")
    if 0 < n_story < 3:
        print(f"!! only {n_story} story beat(s): use 3-4 (setup -> escalation -> snap) so the word lands at a peak.")
    shots = [(x.get("cartoon") or {}).get("shot") for x in segs if x["type"] == "story"]
    for a, b, sid in zip(shots, shots[1:], [x["id"] for x in segs if x["type"] == "story"][1:]):
        if a and a == b:
            print(f"!! [{sid}] same shot '{a}' as the story beat before it: give each beat its own angle (wide/low/over/two/high).")
    places = [(x.get("cartoon") or {}).get("place") for x in segs if x["type"] in ("example", "quiz", "outro")]
    named = [p for p in places if p]
    if len(named) >= 3 and len(set(named)) == 1:
        print(f"!! examples, quiz and outro are all at '{named[0]}': move the later scenes to new places in the town.")
    # places: a town spot, a ready-made set, or a room the Short describes in "rooms" (a new location)
    rooms = script.get("rooms") or {}
    for x in segs:
        pl = (x.get("cartoon") or {}).get("place")
        if pl and pl not in PLACES and pl not in rooms:
            print(f"!! [{x['id']}] place '{pl}' does not exist: use one of {', '.join(PLACES)}, or describe it in \"rooms\" (script-format.md).")
    for name, r in rooms.items():
        if name in PLACES:
            print(f"!! room '{name}' has the name of a ready-made place: rename it (the ready-made one wins).")
        for pr in r.get("props", []):
            if pr.get("name") not in PROP_KIT:
                print(f"!! room '{name}': unknown prop '{pr.get('name')}' (skipped). Props: {', '.join(PROP_KIT)}")
    whos = {m.get("who") for x in segs for m in (x.get("cartoon") or {}).get("cast", [])}
    if whos and len(whos) < 3:
        print(f"!! only {len(whos)} kinds of character ({', '.join(sorted(w for w in whos if w))}): bring in a new face in a later scene.")


# ------------------------------------------------------------------ remotion
def stage(eng, proj):
    """Copy ONE short's data into the engine's public/eu/<slug>/ (Remotion only serves files from public/). Other
    shorts' data is removed first: every bundle copies all of public/, so it stays small and fast."""
    tl = short_file(proj, "cartoon.json")
    if not tl.exists():
        sys.exit(f"No timeline in {proj}: run `build` first.")
    data = json.loads(tl.read_text(encoding="utf-8"))
    root = eng / "public" / "eu"
    if root.exists():
        for x in root.iterdir():
            if x.name != data["slug"]:
                shutil.rmtree(x, ignore_errors=True)
    dst = root / data["slug"]
    dst.mkdir(parents=True, exist_ok=True)
    for f in ["cartoon.json", "narration.wav", "music_bed.mp3"]:
        src = short_file(proj, f)
        if src.exists():
            shutil.copy2(src, dst / f)
        elif (dst / f).exists():
            (dst / f).unlink()
    return data


def stills(a):
    proj = Path(a.project).resolve()
    eng = ensure_engine(a)
    data = stage(eng, proj)
    out = work_dir(proj) / "stills"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("s_*.png"):  # the sheet shows only this run's frames
        old.unlink()
    at = a.at
    if at == "segments":  # one still at every card's key moment (+0.5 s), a quick check of the whole Short
        at = ",".join(f"{seg_key(s) + 0.5:.1f}" for s in data["segments"])
    node(eng, ["stills", data["slug"], str(out), at, a.scale, a.gl])
    pngs = sorted(out.glob("s_*.png"))
    if len(pngs) > 1:  # contact sheet: all stills side by side
        cols = min(5, len(pngs))
        run(["ffmpeg", "-y", "-loglevel", "error", *sum([["-i", str(p)] for p in pngs], []), "-filter_complex",
             "".join(f"[{i}:v]scale=270:-1[v{i}];" for i in range(len(pngs))) +
             "".join(f"[v{i}]" for i in range(len(pngs))) +
             f"xstack=inputs={len(pngs)}:layout=" + "|".join(f"{(i % cols) * 270}_{(i // cols) * 480}" for i in range(len(pngs))) +
             ":fill=black", str(out / "sheet.jpg")])
    print(f"\nStills: {out}")


def seg_key(s):
    c = s["cues"]
    if s["type"] == "freeze" and isinstance(c.get("m"), (int, float)):
        return c["m"] + 0.3
    if s["type"] == "quiz" and isinstance(c.get("ans"), (int, float)):
        return c["ans"]
    for k in ("hit", "galat", "real", "reveal", "m", "sub"):
        if isinstance(c.get(k), (int, float)) and s["scene"][0] <= c[k] < s["scene"][1]:
            return c[k]
    return (s["scene"][0] + s["scene"][1]) / 2


def render(a, proj=None):
    proj = proj or Path(a.project).resolve()
    eng = ensure_engine(a)
    data = stage(eng, proj)
    out = proj / f"{data['slug']}.mp4"
    thumb_dir = "-" if getattr(a, "no_thumbs", False) else str(proj)   # video + thumbnails from ONE bundle
    node(eng, ["video", data["slug"], str(out), str(getattr(a, "scale", 1) or 1), getattr(a, "gl", "angle"),
               str(getattr(a, "concurrency", 2) or 2), thumb_dir])
    print(f"\nDone -> {out}" + ("" if thumb_dir == "-" else f"\nThumbnails: {proj / 'thumb_1_word.jpg'} (+3)"))


def thumbs(a):
    proj = Path(a.project).resolve()
    eng = ensure_engine(a)
    data = stage(eng, proj)
    node(eng, ["thumbs", data["slug"], str(proj), getattr(a, "gl", "angle")])
    print(f"\nThumbnails: {proj / 'thumb_1_word.jpg'} (+3)")


# ------------------------------------------------------------------ scan (batch mode)
JUNK = {"desktop.ini", "thumbs.db", ".ds_store"}      # files Windows / macOS drop into a folder: it still counts as empty
NOT_WORDS = {"node_modules", "thumbnails", "stills", "images", "audio", "music", "output", "out", "assets"}


def folder_word(name):
    """the word / phrase a folder is named for: "02. Break_the_ice" -> "Break the ice" """
    name = re.sub(r"^\d+(?:\s*[.)_-]\s+|_)", "", name).replace("_", " ")
    return re.sub(r"\s+", " ", name).strip()


def is_cartoon(script):
    return any(isinstance(x, dict) and x.get("cartoon") for x in script.get("segments", []))


def read_script(p):
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def scan(a):
    """Read-only. Lists the empty folders under a folder (each one is a Short to make), the cartoon Shorts that were
    started but have no video, and what earlier Shorts used. Only the folder itself and folders that hold nothing but
    folders (a "Words/" or "Phrases/" group) are searched, so the insides of a finished Short are never picked up."""
    root = Path(a.folder).resolve()
    if not root.is_dir():
        sys.exit(f"Not a folder: {root}")
    new, resume, skipped = [], [], []

    def walk(d):
        try:
            items = sorted((x for x in d.iterdir() if x.name.lower() not in JUNK), key=lambda x: x.name.lower())
        except OSError as e:
            skipped.append((d, f"cannot be read ({e.strerror})"))
            return
        if d != root:
            if not items:
                if re.match(r"new folder\b", d.name, re.I):
                    skipped.append((d, "still has the default name: rename it to a word or phrase"))
                elif not re.search(r"[A-Za-z]", folder_word(d.name)):
                    skipped.append((d, "the name is not an English word or phrase"))
                else:
                    new.append(d)
                return
            if any(x.is_file() for x in items):
                if (d / "script.json").is_file() and not any(x.suffix.lower() == ".mp4" for x in items) \
                        and is_cartoon(read_script(d / "script.json")):
                    resume.append(d)
                return
        for x in items:
            if x.is_dir() and not x.is_symlink() and os.path.realpath(x) == str(x) \
                    and x.name[0] not in "._$" and x.name.lower() not in NOT_WORDS:
                walk(x)

    walk(root)
    print(f"Folder: {root}")
    print(f"\nTO MAKE ({len(new)} empty folders):")
    for d in new:
        w = folder_word(d.name)
        print(f"  {w}  [{'phrase' if len(w.split()) > 1 else 'word'}]  -> {d}")
    print(f"\nUNFINISHED ({len(resume)}: script.json but no video, continue these):")
    for d in resume:
        print(f"  {read_script(d / 'script.json').get('word', d.name)}  -> {d}")
    if skipped:
        print(f"\nSKIPPED ({len(skipped)}):")
        for d, why in skipped:
            print(f"  {d}: {why}")
    if not new and not resume:
        print("\nNothing to make: create one empty folder per word or phrase, named for it.")

    # what earlier Shorts used (this folder and its neighbours), newest first, so the new ones are different
    found = {p for base in (root, root.parent) for pat in ("*/script.json", "*/*/script.json") for p in base.glob(pat)}
    used = []
    for p in found:
        s = read_script(p)
        if is_cartoon(s):
            carts = [x.get("cartoon") or {} for x in s["segments"]]
            places = list(dict.fromkeys(c["place"] for c in carts if c.get("place")))
            whos = list(dict.fromkeys(m["who"] for c in carts for m in c.get("cast", []) if m.get("who")))
            used.append((p.stat().st_mtime, f"  {s.get('word')}: recipe {s.get('recipe', '-')} | places {', '.join(places)} | cast {', '.join(whos)}"))
    if used:
        print("\nEARLIER SHORTS (newest first: do not repeat their recipe / main place / hero):")
        for _, line in sorted(used, reverse=True)[:12]:
            print(line)


# ------------------------------------------------------------------ main
def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--engine", help="Remotion engine folder (default: %%LOCALAPPDATA%%/cartoon-3d-short/engine, or CARTOON_ENGINE)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("setup")
    s.add_argument("--reinstall", action="store_true")
    sub.add_parser("music")
    sc = sub.add_parser("scan", help="batch mode: list the empty folders (= words / phrases) to make Shorts for")
    sc.add_argument("folder", nargs="?", default=".", help="the selected folder (default: the current folder)")
    b = sub.add_parser("build")
    b.add_argument("script")
    b.add_argument("--out")
    b.add_argument("--music", help="name or number from `music`, a path, or 'none'")
    b.add_argument("--music-volume", type=float, default=0.12)
    b.add_argument("--pace", choices=list(eu.PACES))
    b.add_argument("--voice")
    b.add_argument("--tts-model")
    b.add_argument("--api-pause", type=float, default=3.0)
    b.add_argument("--force-tts", action="store_true")
    b.add_argument("--split-tts", action="store_true")
    b.add_argument("--render", action="store_true")
    b.add_argument("--dry", action="store_true", help="no TTS: guessed timing + silent voice, for a free look check")
    b.add_argument("--no-thumbs", action="store_true")
    for name in ("stills", "render", "thumbs"):
        p = sub.add_parser(name)
        p.add_argument("project", nargs="?", default=".", help="the short's folder (default: the current folder)")
        p.add_argument("--gl", default="angle", help="Chrome GL backend: angle (default), swangle (no GPU), egl")
        if name == "stills":
            p.add_argument("--at", default="1,6,12,20,30")
            p.add_argument("--scale", default="0.5")
        if name == "render":
            p.add_argument("--scale", default="1", help="1 = 1080x1920, 1.3333 = 1440x2560 (2K)")
            p.add_argument("--concurrency", default="2")
            p.add_argument("--no-thumbs", action="store_true")
    for p in [b]:
        p.add_argument("--gl", default="angle")
        p.add_argument("--scale", default="1")
        p.add_argument("--concurrency", default="2")
    a = ap.parse_args()
    if a.cmd == "setup":
        setup(a)
    elif a.cmd == "music":
        eu.list_music()
    elif a.cmd == "scan":
        scan(a)
    elif a.cmd == "build":
        build(a)
    elif a.cmd == "stills":
        stills(a)
    elif a.cmd == "render":
        render(a)
    else:
        thumbs(a)


if __name__ == "__main__":
    main()
