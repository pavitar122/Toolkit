# cartoon-3d-short — Google Antigravity skill

Makes 55-70 s vertical animated story shorts (2D cartoon characters in a painted 3D world, three.js inside Remotion),
and 60-90 s English Unlocked word / phrase Shorts in the same look (Hinglish voice via its own copy of the English
Unlocked Gemini TTS + MMS timing pipeline, cartoon characters acting out every example, teaching cards, karaoke captions).
Converted from the Claude skill "claude-animated-shorts" (MIT licence, see LICENSE).

## Install
Run `install.bat`: it downloads the music tracks (not in git; listed in `english/voice/assets/music/library.json`) and copies the skill to `~/.claude/skills/` and `~/.gemini/config/skills/`. Copying the folder by hand also works; `python english/eu_cartoon.py setup` then downloads the music.

Global (all workspaces), either path works:
- `~/.gemini/config/skills/cartoon-3d-short/`
- legacy IDE path: `~/.gemini/antigravity/skills/cartoon-3d-short/`

One workspace only: `<project>/.agents/skills/cartoon-3d-short/` (legacy `.agent/skills/` also works).

Then start a new conversation (CLI: `/skills reload`) and say: "Use the cartoon-3d-short skill and make a short about ...".

## Batch: one Short per empty folder
Make one empty folder per word or phrase (`Obvious/`, `Break the ice/`), open the folder that holds them and call the
skill without a word. Every empty folder becomes a finished Short; folders that already have a video are left alone,
and calling it again continues a stopped batch. See what it would make: `python english/eu_cartoon.py scan "<folder>"`.

## Layout
- `SKILL.md` instructions (pipeline, rules, look values)
- `scripts/` stills, side-by-side sheets, merge and QA helpers
- `resources/bridge/` full source of the example short
- `resources/audio/` synthesized SFX, music and mix code
- `resources/references/` style bible, measured reports, reference frames
- `english/` English Unlocked mode: `eu_cartoon.py` (setup / scan / build / stills / render / thumbs), `engine/` (Remotion
  project source), `script-format.md` (story format + acting fields), `examples/` (`obvious-story.json` = the default story format, `burst-into-tears.json` = old lesson format), `voice/` (own copy of the English Unlocked voice / timing / music
  pipeline: `scripts/` + `assets/`; music audio is not in git: `install.bat` / `eu_cartoon.py setup` download the
  tracks into `voice/assets/music/<mood>/`).
  Self-contained: no other skill needed. Gemini key: copy `.env.example` to `.env`.

## Requirements
Node 22+, Python 3.9+, ffmpeg; `pip install numpy torch torchaudio` (+ `cactus-compute huggingface_hub` for Shruti)
for English mode. `python english/eu_cartoon.py setup` installs the Remotion + three.js engine once into
`%LOCALAPPDATA%\cartoon-3d-short\engine` (or `CARTOON_ENGINE` / `--engine`), never inside your Short folders.
