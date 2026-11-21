# English Unlocked Shorts

Builds a 60–90 s vertical YouTube Short (1080×1920 MP4) that teaches **one English word or phrase** in Hinglish
(Hindi + English, Indian accent) for the *English Unlocked* channel. It is an agent skill
([SKILL.md](SKILL.md) has the full agent workflow) built on plain Python scripts.

```
word -> script.json -> Gemini TTS -> MMS forced alignment (every word timed) -> pacing pass
     -> captions + scene cues -> ducked music bed -> HyperFrames index.html -> MP4 + 4 thumbnails
```

## Setup

1. Node.js 22+, FFmpeg and Python 3.9+ on `PATH` (`npx hyperframes doctor` checks Node, FFmpeg, Chrome).
2. `pip install numpy torch torchaudio` (optional fallback: `faster-whisper`).
3. Copy `.env.example` to `.env` and paste a Google AI Studio key (https://aistudio.google.com/apikey) as
   `GEMINI_API_KEY`, or set the environment variable.
4. Put the music back into `assets/music/<mood>/` (not in git; track list in `assets/music/library.json`,
   details in [assets/music/README.md](assets/music/README.md)).
5. Run `install.bat` to copy the skill into `~/.claude/skills` and `~/.gemini/config/skills`.

The first build downloads the MMS alignment model once (~1.2 GB into `~/.cache/torch`).

## Usage

```powershell
python scripts\build_short.py music
```

```powershell
python scripts\build_short.py themes
```

```powershell
python scripts\build_short.py build profound\script.json --out profound --theme neon --music 1 --render
```

| Flag | Default | Meaning |
|---|---|---|
| `--theme` | `neon` | one of 13 looks: neon, sunrise, midnight, chalkboard, notebook, bollywood, ocean, forest, synthwave, mono, candy, royal, cyber (pictures in `assets/themes/`) |
| `--music` | ask | track number, name, `mood/file.mp3`, or `none` |
| `--pace` | `dynamic` | `dynamic`, `calm` or `flat` |
| `--voice` | `Bodi` | Gemini TTS voice (`Kore`, `Puck`, `Charon`, ...) |
| `--align` | `auto` | `mms`, `whisper` or `linear` |
| `--force-tts` | off | make a new voice take |
| `--render` | off | render the MP4 right after building |
| `--no-thumbs` | off | skip the 4 thumbnails |
| `--quality` | `high` | `draft`, `standard`, `high` |

Other subcommands: `thumbs <project>` (re-make thumbnails), `render <project>`.
TTS and alignment are cached in `<project>/_work/`, so changing theme, pace or music rebuilds in seconds.

## Script format

`script.json` follows a fixed episode structure (hook, intro, meaning, 3 examples, common mistake, synonyms, outro;
phrases add a literal-vs-real card and a how-to-use card). Schema and rules:
[references/script-format.md](references/script-format.md). Examples: `assets/examples/profound.json`
(word) and `assets/examples/burst-into-tears.json` (phrase).

## Layout

```
SKILL.md                 agent workflow
scripts/build_short.py   pipeline CLI (build, thumbs, render, music, themes)
scripts/gemini_tts.py    Gemini TTS
scripts/align.py         MMS forced aligner (own copy of ../mmsalign.py so the skill installs alone)
scripts/themes.py        the 13 looks
scripts/thumbs.py        thumbnails
scripts/make_theme_gallery.py   rebuild assets/themes/*.jpg from the cached sample
assets/template.html     HyperFrames scene template
assets/fonts/            Baloo 2 (OFL)
assets/examples/         example scripts + sample-cache (cached voice + alignment for the gallery)
```
