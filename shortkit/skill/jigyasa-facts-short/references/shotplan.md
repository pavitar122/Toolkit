# Shot plan from the voiceover (before any Flow generation)

Input: `<project>\short\_work\transcript.txt` (Hindi sentence starts + word timings; if two languages requested:
`<project>\short\short_hi\_work\transcript.txt`). Output: `<project>\shot_plan.md`. The plan is built on the Hindi voice.

## Budget
- Screen time to fill: T = Hindi voice + 1.3 s (60-90 s).
- Clips: always **5 × 8 s Veo 3.1 Lite = 50 credits** (10 each), 40 s of footage (each file is 7.92 s). No other
  model, length or split. The Flow Agent's approval card is the truth: 5 videos, 50 credits.
  Usually ~32-36 s of the clips are used on screen (trim the weakest shots); the spare seconds are cut-aways.
- Stills fill the rest: T - clip screen ≈ 25-50 s → **14-26 stills** at 1.4-2.2 s each (slow zoom). Each image
  prompt gives 1 image (x1) = 1 still, so plan one prompt per still slot.
- Check: clip screen time + still time ≈ T. If short, add a still slot; if long, merge two stills.

## Steps
1. Split the transcript into sentences with start/end times (end = next sentence start).
2. Tag each sentence: **motion** (the event happening, people leaving, ships vanishing, storm, investigation,
   the reveal, the finale) → clip; the **hook** (first sentence, ~3-4 s) is always motion → CLIP1; **static**
   (place, year, document, map, myth image, fact object,
   open question) → still.
3. Group motion sentences into 5 clip blocks of ~6.5-9 s of voice each (an 8 s clip). Typical: CLIP1 the hook + the event (its first 3-4 s = 3 fast shots of the most striking moment in motion, then the event) ·
   CLIP2 myth/legend dramatized · CLIP3 the key historical moment · CLIP4 investigation / modern facts · CLIP5 finale. Split each block into **4-5 shots of ≥ 1.5 s** at word starts
   (Veo 3.1 Lite dissolves or drops shorter ones; the edit can still cut inside a shot); each shot shows exactly the
   words under it. Write shot times relative to the clip (0-1.9, 1.9-3.6 ...).
4. Fill every remaining gap with stills (≤ 2.2 s each; longer gap → two stills, e.g. wide then detail).
5. Open on CLIP1, never a still: the first ~3.4 s are only clip shots, a cut every 0.8-1.6 s (the edit cuts inside
   the Veo shots), the most intriguing moving close-up first; put a picture change on every reveal word; end on
   the most cinematic wide still (runs to the end, under the CTA).
6. Myth vs fact pairs: myth = moodier, legend-like frame; fact = clear, real-looking object/place/document.
7. Count: 5 clips = 50 credits, total ≈ T, image prompt list complete. Fix before writing prompts.

## shot_plan.md format
IDs are the asset names in Flow and the file names in `short\`: `REF_world`, stills `img01_map`, `img02_street` …
(two digits, a short English word), clips `clip1` … `clip5`. Mark stills that show the world place with [REF].
```
T = 76.4 s | clips 5 x 8 s Veo 3.1 Lite = 50 cr | images REF_world + 21 stills
| voice time  | words                                   | footage                    | shows
| 0.00-1.10   | एक ही रात में                             | clip1 0.0-1.6              | oil lamp flickering in an empty doorway, wind pushes the door
| 1.10-2.30   | पूरा गाँव                                  | clip1 1.6-3.4              | dust blowing down the empty village street
| 2.30-3.40   | गायब हो गया...                           | clip1 3.4-5.2              | villagers with bundles walking into dark desert
| 3.40-5.30   | राजस्थान, जैसलमेर से 18 किलोमीटर दूर         | img01_map                  | old parchment map, Jaisalmer marked (illegible text)
| 5.30-7.10   | पत्थर की गलियाँ                             | img02_street [REF]         | sandstone street at dusk, empty
...
```
The same table drives the master prompt (one clip prompt per CLIP, shots in table order with these durations;
one image prompt per IMG) and later the shortkit SHOTS list (end_time = the next row's voice start).

## English (skip unless the user asked for an English Short too)
Same footage, its own times. Same sentence order → same footage rows. From `short\short_en\_work\transcript.txt` add an `en time` column: each row
starts at the English word that matches the row's Hindi words. English usually runs shorter, so still holds shrink
(keep ≥ 1.0 s; a row that would fall under that merges into its neighbour and the still is skipped in English) and
clip shots use less of their 8 s. If English runs longer at a spot, hold the still longer (≤ 2.4 s) or use a clip's
spare seconds; no extra image prompts just for English unless a gap is > 2.4 s.

## Veo 3.1 Lite timing (seen Nov 2026, plan around it)
- Each dissolve between shots eats ~0.3-0.5 s, so a planned 2.0 s shot gives ~1.5 s of clean footage. Plan clip
  shots ≥ 1.8 s and the clip's voice block ≤ 7.6 s, or the edit has to slow shots down (5 slow-motion shots in the
  "7 year cells" Short).
- With REF_world as the ingredient, a clip whose shots are set somewhere else (e.g. a 1960s bomb test in a "world
  inside the body" Short) opens with ~1.5 s of the REF_world look before shot 1. Put such scenes after a REF-world
  first shot, or plan the first 1.5 s as a spare cut-away.
- The analyze inventory often merges dissolved shots into one scene: time SHOTS from the 0.5 s frame sheet.

## What the clip model gives back
With the shots written as "0-1.3 s: ... 1.3-3.1 s: ..." the clip's scene cuts land within ~0.1 s of those times
(scenedetect in analyze), and the shots come out in the written order (seen with Omni Flash; with Veo 3.1 Lite
always use the inventory's real scene ranges, not the planned times, for SHOTS `src_start`). A dark/abstract opening
("in darkness...") may be ignored by the model; plan the hook shot so it still works if it opens lit.
CLIP1 opens the Short: write its first shot in the REF_world place (so the ~1.5 s REF look is the hook itself)
and make it something already moving at frame 1 (flame, door, dust, water, a figure turning), never a slow fade-in.
