# English Unlocked Shorts

Builds a 60–90 s vertical YouTube Short (1080×1920 MP4) that teaches **one English word or phrase** in Hinglish
(Hindi + English, Indian accent) for the *English Unlocked* channel. It is an agent skill
([SKILL.md](SKILL.md) has the full agent workflow) built on plain Python scripts.

```
word -> script.json -> Gemini TTS -> MMS forced alignment (every word timed) -> pacing pass
     -> captions + scene cues -> ducked music bed -> Remotion composition -> MP4 + 4 thumbnails
```

## Setup

1. Node.js 18+ (npm), FFmpeg and Python 3.9+ (`pip install pillow`) on `PATH`. Remotion 4.0.530, React 18 and GSAP
   are used from the global npm folder; the first build installs any that are missing, plus Chrome Headless Shell.
2. `pip install numpy torch torchaudio` (MMS word timing); `pip install cactus-compute huggingface_hub` for Shruti,
   which writes what the voice really says when a TTS take does not read the script.
3. Copy `.env.example` to `.env` and paste a Google AI Studio key (https://aistudio.google.com/apikey) as
   `GEMINI_API_KEY`, or set the environment variable.
4. Run `install.bat`: it downloads the 5 music tracks that are missing from `assets/music/curious/`
   (`scripts\fetch_music.py`; the audio is not in git, only `assets/music/library.json` — details in
   [assets/music/README.md](assets/music/README.md)), then copies the skill into `~/.claude/skills` and
   `~/.gemini/config/skills`. Re-run it after editing the kit.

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
| `--theme` | `neon` | `auto` (least used nearby) or one of 13 looks: neon, sunrise, midnight, chalkboard, notebook, bollywood, ocean, forest, synthwave, mono, candy, royal, cyber (pictures in `assets/themes/`) |
| `--music` | ask | track number, name, `mood/file.mp3`, `auto` (least used nearby), or `none` |
| `--pace` | `dynamic` | `dynamic`, `calm` or `flat` |
| `--voice` | `Bodi` | Gemini TTS voice (`Kore`, `Puck`, `Charon`, ...) |
| `--force-tts` | off | make a new voice take |
| `--render` | off | render the MP4 right after building |
| `--no-thumbs` | off | skip the 4 thumbnails |
| `--quality` | `high` | `draft`, `standard`, `high` |

Batch mode: make one empty folder per word or phrase (named for it), then
`python scripts\build_short.py scan <folder>` lists them; the agent writes each `script.json` and builds it inside
its folder with `--music auto --theme auto` (least-used track and theme, so neighbouring Shorts differ).

Other subcommands: `thumbs <project>` (re-make thumbnails), `stills <project> --at 0,3,22` (PNG frames to check),
`render <project>` (Remotion MP4).
TTS and alignment are cached in `<project>/_work/`, so changing theme, pace or music rebuilds in seconds.

## Script format

`script.json` follows a fixed episode structure (hook, intro, meaning, 3 examples, common mistake, synonyms, outro;
phrases add a literal-vs-real card and a how-to-use card). Schema and rules:
[references/script-format.md](references/script-format.md). Examples: `assets/examples/profound.json`
(word) and `assets/examples/burst-into-tears.json` (phrase).

## Layout

```
SKILL.md                 agent workflow
scripts/build_short.py   pipeline CLI (build, thumbs, stills, render, music, themes)
scripts/gemini_tts.py    Gemini TTS
scripts/mmsalign.py      word timing: MMS forced aligner + Shruti check (own copy; this kit is self-contained)
scripts/themes.py        the 13 looks
scripts/thumbs.py        thumbnails
scripts/remotion_env.py  global Remotion install check + render call
scripts/fetch_music.py   downloads the tracks in assets/music/library.json that are missing
scripts/make_theme_gallery.py   rebuild assets/themes/*.jpg from the cached sample
assets/short.css         page CSS of the video
remotion/                Remotion project: Short (video) + Thumbs compositions, render.mjs (one bundle per call)
assets/fonts/            Baloo 2 (OFL)
assets/examples/         example scripts + sample-cache (cached voice + alignment for the gallery)
```
