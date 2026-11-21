#!/usr/bin/env python3
"""Word timings for a KNOWN script spoken in a recording (Hindi, English or Hinglish) - shared by shortkit and dockit.

    import mmsalign
    why = mmsalign.available()          # None when it can run, else the reason (kits then fall back to Whisper)
    words, engine = mmsalign.align_tokens(wav, tokens)   # [(token, start, end, score)], one per token, seconds

Meta's MMS forced aligner (torchaudio MMS_FA, free, local CPU): the script is aligned to the audio with CTC, so it
never skips a sentence and every word lands within ~20-40 ms. ~1 s of compute per second of audio on a 4-core CPU.
One-time model download (~1.2 GB) into ~/.cache/torch. `score` (0-1) is how sure the aligner is that the word was
said there: a run of low scores means the voice does not say what the script says.

Numbers ("1969" read as "उन्नीस सौ उनहत्तर" or "nineteen sixty-nine") are matched by a wildcard. An energy pass snaps
word edges onto real speech, so a caption never lights up during a silence.
Same algorithm as english-unlocked-shorts/scripts/align.py (that kit keeps its own copy because it is installed alone).
"""
import re
import sys
import wave

import numpy as np

SR = 16000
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
    if re.search(r"[0-9\u0966-\u096f]", tok):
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
        import subprocess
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


# ---------------------------------------------------------------- engine 1: MMS forced alignment
_MMS = {}


def _mms():
    if "m" not in _MMS:
        import torch  # noqa: F401
        from torchaudio.pipelines import MMS_FA
        print("  loading MMS forced aligner (downloads ~1.2 GB only the very first time) ...", flush=True)
        _MMS["m"] = MMS_FA.get_model(with_star=False).eval()
        _MMS["dict"] = MMS_FA.get_dict(star="*")          # '*' = extra last column, added in _emission
        _MMS["fa"] = MMS_FA
    return _MMS["m"], _MMS["dict"]


def available():
    """None when MMS alignment can run here, else why not (missing package)."""
    try:
        import torch  # noqa: F401
        import torchaudio.functional as F
        from torchaudio.pipelines import MMS_FA  # noqa: F401
        if not hasattr(F, "forced_align"):
            return "this torchaudio has no forced_align (needs torchaudio 2.1+)"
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


def mms_align(a, roms):
    import torch
    import torchaudio.functional as F
    model, dic = _mms()
    em, dur = _emission(model, a)
    keep = [i for i, r in enumerate(roms) if r]
    targets = [dic[c] for i in keep for c in roms[i] if c in dic]
    lens = [len([c for c in roms[i] if c in dic]) for i in keep]
    if not targets or len(targets) > em.shape[0]:
        raise RuntimeError("script longer than audio frames")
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


# ---------------------------------------------------------------- engine 2: whisper + romanised char match
def whisper_align(path, roms, model_name="small", language="hi"):
    import difflib
    from faster_whisper import WhisperModel
    print(f"[align] faster-whisper {model_name} (slow on CPU)...")
    wm = WhisperModel(model_name, device="cpu", compute_type="int8")
    segs, _ = wm.transcribe(str(path), language=language, word_timestamps=True, beam_size=5,
                            condition_on_previous_text=False, vad_filter=False)
    ww = [(romanize(w.word), w.start, w.end) for s in segs for w in s.words]
    ww = [w for w in ww if w[0]]
    if not ww:
        return [None] * len(roms)
    # character streams with owner indices
    wa, wt = [], []
    for txt, s, e in ww:
        for j, c in enumerate(txt):
            wa.append(c)
            wt.append(s + (e - s) * j / max(1, len(txt)))
    sa, so = [], []
    for i, r in enumerate(roms):
        for c in r:
            sa.append(c); so.append(i)
    sm = difflib.SequenceMatcher(None, sa, wa, autojunk=False)
    first, last = {}, {}
    for blk in sm.get_matching_blocks():
        for d in range(blk.size):
            i, t = so[blk.a + d], wt[blk.b + d]
            first.setdefault(i, t)
            last[i] = t
    res = [None] * len(roms)
    for i in first:
        res[i] = (first[i], last[i] + 0.06, 0.5)
    return res


# ---------------------------------------------------------------- fill, snap, sanity
def _fill(res, roms, dur, voiced, hop):
    """Give un-aligned tokens time between their aligned neighbours (by length), keep it monotonic."""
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


def align_tokens(wav_path, tokens, engine="auto", whisper_model="small", language="hi", verbose=True):
    """[(token, start, end, score)] for every token, in seconds relative to `wav_path`."""
    a = load_wav(wav_path)
    dur = len(a) / SR
    db, hop = energy_db(a)
    voiced = voiced_mask(db)
    roms = [spell(t) for t in tokens]
    res, used = None, None
    order = ["mms", "whisper", "linear"] if engine == "auto" else [engine]
    if engine == "mms":                       # kits that have their own fallback: fail loudly instead of guessing
        res = mms_align(a, roms)
        order, used = [], "mms"
    for eng in order:
        try:
            if eng == "mms":
                res = mms_align(a, roms)
            elif eng == "whisper":
                res = whisper_align(wav_path, roms, whisper_model, language)
            else:
                res = [None] * len(tokens)
            used = eng
            break
        except Exception as e:  # noqa: BLE001
            print(f"[align] {eng} unavailable: {e}", file=sys.stderr)
    hit = sum(r is not None for r in res)
    if verbose:
        print(f"  [align] engine={used}: {hit}/{len(tokens)} words placed directly")
    if used == "mms":
        sc = [r[2] for r in res if r is not None]
        speech = float(voiced.sum()) * hop
        span = sum(r[1] - r[0] for r in res if r is not None)
        if verbose and ((sc and np.mean(sc) < 0.35) or speech > 1.35 * span + 3):
            print(f"!! the voice does not match the script well (confidence {np.mean(sc):.2f}, {speech:.0f}s of "
                  f"speech for {span:.0f}s of script). TTS may have read the style aloud or skipped/added words: "
                  f"listen to the recording.", file=sys.stderr)
    if used == "linear":
        print("!! word times are estimated (no aligner available)", file=sys.stderr)
    out = _snap(_fill(res, roms, dur, voiced, hop), voiced, hop)
    return [(t, round(s, 3), round(e, 3), round(sc, 3)) for t, (s, e, sc) in zip(tokens, out)], used


if __name__ == "__main__":
    import json
    wav, txt = sys.argv[1], open(sys.argv[2], encoding="utf-8").read()
    toks = [t for t in txt.split() if any(c.isalnum() for c in t)]
    words, eng = align_tokens(wav, toks)
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(words, ensure_ascii=False, indent=0))
