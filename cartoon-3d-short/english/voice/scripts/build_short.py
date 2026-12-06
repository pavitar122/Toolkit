#!/usr/bin/env python3
"""English Unlocked - English-word YouTube Short builder.

    python build_short.py music                          # list background tracks
    python build_short.py build  word.json --music 3 [--theme neon] [--pace dynamic] [--render]
    python build_short.py render profound                # (re)render an existing project

Run it from the folder where the Short should be made: the project (and its MP4) is created in
<current folder>/<word-slug>/ unless --out says otherwise.

Pipeline:
  Gemini TTS (1 request) -> trim -> forced alignment of the script to the voice (MMS, word level)
  -> pacing pass (fast Hindi talk, slow English examples, dramatic beats, dead air removed; every word time is
     carried through exactly) -> captions + scene cues from those times -> ducked music bed
  -> HyperFrames index.html (1080x1920) -> lint -> render MP4.
"""
import argparse
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(HERE))
import mmsalign  # noqa: E402  (own copy: MMS word timing + Shruti check)
import gemini_tts  # noqa: E402
import themes  # noqa: E402
import thumbs  # noqa: E402
from themes import THEMES  # noqa: E402

NPX = "npx.cmd" if os.name == "nt" else "npx"
RATE = 24000
LEAD_IN = 0.25       # silence before the first word
TAIL = 1.3           # after the last word (subscribe button keeps pulsing)
END_P = ".!?।…"
MID_P = ",;"
BEAT_P = ":—–-"

# Pacing profiles: tempo multiplier per kind of speech (1.10 = 10 % faster) and the pause that follows it.
PACES = {
    "dynamic": dict(
        tempo=dict(hook=1.03, intro=1.05, meaning=1.04, example=1.07, mistake=1.06, synonyms=1.05, outro=1.08,
                   generic=1.05, literal=1.05, usage=1.04, story=1.05, freeze=1.0, quiz=1.04, quote=0.91, emph=0.88),
        seg_pause=dict(hook=0.55, intro=0.42, meaning=0.45, literal=0.48, usage=0.45, example=0.48, mistake=0.45,
                       synonyms=0.40, generic=0.42, story=0.32, freeze=0.5, quiz=0.45),
        end=0.36, mid=0.17, beat=0.34, reveal=0.50, breath=0.12, quiz_wait=1.7),
    "calm": dict(
        tempo=dict(hook=1.0, intro=1.0, meaning=1.0, example=1.02, mistake=1.0, synonyms=1.0, outro=1.04,
                   generic=1.0, story=1.0, freeze=0.97, quiz=1.0, quote=0.95, emph=0.94),
        seg_pause=dict(hook=0.55, intro=0.45, meaning=0.45, example=0.50, mistake=0.50, synonyms=0.45, generic=0.45,
                       story=0.36, freeze=0.55, quiz=0.5),
        end=0.36, mid=0.18, beat=0.34, reveal=0.45, breath=0.14, quiz_wait=1.9),
    "flat": None,     # keep the TTS delivery, only cap long silences
}


# ----------------------------------------------------------------- helpers
def run(cmd, check=True, cwd=None, quiet=False):
    if not quiet:
        print("$", " ".join(str(c) for c in cmd))
    return subprocess.run([str(c) for c in cmd], check=check, cwd=cwd)


def need(tool):
    if not shutil.which(tool):
        sys.exit(f"'{tool}' not found on PATH. Install it first (see SKILL.md > Setup).")


def esc(s):
    return html.escape(s, quote=True)


def rich(s):
    """Escape text but keep <b>...</b> so display fields can emphasise words."""
    return esc(s).replace("&lt;b&gt;", "<b>").replace("&lt;/b&gt;", "</b>")


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "short"


def has_word(tok):
    return any(c.isalnum() for c in tok)


def norm(tok):
    return re.sub(r"[^\wऀ-ॿ'-]", "", tok.lower()).replace("।", "")


def is_phrase(script):
    return script.get("kind") == "phrase" or len(script["word"].split()) > 1


def key_words(word):
    """Words of the target word/phrase that should be stressed (skip tiny ones like 'a', 'in')."""
    return [norm(w) for w in word.split() if len(norm(w)) >= 3] or [norm(word)]


def tokens_of(text):
    return [t for t in re.findall(r"\S+", text) if has_word(t)]


def read_pcm(path):
    with wave.open(str(path), "rb") as w:
        assert w.getnchannels() == 1 and w.getsampwidth() == 2, path
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).copy(), w.getframerate()


def write_pcm(path, pcm, rate=RATE):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(np.asarray(pcm, dtype=np.int16).tobytes())


# ------------------------------------------------------------------- music
def find_music_tracks():
    """Return all audio files in assets/music (including subfolders), sorted by relative path."""
    d = SKILL / "assets" / "music"
    if not d.exists():
        return []
    exts = {".mp3", ".wav", ".m4a", ".ogg", ".flac"}
    files = [p for p in d.rglob("*") if p.is_file() and p.suffix.lower() in exts and not p.name.startswith(".")]
    return sorted(files, key=lambda p: (len(p.relative_to(d).parts) > 1, str(p.relative_to(d)).lower()))


def load_music_library():
    """Load metadata from assets/music/library.json if present."""
    lib_path = SKILL / "assets" / "music" / "library.json"
    meta = {}
    if lib_path.exists():
        try:
            lib = json.loads(lib_path.read_text(encoding="utf-8"))
            for mood, items in lib.get("moods", {}).items():
                for item in items:
                    rel = item.get("file", "").replace("\\", "/")
                    meta[rel.lower()] = {
                        "mood": mood,
                        "title": item.get("title", ""),
                        "length": item.get("length", ""),
                        "feel": item.get("feel", ""),
                        "credit": item.get("credit", ""),
                    }
        except Exception:
            pass
    return meta


def list_music():
    d = SKILL / "assets" / "music"
    tracks = find_music_tracks()
    if not tracks:
        print(f"No tracks yet. Drop royalty-free .mp3 files into {d}")
        return
    lib_meta = load_music_library()
    print("Available background music:")
    for i, p in enumerate(tracks, 1):
        rel = str(p.relative_to(d)).replace("\\", "/")
        m = lib_meta.get(rel.lower())
        mood = m["mood"] if m else (p.parent.name if p.parent != d else "general")
        title = m["title"] if (m and m["title"]) else p.stem
        feel = f"  [{m['feel']}]" if (m and m["feel"]) else ""
        dur = m["length"] if (m and m["length"]) else ""
        if not dur:
            try:
                out = subprocess.run(
                    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                    capture_output=True, text=True).stdout.strip()
                s = float(out)
                dur = f"{int(s // 60):02d}:{int(s % 60):02d}"
            except Exception:
                dur = "?"
        prefix = f"[{mood}] " if mood != "general" else ""
        print(f"  {i:2d}. {prefix + title:<35} ({dur}){feel}")
    print("   0. none (voice only)")


def resolve_music(choice):
    if not choice or choice.lower() in ("none", "0", "no"):
        return None
    d = SKILL / "assets" / "music"
    cand = Path(choice)
    if cand.exists():
        return cand
    if (d / choice).exists():
        return d / choice
    tracks = find_music_tracks()
    if not tracks:
        sys.exit(f"No music tracks found in {d}")
    if choice.isdigit():
        n = int(choice)
        if 1 <= n <= len(tracks):
            return tracks[n - 1]
    choice_low = choice.lower().strip()
    lib_meta = load_music_library()
    for p in tracks:
        rel = str(p.relative_to(d)).replace("\\", "/").lower()
        m = lib_meta.get(rel)
        if choice_low in (rel, p.name.lower(), p.stem.lower()) or (m and choice_low == m["title"].lower()):
            return p
    for p in tracks:
        rel = str(p.relative_to(d)).replace("\\", "/").lower()
        m = lib_meta.get(rel)
        if choice_low in rel or (m and choice_low in m["title"].lower()):
            return p
    sys.exit(f"Music '{choice}' not found. Run: python scripts/build_short.py music")


def make_music_bed(src, narration, total, volume, out_dir):
    """Loop/trim the track, fade it, and duck it under the voice (it swells a little in the pauses)."""
    dst = out_dir / "music_bed.mp3"
    fade_out = 2.5
    fc = (f"[0:a]aresample=44100,aformat=channel_layouts=stereo,volume={volume * 1.7:.3f},"
          f"afade=t=in:st=0:d=1.2,afade=t=out:st={max(0, total - fade_out):.2f}:d={fade_out}[m];"
          f"[1:a]aresample=44100,aformat=channel_layouts=stereo,apad[v];"
          f"[m][v]sidechaincompress=threshold=0.015:ratio=5:attack=30:release=450:makeup=1[out]")
    run(["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-i", src, "-i", narration,
         "-filter_complex", fc, "-map", "[out]", "-t", f"{total:.2f}", "-ar", 44100, "-ac", 2, "-b:a", "192k", dst])
    return dst.name


# --------------------------------------------------------------- narration
def raw_narration(script, a, work):
    """Gemini TTS -> one trimmed mono 24 kHz WAV of the whole script (no lead-in yet)."""
    tts_dir = work / "tts"
    single = not a.split_tts
    paths = gemini_tts.generate(script, tts_dir, a.voice, a.tts_model, None, a.api_pause, a.force_tts,
                                single_request=single)
    srcs = [paths["full"]] if single else [paths[s["id"]] for s in script["segments"]]
    af = ("silenceremove=start_periods=1:start_threshold=-50dB,areverse,"
          "silenceremove=start_periods=1:start_threshold=-50dB,areverse")
    pcs = []
    for i, src in enumerate(srcs):
        dst = work / f"_trim{i}.wav"
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-af", af, "-ar", RATE, "-ac", 1, dst], quiet=True)
        pcs.append(read_pcm(dst)[0])
        dst.unlink()
    gap = np.zeros(int(0.45 * RATE), dtype=np.int16)
    pcm = np.concatenate([x for p in pcs for x in (p, gap)][:-1]) if len(pcs) > 1 else pcs[0]
    out = work / "voice_raw.wav"
    write_pcm(out, pcm)
    return out


def script_tokens(script, word):
    """Flat token list (what TTS says, for alignment) + per-segment caption tokens (what the screen shows)."""
    tts_tok, segs = [], []
    for si, seg in enumerate(script["segments"]):
        shown = tokens_of(seg["text"])
        said = tokens_of(seg.get("tts_text") or seg["text"])
        if not shown or not said:
            continue
        d = seg.get("display", {})
        emph = set(key_words(word)) | {norm(x) for x in d.get("items", [])} | {norm(d.get("right_word", ""))}
        emph.discard("")
        info, quote = [], False
        for t in shown:
            opens = t[0] in "\"“'‘" and not quote
            if opens:
                quote = True
            core = norm(t)
            info.append(dict(tok=t, seg=si, quote=quote,
                             emph=(not quote and core.startswith(tuple(emph)) and len(core) >= 3),
                             end=t.rstrip("\"”'’)")[-1:] if t.rstrip("\"”'’)") else ""))
            closes = t.rstrip(".,!?;:।…")[-1:] in "\"”'’" and (quote and (not opens or len(t) > 1))
            if closes:
                quote = False
        segs.append(dict(seg=seg, idx=si, shown=info, said_from=len(tts_tok), said_n=len(said)))
        tts_tok += said
    return tts_tok, segs


def map_said_to_shown(segs, timed):
    """Give every caption token a time. Same token count -> 1:1, otherwise spread over the TTS words by length."""
    for s in segs:
        said = timed[s["said_from"]: s["said_from"] + s["said_n"]]
        shown = s["shown"]
        if len(said) == len(shown):
            for w, (_, a, b, sc) in zip(shown, said):
                w["s"], w["e"] = a, b
            continue
        # piecewise by character fraction
        cs = np.cumsum([0] + [max(1, len(x[0])) for x in said]) / max(1, sum(max(1, len(x[0])) for x in said))
        ts = [said[0][1]] + [x[2] for x in said]
        cw = np.cumsum([0] + [max(1, len(w["tok"])) for w in shown]) / sum(max(1, len(w["tok"])) for w in shown)
        for k, w in enumerate(shown):
            w["s"] = float(np.interp(cw[k], cs, ts))
            w["e"] = float(np.interp(cw[k + 1], cs, ts))
    return segs


def atempo(pcm, tempo):
    if abs(tempo - 1.0) < 0.005 or len(pcm) < RATE // 20:
        return pcm
    p = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "-",
                        "-af", f"atempo={tempo:.4f}", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-"],
                       input=pcm.tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, dtype=np.int16)


def fade(pcm, ms=8):
    n = min(len(pcm) // 2, int(RATE * ms / 1000))
    if n <= 1:
        return pcm
    x = pcm.astype(np.float32)
    ramp = np.linspace(0, 1, n, dtype=np.float32)
    x[:n] *= ramp
    x[-n:] *= ramp[::-1]
    return x.astype(np.int16)


def pace(raw_wav, segs, script, mode, tempo_all, out_wav):
    """Cut the voice at its natural pauses, give each phrase its own speed and each pause a designed length,
    and move every word time along. Returns total length (with lead-in and tail)."""
    pcm, sr = read_pcm(raw_wav)
    assert sr == RATE
    prof = PACES.get(mode)
    words = [w for s in segs for w in s["shown"]]
    types = {s["idx"]: s["seg"]["type"] for s in segs}
    pause_after = {s["idx"]: s["seg"].get("pause_after") for s in segs}
    word_n = norm(script["word"].split()[0])

    # phrases = runs of words with no real pause between them
    runs, cur = [], [0]
    for k in range(1, len(words)):
        gap = words[k]["s"] - words[k - 1]["e"]
        if gap >= 0.07 or (words[k]["seg"] != words[k - 1]["seg"] and gap >= 0.03):
            runs.append(cur)
            cur = []
        cur.append(k)
    runs.append(cur)

    def run_tempo(r):
        if not prof:
            return tempo_all
        dur = {"quote": 0.0, "emph": 0.0, "base": 0.0}
        for k in r:
            w = words[k]
            d = w["e"] - w["s"]
            dur["quote" if w["quote"] else "emph" if w["emph"] else "base"] += d
        kind = max(dur, key=dur.get)
        t = prof["tempo"]["quote"] if kind == "quote" else prof["tempo"]["emph"] if kind == "emph" else \
            prof["tempo"].get(types[words[r[0]]["seg"]], 1.05)
        return t * tempo_all

    def is_q(w):
        return w["tok"].rstrip("\"”'’)").endswith("?")

    def pause_len(r, nxt, orig):
        last, first = words[r[-1]], words[nxt[0]]
        # quiz: thinking time (countdown on screen) after the question, before the answer
        if (last["seg"] == first["seg"] and types[last["seg"]] == "quiz" and is_q(last)
                and not any(is_q(w) for w in words[r[-1] + 1:] if w["seg"] == last["seg"])):
            return (prof or {}).get("quiz_wait", 1.7)
        if not prof:
            return min(orig, 0.45)
        if last["seg"] != first["seg"]:
            p = pause_after.get(last["seg"])
            return float(p) if p is not None else prof["seg_pause"].get(types[last["seg"]], 0.4)
        ch = last["end"]
        reveal = first["quote"] and not last["quote"] or norm(first["tok"]).startswith(word_n) or first["emph"]
        if ch in BEAT_P or last["tok"].endswith(("—", "-", ":")):
            return prof["reveal"] if reveal else prof["beat"]
        if ch in END_P:
            return prof["reveal"] if reveal else prof["end"]
        if ch in MID_P:
            return prof["mid"]
        return min(orig, prof["breath"]) if not reveal else prof["mid"]

    # phrase edges = where the sound really starts/stops (aligner word edges can sit inside a fading syllable)
    db, hop = mmsalign.energy_db(pcm.astype(np.float32) / 32768.0, RATE)
    voiced = mmsalign.voiced_mask(db)
    nf, dur = len(voiced), len(pcm) / RATE

    def is_v(t):
        return voiced[min(nf - 1, max(0, int(t / hop)))]

    bounds = []
    for i, r in enumerate(runs):
        s0, s1 = words[r[0]]["s"], words[r[-1]]["e"]
        lo = (words[runs[i - 1][-1]]["e"] + s0) / 2 if i else 0.0
        hi = (s1 + words[runs[i + 1][0]]["s"]) / 2 if i + 1 < len(runs) else dur
        a = s0
        while a - hop > lo and is_v(a - hop):
            a -= hop
        b = s1
        while b + hop < hi and is_v(b):
            b += hop
        bounds.append((max(lo, a - 0.02), min(hi, b + 0.035)))

    out = [np.zeros(int(LEAD_IN * RATE), dtype=np.int16)]
    t_out = LEAD_IN
    for i, r in enumerate(runs):
        a, b = bounds[i]
        tp = run_tempo(r)
        seg_pcm = fade(atempo(pcm[int(a * RATE): int(b * RATE)], tp))
        scale = len(seg_pcm) / max(1, int(b * RATE) - int(a * RATE))
        for k in r:
            w = words[k]
            w["s"] = round(t_out + (w["s"] - a) * scale, 3)
            w["e"] = round(t_out + min(w["e"] - a, b - a) * scale, 3)
        out.append(seg_pcm)
        t_out += len(seg_pcm) / RATE
        if i + 1 < len(runs):
            orig = bounds[i + 1][0] - b                     # the silence the TTS left here
            sil = max(0.03, pause_len(r, runs[i + 1], orig) - 0.05)
            out.append(np.zeros(int(sil * RATE), dtype=np.int16))
            t_out += int(sil * RATE) / RATE
    out.append(np.zeros(int(TAIL * RATE), dtype=np.int16))
    pcm_out = np.concatenate(out)
    write_pcm(out_wav, pcm_out)
    return round(len(pcm_out) / RATE, 3), len(runs)


def timings(segs, total):
    """Scene windows: each scene starts just before its first word and lasts until the next one starts."""
    for i, s in enumerate(segs):
        s["start"] = s["shown"][0]["s"]
        s["end"] = s["shown"][-1]["e"]
    for i, s in enumerate(segs):
        s["scene_start"] = 0.0 if i == 0 else max(segs[i - 1]["end"] + 0.05, s["start"] - 0.22)
    for i, s in enumerate(segs):
        s["scene_end"] = segs[i + 1]["scene_start"] if i + 1 < len(segs) else total
    return segs


# ----------------------------------------------------------- captions
def build_caption_chunks(segs, max_words=4, max_chars=22):
    chunks = []
    for s in segs:
        cur, cur_ch = [], []
        sc = []
        for w in s["shown"]:
            if cur and w["quote"] and w["tok"][0] in "\"“'‘":           # a quote starts on a fresh line
                sc.append(cur)
                cur = []
            cur.append(w)
            chars = sum(len(x["tok"]) for x in cur) + len(cur) - 1
            last = w["tok"].rstrip("\"”'’)")[-1:]
            if (len(cur) >= max_words or chars >= max_chars or last in END_P or last in "—:"
                    or (last in MID_P and len(cur) >= 2)):
                sc.append(cur)
                cur = []
        if cur:
            sc.append(cur)
        # no orphans: a lone word joins its neighbour if the line stays readable
        merged = []
        for c in sc:
            if merged and len(c) == 1 and merged[-1][-1]["tok"].rstrip("\"”'’)")[-1:] not in END_P:
                prev = merged[-1]
                if sum(len(x["tok"]) for x in prev + c) + len(prev) <= max_chars + 6 and len(prev) < 5:
                    merged[-1] = prev + c
                    continue
            merged.append(c)
        chunks += merged
    return chunks


def captions_html_js(chunks):
    h, js = [], []
    for ci, ch in enumerate(chunks):
        words = "".join(f'<span class="w" id="c{ci}w{wi}">{esc(w["tok"])}</span>' for wi, w in enumerate(ch))
        h.append(f'    <div class="cap" id="c{ci}">{words}</div>')
        start = max(0.0, ch[0]["s"] - 0.06)
        nxt = chunks[ci + 1][0]["s"] - 0.06 if ci + 1 < len(chunks) else None
        end = ch[-1]["e"] + 0.35
        if nxt is not None and (nxt - ch[-1]["e"] < 0.8 or end > nxt):
            end = nxt - 0.005
        js.append(f'tl.set("#c{ci}", {{ opacity: 1 }}, {start:.3f});')
        js.append(f'tl.fromTo("#c{ci}", {{ y: 18, scale: .96 }}, {{ y: 0, scale: 1, duration: .14, ease: "power2.out" }}, {start:.3f});')
        for wi, w in enumerate(ch):
            a = w["s"]
            nx = ch[wi + 1]["s"] if wi + 1 < len(ch) else w["e"]
            off = max(a + 0.1, min(w["e"], nx))
            js.append(f'tl.to("#c{ci}w{wi}", {{ color: "var(--accent)", opacity: 1, scale: 1.08, duration: .07, ease: "power2.out" }}, {a:.3f});')
            js.append(f'tl.to("#c{ci}w{wi}", {{ color: "#ffffff", scale: 1, duration: .12 }}, {off:.3f});')
        js.append(f'tl.set("#c{ci}", {{ opacity: 0 }}, {end:.3f});')
    return "\n".join(h), "\n    ".join(js)


# -------------------------------------------------------------------- HTML
def hl(sentence, word, mark=None):
    """HTML-escape `sentence` and wrap the word / phrase (any ending: burst, bursts, bursting) in <mark>.
    `mark` = exact text to highlight when the phrase changes shape (got acquainted -> "got acquainted")."""
    if mark:
        pat = re.escape(mark)
    elif len(word.split()) == 1:
        pat = re.escape(word) + r"\w*"
    else:
        pat = r"\s+".join(re.escape(w[:max(3, len(w) - 2)]) + r"\w*" for w in word.split())
    out, last = [], 0
    for m in re.finditer(pat, sentence, flags=re.I):
        out.append(esc(sentence[last:m.start()]))
        out.append(f"<mark>{esc(m.group(0))}</mark>")
        last = m.end()
    out.append(esc(sentence[last:]))
    return "".join(out)


def cue(s, phrase, after=None, fallback=None):
    """Time the narrator says `phrase` (its first word) inside segment `s`, or `fallback`."""
    first = norm(re.sub(r"<[^>]+>", "", phrase or "").split()[0]) if (phrase or "").split() else ""
    if not first:
        return fallback
    for w in s["shown"]:
        if after is not None and w["s"] < after - 0.01:
            continue
        n = norm(w["tok"])
        if n and (n == first or (len(first) >= 3 and n.startswith(first)) or (len(n) >= 4 and first.startswith(n))):
            return w["s"]
    return fallback


def cue_seq(s, phrase, fallback=None):
    """Time the narrator starts saying the whole `phrase` (all its words in a row) inside segment `s`."""
    want = [norm(w) for w in (phrase or "").split() if norm(w)]
    toks = s["shown"]
    for k in range(len(toks) - len(want) + 1):
        if want and all(norm(toks[k + j]["tok"]) == want[j] for j in range(len(want))):
            return toks[k]["s"]
    return cue(s, phrase, fallback=fallback) if len(want) == 1 else fallback


def scene_html(i, seg, word, channel, phrase=False):
    d = seg.get("display", {})
    t = seg["type"]
    if t == "hook":
        title = d.get("title", word).upper()
        tw = title.split() or [title]
        size = min(200, int(930 / (max(len(w) for w in tw) * 0.70)))
        if len(tw) > 1:                                  # phrases wrap onto lines: keep the block under ~560 px
            size = min(size, int(560 / (min(3, len(tw)) * 1.05)))
        letters = "".join('<span class="wd">' + "".join(
            f'<span class="L grad" style="font-size:{size}px">{esc(c)}</span>' for c in w) + "</span>" for w in tw)
        kicker = "आज का phrase" if phrase else "आज का शब्द"
        body = (f'<div class="hook-kicker">{kicker}</div>'
                f'<div class="hook-title" style="column-gap:{round(size * .34)}px">{letters}</div>'
                f'<div class="hook-line"></div>'
                f'<div class="hook-sub">{rich(d.get("subtitle", ""))}</div>')
    elif t == "intro":
        w = d.get("word", word)
        size = min(180, int(860 / (max(len(x) for x in (w.split() or [w])) * 0.62)))
        if len(w.split()) > 1:
            size = min(size, 128)
        if phrase:  # phrases: no pronunciation line - show WHEN to use it (+ optional tone chip) instead
            tone = f'<div class="when-tone">{esc(d["tone"])}</div>' if d.get("tone") else ""
            extra = (f'<div class="when"><div class="when-tag">💡 कब बोलें</div>'
                     f'<div class="when-txt">{rich(d.get("when", ""))}</div>{tone}</div>')
        else:
            bars = "".join("<i></i>" for _ in range(13))
            extra = (f'<div class="bars">{bars}</div>'
                     f'<div class="pron"><span class="spk">🔊</span> {esc(d.get("pron", ""))}</div>')
        body = (f'<div class="label k0">{"Phrase" if phrase else "Word"} of the day</div>'
                f'<div class="glass word-card k1"><div class="word-big grad" style="font-size:{size}px">{esc(w)}</div>'
                f'{extra}</div>')
    elif t == "meaning":
        en = f'<div class="meaning-en k3">{esc(d["meaning_en"])}</div>' if d.get("meaning_en") else ""
        body = (f'<div class="chip k0">{esc(d.get("pos", ""))}</div>'
                f'<div class="label k1">मतलब</div>'
                f'<div class="meaning-hi grad k2">{esc(d.get("meaning_hi", ""))}</div>{en}')
    elif t == "example":
        n = re.search(r"\d+", d.get("label", "")) or re.search(r"\d+", seg["id"])
        num = n.group(0) if n else "★"
        body = (f'<div class="label k0">Example {esc(num)}</div>'
                f'<div class="glass ex-card k1">'
                f'<div class="ex-en">“{hl(d.get("en", ""), word, d.get("mark"))}”</div>'
                f'<div class="ex-rule"></div>'
                f'<div class="ex-hi k2">{esc(d.get("hi", ""))}</div></div>')
    elif t == "mistake":
        wrong, right = d.get("wrong", ""), d.get("right", "")
        wrong_html, right_html = esc(wrong), esc(right)
        if d.get("wrong_word"):
            wrong_html = esc(wrong).replace(esc(d["wrong_word"]), f"<s>{esc(d['wrong_word'])}</s>")
        if d.get("right_word"):
            right_html = esc(right).replace(esc(d["right_word"]), f"<b>{esc(d['right_word'])}</b>")
        note = f'<div class="note k3">{rich(d["note"])}</div>' if d.get("note") else ""
        body = (f'<div class="label warn k0">Common mistake</div>'
                f'<div class="mk bad k1"><div class="ico">✕</div><div class="txt">{wrong_html}</div></div>'
                f'<div class="mk good k2"><div class="ico">✓</div><div class="txt">{right_html}</div></div>{note}')
    elif t == "synonyms":
        items = d.get("items", [])
        star = d.get("highlight")
        chips = "".join(
            f'<div class="syn s{k % 4} y{k}{" long" if len(it) > 14 else ""}{" star" if (star and it.lower() == star.lower()) else ""}">'
            f'{esc(it)}{"<em>PRO</em>" if (star and it.lower() == star.lower()) else ""}</div>'
            for k, it in enumerate(items))
        lab = d.get("label") or ("Similar phrases" if phrase else "Synonyms")
        body = f'<div class="label k0">{esc(lab)}</div><div class="syn-wrap">{chips}</div>'
    elif t == "literal":
        note = f'<div class="note k3">{rich(d["note"])}</div>' if d.get("note") else ""
        body = (f'<div class="label k0">{esc(d.get("label", "Literal vs real"))}</div>'
                f'<div class="lit no k1"><div class="tag">शब्दशः ✕</div><div class="lit-txt">{rich(d.get("literal", ""))}</div></div>'
                f'<div class="lit yes k2"><div class="tag">असली मतलब ✓</div><div class="lit-txt">{rich(d.get("real", ""))}</div></div>{note}')
    elif t == "usage":
        forms = "".join(f'<div class="form f{k}">{esc(f)}</div>' for k, f in enumerate(d.get("forms", [])))
        forms = f'<div class="forms">{forms}</div>' if forms else ""
        note = f'<div class="use-note k3">{rich(d["note"])}</div>' if d.get("note") else ""
        body = (f'<div class="label k0">{esc(d.get("label", "How to use"))}</div>'
                f'<div class="glass use-box k1"><div class="use-pattern">{rich(d.get("pattern", ""))}</div>{forms}</div>{note}')
    elif t == "outro":
        nxt = f'<div class="next k0">{rich(d["next"])}</div>' if d.get("next") else ""
        body = (f'{nxt}<div class="cta-name grad k1">{esc(channel)}</div>'
                f'<div class="sub-btn k2">SUBSCRIBE <span class="bell">🔔</span></div>')
    else:  # generic
        body = (f'<div class="gen-title grad k0">{esc(d.get("title", ""))}</div>'
                f'<div class="gen-body k1">{esc(d.get("body", ""))}</div>')
    return (f'  <div id="s{i}" class="clip scene" data-start="{seg["_ss"]:.3f}" data-duration="{seg["_sd"]:.3f}" '
            f'data-track-index="1"><div class="inner">{body}</div></div>')


IN = '{ y: 60, opacity: 0, scale: .94, duration: .5, ease: "back.out(1.6)" }'


def scene_js(i, s, word, channel="English Unlocked", phrase=False):
    """Scene animations, each keyed to the moment the narrator says the matching words."""
    seg, ss, se = s["seg"], s["scene_start"], s["scene_end"]
    d = seg.get("display", {})
    t = seg["type"]
    sid = f"#s{i}"
    a = s["start"] - 0.08 if i else 0.0
    js = []

    def at(sel, time, frm=IN):
        js.append(f'tl.from("{sid} {sel}", {frm}, {max(ss, time):.3f});')

    if t == "hook":
        # the word is on screen from frame 0 (first impression while swiping), then punches in letter by letter
        js.append(f'tl.fromTo("{sid} .L", {{ scale: 1.3, y: -10 }}, {{ scale: 1, y: 0, duration: .38, ease: "back.out(2.2)", stagger: .035 }}, 0);')
        sub_t = s["shown"][1]["s"] if len(s["shown"]) > 1 else a + .6
        at(".hook-kicker", 0.15, '{ opacity: 0, y: -20, duration: .4 }')
        at(".hook-line", sub_t - .15, '{ scaleX: 0, duration: .45, ease: "power3.out" }')
        at(".hook-sub", sub_t - .05, '{ y: 40, opacity: 0, duration: .45, ease: "power3.out" }')
        js.append(f'tl.to("{sid} .L", {{ y: -14, duration: .45, ease: "sine.inOut", stagger: .045, yoyo: true, repeat: 1 }}, {sub_t + .5:.3f});')
    elif t == "intro":
        reveal = cue(s, d.get("word", word), after=s["start"] + 1.0, fallback=a + 1.2)
        at(".k0", a)
        at(".k1", a + .15)
        js.append(f'tl.fromTo("{sid} .word-big", {{ filter: "blur(28px)", opacity: .25, scale: .9 }}, {{ filter: "blur(0px)", opacity: 1, scale: 1, duration: .45, ease: "power3.out" }}, {max(ss, reveal - .05):.3f});')
        if phrase:
            w_t = cue(s, d.get("when_cue", "जब"), after=reveal, fallback=reveal + 1.0)
            at(".when", w_t - .1, '{ y: 30, opacity: 0, duration: .4, ease: "power3.out" }')
            if d.get("tone"):
                at(".when-tone", w_t + .5, '{ scale: .6, opacity: 0, duration: .35, ease: "back.out(2)" }')
            js.append(f'tl.to("{sid} .word-big", {{ scale: 1.04, duration: .5, ease: "sine.inOut", yoyo: true, repeat: 1 }}, {w_t + .2:.3f});')
        else:
            pron = cue(s, d.get("pron", ""), after=reveal, fallback=reveal + 1.0)
            at(".pron", pron - .08, '{ y: 30, opacity: 0, duration: .4, ease: "power3.out" }')
        for k in range(13 if not phrase else 0):
            js.append(f'tl.to("{sid} .bars i:nth-child({k + 1})", {{ scaleY: {0.35 + ((k * 37) % 65) / 100:.2f}, duration: .26, ease: "sine.inOut", yoyo: true, repeat: {max(3, int((se - pron) / .26))} }}, {pron + k * .025:.3f});')
    elif t == "meaning":
        m = (cue(s, "means", fallback=None) or cue(s, "meaning", fallback=None) or cue(s, "मतलब", fallback=None)
             or cue(s, d.get("meaning_hi", ""), fallback=a + 1.5))
        at(".k0", a)
        at(".k1", m - .1)
        at(".k2", m + .05)
        at(".k3", m + .9)
    elif t == "example":
        q = next((w["s"] for w in s["shown"] if w["quote"]), a + .6)
        hit = cue(s, word, after=q, fallback=q + 1.0)
        qe = max((w["e"] for w in s["shown"] if w["quote"]), default=q + 2)
        hi = (cue(s, "means", after=qe - .05) or cue(s, "meaning", after=qe - .05) or cue(s, "मतलब", after=qe - .05)
              or cue(s, "यानी", after=qe - .05) or qe + .2)
        at(".k0", a)
        at(".k1", a + .1)
        js.append(f'tl.fromTo("{sid} mark", {{ backgroundSize: "0% 100%" }}, {{ backgroundSize: "100% 100%", duration: .3, ease: "power2.out" }}, {max(ss, hit - .04):.3f});')
        js.append(f'tl.fromTo("{sid} mark", {{ scale: 1 }}, {{ scale: 1.1, duration: .2, ease: "power2.out", yoyo: true, repeat: 1 }}, {max(ss, hit - .04):.3f});')
        at(".ex-rule", hi - .2, '{ scaleX: 0, duration: .35, ease: "power2.out" }')
        at(".k2", hi - .1, '{ y: 30, opacity: 0, duration: .4, ease: "power3.out" }')
    elif t == "mistake":
        wrong_t = cue(s, d.get("wrong", ""), fallback=a + 1.2)
        galat = cue(s, "wrong", after=wrong_t, fallback=None) or cue(s, "गलत", after=wrong_t, fallback=None)
        right_t = cue(s, d.get("right_cue") or d.get("right_word", ""), after=(galat or wrong_t) + .1, fallback=(galat or wrong_t) + 1.2)
        note_t = cue(s, re.sub(r"<[^>]+>", "", d.get("note", "")), after=right_t + .1, fallback=right_t + 1.2)
        at(".k0", a)
        at(".k1", wrong_t - .1)
        if galat:
            js.append(f'tl.fromTo("{sid} .mk.bad", {{ x: 0 }}, {{ x: 14, duration: .05, yoyo: true, repeat: 7, ease: "none" }}, {galat:.3f});')
            js.append(f'tl.to("{sid} .mk.bad s", {{ color: "#ff4d63", duration: .2 }}, {galat:.3f});')
        at(".k2", right_t - .12)
        js.append(f'tl.fromTo("{sid} .mk.good b", {{ scale: 1 }}, {{ scale: 1.15, duration: .22, yoyo: true, repeat: 1, ease: "power2.out" }}, {right_t + .1:.3f});')
        at(".k3", min(note_t, se - 1.0) - .1)
    elif t == "literal":
        lit = cue(s, d.get("literal_cue") or d.get("literal", ""), fallback=a + .6)
        real = (cue(s, d.get("real_cue") or "real", after=lit + .3) or cue(s, "actually", after=lit + .3)
                or cue(s, "असल", after=lit + .3) or cue(s, "means", after=lit + .3) or cue(s, "मतलब", after=lit + .3)
                or cue(s, d.get("real", ""), after=lit + .3) or lit + 2.0)
        at(".k0", a)
        at(".k1", lit - .1)
        js.append(f'tl.to("{sid} .lit.no", {{ opacity: .45, scale: .96, duration: .3 }}, {real - .15:.3f});')
        at(".k2", real - .1, '{ y: 50, opacity: 0, scale: .9, duration: .45, ease: "back.out(1.8)" }')
        at(".k3", cue(s, re.sub(r"<[^>]+>", "", d.get("note", "")), after=real + .3, fallback=real + 1.5) - .1)
    elif t == "usage":
        at(".k0", a)
        at(".k1", a + .1)
        prev = a + .3
        for k, f in enumerate(d.get("forms", [])):
            tk = cue(s, f, after=prev + .05, fallback=prev + .5)
            at(f".f{k}", tk - .08, '{ y: 20, opacity: 0, scale: .85, duration: .35, ease: "back.out(2)" }')
            prev = tk
        at(".k3", cue(s, re.sub(r"<[^>]+>", "", d.get("note", "")), after=prev + .2, fallback=prev + 1.0) - .1)
    elif t == "synonyms":
        at(".k0", a)
        prev = a
        for k, it in enumerate(d.get("items", [])):
            tk = cue(s, it, after=prev + .05, fallback=prev + .6)
            at(f".y{k}", tk - .08, '{ x: -80, opacity: 0, scale: .9, duration: .4, ease: "back.out(1.8)" }')
            prev = tk
        js.append(f'tl.to("{sid} .syn.star", {{ scale: 1.08, duration: .38, ease: "sine.inOut", yoyo: true, repeat: 3 }}, {prev + .4:.3f});')
    elif t == "outro":
        brand = cue_seq(s, channel, fallback=cue(s, "subscribe", fallback=a + 1.0))
        sub = cue(s, "subscribe", fallback=brand + .6)
        at(".k0", a)
        at(".k1", brand - .1, '{ scale: .6, opacity: 0, duration: .45, ease: "back.out(2)" }')
        at(".k2", sub - .15, '{ y: 50, opacity: 0, scale: .8, duration: .45, ease: "back.out(2)" }')
        js.append(f'tl.to("{sid} .sub-btn", {{ scale: 1.07, duration: .4, ease: "sine.inOut", yoyo: true, repeat: {max(3, int((se - sub) / .4))} }}, {sub + .4:.3f});')
        js.append(f'tl.to("{sid} .bell", {{ rotation: 18, duration: .1, ease: "sine.inOut", yoyo: true, repeat: 11 }}, {sub + .3:.3f});')
    else:
        at(".k0", a)
        at(".k1", a + .5)
    if i + 1 < 10 ** 6 and t != "outro":
        js.append(f'tl.to("{sid} .inner", {{ opacity: 0, y: -36, scale: .98, duration: .22, ease: "power2.in" }}, {max(ss + .6, se - .22):.3f});')
    return "\n    ".join(js)


def compose(script, segs, total, chunks, theme, music_name, out_dir):
    word = script["word"]
    channel = script.get("channel", "English Unlocked")
    logo = (channel.strip()[:1] or "V").upper()
    tpl = (SKILL / "assets" / "template.html").read_text(encoding="utf-8")
    for s in segs:
        s["seg"]["_ss"] = s["scene_start"]
        s["seg"]["_sd"] = s["scene_end"] - s["scene_start"]
    phrase = is_phrase(script)
    scenes = "\n".join(scene_html(i, s["seg"], word, channel, phrase) for i, s in enumerate(segs))
    tjs = "\n    ".join(scene_js(i, s, word, channel, phrase) for i, s in enumerate(segs))
    # HUD: after the word is revealed, the "WORD OF THE DAY" tag turns into the word itself
    intro = next((s for s in segs if s["seg"]["type"] == "intro"), None)
    reveal = cue(intro, word, after=intro["start"] + 1.0, fallback=intro["start"] + 1.5) if intro else 6.0
    tjs += (f'\n    tl.to("#wotd", {{ opacity: 0, y: -16, duration: .25 }}, {reveal + .3:.3f});'
            f'\n    tl.fromTo("#wordtag", {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: .3, ease: "back.out(2)" }}, {reveal + .45:.3f});')
    cap_html, cap_js = captions_html_js(chunks)
    vars_css = themes.theme_vars(theme)
    pat_css, pat_js = themes.pattern(theme)
    music_tag = ""
    if music_name:
        music_tag = (f'  <audio id="music" data-start="0" data-duration="{total:.3f}" data-track-index="5" '
                     f'data-volume="1" src="{music_name}"></audio>')
    html_out = (tpl.replace("__TITLE__", esc(word.upper() + " | " + channel))
                .replace("__THEME_VARS__", vars_css)
                .replace("__DURATION__", f"{total:.3f}")
                .replace("__SCENES__", scenes)
                .replace("__CHANNEL__", esc(channel))
                .replace("__LOGO__", esc(logo))
                .replace("__PATTERN_CSS__", pat_css)
                .replace("__PATTERN_JS__", "    " + pat_js if pat_js else "")
                .replace("__WOTD__", "PHRASE OF THE DAY" if phrase else "WORD OF THE DAY")
                .replace("__WORD__", esc(word.lower()))
                .replace("__CAPTIONS__", cap_html)
                .replace("__MUSIC_TAG__", music_tag)
                .replace("__TIMELINE__", "    " + tjs + "\n    " + cap_js))
    (out_dir / "index.html").write_text(html_out, encoding="utf-8")


# --------------------------------------------------------------------- main
def init_project(proj):
    """Minimal HyperFrames project (no network, works on a folder that already has files)."""
    proj.mkdir(parents=True, exist_ok=True)
    if not (proj / "hyperframes.json").exists():
        (proj / "hyperframes.json").write_text(json.dumps({
            "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
            "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"},
            "media": {"autoProxy": True}}, indent=2), encoding="utf-8")
    if not (proj / "meta.json").exists():
        (proj / "meta.json").write_text(json.dumps({"id": proj.name, "name": proj.name}, indent=2), encoding="utf-8")


def render(proj, quality="high", name=None):
    out = proj / (name or f"{proj.name}.mp4")
    run([NPX, "--yes", "hyperframes", "lint"], check=False, cwd=proj)
    run([NPX, "--yes", "hyperframes", "render", "--quality", quality, "--fps", 30, "--output", out.name], cwd=proj)
    print(f"\nDone -> {out}")


def cached_alignment(raw, tokens, work, a):
    """Every script token timed in the raw TTS voice by the MMS aligner (cached in _work/alignment.json).
    When the voice does not read the script, Shruti writes what it really says (_work/shruti_transcript.txt)."""
    def key_of(tag):
        return hashlib.sha256(raw.read_bytes() + "\n".join(tokens).encode() + tag).hexdigest()
    key = key_of(b"mms")
    cache = work / "alignment.json"
    if cache.exists():
        c = json.loads(cache.read_text(encoding="utf-8"))
        if c.get("engine") == "mms" and c.get("key") in (key, key_of(b"auto"), key_of(b"mms")):   # older caches too
            print("[align] cached (mms)")
            return c["words"], "mms"
    try:
        r = mmsalign.time_script(raw, tokens)
    except RuntimeError as e:
        sys.exit(f"[align] {e}")
    print(f"[align] MMS: {len(tokens)} words timed (confidence {r['conf']:.0%})")
    for t, sent, c in r["weak"]:
        print(f"!! {t:.1f}s (confidence {c:.0%}): the voice may not say \"{sent}\"", file=sys.stderr)
    if not r["ok"]:
        print(f"!! the voice does not read the script (confidence {r['conf']:.0%}). TTS may have read the style aloud or "
              f"skipped/added words: listen to {raw.name} and rerun with --force-tts.", file=sys.stderr)
        try:
            heard = mmsalign.transcribe(raw, "hi", log=lambda m: print(m, flush=True))
            (work / "shruti_transcript.txt").write_text(heard + "\n", encoding="utf-8")
            print(f"!! Shruti hears: {heard[:400]}{' ...' if len(heard) > 400 else ''}\n"
                  f"   (all of it: {work / 'shruti_transcript.txt'})", file=sys.stderr)
        except Exception as e:  # noqa: BLE001
            print(f"   (Shruti could not say what the voice reads: {e})", file=sys.stderr)
    words = [list(w) for w in r["words"]]
    cache.write_text(json.dumps(dict(key=key, engine="mms", words=words), ensure_ascii=False), encoding="utf-8")
    return words, "mms"


def build(a):
    need("ffmpeg")
    need("node")
    script_path = Path(a.script)
    script = json.loads(script_path.read_text(encoding="utf-8"))
    word = script["word"]
    proj = Path(a.out or slug(word)).resolve()   # relative to the folder the skill is run from
    init_project(proj)
    work = proj / "_work"  # scratch files live inside the project folder
    work.mkdir(parents=True, exist_ok=True)

    raw = raw_narration(script, a, work)
    tts_tokens, segs = script_tokens(script, word)
    timed, engine = cached_alignment(raw, tts_tokens, work, a)
    segs = map_said_to_shown(segs, timed)
    mode = a.pace or script.get("pace", "dynamic")
    total, n_runs = pace(raw, segs, script, mode, float(script.get("tempo", 1.0)), proj / "narration.wav")
    segs = timings(segs, total)
    shutil.copytree(SKILL / "assets" / "fonts", proj / "fonts", dirs_exist_ok=True)

    raw_len = mmsalign.load_wav(raw).shape[0] / mmsalign.SR
    print(f"\nNarration: raw TTS {raw_len:.1f}s -> paced '{mode}' {total:.1f}s video ({n_runs} phrases, aligner: {engine})")
    if total < 70 or total > 110:
        print("!! Length is outside the ~1:30 target - add/remove an example or trim text (see SKILL.md > Length).")

    chunks = build_caption_chunks(segs)
    music_file = resolve_music(a.music)
    music_name = make_music_bed(music_file, proj / "narration.wav", total, a.music_volume, proj) if music_file else None
    compose(script, segs, total, chunks, a.theme, music_name, proj)
    (work / "timeline.json").write_text(json.dumps(
        [dict(id=s["seg"]["id"], scene=[round(s["scene_start"], 2), round(s["scene_end"], 2)],
              words=[[w["tok"], w["s"], w["e"]] for w in s["shown"]]) for s in segs],
        ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Word timings: {work / 'timeline.json'}")
    (work / "build.json").write_text(json.dumps({"theme": a.theme, "script": str(script_path.resolve())}), encoding="utf-8")
    if not a.no_thumbs:
        thumbs.make(script, a.theme, proj)
    print(f"\nProject ready: {proj}\n  preview: cd {proj} && npx hyperframes preview")
    if a.render:
        render(proj, a.quality)


def list_themes():
    gal = SKILL / "assets" / "themes"
    print("Themes (reference pictures: assets/themes/<name>.jpg, all together: assets/themes/gallery.jpg):")
    for i, (k, t) in enumerate(THEMES.items(), 1):
        pic = gal / f"{k}.jpg"
        print(f"  {i:2d}. {k:<11} {t['desc']}{'' if pic.exists() else '   (no picture yet)'}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("music")
    sub.add_parser("themes")
    b = sub.add_parser("build")
    b.add_argument("script")
    b.add_argument("--out")
    b.add_argument("--music", help="file name in assets/music, a number from `music`, a path, or 'none'")
    b.add_argument("--music-volume", type=float, default=0.12)
    b.add_argument("--theme", choices=list(THEMES), default="neon")
    b.add_argument("--pace", choices=list(PACES), help="dynamic (default), calm, flat")
    b.add_argument("--voice")
    b.add_argument("--tts-model")
    b.add_argument("--api-pause", type=float, default=3.0)
    b.add_argument("--force-tts", action="store_true")
    b.add_argument("--split-tts", action="store_true", help="one TTS request per segment (default: 1 request)")
    b.add_argument("--render", action="store_true")
    b.add_argument("--no-thumbs", action="store_true", help="skip the 4 thumbnails")
    b.add_argument("--quality", default="high", choices=["draft", "standard", "high"])
    t = sub.add_parser("thumbs", help="(re)make the 4 thumbnails of a built project")
    t.add_argument("project")
    t.add_argument("--theme", choices=list(THEMES), help="default: the theme the project was built with")
    t.add_argument("--script", help="default: the script the project was built from")
    r = sub.add_parser("render")
    r.add_argument("project")
    r.add_argument("--quality", default="high", choices=["draft", "standard", "high"])
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if a.cmd == "music":
        list_music()
    elif a.cmd == "themes":
        list_themes()
    elif a.cmd == "thumbs":
        proj = Path(a.project).resolve()
        bj = proj / "_work" / "build.json"
        info = json.loads(bj.read_text(encoding="utf-8")) if bj.exists() else {}
        sp = Path(a.script or info.get("script") or proj / "script.json")
        if not sp.exists():
            sys.exit(f"script not found ({sp}): pass --script <script.json>")
        thumbs.make(json.loads(sp.read_text(encoding="utf-8")), a.theme or info.get("theme") or "neon", proj)
    elif a.cmd == "build":
        build(a)
    else:
        render(Path(a.project).resolve(), a.quality)


if __name__ == "__main__":
    main()
