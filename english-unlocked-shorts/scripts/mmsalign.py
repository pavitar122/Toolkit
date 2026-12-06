#!/usr/bin/env python3
"""Word timing of a voiceover (Hindi, English or Hinglish) - english-unlocked-shorts's own copy of the kits' word-timing pipeline.

The pipeline (the same in every kit; each kit keeps its own copy so it works on its own):
  1. the voice has a script  -> Meta's MMS forced aligner times every script word in the recording
  2. no script, or the voice does not read the script (aligner confidence < MIN_CONF)
                             -> Shruti speech-to-text writes what the voice really says, then MMS times that
                                transcript and pause_breaks() ends its sentences (Shruti writes no punctuation)
There is no Whisper and no guessed timing: when MMS cannot run, the caller stops with the install command.

    import mmsalign
    why = mmsalign.available()                       # None when MMS can run, else the reason + install command
    words = mmsalign.align_tokens(wav, tokens)       # [(token, start, end, score)], one per token, seconds
    r = mmsalign.time_script(wav, text)              # script words timed + confidence + weak sentences
    r = mmsalign.time_voice(wav, text_or_None, lang) # the whole pipeline (script, else Shruti)
    text = mmsalign.transcribe(wav, lang)            # Shruti alone: what the voice says (Devanagari + Latin)

MMS (torchaudio MMS_FA, free, local CPU): the script is aligned to the audio with CTC, so it never skips a sentence
and every word lands within ~20-40 ms. ~1 s of compute per second of audio on a 4-core CPU. One-time model download
(~1.2 GB) into ~/.cache/torch. `score` (0-1) is how sure the aligner is that the word was said there: read from this
script ~0.85-0.95, another text ~0.4 (measured).
Shruti (Udgam Labs, Apache-2.0, on the Cactus engine, `pip install cactus-compute`): Hindi / English / Hinglish,
Devanagari with English words in Latin, numbers as words, no punctuation. ~10 s for a Short on CPU; the 29.5 MB model
is downloaded into MODEL_DIR on first use.

Numbers ("1969" read as "उन्नीस सौ उनहत्तर" or "nineteen sixty-nine") are matched by a wildcard. An energy pass snaps
word edges onto real speech, so a caption never lights up during a silence.
"""
import os
import re
import subprocess
import sys
import tempfile
import wave

import numpy as np

KIT = "english-unlocked-shorts"
MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models", "shruti")
SHRUTI_REPO = "udgamlabs/Shruti"

SR = 16000
MIN_CONF = 0.5         # whole voiceover: below this the voice does not read the script
SENT_CONF = 0.6        # one sentence: below this it may be misread -> listen
PUNCT_END = ".!?।…"
PUNCT_MID = ",;:—–-"

# ---------------------------------------------------------------- romanisation (uroman-style, MMS alphabet a-z ')
_CONS = {
    "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "n", "च": "ch", "छ": "chh", "ज": "j", "झ": "jh", "ञ": "n",
    "ट": "t", "ठ": "th", "ड": "d", "ढ": "dh", "ण": "n", "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n",
    "प": "p", "फ": "ph", "ब": "b", "भ": "bh", "म": "m", "य": "y", "र": "r", "ल": "l", "व": "v", "श": "sh",
    "ष": "sh", "स": "s", "ह": "h", "ळ": "l", "क़": "q", "ख़": "kh", "ग़": "g", "ज़": "z", "ड़": "r", "ढ़": "rh",
    "फ़": "f", "य़": "y", "ऩ": "n", "ऱ": "r",
}
_NUKTA = {"क": "q", "ख": "kh", "ग": "g", "ज": "z", "ड": "r", "ढ": "rh", "फ": "f", "य": "y"}
_VOW = {"अ": "a", "आ": "a", "इ": "i", "ई": "i", "उ": "u", "ऊ": "u", "ऋ": "ri", "ए": "e", "ऐ": "ai", "ओ": "o",
        "औ": "au", "ऑ": "o", "ऍ": "e", "ॐ": "om"}
_MATRA = {"ा": "a", "ि": "i", "ी": "i", "ु": "u", "ू": "u", "ृ": "ri", "े": "e", "ै": "ai", "ो": "o", "ौ": "au",
          "ॉ": "o", "ॅ": "e"}
_DIGITS = "zero one two three four five six seven eight nine".split()


def spell(tok):
    """What the aligner looks for: romanised letters, or '*' (anything) for numbers / symbols-only tokens."""
    if re.search(r"[0-9०-९]", tok):
        return "*"
    return romanize(tok)


def romanize(tok):
    """Lower-case a-z/' spelling of one token, Devanagari transliterated, punctuation dropped."""
    out, i, s = [], 0, tok
    while i < len(s):
        c = s[i]
        nxt = s[i + 1] if i + 1 < len(s) else ""
        if c in _CONS:
            base = _CONS[c]
            if nxt == "़":
                base = _NUKTA.get(c, base)
                i += 1
                nxt = s[i + 1] if i + 1 < len(s) else ""
            if nxt in _MATRA:
                out.append(base + _MATRA[nxt]); i += 2; continue
            if nxt == "्":
                out.append(base); i += 2; continue
            # inherent vowel, dropped at the end of a word (schwa deletion: "गहरा" not "gaharaa")
            end = not nxt or not ("ऀ" <= nxt <= "ॣ")
            out.append(base if end else base + "a"); i += 1; continue
        if c in _VOW:
            out.append(_VOW[c])
        elif c in _MATRA:
            out.append(_MATRA[c])
        elif c in "ंँ":
            out.append("n")
        elif c == "ः":
            out.append("h")
        elif c.isdigit():
            out.append(_DIGITS[int(c)] if c in "0123456789" else "")
        elif "a" <= c.lower() <= "z" or c == "'":
            out.append(c.lower())
        i += 1
    return re.sub(r"[^a-z']", "", "".join(out)).strip("'")


# ---------------------------------------------------------------- audio helpers
def load_wav(path, sr=SR):
    """Mono float32 at `sr`: PCM WAV read directly, anything else (mp3, m4a, float wav ...) decoded by ffmpeg."""
    try:
        return _load_pcm_wav(path, sr)
    except Exception:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        return np.frombuffer(raw, dtype=np.float32).copy()


def _load_pcm_wav(path, sr):
    with wave.open(str(path), "rb") as w:
        n, ch, rate, width = w.getnframes(), w.getnchannels(), w.getframerate(), w.getsampwidth()
        raw = w.readframes(n)
    dt = {1: np.uint8, 2: np.int16, 4: np.int32}[width]
    a = np.frombuffer(raw, dtype=dt).astype(np.float32)
    if width == 1:
        a = (a - 128) / 128
    else:
        a /= float(2 ** (8 * width - 1))
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    if rate != sr:
        try:
            import torch
            import torchaudio.functional as AF
            a = AF.resample(torch.from_numpy(a), rate, sr).numpy()
        except Exception:
            idx = np.arange(0, len(a) * sr / rate) * rate / sr
            a = np.interp(idx, np.arange(len(a)), a).astype(np.float32)
    return a


def energy_db(a, sr=SR, hop=0.01):
    h = int(sr * hop)
    n = len(a) // h
    rms = np.sqrt(np.mean(a[: n * h].reshape(n, h) ** 2, axis=1) + 1e-10)
    db = 20 * np.log10(rms)
    return db, hop


def voiced_mask(db):
    thr = max(np.percentile(db, 95) - 32, -55)
    return db > thr


# ---------------------------------------------------------------- MMS forced alignment
_MMS = {}


def _mms():
    if "m" not in _MMS:
        import torch  # noqa: F401
        from torchaudio.pipelines import MMS_FA
        print("  loading MMS forced aligner (downloads ~1.2 GB only the very first time) ...", flush=True)
        _MMS["m"] = MMS_FA.get_model(with_star=False).eval()
        _MMS["dict"] = MMS_FA.get_dict(star="*")          # '*' = extra last column, added in _emission
    return _MMS["m"], _MMS["dict"]


def available():
    """None when MMS alignment can run here, else why not (with the install command)."""
    try:
        import torch  # noqa: F401
        import torchaudio.functional as F
        from torchaudio.pipelines import MMS_FA  # noqa: F401
        if not hasattr(F, "forced_align"):
            return "this torchaudio has no forced_align (needs torchaudio 2.1+): python -m pip install -U torch torchaudio"
    except Exception as e:  # noqa: BLE001
        return f"torch/torchaudio not installed ({e.__class__.__name__}): python -m pip install torch torchaudio"
    return None


def _emission(model, a, win=30.0, ctx=1.0):
    """Log-probs for the whole file, computed in 30 s windows with 1 s of context each side."""
    import torch
    frames = []
    step = int(win * SR)
    pad = int(ctx * SR)
    with torch.inference_mode():
        for s in range(0, len(a), step):
            lo, hi = max(0, s - pad), min(len(a), s + step + pad)
            x = torch.from_numpy(a[lo:hi]).unsqueeze(0)
            em, _ = model(x)
            em = torch.log_softmax(em[0], dim=-1)
            # wildcard '*' (numbers): "any letter is being said" = 1 - P(blank); keeps real scores in 0-1
            star = torch.log1p(-em[:, :1].exp().clamp(max=0.9999))
            em = torch.cat([em, star], dim=1)
            r = em.shape[0] / (hi - lo)                     # frames per sample (~1/320)
            f0 = int(round((s - lo) * r))
            f1 = int(round((min(len(a), s + step) - lo) * r))
            frames.append(em[f0:f1])
    return torch.cat(frames), len(a) / SR


def _mms_align(a, roms):
    import torch
    import torchaudio.functional as F
    model, dic = _mms()
    em, dur = _emission(model, a)
    keep = [i for i, r in enumerate(roms) if r]
    targets = [dic[c] for i in keep for c in roms[i] if c in dic]
    lens = [len([c for c in roms[i] if c in dic]) for i in keep]
    if not targets or len(targets) > em.shape[0]:
        raise RuntimeError("the script is longer than the audio")
    ali, scores = F.forced_align(em.unsqueeze(0), torch.tensor([targets], dtype=torch.int32), blank=0)
    spans = F.merge_tokens(ali[0], scores[0].exp())
    sec = dur / em.shape[0]
    res, k = [None] * len(roms), 0
    for i, n in zip(keep, lens):
        sp = spans[k:k + n]
        k += n
        if sp:
            res[i] = (sp[0].start * sec, sp[-1].end * sec, float(np.mean([s.score for s in sp])))
    # a number ('*') only catches a sliver of CTC frames: give it the whole gap between its neighbours,
    # and the neighbours' confidence (the wildcard says nothing about whether the voice read the script)
    for i, r in enumerate(roms):
        if r == "*" and res[i] is not None:
            prev = next((res[j] for j in range(i - 1, -1, -1) if res[j] is not None and roms[j] != "*"), None)
            nxt = next((res[j] for j in range(i + 1, len(res)) if res[j] is not None and roms[j] != "*"), None)
            s0 = prev[1] if prev else res[i][0]
            s1 = nxt[0] if nxt else res[i][1]
            near = [x[2] for x in (prev, nxt) if x]
            res[i] = (s0, max(s1, s0 + 0.1), float(np.mean(near)) if near else res[i][2])
    return res


# ---------------------------------------------------------------- fill, snap
def _fill(res, roms, dur, voiced, hop):
    """Tokens with no letters to align (punctuation-only) get time between their aligned neighbours, by length."""
    n = len(res)
    out = list(res)
    i = 0
    while i < n:
        if out[i] is not None:
            i += 1
            continue
        j = i
        while j < n and out[j] is None:
            j += 1
        t0 = out[i - 1][1] if i > 0 else _first_voice(voiced, hop)
        t1 = out[j][0] if j < n else _last_voice(voiced, hop, dur)
        if t1 <= t0:
            t1 = t0 + 0.12 * (j - i)
        w = [max(1, len(roms[k])) for k in range(i, j)]
        tot, t = float(sum(w)), t0
        for k, wk in zip(range(i, j), w):
            d = (t1 - t0) * wk / tot
            out[k] = (t, t + d, 0.0)
            t += d
        i = j
    return out


def _first_voice(voiced, hop):
    idx = np.flatnonzero(voiced)
    return float(idx[0] * hop) if len(idx) else 0.0


def _last_voice(voiced, hop, dur):
    idx = np.flatnonzero(voiced)
    return float((idx[-1] + 1) * hop) if len(idx) else dur


def _snap(out, voiced, hop):
    """Move edges that fall in silence onto the nearest speech, inside the gap to the neighbour word."""
    n = len(voiced)

    def fr(t):
        return min(n - 1, max(0, int(t / hop)))

    res = []
    for k, (s, e, sc) in enumerate(out):
        prev_e = res[-1][1] if res else 0.0
        nxt_s = out[k + 1][0] if k + 1 < len(out) else e + 0.5
        # start: if silent, walk forward to voice (not past the word's own end)
        f = fr(s)
        while f < fr(e) and not voiced[f]:
            f += 1
        s2 = f * hop if f < fr(e) else s
        # end: if silent, walk back to voice; if voiced, extend into the trailing voiced frames (max 120 ms)
        g = fr(e)
        if not voiced[g]:
            while g > fr(s2) and not voiced[g]:
                g -= 1
            e2 = (g + 1) * hop
        else:
            lim = min(fr(nxt_s), g + 12)
            while g < lim and voiced[g]:
                g += 1
            e2 = g * hop
        s2 = max(s2, prev_e)
        e2 = max(e2, s2 + 0.06)
        res.append((s2, e2, sc))
    return res


def align_tokens(wav_path, tokens):
    """[(token, start, end, score)] for every token, in seconds relative to `wav_path` (MMS forced alignment).
    Raises RuntimeError when MMS cannot run here (message = the install command) or the audio is too short."""
    why = available()
    if why:
        raise RuntimeError(f"MMS aligner not available: {why}")
    a = load_wav(wav_path)
    dur = len(a) / SR
    db, hop = energy_db(a)
    voiced = voiced_mask(db)
    roms = [spell(t) for t in tokens]
    res = _mms_align(a, roms)
    out = _snap(_fill(res, roms, dur, voiced, hop), voiced, hop)
    return [(t, round(s, 3), round(e, 3), round(sc, 3)) for t, (s, e, sc) in zip(tokens, out)]


# ---------------------------------------------------------------- the pipeline
def script_tokens(text):
    """The words of a script, house style: sentences end with '.' (। and ॥ become '.')."""
    return [w.replace("॥", ".").replace("।", ".") for w in text.split()]


def confidence(words):
    """Mean aligner score of [(token, start, end, score)]."""
    return sum(w[3] for w in words) / max(1, len(words))


def weak_sentences(words, limit=SENT_CONF):
    """[(start, sentence, confidence)] for every sentence the voice may not say as written."""
    out, sent = [], []
    for k, (w, s, e, c) in enumerate(words):
        sent.append((w, s, c))
        if w[-1:] in PUNCT_END or k == len(words) - 1:
            m = sum(x[2] for x in sent) / len(sent)
            if m < limit:
                out.append((sent[0][1], " ".join(x[0] for x in sent), m))
            sent = []
    return out


def time_script(wav_path, text_or_tokens, min_conf=MIN_CONF):
    """The script's words timed to the voice: {"words": [(w, s, e, score)], "conf", "ok", "weak"}.
    ok = False when the voice does not read this script (confidence < min_conf)."""
    toks = script_tokens(text_or_tokens) if isinstance(text_or_tokens, str) else list(text_or_tokens)
    words = align_tokens(wav_path, toks)
    conf = confidence(words)
    return {"words": words, "conf": conf, "ok": conf >= min_conf, "weak": weak_sentences(words)}


def pause_breaks(words, gap=0.3):
    """A transcript has no punctuation: end a sentence ('.') on every word followed by a pause of >= gap s
    (sentence ends measured 0.37-0.43 s in Gemini TTS Hindi; inside a sentence mostly < 0.2 s)."""
    out = [list(w) for w in words]
    for k, w in enumerate(out):
        if k + 1 == len(out) or out[k + 1][1] - w[2] >= gap:
            w[0] = w[0].rstrip(".।!?,") + "."
    return [tuple(w) for w in out]


def time_voice(wav_path, text=None, lang="hi", min_conf=MIN_CONF, log=print):
    """The whole pipeline: the script timed by MMS; no script or the voice does not read it -> Shruti transcript
    timed by MMS. {"words": [(w, s, e, score)], "source": "script"|"shruti", "conf", "weak", "transcript",
    "script_conf"}. Raises RuntimeError when MMS (or, needed, Shruti) cannot run."""
    script_conf = None
    if text and text.strip():
        log("  aligning the script to the voice (MMS forced alignment) ...")
        r = time_script(wav_path, text, min_conf)
        if r["ok"]:
            log(f"  every script word timed to the voice by MMS (confidence {r['conf']:.0%})")
            return {**r, "source": "script", "transcript": None, "script_conf": r["conf"]}
        script_conf = r["conf"]
        log(f"  the voice does not read this script (aligner confidence {r['conf']:.0%}): "
            "transcribing it with Shruti instead")
    heard = transcribe(wav_path, lang, log=log)
    if not heard:
        raise RuntimeError("Shruti heard no words in this voiceover: check the audio")
    log("  timing the Shruti transcript (MMS forced alignment) ...")
    words = pause_breaks(align_tokens(wav_path, script_tokens(heard)))
    conf = confidence(words)
    return {"words": words, "source": "shruti", "conf": conf, "ok": True, "weak": weak_sentences(words),
            "transcript": heard, "script_conf": script_conf}


# ---------------------------------------------------------------- Shruti speech-to-text
_SHRUTI = {}


def shruti_available():
    """None when Shruti can run here, else why not (with the install command)."""
    try:
        import cactus  # noqa: F401
    except ImportError as e:
        return f"the Shruti transcriber needs the Cactus engine ({e}): python -m pip install cactus-compute"
    return None


def transcribe(wav_path, lang="hi", log=print):
    """What the voice says, by Shruti (local CPU). Hindi in Devanagari with English words in Latin, numbers as words,
    no punctuation. Raises RuntimeError when the Cactus engine is missing."""
    os.environ.setdefault("CACTUS_TELEMETRY", "0")                    # no usage counts sent
    os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")     # Windows without developer mode
    why = shruti_available()
    if why:
        raise RuntimeError(why)
    from cactus import Whistle
    model_file = os.path.join(MODEL_DIR, "shruti.cact")
    if not os.path.exists(model_file):
        from huggingface_hub import hf_hub_download
        log(f"  downloading Shruti (29.5 MB) into {MODEL_DIR} ...")
        for f in ("shruti.cact", "config.json", "LICENSE", "NOTICE"):
            hf_hub_download(SHRUTI_REPO, f, local_dir=MODEL_DIR)
    if "m" not in _SHRUTI:
        _SHRUTI["m"] = Whistle(model_file)
    fd, tmp = tempfile.mkstemp(suffix="_shruti16k.wav")
    os.close(fd)
    try:
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(wav_path), "-ar", "16000", "-ac", "1",
                        "-c:a", "pcm_s16le", tmp], check=True)
        log("  transcribing with Shruti ...")
        r = _SHRUTI["m"].transcribe(tmp, language=None if lang in (None, "", "hi", "auto") else lang)
    finally:
        os.remove(tmp)
    return re.sub(r"\s+", " ", (r or {}).get("text") or "").strip()


if __name__ == "__main__":
    # python mmsalign.py <voice> [script.txt] [lang]   -> JSON word timings (script, else Shruti transcript)
    import json
    sys.stdout.reconfigure(encoding="utf-8")
    wav = sys.argv[1]
    txt = open(sys.argv[2], encoding="utf-8").read() if len(sys.argv) > 2 and sys.argv[2] != "-" else None
    r = time_voice(wav, txt, sys.argv[3] if len(sys.argv) > 3 else "hi", log=lambda m: print(m, file=sys.stderr))
    print(json.dumps({"source": r["source"], "conf": round(r["conf"], 3), "words": r["words"]},
                     ensure_ascii=False, indent=0))
