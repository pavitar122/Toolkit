# Changelog

## Unreleased
### Changed
- **dockit clips: credit budget, no 10-clip cap**: the documentary skill asks how many Flow credits to spend on clips
  and makes credits ÷ 10 clips (Veo 3.1 Lite, 10 credits each), as many as that buys. `dockit.py new --clip-credits N`
  stores the budget (`"clip_credits"`); `master` refuses more clips than it buys and puts clips in messages of 10.
- **english-unlocked-shorts renders with Remotion instead of HyperFrames**: `remotion/` (Short + Thumbs compositions,
  `render.mjs` bundles once per call) on the global Remotion 4.0.530 that shortkit / dockit use, plus global gsap.
  Same look and word-timed animations: `build_short.py` now writes them as props (`_work/remotion/short_props.json`:
  scene markup, `assets/short.css` with the theme, GSAP tweens) instead of an `index.html`. New `stills` command
  replaces `hyperframes snapshot`; thumbnails and `make_theme_gallery.py` use Remotion stills.
- english-unlocked-shorts music: only the 5 `curious` tracks are listed.
- **One word-timing pipeline in every kit** (shortkit's): the script force-aligned to the voice by the MMS aligner;
  no script, or a voice that does not read it -> Shruti speech-to-text, timed by MMS. Each kit has its own copy,
  `mmsalign.py` (dockit, shortkit, `english-unlocked-shorts/scripts/`, `cartoon-3d-short/english/voice/scripts/`),
  with its own Shruti model folder, so every kit still works on its own.
  - dockit: `timing` shows `[Shruti hears] ...` for scenes the voice does not read as written; MMS is required.
  - english-unlocked-shorts / cartoon-3d-short: numbers now match however they are read, better resampling,
    and a misread take prints what Shruti hears (`_work/shruti_transcript.txt`).
### Removed
- Whisper everywhere: `dockit/transcribe.py`, dockit's word-level Whisper matching, the old `align.py` in
  english-unlocked-shorts and cartoon-3d-short, and their `--align`, `--whisper-model`, `--language` flags.
  `faster-whisper` is no longer installed.
- **dockit: one `jigyasa-documentary` skill** replaces the four per-theme skills (itihaas, noir, archive,
  expedition): the user names the theme; reference pictures moved to `skill/jigyasa-documentary/references/<theme>/`.
  `install_skills.bat` removes the old installed copies.
- **Music is downloaded, not committed**: every kit keeps only its track list (`library.json`, dockit's intro in
  `brands/music/CREDITS.txt`) and its own `fetch_music.py`, which every installer runs to download the missing
  Kevin MacLeod tracks from incompetech.com (shortkit now has its own `assets/music/library.json`).
### Added
- **shortkit**: batch mode for `jigyasa-facts-short`. Run on a folder without a topic, it makes one Short per empty
  folder (folder name = topic). New read-only `shortkit.py scan [<folder>]` lists the topics and the stage of started Shorts.
- **shortkit transitions** (`TRANSITIONS = "auto"`, default): every cut gets a Remotion transition (whips, zooms,
  spin, wipe, iris, blur, glitch, flash, punch) from the same global Remotion 4.0.530 install as dockit;
  `TRANSITIONS = "cut"` keeps the old hard cuts. Missing Remotion falls back to hard cuts with a warning.
- **shortkit hook**: `HOOK_FX = "punch"` (default) slams the title lines in over a dark shade (`HOOK_SHADE`) and
  punch-zooms every cut in the first 3.4 s (`HOOK_PUNCH`); `"plain"` is the old title.
- **cartoon-3d-short** is now in the repository: cartoon story Shorts and English Unlocked word / phrase Shorts
  (three.js in Remotion), with its own engine, voice pipeline copy, batch `scan` and installer.

## v2.1.1 — voiceover crackle fix
### Fixed
- **dockit** (all four skins): the crackle in the joined voiceover. AI Studio recordings peak at or above 0 dBFS
  (true peaks of +0.3 to +3 dBFS measured); resampling to 48 kHz and writing 16-bit hard-clipped them, then a
  single-pass `loudnorm` (I=-15, TP=-1.5) moved its gain by about 8 dB inside a minute and pumped and distorted the
  peaks. Chapters are now cleaned and kept as 32-bit float with a few ms of fade at both ends, levelled to one loudness
  with a static gain, and joined with one lookahead limiter (ceiling -2 dBFS). Re-run `dockit.py tts` on old projects.
### Added
- `dockit.py voicecheck <project> [--video]`: per-chapter loudness / true peak, clipped samples, seam check; with
  `--video` also the rendered audio. `voice_lufs` in documentary.json (default -16).
### Changed
- **Every kit is self-contained** (dockit, shortkit, english-unlocked-shorts, cartoon-3d-short): no folder reads
  another. dockit and shortkit carry their own `mmsalign.py` / `musictaste.py` (the root copies are gone); the root
  `antigravity_note.md` moved to `shortkit/`, and dockit's Flow note is `dockit/antigravity_flow_note.md`;
  english-unlocked-shorts no longer falls back to `shortkit/gemini_key.txt`; cartoon-3d-short has its own copy of the
  English Unlocked voice pipeline in `english/voice/` (scripts, fonts, music library) and its own `.env`.

## v2.1.0 — 2026-11-21

### Added
- **english-unlocked-shorts**: new kit/skill for Hinglish word and phrase Shorts — Gemini TTS, MMS-aligned karaoke
  captions, pacing pass, 13 themes with reference pictures, phrase mode, 4 thumbnails per build, HyperFrames render.
- **mmsalign.py**: shared Meta MMS forced aligner (local CPU) giving exact word timings for a known script; used by
  dockit and shortkit, falls back to faster-whisper when torch is not installed.
- Documentation: root README rewritten, new `dockit/README.md`, `english-unlocked-shorts/README.md` and this changelog.

### Changed
- **dockit**: Remotion is now installed globally (`npm install -g`, version pinned in `dockit.py`);
  `remotion.config.ts` resolves the global modules and the local `package.json` / `package-lock.json` are gone.
  `doctor --install` sets it up. Word timing uses the MMS aligner. All four skins' skills updated.
- **shortkit**: captions from a script are force-aligned with MMS (`--no-mms` for Whisper timings);
  jigyasa-facts-short skill and references updated.
- `.gitignore`: ignores render/scratch folders (`out/`, `_work/`, `_dk/`), model weights and caches, editor folders;
  keeps `.env.example`.

## v2.0.1
- dockit: wrap and shrink long comment questions on the end card.

## v2.0.0
- dockit skins (manuscript, noir, archive, expedition), shortkit skills, shared music taste.
