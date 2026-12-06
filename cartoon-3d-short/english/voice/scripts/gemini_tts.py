#!/usr/bin/env python3
"""Generate narration WAVs (one per script segment) with Gemini TTS.

Uses a Google AI Studio API key (env GEMINI_API_KEY or GOOGLE_API_KEY, or a .env file).
Pure standard library, no pip installs needed.

    python gemini_tts.py --script word.json --out work/tts [--voice Kore] [--model ...]

Output: <out>/<segment id>.wav  (24 kHz, mono, 16-bit PCM)
Results are cached by a hash of (text + voice + style + model), so re-runs only
regenerate segments whose text changed.
"""
import argparse
import base64
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path

API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
DEFAULT_MODEL = "gemini-3.8-flash-tts"
FALLBACK_MODEL = "gemini-3.1-flash-tts-preview"
DEFAULT_VOICE = "Bodi"
DEFAULT_LANGUAGE = "en-IN"  # Indian English locale: keeps the English parts in an Indian accent
DEFAULT_STYLE = (
    "ACCENT (most important, for the WHOLE transcript): you are an Indian teacher from Delhi with a strong, natural "
    "Indian accent. Every English word - the word of the day, the example sentences, the hook, the subscribe line - "
    "must be spoken in Indian English exactly the way an Indian speaks it, with the same voice and accent as the "
    "Hindi parts: Indian vowels, retroflex t and d, tapped r, syllable-timed Indian rhythm and intonation. "
    "Never switch to an American or British accent when a sentence is in English, not even for a single word. "
    "You are a popular Indian YouTube Shorts English teacher talking to a friend in Hinglish (Hindi mixed with "
    "English); speak the Hindi like a native Hindi speaker. Keep the energy "
    "high and the pace dynamic, never flat: say the opening hook with punch and excitement; rattle through the "
    "Hindi explanations quickly and conversationally; slow down and articulate "
    "every quoted English example sentence and the word of the day clearly (still in the Indian accent) so a "
    "learner can repeat it; take a "
    "short dramatic pause just before revealing the word, the correct answer and the impressive upgrade word; "
    "sound genuinely surprised at the common mistake; finish the subscribe line fast and upbeat. "
    "Read only the transcript below, exactly as written"
)


def load_env():
    """Tiny .env loader (cwd, cartoon-3d-short skill dir, english/voice, home)."""
    here = Path(__file__).resolve().parent.parent
    for p in (Path.cwd() / ".env", here.parent.parent / ".env", here / ".env", Path.home() / ".env"):
        if p.exists():
            for line in p.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    if not os.environ.get("GEMINI_API_KEY") and not os.environ.get("GOOGLE_API_KEY"):
        for kp in (Path.cwd() / "gemini_key.txt", here / "gemini_key.txt"):
            if kp.exists():
                key = kp.read_text(encoding="utf-8").strip()
                if key:
                    os.environ.setdefault("GEMINI_API_KEY", key)
                    break


def api_key():
    load_env()
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        sys.exit(
            "No API key found. Create one at https://aistudio.google.com/apikey and set it:\n"
            "  export GEMINI_API_KEY=your_key     (or put GEMINI_API_KEY=... in a .env file)"
        )
    return key


def synth(text, voice, model, key, style=None, retries=6, language=DEFAULT_LANGUAGE):
    """Return raw PCM bytes (24 kHz, mono, 16-bit) for `text`."""
    prompt = f"{style}:\n{text}" if style else text
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}},
        },
    }
    if language:
        body["generationConfig"]["speechConfig"]["languageCode"] = language
    data = json.dumps(body).encode("utf-8")
    delay = 8
    last_err = None
    for attempt in range(1, retries + 1):
        req = urllib.request.Request(
            API.format(model=model),
            data=data,
            headers={"Content-Type": "application/json", "x-goog-api-key": key},
        )
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                payload = json.loads(r.read().decode("utf-8"))
            parts = payload["candidates"][0]["content"]["parts"]
            for part in parts:
                inline = part.get("inlineData") or part.get("inline_data")
                if inline and inline.get("data"):
                    return base64.b64decode(inline["data"])
            last_err = "response had no audio part (model returned text) - retrying"
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "ignore")[:300]
            last_err = f"HTTP {e.code}: {msg}"
            if e.code == 400 and language and "language" in msg.lower():
                print(f"   languageCode {language!r} not accepted - retrying without it", file=sys.stderr)
                return synth(text, voice, model, key, style, retries, language=None)
            if e.code in (400, 401, 403, 404):  # not retryable
                raise RuntimeError(last_err)
        except (urllib.error.URLError, TimeoutError, KeyError, IndexError) as e:
            last_err = repr(e)
        print(f"   attempt {attempt}/{retries} failed: {last_err}", file=sys.stderr)
        time.sleep(delay)
        delay = min(delay * 2, 60)
    raise RuntimeError(f"TTS failed after {retries} attempts: {last_err}")


def write_wav(path, pcm, rate=24000):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)


def generate(script, out_dir, voice=None, model=None, style=None, pause=3.0, force=False, single_request=True):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    key = api_key()
    voice = voice or script.get("voice") or DEFAULT_VOICE
    model = model or script.get("tts_model") or DEFAULT_MODEL
    style = style if style is not None else script.get("style", DEFAULT_STYLE)
    language = script.get("language_code", DEFAULT_LANGUAGE)

    if single_request:
        wav = out_dir / "narration_raw.wav"
        meta = out_dir / "narration_raw.hash"
        texts = []
        for seg in script["segments"]:
            t = (seg.get("tts_text") or seg["text"]).strip()
            texts.append(t)
        full_text = "\n\n".join(texts)
        h = hashlib.sha256(f"{model}|{voice}|{language}|{style}|{full_text}".encode()).hexdigest()
        if not force and wav.exists() and meta.exists() and meta.read_text() == h:
            print(f"[tts] full narration: cached ({wav.name})")
            return {"full": wav}

        print(f"[tts] generating full narration in 1 request ({len(full_text)} chars, voice={voice}, model={model})")
        try:
            pcm = synth(full_text, voice, model, key, style, language=language)
        except RuntimeError as e:
            if model != FALLBACK_MODEL and ("404" in str(e) or "voice" in str(e).lower()):
                print(f"   model {model} failed ({e}), falling back to {FALLBACK_MODEL}")
                model = FALLBACK_MODEL
                pcm = synth(full_text, voice, model, key, style, language=language)
            else:
                raise
        write_wav(wav, pcm)
        meta.write_text(h)
        return {"full": wav}

    paths = {}
    for seg in script["segments"]:
        text = seg.get("tts_text") or seg["text"]
        wav = out_dir / f"{seg['id']}.wav"
        meta = out_dir / f"{seg['id']}.hash"
        h = hashlib.sha256(f"{model}|{voice}|{language}|{style}|{text}".encode()).hexdigest()
        if not force and wav.exists() and meta.exists() and meta.read_text() == h:
            print(f"[tts] {seg['id']}: cached")
            paths[seg["id"]] = wav
            continue
        print(f"[tts] {seg['id']}: generating ({len(text)} chars, voice={voice}, model={model})")
        try:
            pcm = synth(text, voice, model, key, style, language=language)
        except RuntimeError as e:
            if model != FALLBACK_MODEL and ("404" in str(e) or "voice" in str(e).lower()):
                print(f"   model {model} failed ({e}), falling back to {FALLBACK_MODEL}")
                model = FALLBACK_MODEL
                pcm = synth(text, voice, model, key, style, language=language)
            else:
                raise
        write_wav(wav, pcm)
        meta.write_text(h)
        paths[seg["id"]] = wav
        time.sleep(pause)  # stay under free-tier rate limits
    return paths


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--voice")
    ap.add_argument("--model")
    ap.add_argument("--style")
    ap.add_argument("--pause", type=float, default=3.0, help="seconds between API calls")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    script = json.loads(Path(a.script).read_text(encoding="utf-8"))
    generate(script, a.out, a.voice, a.model, a.style, a.pause, a.force)


if __name__ == "__main__":
    main()
