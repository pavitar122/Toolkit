"""Word timing of a voiceover for dockit: always local, faster-whisper on the CPU (no internet, no API key, no quota).

words(audio, lang) -> ("whisper", [(word, start, end)]); dies with the install command when faster-whisper is missing.
whisper_words(audio, lang, size, quick) -> [(word, start, end)] or None when faster-whisper is not installed.
"""
import sys

_WHISPER = {}


def whisper_words(audio, lang, size="small", quick=False):
    """[(word, start, end)] from faster-whisper; None when not installed. quick=True (a few seconds of audio): one
    greedy pass, no retries at higher temperature (they can take minutes on this CPU), no carried-over context."""
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return None
    name = f"{size}.en" if lang == "en" else size
    if name not in _WHISPER:
        print(f"  loading Whisper {name} (word timing) ...", flush=True)
        _WHISPER[name] = WhisperModel(name, device="cpu", compute_type="int8")
    extra = {"temperature": 0.0, "condition_on_previous_text": False} if quick else {}
    segs, _ = _WHISPER[name].transcribe(audio, language=lang, word_timestamps=True, beam_size=1, vad_filter=True,
                                        **extra)
    return [(w.word.strip(), round(w.start, 3), round(w.end, 3)) for s in segs for w in (s.words or [])]


def words(audio, lang):
    w = whisper_words(audio, lang)
    if w is None:
        sys.exit("dockit: word timing runs locally with faster-whisper, which is not installed: "
                 "python -m pip install faster-whisper")
    return "whisper", w


def ready(lang, size="small"):
    """None when local Whisper can run for `lang` (the model is loaded now, downloading it on first use);
    otherwise what is wrong. Checked before any TTS request, since shared requests are cut apart with it."""
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return "faster-whisper is not installed: python -m pip install faster-whisper"
    name = f"{size}.en" if lang == "en" else size
    try:
        if name not in _WHISPER:
            print(f"  loading Whisper {name} ...", flush=True)
            _WHISPER[name] = WhisperModel(name, device="cpu", compute_type="int8")
    except Exception as e:
        return f"Whisper {name} cannot be loaded ({e}): check the internet for its first download, or disk space"
    return None
