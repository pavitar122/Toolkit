# Shot plan from the voice timings, using only the existing 16:9 footage

Input: `short\_work\transcript.txt` (word timings), `<promo>\_inv\inventory.md`, `<promo>\_inv\inv_sheet_*.jpg`.
Output: `<promo>\shot_plan.md` and `short\prep.json`.

## Budget
- Screen time T = voice + 1.3 s (50-75 s). One picture change every 1.0-2.2 s → **28-45 shots**.
- Sources: images come as `<id>_a.jpg` / `<id>_b.jpg` (two different frames of one prompt: both may be used, as
  wide + detail); clips as `<id>_clip_raw.mp4` (8 s, often 1 continuous shot: check its 3 frames on the sheet).
- Mix: ~40-50 % of screen time from clips and pans (motion keeps viewers), the rest stills with shortkit's zoom.
  The 10-ish clips of a long video are the most valuable footage: use every clip that fits the thread.
- No picture twice (each image file once; a clip's time ranges never overlap). A different crop of the same
  image still counts as a reuse, except a deliberate wide (`fit`) → detail (`crop`) pair on one long sentence.

## Steps
1. Split the transcript into sentences with start/end times (end = next sentence start).
2. For every sentence pick the picture whose narration/prompt in `inventory.md` matches the words (same object,
   place, number). Read the sheet to confirm what it shows. The hook gets the most striking **clip** (motion, never a still): the first ~3.4 s are only `clip_N`
   rows from real clips (pans only if no clip fits), a cut every 0.8-1.6 s. The CTA gets the
   most cinematic wide of the main subject (it runs to the end).
3. Choose a framing per picture (`references/framing.md`): `crop` (one subject), `fit` (wide/comparison frames),
   `pan` (a landscape or a row of people: an image becomes a short moving clip).
4. Sentences longer than 2.2 s → two or three shots (a clip's next scene, or wide → detail).
5. Cut on word starts, and put a picture change on every reveal word / number.
6. Check: total ≈ T, no reuse, every sentence covered, 5-7 flash cuts marked on reveals.

## shot_plan.md format
```
T = 61.3 s | sources: 9 clip_N (6 from clips, 3 pans) + 21 stills | thread: 2001 Spanish expedition
| voice time | words                          | source (16:9)          | framing            | out    | shows
| 0.00-1.20  | एवरेस्ट से 2,200 मीटर            | h01_clip_raw.mp4 0-8   | crop x 0.5         | clip_1 | storm clouds racing over the summit
| 1.20-2.40  | छोटा पहाड़...                      | h05_clip_raw.mp4 0-8   | crop x 0.4         | clip_2 | camera rising up the ice face
| 2.40-3.60  | फिर भी आज तक कोई                 | h01_clip_raw.mp4 4-8   | crop x 0.5         | clip_1 | snow blowing off the peak
| 3.60-5.20  | इसके शिखर पर नहीं पहुँचा           | s03_a.jpg              | pan x 0.2→0.7, 1.6s | clip_2 | Kailash above the plateau
...
```
The `out` column = shortkit alias (images: `<id><a|b>` like `h02b`; clips and pans: `clip_N`, alias `N`).
This table becomes `prep.json` (one item per distinct out) and later the SHOTS list (end_time = next row's start).
One `clip_N` made from a whole 8 s clip may serve several rows (different scene ranges, never overlapping).
