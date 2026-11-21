# Background music

This skill comes with **30 curated royalty-free tracks** by Kevin MacLeod (Incompetech, CC-BY 4.0), organized across 6 moods:
- **curious** (5 tracks: *Doobly Doo*, *Investigations*, *Marty Gots a Plan*, *Sneaky Snitch*, *Wallpaper*)
- **inspire** (5 tracks: *Aretes*, *Bathed in the Light*, *Danse Morialta*, *Eternal Hope*, *Inspired*)
- **wonder** (5 tracks: *Equatorial Complex*, *Frozen Star*, *Infinite Perspective*, *Numinous Shine*, *Odyssey*)
- **epic** (5 tracks: *Impact Lento*, *Juniper*, *Majestic Hills*, *Tabuk*, *Tempting Secrets*)
- **dark** (5 tracks: *Aftermath*, *Long Note Two*, *Ossuary 6 - Air*, *Penumbra*, *Spider Eyes*)
- **mystery** (5 tracks: *Crypto*, *Echoes of Time v2*, *Lightless Dawn*, *Lost Frontier*, *Thunder Dreams*)

List all available tracks anytime with:

    python scripts/build_short.py music

Pick one per video with:
- Track number: `--music 1`
- Track name or mood: `--music "Sneaky Snitch"` or `--music "inspire/Aretes.mp3"`
- None: `--music none` (or `0`)

You can also drop your own royalty-free tracks (`.mp3`, `.wav`, `.m4a`, `.ogg`, `.flac`) directly into `assets/music/` or any subfolder. Tracks are looped/trimmed automatically, faded in and out, and mixed at volume 0.12 (change with `--music-volume`).
