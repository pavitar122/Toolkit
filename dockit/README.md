# dockit — long-form Hindi documentaries

Image-based story documentaries (2–20 min) for the Jigyasa (जिज्ञासा) channel:
Google Flow images and clips + a hand-made Google AI Studio voiceover + a Remotion edit, with Hindi subtitles,
thumbnails and YouTube text. Normally driven by one of the four `jigyasa-*` agent skills in [`skill/`](skill/);
every step is also a plain command.

## Skins

| Skin | Skill | Look |
|---|---|---|
| `manuscript` | `jigyasa-itihaas-documentary` | parchment pages, framed plates, ink text, gold highlights, ink-blot / page-turn transitions |
| `noir` | `jigyasa-cinematic-noir` | muted teal-and-warm colour, letterbox, grain, red underlined words, huge fact numbers |
| `archive` | `jigyasa-archive-explainer` | newspaper clippings on newsprint, highlighter sweeps, headline-box facts |
| `expedition` | `jigyasa-expedition-journal` | explorer's diary on map paper, taped polaroids, hand-written notes, compass |

Reference pictures for each look are in `skill/<name>/references/`.

## Install

```powershell
dockit\install.bat
```

Installs `numpy faster-whisper torch torchaudio`, Remotion **globally** (`npm install -g`, version pinned as
`REMOTION_VERSION` in `dockit.py`, plus its headless Chrome) and copies the skills to Claude Code and Antigravity.
`remotion.config.ts` and `stills.mjs` resolve the global `node_modules`, so there is no local `package.json`.

```powershell
python dockit\dockit.py doctor
```

checks node, ffmpeg, Remotion and the word-timing engine (`--install` installs what is missing).

## Workflow

```
new  ->  write documentary.json (story script)  ->  narration  ->  (you record each chapter in AI Studio)
     ->  tts  ->  timing  ->  master  ->  (you run the master prompt in Google Flow)  ->  assets
     ->  check / still  ->  build
```

| Step | Command | Result |
|---|---|---|
| 1. Project | `dockit.py new <folder> --title "..." --skin <skin> --pace fast\|medium` | `documentary.json` with the skin's house settings and word / scene targets |
| 2. Script | edit `documentary.json` (chapters → scenes: `id`, `text`, `prompt`, `move`, `focus`, `fact`) | the story; writing rules in [`guides/`](guides/) |
| 3. Voice | `dockit.py narration <proj>` | `narration.md`: AI Studio settings + every chapter's text. Save the recordings as `_dk/tts/Chapter_<N>.wav` |
| 4. Take in voice | `dockit.py tts <proj>` | `voiceover.wav` (no API used) |
| 5. Timing | `dockit.py timing <proj>` | `timing.md`: every scene's real start/end — the script is force-aligned to the voice with MMS |
| 6. Images | `dockit.py master <proj>` | `master_prompt.md` for Google Flow's Agent mode, matched to the timing |
| 7. Take in images | `dockit.py assets <proj>` | Flow downloads from `<proj>/_flow` sorted into scenes |
| 8. Check | `dockit.py check <proj>`, `dockit.py still <proj> <sec> ...` | timing table; single frames in `_dk/stills/` |
| 9. Render | `dockit.py build <proj> [--draft]` | `<title>.mp4`, `.hi.srt`, description |

Other commands: `prompts` (per-image prompts), `take` / `grab` / `pick` (pick Flow candidates by hand),
`voices` (list / choose the AI Studio voice), `music --list` (music library by mood).
Run `python dockit\dockit.py --help` for the full list.

## Layout

```
dockit/
  dockit.py            the CLI (all commands)
  transcribe.py        Whisper fallback for word timing
  remotion/            Remotion compositions (src/*.tsx), remotion.config.ts, stills.mjs
  skill/<name>/        the 4 agent skills (SKILL.md + reference pictures)
  guides/              story and script writing guides
  brands/              brand settings (jigyasa.json), intro assets, credits
  assets/sfx/          transition and fact sound effects (tracked)
  assets/music/        music library: library.json tracked, audio files local only
```

Word timing uses the shared [`../mmsalign.py`](../mmsalign.py); music is chosen by [`../musictaste.py`](../musictaste.py).
