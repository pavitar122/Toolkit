# Toolkit

Video production toolkit for the **Jigyasa (जिज्ञासा)** Hindi documentary channel and the **English Unlocked**
Hinglish vocabulary channel. Each kit is a set of Python command-line tools plus agent skills (Claude Code and
Google Antigravity) that drive them, so a whole video can be made by chatting with the agent.

Latest tagged release: **v2.1.0**; v2.1.1 and the *Unreleased* changes are on `main` — see [CHANGELOG.md](CHANGELOG.md).

| Folder / file | What it makes | Docs |
|---|---|---|
| [`dockit/`](dockit/) | Long-form Hindi documentaries (2–20 min): story script, hand-made AI Studio voice, MMS word timing, Google Flow images/clips, Remotion render in 4 skins (manuscript, noir, archive, expedition), subtitles, thumbnails, YouTube text | [dockit/README.md](dockit/README.md) |
| [`shortkit/`](shortkit/) | Vertical YouTube Shorts (English or Hindi) from a folder of raw AI footage (or a script: Gemini TTS voice): MMS-timed captions, Remotion transitions, auto thumbnails; Jigyasa facts Shorts (one or a batch) and promo Shorts for the long videos | [shortkit/README.md](shortkit/README.md) |
| [`english-unlocked-shorts/`](english-unlocked-shorts/) | 60–90 s Hinglish Shorts that teach one English word or phrase: Gemini TTS, karaoke captions, 13 themes, Remotion render, 4 thumbnails | [english-unlocked-shorts/README.md](english-unlocked-shorts/README.md) |
| [`cartoon-3d-short/`](cartoon-3d-short/) | Cartoon Shorts (2D characters in a painted 3D world, three.js in Remotion): story Shorts and English Unlocked word / phrase Shorts in that look | [cartoon-3d-short/README.md](cartoon-3d-short/README.md) |

**Every kit is self-contained**: nothing is shared between folders, so any one of them can be copied, moved or
installed on its own. Helpers several kits need (the word-timing pipeline `mmsalign.py` (MMS aligner + Shruti), music-by-taste
`musictaste.py`, the Antigravity note, the English Unlocked voice pipeline in `cartoon-3d-short/english/voice/`) are
kept as a separate copy inside each kit that uses them. A fix in one copy does not reach the others — port it by hand.

## Requirements

| Tool | Used by | Notes |
|---|---|---|
| Python 3.9+ | all | `numpy`, `torch`, `torchaudio`, `cactus-compute`, `huggingface_hub` (+ `pillow`, `scenedetect` for shortkit) |
| FFmpeg / ffprobe on `PATH` | all | gyan.dev *full* build on Windows (libass, libharfbuzz for Hindi text) |
| Node.js 18+ (22+ for cartoon-3d-short) | dockit, shortkit (transitions; optional), english-unlocked-shorts, cartoon-3d-short | dockit, shortkit and english-unlocked-shorts share one **global** Remotion 4.0.530 (`npm install -g`, pinned as `REMOTION_VERSION` in each kit; english-unlocked-shorts adds gsap); whichever kit runs first installs it. cartoon-3d-short has its own engine in `%LOCALAPPDATA%\cartoon-3d-short\engine` (`eu_cartoon.py setup`) |
| Google AI Studio API key | shortkit TTS, english-unlocked-shorts, cartoon-3d-short (English mode) | free tier; https://aistudio.google.com/apikey |

Word timing is the same pipeline in every kit (each keeps its own `mmsalign.py`): the script is force-aligned to the
voice by Meta's MMS aligner; with no script, or a voice that does not read it, Shruti (local Hindi / Hinglish
speech-to-text) writes what is said and MMS times that. No Whisper. The first run downloads the MMS model once
(~1.2 GB into `~/.cache/torch`); Shruti (29.5 MB) goes into the kit's own `models/shruti/` on first use.

## Pipelines at a glance

```
dockit      new -> documentary.json (story script) -> narration -> [you record each chapter in AI Studio] -> tts
            -> timing (MMS; Shruti flags misread scenes) -> master -> [you run the prompt in Google Flow] -> assets
            -> check / still -> build (Remotion: MP4 + .srt + YouTube_upload.txt) -> thumb
shortkit    [tts: script -> Gemini voice] -> analyze (contact sheets, MMS / Shruti transcript, draft config)
            -> short_config.py -> build (shots + Remotion transitions + captions -> Final_Short.mp4) -> verify -> thumb
english-    script.json -> build (Gemini TTS -> MMS timing -> pacing -> captions + GSAP cues -> music bed)
unlocked    -> stills -> render (Remotion) -> MP4 + 4 thumbnails
cartoon-3d  story short: SKILL.md workflow (three.js in Remotion); English mode: eu_cartoon.py setup -> build
            (same voice pipeline as english-unlocked) -> stills -> render -> MP4 + 4 thumbnails
```

Batch mode in shortkit (`jigyasa-facts-short`), english-unlocked-shorts and cartoon-3d-short: one empty folder per
topic / word, named for it; each kit's `scan` lists what it would make, and the skill fills every empty folder.

## Setup

```powershell
git clone https://github.com/pavitar122/Toolkit.git
cd Toolkit
```

Then run each kit's installer (they check the tools and copy the skills into `~/.claude/skills` and
`~/.gemini/config/skills`):

| Kit | Install | Check |
|---|---|---|
| dockit | `dockit\install.bat` (Python packages + global Remotion + skills); `dockit\install_skills.bat` re-copies only the skills | `python dockit\dockit.py doctor` |
| shortkit | `shortkit\setup.bat` | `python shortkit\shortkit.py doctor` |
| english-unlocked-shorts | `english-unlocked-shorts\install.bat` | `python english-unlocked-shorts\scripts\build_short.py themes` (the first build installs missing Remotion packages) |
| cartoon-3d-short | `cartoon-3d-short\install.bat` (music + skill copy); English mode: `python cartoon-3d-short\english\eu_cartoon.py setup` | — |

Re-run the installer after editing a skill in the repo — never edit the installed copies.

### API keys

- shortkit: paste the key into `shortkit\gemini_key.txt` or set `GEMINI_API_KEY`.
- english-unlocked-shorts: copy `.env.example` to `.env` and fill in `GEMINI_API_KEY`.
- cartoon-3d-short: copy `cartoon-3d-short\.env.example` to `cartoon-3d-short\.env` and fill in `GEMINI_API_KEY`.

Each kit reads only its own key file (all git-ignored); `GEMINI_API_KEY` in the environment works for all.

### Music

Music libraries are **not** in git (they are hundreds of MB). Each kit keeps its track list in git
(`library.json`: file, mood tags, credit and incompetech.com download link; dockit's intro track in
`brands/music/CREDITS.txt`), and every installer runs the kit's `fetch_music.py` first, which downloads only the
missing tracks into `dockit/assets/music/<mood>/`, `shortkit/assets/music/<mood>/`,
`english-unlocked-shorts/assets/music/<mood>/` and `cartoon-3d-short/english/voice/assets/music/<mood>/`.
Tracks already on disk are never downloaded again; run `python <kit>\fetch_music.py` (english-unlocked-shorts:
`scripts\fetch_music.py`) to fetch them by hand. The tracks are Kevin MacLeod (incompetech.com, CC-BY 4.0) — see
each kit's credits file.

## Agent skills

| Skill | Kit | Use for |
|---|---|---|
| `jigyasa-documentary` | dockit | Hindi story documentary; name the theme: itihaas (manuscript history), noir (mysteries, true crime), archive (newspaper explainer), expedition (journeys, explorer's diary) |
| `jigyasa-facts-short` | shortkit | Hindi facts Short |
| `jigyasa-promo-short` | shortkit | promo Short cut from a long video's footage |
| `english-unlocked-shorts` | english-unlocked-shorts | word / phrase of the day Short |
| `cartoon-3d-short` | cartoon-3d-short | cartoon story Short, or English Unlocked Short in cartoon style |

## Not in git

See [.gitignore](.gitignore): music and other audio/video (`*.mp3`, `*.mp4`, …; the installers download the music), renders and per-project scratch
(`out/`, `_work/`, `_dk/`), `node_modules/`, model weights and caches, and secrets (`gemini_key*`, `.env`).
The one exception is the small cached sample in `english-unlocked-shorts/assets/examples/sample-cache/`, which
`make_theme_gallery.py` reuses so the theme pictures can be rebuilt without TTS calls.

## Versioning

Releases are git tags (`vMAJOR.MINOR.PATCH`) on `main`; each one is described in [CHANGELOG.md](CHANGELOG.md).
