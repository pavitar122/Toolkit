# Background music

This skill comes with **5 curated royalty-free tracks** by Kevin MacLeod (Incompetech, CC-BY 4.0), all in one mood:
- **curious** (5 tracks: *Doobly Doo*, *Investigations*, *Marty Gots a Plan*, *Sneaky Snitch*, *Wallpaper*)

List all available tracks anytime with:

    python scripts/build_short.py music

Pick one per video with:
- Track number: `--music 1`
- Track name or mood: `--music "Sneaky Snitch"` or `--music "curious/Wallpaper.mp3"`
- None: `--music none` (or `0`)

You can also drop your own royalty-free tracks (`.mp3`, `.wav`, `.m4a`, `.ogg`, `.flac`) directly into `assets/music/` or any subfolder. Tracks are looped/trimmed automatically, faded in and out, and mixed at volume 0.12 (change with `--music-volume`).
