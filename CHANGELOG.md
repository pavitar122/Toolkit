# Changelog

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
