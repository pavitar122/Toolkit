# Toolkit

Video production toolkit for the **Jigyasa (जिज्ञासा)** Hindi documentary channel and the **English Unlocked**
Hinglish vocabulary channel. Each kit is a set of Python command-line tools plus agent skills (Claude Code and
Google Antigravity) that drive them, so a whole video can be made by chatting with the agent.

Current version: **v2.1.0** — see [CHANGELOG.md](CHANGELOG.md).

| Folder / file | What it makes | Docs |
|---|---|---|
| [`dockit/`](dockit/) | Long-form Hindi documentaries (2–20 min): story script, hand-made AI Studio voice, MMS word timing, Google Flow images/clips, Remotion render in 4 skins (manuscript, noir, archive, expedition), subtitles, thumbnails, YouTube text | [dockit/README.md](dockit/README.md) |
| [`shortkit/`](shortkit/) | Vertical YouTube Shorts (English or Hindi) from a folder of raw AI footage: Jigyasa facts Shorts and promo Shorts for the long videos | [shortkit/README.md](shortkit/README.md) |
| [`english-unlocked-shorts/`](english-unlocked-shorts/) | 60–90 s Hinglish Shorts that teach one English word or phrase: Gemini TTS, karaoke captions, 13 themes, HyperFrames render, 4 thumbnails | [english-unlocked-shorts/README.md](english-unlocked-shorts/README.md) |
| [`mmsalign.py`](mmsalign.py) | Shared: forced alignment of a known script to a recording (Meta MMS, local CPU) — exact word timings for captions | docstring |
| [`musictaste.py`](musictaste.py) | Shared: picks background music by the mood of the script | docstring |
| [`antigravity_note.md`](antigravity_note.md) | Appended to every skill when it is installed for Antigravity | — |

## Requirements

| Tool | Used by | Notes |
|---|---|---|
| Python 3.9+ | all | `numpy`, `faster-whisper`, `torch`, `torchaudio` (+ `pillow`, `scenedetect` for shortkit) |
| FFmpeg / ffprobe on `PATH` | all | gyan.dev *full* build on Windows (libass, libharfbuzz for Hindi text) |
| Node.js 22+ | dockit, english-unlocked-shorts | dockit installs Remotion **globally** (version pinned in `dockit/dockit.py`); english-unlocked-shorts uses `npx hyperframes` |
| Google AI Studio API key | shortkit TTS, english-unlocked-shorts | free tier; https://aistudio.google.com/apikey |

The first word-timing run downloads the MMS aligner model once (~1.2 GB into `~/.cache/torch`).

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
| english-unlocked-shorts | `english-unlocked-shorts\install.bat` | `npx hyperframes doctor` |

Re-run the installer after editing a skill in the repo — never edit the installed copies.

### API keys

- shortkit: paste the key into `shortkit\gemini_key.txt` or set `GEMINI_API_KEY`.
- english-unlocked-shorts: copy `.env.example` to `.env` and fill in `GEMINI_API_KEY`.

Both files are git-ignored.

### Music

Music libraries are **not** in git (they are hundreds of MB). Each kit keeps its `library.json` (track list + mood
tags) and credits in git; put the audio files back into `dockit/assets/music/<mood>/`,
`shortkit/assets/music/` and `english-unlocked-shorts/assets/music/<mood>/` after cloning. The tracks are
Kevin MacLeod (incompetech.com, CC-BY 4.0) — see each kit's credits file.

## Agent skills

| Skill | Kit | Use for |
|---|---|---|
| `jigyasa-itihaas-documentary` | dockit | manuscript / parchment history story |
| `jigyasa-cinematic-noir` | dockit | mysteries, true crime, film-style |
| `jigyasa-archive-explainer` | dockit | newspaper-clipping explainer |
| `jigyasa-expedition-journal` | dockit | journeys, places, explorer's diary |
| `jigyasa-facts-short` | shortkit | Hindi facts Short |
| `jigyasa-promo-short` | shortkit | promo Short cut from a long video's footage |
| `english-unlocked-shorts` | english-unlocked-shorts | word / phrase of the day Short |

## Not in git

See [.gitignore](.gitignore): music and other audio/video (`*.mp3`, `*.mp4`, …), renders and per-project scratch
(`out/`, `_work/`, `_dk/`), `node_modules/`, model weights and caches, and secrets (`gemini_key*`, `.env`).
The one exception is the small cached sample in `english-unlocked-shorts/assets/examples/sample-cache/`, which
`make_theme_gallery.py` reuses so the theme pictures can be rebuilt without TTS calls.

## Versioning

Releases are git tags (`vMAJOR.MINOR.PATCH`) on `main`; each one is described in [CHANGELOG.md](CHANGELOG.md).
