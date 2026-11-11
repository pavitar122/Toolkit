# Framing 16:9 footage for 9:16 (prep_vertical.py)

`PREP` = `python "{KIT}\skill\jigyasa-promo-short\scripts\prep_vertical.py"`. It reads `short\prep.json` and writes
the vertical sources into `short\`. It never generates anything: it only crops, pans and blurs.

## prep.json
```json
{
  "data": "D:/Jigyasa/Kailash/_dk/flow",
  "anchor": [960, 1780],
  "items": [
    {"src": "h03_a.jpg",        "out": "h03a",   "mode": "crop", "x": 0.5},
    {"src": "h01_clip_raw.mp4", "out": "clip_1", "mode": "crop", "x": 0.5, "t0": 0, "t1": 8},
    {"src": "h02_b.jpg",        "out": "h02b",   "mode": "fit", "scale": 1.3},
    {"src": "s01_a.jpg",        "out": "clip_2", "mode": "pan", "x0": 0.15, "x1": 0.75, "dur": 2.4}
  ]
}
```
Write paths with forward slashes (`D:/...`): backslashes break JSON. Write the file with the file tool.
`anchor` stays `[960, 1780]` and equals `LOGO_CENTER` in short_config.py: the script stamps a small dark ✦ there on
every output (the Flow watermark is kept out of every window) so shortkit locks the AI Verse logo onto it; verify
then checks it ("watermark worst-case reach ... inside logo radius").

## Which mode
A 9:16 window shows only **the middle ~32 % of the width** of a 16:9 frame. Look at each picture on the sheet:
| the picture | mode | settings |
|---|---|---|
| one subject (a face, a compass, a monk, a climber, the peak) | `crop` | `x` = subject centre 0..1 (0.5 middle), `y` if zoomed, `zoom` 1.0-1.4 for a tighter detail |
| two things that must both show (Everest vs Kailash, two lakes, a map) | `fit` | `scale` 1.0 (whole frame) to 1.5 (bigger, sides cut); `x` which part stays; `y` 0.40-0.45 |
| a wide landscape, a line of climbers, a ridge | `pan` | `x0` → `x1` (0.15 → 0.75 is a full sweep), `dur` = that shot's length + 0.3 s |
| a clip | `crop` (or `pan`, or `fit` for a wide clip) | `t0`/`t1`: the part you need (whole clip by default) |
Rules: subject never cut by the frame edge; faces/eyes in the upper half; nothing important in the caption zone
(y 1230-1450) or under the logo (bottom-right). The Flow watermark corner is excluded automatically: a subject at
the far right edge (x > 0.8) is pushed left; use `fit` for it instead.
Use `fit` for at most ~1 in 6 shots (the blurred bands look static); prefer `crop`/`pan`.

## Names
- Image outputs (`crop`/`fit` of a .jpg): `out` = letters+digits, the id + candidate (`s05a`, `h02b`) → `<out>.jpg`.
- Clips and pans: `out` = `clip_1`, `clip_2`, ... (numbered in order of first use) → `clip_N.mp4`, alias `"N"`.
- One 16:9 clip may give two outputs (two crops / time ranges, e.g. `clip_3` t0 0-4 x 0.3, `clip_4` t0 4-8 x 0.6).

## Run and check
```
PREP "<promo>\short"
```
(~10 s per output; run it in the background for > 15 items.) Then look at `short\_work\prep_sheet.jpg`: each
output's middle frame with the caption band (yellow) and the logo circle (green). A cut-off subject or a busy
caption zone → change `x`/`mode` for that item and run again (it rewrites everything listed). Delete any output
file you dropped from prep.json so analyze does not pick it up.
