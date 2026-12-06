# Background music

This skill comes with **5 royalty-free tracks** by Kevin MacLeod (Incompetech, CC-BY 4.0), all in the
**curious** mood (`assets/music/curious/`). The audio is not in git: `install.bat` (or
`python scripts/fetch_music.py`) downloads the missing ones from incompetech.com using the links in `library.json`.

| # | Track | Length | Feel |
|---|---|---|---|
| 1 | Doobly Doo | 03:28 | Bouncy, Bright, Relaxed |
| 2 | Investigations | 01:34 | Humorous, Mysterious |
| 3 | Marty Gots a Plan | 02:48 | Humorous, Bouncy, Mysterious |
| 4 | Sneaky Snitch | 02:17 | Bouncy, Dark, Humorous, Mysterious |
| 5 | Wallpaper | 03:40 | Bouncy, Bright, Calming, Uplifting |

List them anytime with:

    python scripts/build_short.py music

Pick one per video with:
- Track number: `--music 1`
- Track name: `--music "Sneaky Snitch"` or `--music "curious/Wallpaper.mp3"`
- None: `--music none` (or `0`)

You can also drop your own royalty-free tracks (`.mp3`, `.wav`, `.m4a`, `.ogg`, `.flac`) directly into `assets/music/` or any subfolder. Tracks are looped/trimmed automatically, faded in and out, and mixed at volume 0.12 (change with `--music-volume`).

Credit line for the video description (CC-BY 4.0):
"<Track title>" Kevin MacLeod (incompetech.com), licensed under Creative Commons: By Attribution 4.0 License, http://creativecommons.org/licenses/by/4.0/
