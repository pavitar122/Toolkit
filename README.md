# Toolkit

Video production toolkit for the Jigyasa channel.

| Folder | What it does |
|---|---|
| `dockit/` | Long-form Hindi documentaries — script, voice transcription, Remotion render (skins: manuscript, noir, archive, expedition), thumbnails |
| `shortkit/` | Vertical YouTube Shorts (facts / promo) |
| `musictaste.py` | Shared: picks background music by the mood of the script |
| `antigravity_note.md` | Notes appended to skills when installed for Antigravity |

## Setup

- `dockit/install.bat` — Python + Remotion dependencies; `dockit/install_skills.bat` installs the Claude skills
- `shortkit/setup.bat` — Shorts dependencies

## Not in git

Music libraries (`assets/music/**`), rendered videos, `node_modules/`, and API keys (`gemini_key*`) are ignored.
Add your own music and keys locally after cloning.
