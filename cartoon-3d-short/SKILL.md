---
name: cartoon-3d-short
description: Produces vertical cartoon shorts in the "2D characters in a colourful 3D world" style (flat bean-head cartoon cards with ink outlines, painted 3D town, depth-of-field, gliding cameras), rendered with three.js inside Remotion. Two modes. (1) Story short, 55-70 s, English, no captions, synthesized SFX and march-style music - use when the user asks for a video like "the bridge video", a history or science story short with cartoon characters in 3D, or says "use the cartoon short skill". (2) English Unlocked cartoon Short, 60-90 s, Hinglish - teaches one English word or phrase / idiom / phrasal verb as a tiny cartoon story (the word happens to a character, the picture rewinds and freezes on that moment to name it, the same characters use it again, then a quiz), explanatory text cards, word-by-word captions, a clean calm look (no sound effects, no floating symbols or speech bubbles), the English Unlocked script format, Gemini TTS voice (Google AI Studio key) and MMS word timing - use when the user wants an English Unlocked / word of the day / phrase of the day / vocabulary short "in cartoon style", "with cartoon characters", "like the cartoon skill", "animated 3D cartoon", or asks to remake an English Unlocked short as a cartoon. Batch mode - called on a selected folder with no word given, it scans for empty folders and makes one Short per empty folder, the folder name being the word or phrase.
---

# Cartoon 3D story short (three.js + Remotion)

Proven example: **The Bridge That Fell for a Song**. It is an original 67 s short about the 1831 Broughton bridge and 74 soldiers marching in step.
- Code: `src/videos/bridge/` of your Remotion project (composition `BridgeShort`, 1080x1920, 30 fps).
- Script, voice and sound: `~/bridge-short/`.
- Style research: `resources/references/`.

The style reference is a channel studied privately (`resources/references/`: STYLE_BIBLE.md, reports/*.md, frames/).
- Those videos are private study material. Never upload, publish or send them.
- Never copy their scripts, characters or shots. Story, characters and voice are always OUR OWN.
- Never say the channel's name in a voice-over or description.

**Start here: called with no word, topic or story?** (the user selected a folder and just called the skill, or said "make
all", "scan this folder"): go straight to "Batch mode: one Short per empty folder" in Mode 2. Do not ask for a word first.

Two modes share the look (world, characters, ink, lens, grade):
- **Story short** (the pipeline below, from "Setup" to "Readability traps").
- **English Unlocked cartoon Short**: see the section "Mode 2: English Unlocked cartoon Shorts" at the end. Its own
  rules replace the story rules marked (story) below: it HAS captions and cards, and it is Hinglish.

User rules that apply (story shorts):
- No captions or labels in the video. (story)
- English only. (story)
- Voice: one steady tone.
- Jokes are researched real facts.
- Standard mix: music +3 dB, SFX -6 dB, voice unchanged.
- Final export 2K vertical: 1440x2560, `--scale 1.3333`.
- An independent verifier (a fresh agent with no memory of the work) checks every look pass.
- Save after every step.
- "Just do it" once the script is approved.

## Setup (do once per Remotion project)
- Needs Node, Python 3, ffmpeg and a Remotion project with `@remotion/three`, `three`, `@react-three/fiber`, `@react-three/postprocessing`.
- Copy this skill's `scripts/*` into the project's `scripts/` folder. Every `scripts/...` command below runs from the project root.
- Paths in this file are relative to this skill's folder: `resources/bridge/` (world source), `resources/audio/` (sound code), `resources/references/` (style research), `resources/SCRIPT_example.md`, `resources/sandbox_index_example.tsx`.
- Copy `resources/audio/*` to `~/bridge-short/audio/` (or your own `<name>-short/audio/`) before step 8.
- Set `TEMP`/`TMP` to a folder on a big drive before any render (see Gotchas: Disk).
- The scripts contain the placeholder `your Remotion project`: replace it with the real project path.

## Pipeline
1. **Topic and facts.** Pick one surprising true story with a physical cause and effect (it should be visual), plus a simple everyday analogy that explains it.
   - Write the facts with their source at the top of `SCRIPT.md`.
2. **Script** (~3.7 words/s, 55-70 s). Beat formula from the bridge short:
   - **Hook:** the absurd fact in one line ("Seventy-four soldiers knocked down an iron bridge just by walking across it.").
   - **Setting:** year, place, pride.
   - **Action:** escalation over three or four beats, each a little bigger.
   - **Snap:** the moment it breaks.
   - **Deadpan double line:** "Luckily ... / Unluckily ...".
   - **Explanation:** one physics idea through an everyday analogy (the kid on a swing).
   - **Consequence:** the rule it created.
   - **Callback twist:** the ending.
   - Never describe on screen what the viewer already sees.
3. **Voice.** Record or generate `voice.wav`, then make its word timings `words.json` (any speech-to-text with word times).
   - Put them in the project folder, e.g. `~/bridge-short/voice/`.
   - Hand-fix the word timings. Everything is timed to words.json.
4. **Shot plan** in `story.ts`: copy `resources/bridge/` (the final bridge source, same as `src/videos/bridge/` of your Remotion project) to `src/videos/<name>/`, register a new composition next to `BridgeShort` in `src/Root.tsx`, and rename it.
   - `SHOTS`: id, a/b frames, light day/golden, crowd mode, `tau` story time.
   - `XFADE`: crossfades at place/time changes.
   - `FLASH_AT`: a white flash after the hook.
   - `CAMS`: per-shot keys `{f, dur?, cut?, s: f => {pos, look, fov, roll}}`.
   - `KICKS`: impact flip-shakes.
   - `DOF`/`dofAt`: lens blur per beat.
   - `FOREGROUND`: near framing props.
   - Every visual reaction lands 0-3 frames before its word.
5. **World.**
   - `lights.ts`: LIGHTS plus the LOOK sky/river/cloud palette per light.
   - `shade.ts`: two-tone shading and `untone()`.
   - `build.ts`: town, houses and Kenney CC0 kit props, recoloured, with sight-line culling of anything blocking a camera.
   - `paint.ts`: HD Canvas2D painted textures with seams painted in as dark tints.
   - `world.ts`: sky shader, fog = horizon colour, river, per-frame posing, sun frozen per shot and camera-relative.
6. **Characters.**
   - `toon.ts`: the Canvas2D `Pen` drawing API, 600x1000 design canvas, soles at y = 975, bean heads, stick limbs, plum variable-width outline, face library.
   - `cast.ts`: camera-facing billboards, crowds, effect cards, blinks, walk cycles. All billboards go on the `NOINK` layer.
   - `cardshade.ts`: cards lit by the scene light, no emissive.
7. **Post** (`Bridge.tsx` + `ink.ts` + `lensblur.ts` + `grade.ts`).
   - Composer order: ink → lens pre → lens main → bloom → NEUTRAL tone map → grade (MSAA 4).
   - Every pixel parameter scales with output height / 1920.
8. **Sound** (`~/bridge-short/audio/`: timeline.py, sfx_gen.py, sfx.py, music.py, instruments.py, dsp.py, mix.py).
   - Event table → synthesized SFX plus an original score ducked under the voice.
   - Output: mix.wav (48 kHz, exact length), stems and cues.md.
   - Lock the picture's time constants before the sound is made. Any later timing change means re-running the sound.
9. **Look checks.** Run `node scripts/bridge-stills.mjs out/<name>/x_ 100,400 0.5`.
   - Set `BRIDGE_ENTRY=src/sandboxes/<n>/index.tsx` to render a sandbox copy.
   - Make side-by-sides against reference frames (`resources/references/frames/`) with `python scripts/sbs_sheet.py out.jpg --ours ... --ref ...`.
   - Send them to a fresh, independent verifier agent (strongest model available): 1-3 images, a ≤200-word verdict.
10. **Final render.**
    - `npx remotion render src/index.ts <Comp> out/<name>/video.mp4 --codec h264 --crf 16 --scale 1.3333`
    - Mux with `-map 0:v:0 -map 1:a:0` (Remotion writes a silent audio track).
    - QA: `python scripts/short_qa.py final.mp4 out/<name>/qa shots.json` checks every frame for black, white, frozen and pop frames, plus loudness and sheets.
    - Fix anything it finds, then run a deep audit with a fresh verifier agent.
11. **Deliver.** Hand the final mp4 to the user, then write notes of what changed.

## Final look values (bridge after 4 verifier rounds; all in `resources/bridge/`)
Start every new short from `resources/bridge/` (copy to `src/videos/<name>/`): the look lives in these values, the
story lives in story.ts / build.ts layout / cast.ts roles. Verifier scores at the end: colour day 7, golden 5-6,
lighting 5-6, ink 6, textures 5-6, characters 7, depth 6-7, composition 6-7 (from 5/3/4/5/4/7/4/6 at the start).
- **Light presets** (`lights.ts`, sun camera-relative and frozen per shot):
  - day: az 75 / el 48, lit [1.58,1.5,1.33], shade [.30,.29,.36], lift [.05,.06,.11] (cool tint ONLY in shade), sky
    top #3e7fd2 → horizon #b8d0ec, fog = horizon, 25→300 m, uSat 1.08, ~15 % blue haze past 60 m.
  - golden: az 6 / el 7 (backlit low sun), key toward #FFB36B ×1.5, violet-blue shade (facade ≈ #444380), sky
    #ffc47c → #8a6f8a, peach fog only past 50 m, sun disc #ffcf9e + bloom, contact blobs + real card shadows.
- **Albedos** (`paint.ts`/`build.ts`): muted brick / cream / ochre / terracotta houses with plinth, cornice, sills,
  hoods, door step, chimney + pot, heights 7 / 8.4 / 9.8 m; warm grey/beige stone (saturation −35 % from "storybook");
  ochre wood deck C* ~51-58 with near-black seams; iron dark and desaturated. Never lemon, never lavender lit faces.
- **Ink** (`ink.ts`): #030303, 5.1 px near (6 m) → 3.3 px far (90 m) at 1080x1920, creases ×0.8 from 35°, depth
  jumps from 1 %, fog tint 0.3 only far; character cards on layer `NOINK` (they carry their own plum ink).
- **Lens** (`lensblur.ts` + `dofAt` in story.ts): cInf px at 1080: hook/river CU 15-16, close-ups 12-14, MS 10-12,
  park 7, golden sway 5, wides/aerials 0. Focus on the eyes of the front row.
- **Post** (`Bridge.tsx`): ink → lens pre → lens main → bloom (thr 1.0, int .5, 6 levels, radius .6) → NEUTRAL tone
  map → grade; MSAA 4. Film grain exists but is OFF (reference measures no grain; it quadruples the file size).
- **Characters** (`toon.ts`/`cast.ts`/`cardshade.ts`): bean heads h/w .94, plum ink #241726, eyes .26 W apart, no blush,
  14 expressions; adults 3.5 head-heights; walk bob 5 %, lean 1-7°, planted 0.8 m stride; blinks 0.5-2.3 s; tight
  contact shadow ~.5 under the feet + sun-direction tail by day; golden rim inner only (never an offset outer copy).
- **Camera** (`story.ts`): cuts on big jumps, smootherstep glides 18-40 f, every hold creeps (no static hold ≥4 f),
  flip kicks decaying over 7 f on impacts, 4-4.6° rolls, foreground props (`FOREGROUND`) in ~1/3 of shots.

## Look targets (measured from the reference; see resources/references/reports/)
- **Ink:**
  - World lines: about 3 px at 1080 wide, near-black #0b0a0c, nearly constant with distance. Silhouettes, depth jumps and normal creases only. No line on wall/floor joins or the horizon. Character cards are never outlined by the world ink.
  - Character ink: dark plum #201628-#2f1d28, thicker on the bottom/shadow side.
- **Colour:**
  - Day median luma ~.57. Non-ink p5 ~.23 (no crushed blacks). Lit chroma C* p90 ~55. Day sky top ~#5e93d9, horizon 1.28x brighter.
  - Golden: peach horizon #ffd08a, violet-blue shadows (never brown), backlit sun.
- **Depth:**
  - DOF on about 1/3 of screen time (CU, MS, inserts), cInf 10-16 px at 1080, focus on the eyes. Establishing and wide shots stay sharp.
  - Fog = horizon colour, 25→420 m day, 20→360 m golden.
  - Bloom only on HDR emissives: threshold 1.0.
- **Camera:**
  - Hard cuts on big jumps. Everything else is a smootherstep glide of 18-40 f, peak ≤ 25 px/f at 720p.
  - Every hold pushes in 0.15-0.35 %/f, with 0.6 %/f on punch words.
  - Rolls of 4-5°.
  - No hand-held float. Impact shakes flip sign every frame and decay over 7 f.
- **Characters:**
  - About 3.5 head-heights tall, legs 1.4 HH.
  - Stick limbs about 0.055 of head width, ink-dot hands.
  - Bean head (h/w ~0.93, narrower chin, pointier crown).
  - No blush or eye highlights. Faces at brightness ~.93.
  - Walk bob 3-7 %, lean 1-7°, planted feet.
  - Blinks every 0.5-2.3 s, lasting 4 f.

## Look-match loop (how the bridge look was reached; reuse for any "make it look like X" pass)
1. **Measure the reference first.** One analysis agent (or one pass) per topic (motion, depth, textures, characters, lighting, outlines, grade), each writing numbers, not adjectives, to `resources/references/reports/<topic>.md`. Shared brief: `resources/references/reports/CONTEXT.md`. Reports are the source of truth for every agent after.
2. **Sandboxes, one owner per file.** Copy the project folder to `src/videos/<name>_{cam,world,mat,char,post}` with entries `src/sandboxes/<n>/index.tsx` (same `index.tsx` as main, only the import path changed). Ownership used for the bridge:
   - cam: story.ts (camera keys, cuts, kicks, DOF table, foreground props)
   - world: world.ts, lights.ts, shade.ts, grade.ts (sun, sky, fog, river, colour, grade)
   - mat: paint.ts, build.ts (painted textures, buildings, props)
   - char: toon.ts, cast.ts, cardshade.ts (character drawing, posing, card lighting, fx cards)
   - post: ink.ts, Bridge.tsx, lensblur.ts (outline pass, composer, lens blur, bloom)
   Agents only edit their own files in their own sandbox and render stills with `BRIDGE_ENTRY=src/sandboxes/<n>/index.tsx node scripts/bridge-stills.mjs out/<name>/<n>/x_ <frames> 0.5`.
3. **Merge** with `python scripts/bridge_merge.py [cam,world,mat,char,post]` (backs main up to `backup/bridge_<time>/`, copies owned files only). Then `npx tsc --noEmit` (filter to the project folder), then **re-sync every sandbox from main** (`cp -f src/videos/<name>/* src/videos/<name>_<n>/`) before the next round.
4. **Verify** with a fresh verifier agent (strongest model available): side-by-side sheets (`python scripts/sbs_sheet.py out.jpg --ours a b --ref r1 r2`), score each area out of 10 (colour day / golden, lighting, ink, textures, characters, depth, composition) plus a numbered fix list with frame numbers. Map each fix to the file owner and send it back to that owner's agent (keeps its context). Bridge scores: round 1 5/3/4/5/4/7/4/6 → round 2 5/4/5/6/4/7/6/6 → round 3 see notes.
5. Contracts between owners live in exported constants (e.g. `NOINK` layer from ink.ts, `dofAt`/`FOREGROUND` from story.ts, `LIGHTS`/`LOOK` from lights.ts). Changing a contract means telling every owner that reads it.

## Gotchas
- Kenney nature-kit materials are teal: recolour them by material name in build.ts.
- Cameras end up inside houses: the sight-line culler in build.ts/world.ts removes anything blocking any camera ray.
- Ink in the same merged effect pass as DOF gets overwritten. Ink must be its own pass before the blur.
- Pixel-sized post parameters must scale with resolution: stills are at 0.5, the final at 1.333. R3F clamps dpr to ≥ 1, so `--scale 0.5` stills still render a 1080x1920 buffer.
- **Disk:** every Remotion bundle copies `public/` (~1.3 GB) into `the temp folder\remotion-webpack-bundle-*` and never deletes it. 60+ GB filled the system drive during the bridge passes and a render died with ENOSPC. Always render with `export TEMP='<big drive>/remotion-tmp' TMP='<big drive>/remotion-tmp'` (bridge-stills.mjs sets it itself) and ask the user before deleting old bundle folders in the shared the temp folder (auto mode blocks the sweep). <big drive>/remotion-tmp fills too (~500 folders / 110 GB after the 4 bridge rounds): when a project is finished and nothing is rendering, delete its `remotion-webpack-bundle-*` and `puppeteer_dev_chrome_profile-*` folders there.
- In JS strings write `"<big drive>/remotion-tmp"`, never `"<big drive>\remotion-tmp"` (`\r` becomes a carriage return).
- Remotion writes a silent audio track: mux with `-map 0:v:0 -map 1:a:0`.
- If a sub-agent can't write report files, ask it for a ≤150-word final message and save that yourself to `out/<name>/<n>/REPORT.md`.
- Scratch `.ts` files inside `out/` break `tsc`: name them `.txt`.
- 2K renders run ~4 fps (≈10 min for 67 s). Stills at 0.5 take 3-8 s each after a ~40 s bundle.
- Film grain at 2.5 % made the 2K file 910 MB instead of ~250 MB and will turn to mush on YouTube; the reference has none. Keep it off.

## Readability traps the verifier caught (check every new prop/shot for these)
- **A swing drawn as one rope that disappears behind the kid reads as a HANGING.** Always two ropes to a wide plank
  with the kid between them (`swingKid` in toon.ts), and a frame whose legs clear the arc (A-frame at each end).
- Props or flotsam closer than ~2 m to a lens become huge cut-off blobs at the frame edge. When a camera moves, re-check
  every prop near its new position (the river cameras moved into the floating hats).
- A foreground bush cut by the frame edge reads as a "green ball"; a foreground prop must be recognisable or gone.
- Flags: red + yellow star/diamond reads as Vietnam's. Use a period-correct flag (St George's cross for England 1831).
- Painted signs lit by a side sun go grey-blue and unreadable: give the sign face an unlit material.
- Golden rim light done as an offset outer copy turns every hat into a picture frame: inner rim only, head/torso only.
- Balcony/railing rails at chest height through characters: put the lens ~2.5 m up so rails cross legs, not torsos.
- Flat holds read as freezes in QA (frozen span ≥12 f): every hold needs a creeping push-in.

## Mode 2: English Unlocked cartoon Shorts (Hinglish word / phrase teaching)

One English word or phrase -> one 60-80 s vertical Short for the English Unlocked channel, in THIS skill's look,
told as a STORY (default since v2; the old lesson format still works):
hook (the story's climax stated as a fact with stakes + one curiosity line) -> 3-4 story beats built like the bridge
short (setup with a want and a rule -> escalation, each beat bigger -> snap: the word HAPPENS at the peak) -> freeze (the picture rewinds to that moment, freezes on the face, "इसे कहते हैं — obvious" + Hindi
meaning + one plain line) -> 2 examples that continue the story (consequence, then reversal: the word turns on someone new) -> quiz (2-3
options, thinking pause, answer + reason; it covers the common mistake) -> outro (one ironic callback line, recap
card, comment prompt, subscribe).
Every Short is DIFFERENT, like the 20 reference Shorts (`resources/references/reports/sheets.md`): pick one of eight
story recipes for the word (`english/script-format.md` > Episode recipes: mocked, loophole, caught, escalate, you,
fable, test, misunderstood), never the same recipe, protagonist type or main place twice in a row; a new town look
per Short (`town` seed + season, default from the word), 3-4 places of 24 (street, square, park, market, school, home,
office, station, chai, busstop, ground, library, clinic, sweets, and the indoor sets workspace, cabin, livingroom,
wedding, classroom, kitchen, bedroom, cafe, doctor, kirana: pick the one the story happens in; if the story happens
somewhere none of them fits (a salon, gym, temple courtyard, police station, rooftop, hospital ward, bank...), MAKE
that location in script.json `"rooms"` - see "New locations" below), story signs (`set: [{"name": "sign", "text": ...}]`),
a new face in a later scene, and a different camera angle every beat (wide, two, low, over, high, close; the planner
also rotates its cut-backs).
Why: in the lesson format (10 places, 10 casts, people standing and talking, the meaning only said) viewers could
not learn the word. Notebook-paper text cards explain each step (the word, the meaning, a plain line, the example sentence
with its Hindi, the quiz reason, a "याद रखो" recap); karaoke captions carry the narration. Clean and professional:
NO sound effects (voice + optional music bed only), NO floating symbols in the scene (ticks, crosses, !, ?, bulbs,
hearts, stars, zzz, thought clouds), NO speech bubbles (the captions show every line), NO decorative overlays (rings,
arrows, badges, flashes). Only physical things on a face (tears, food crumbs) are drawn; props are held in the hand. The voice, the word timing and the music bed are made by this skill's own copy of the English Unlocked
pipeline (`english/voice/`: scripts + music library, used as a library), so script format, Gemini TTS voice, MMS alignment, pacing and
captions behave exactly as in English Unlocked. Only the picture changes.

```
script.json (EU format + "cartoon" acting blocks)
  -> Gemini TTS (Google AI Studio key in <SKILL_DIR>/.env, 1 request, cached)
  -> MMS forced alignment (every word timed) -> pacing (fast Hindi, slow English, beats) -> caption lines
  -> cartoon.json (cards' cue times + each character's reactions resolved to spoken words) + narration.wav + music_bed.mp3
  -> Remotion engine (three.js town + characters + ink/lens/grade post + cards + captions + audio) -> <slug>.mp4 + 4 thumbnails
```

Files (in this skill): `english/eu_cartoon.py` (CLI), `english/engine/` (Remotion project source), `english/script-format.md`
(story format, segment types, acting fields), `english/examples/obvious-story.json`
(complete STORY example: copy its structure), `english/examples/burst-into-tears.json` (old lesson format).
The engine reuses `resources/bridge/` toon.ts, ink.ts, lensblur.ts, grade.ts, shade.ts, lights.ts, paint.ts,
cardshade.ts, build.ts unchanged (copied into the engine's `src/look/` on every run; edit look values there, in the bridge).

Rules for this mode (they replace the story rules marked (story)):
- Captions ON (karaoke, bottom third). Text cards explain (word, meaning, plain line, sentence + Hindi, quiz +
  reason, recap); no labels ("Example 1", "Common mistake", ...), no decorative rings / arrows / badges.
- Story first: the viewer must SEE the word happen before it is named (see `english/script-format.md` > story format).
- Language Hinglish, Indian accent (EU rules).
- This skill is self-contained: it never reads or changes another skill. Everything for this mode lives in `english/`
  here (`english/voice/` is the voice pipeline; keep its pacing / caption code in step with English Unlocked by hand
  if you want the two channels to match).
- Characters, places and jokes are our own. No real people, brands or logos in the scene.
- Every example is acted: the character does the thing on the exact word (see `english/script-format.md` > Acting rules).

### Folders (keep the user's folders clean)
- A short is ONE folder: `script.json`, `<slug>.mp4`, `thumb_1_word.jpg`, `thumb_2_question.jpg`,
  `thumb_3_mistake.jpg`, `thumb_4_story.jpg`, and `_work/` (TTS + alignment cache, voice, timeline, music bed, `stills/`).
  Nothing else is created there: no engine, no temp folder, no `stills/` or `thumbnails/` folder.
- Work INSIDE the word's folder (e.g. `D:/English Unlocked/Obvious/`, cd there, write `script.json` there): a folder
  named for the word IS the short (never `Obvious/obvious/`). From any other folder `build` makes `<slug>/` next to
  the script. `stills` / `render` / `thumbs` take the short's folder (default: the current folder).
- The Remotion engine is ONE shared folder for every short: `%LOCALAPPDATA%/cartoon-3d-short/engine`
  (`~/.cache/...` elsewhere; `CARTOON_ENGINE` or `--engine` to move it, e.g. to a bigger drive). Its temp files
  (Remotion bundles, Chrome profiles) live in `<engine>/.tmp` and are deleted before and after every run; only the
  current short's data stays in its `public/`. Never create `_cartoon_engine` / `_remotion_tmp` in a workspace;
  old ones from earlier versions can be deleted (ask the user first).
- Video + thumbnails render from ONE bundle (`engine/stills.mjs video`), stills from one bundle each run.

### Setup (once per computer)
- Needs Node 22+, Python 3.9+, ffmpeg, `pip install numpy torch torchaudio` (+ `cactus-compute huggingface_hub` for
  Shruti, optional: says what a misread TTS take really says), a Gemini key in `<SKILL_DIR>/.env`
  (copy `.env.example`; `GEMINI_API_KEY` in the environment also works), MMS
  model (~1.2 GB, asked before the first download).
- `python "<SKILL_DIR>/english/eu_cartoon.py" setup` makes the shared engine (Remotion 4.0.530, three 0.169,
  @react-three/fiber 8, postprocessing) and runs `npm install` there once (~2 min). Any command sets it up when
  it is missing; later runs only refresh its source files (seconds).

### Steps
1. **Inputs**: the word/phrase (the only thing to ask for, if it is missing and this is not batch mode). Everything
   else is decided automatically, never asked; whatever the user did say wins:
   - script: write it (or use theirs) and approve it yourself with the 6-point checklist + a clean `--dry` build;
   - music: pick it yourself after the script is written, by the story's mood (`python "<SKILL_DIR>/english/eu_cartoon.py" music`
     lists the library): funny / caught / mocked -> `curious`; warm, hopeful, success -> `inspire`; gentle, dreamy ->
     `wonder`; tense or scary -> `mystery`; big or heroic -> `epic`; `dark` only for a really dark word. Not the track
     of the last Shorts (`_work/build.json` > `music`, where it exists). Pass the track by NAME. "none" only if the user
     wants no music, or the library is empty (then say so in the report);
   - pace `dynamic`, voice `Bodi`.
2. **Script** `<word folder>/script.json` in the STORY format (`english/script-format.md`, examples
   `english/examples/obvious-story.json` (word, recipe "caught") and `burst-into-tears-story.json` (phrase,
   recipe "escalate")): hook, story x3-4, freeze, example x2, quiz, outro (+ literal / usage for phrases when the
   words mislead). First pick the recipe and invent the situation that SHOWS the meaning (cake on the face =
   obvious), build it backwards from the snap, then write the beats; run the 6-point checklist in script-format.md.
   Look at the last Shorts' script.json (`scan` lists what they used) so this one is different; do not ask.
   For every scene ask "where does this really happen?": the place must match the story (an office talk happens in
   `workspace` / `cabin`, a family scene in `livingroom` / `kitchen`, a wedding at `wedding`), never a street spot
   standing in for a room. If no ready-made place fits, describe a new one in `"rooms"` (New locations, below) and
   check it with `--dry` + `stills` before the TTS call. Add a `cartoon` block to every segment: place, shot, cast, props, walk-ins,
   reactions keyed to spoken words, a `cam: "close"` on the key reaction; the freeze names `replay` / `at` / `spot`.
   Do not stop to show the script or wait for approval: go on to the voice (stop only if the user asked to see it first). (Lesson format only if the user asks for it.)
   Free preview before any TTS: `build script.json --dry` (guessed timing, silent voice) then `stills`.
3. **Build** (in the word folder): `python "<SKILL_DIR>/english/eu_cartoon.py" build script.json --music <n|name|none> [--pace calm] [--voice Kore]`
   Healthy output: `[align] engine=mms: N/N words placed directly`, a paced length of 60-100 s, `[story] recipe: ...`, and no `!! cartoon cue '...' is not spoken` / `!! [freeze]` / story-order / story-shape (beats, hook length, repeated shots / places / faces) / `is not drawn` lines (fix the `on` word and rebuild: TTS and alignment are cached, so a
   rebuild takes seconds). `--force-tts` = new voice take.
4. **Look check**: `python "<SKILL_DIR>/english/eu_cartoon.py" stills --at segments` renders one still per
   segment at its key word plus `_work/stills/sheet.jpg` (all side by side; ~1 min). Look at the sheet: every card
   readable, characters big and not cut by a card, props in the hands, the right reaction on each example,
   Hindi renders (no boxes), the freeze still shows the right person at the right moment (cake on the face, the
   lie being told), the quiz still shows the answer + reason.
   `--at 1,6.5,12` for exact seconds. Fix framing with `shot` / `x`, timing with `on` / `delay`.
5. **Render**: `python "<SKILL_DIR>/english/eu_cartoon.py" render` -> `<slug>.mp4` (1080x1920, 30 fps, narration +
   ducked music) and 4 high-CTR thumbnails in the same folder (see "Thumbnails" below).
   `--scale 1.3333` = 2K. ~5-15 min for 85 s depending on the GPU (`--gl swangle` if Chrome has no GPU: much
   slower). `thumbs` remakes only the thumbnails; `--no-thumbs` skips them.
6. **Deliver**: path to the mp4, the 4 thumbnails (say which one you would upload first and why), and the English Unlocked metadata block (title
   `<WORD> Meaning in Hindi | ... | English Unlocked #shorts`, description, hashtags: same as the EU skill Step 5),
   plus duration, voice, music and pace used.

### Batch mode: one Short per empty folder
The user makes empty folders named for words or phrases (`Obvious/`, `Break the ice/`), selects the folder that holds
them and calls the skill. Every empty folder becomes one finished Short, made INSIDE that folder.
1. **Scan** (read-only): `python "<SKILL_DIR>/english/eu_cartoon.py" scan "<selected folder>"`. The selected folder is
   the path the user gave, else the current working directory. It prints:
   - `TO MAKE`: the empty folders, also inside group folders that hold only folders (`Words/`, `Phrases/`).
   - `UNFINISHED`: cartoon scripts with no video, from a stopped batch. Continue them first; keep their `script.json`.
   - `SKIPPED`: e.g. "New folder" (not renamed yet). Tell the user, never guess a word for it.
   - `EARLIER SHORTS`: the recipes, places and casts already used.
   Folders with files in them are never changed (except `UNFINISHED`). Nothing to make -> say so and stop.
2. **Go, with no questions.** Say in one line which words you are making and start at once. Calling the skill on the
   folder is the go-ahead for every Short in the list: scripts and music are approved automatically (Step 1 above).
   Music is picked per Short by its mood, and no track is used twice in a batch while unused ones fit.
   Fix an obvious spelling slip in a folder name in the script's `word` and report it; never rename the folder. If a
   name is not a word or phrase at all (`Old videos`), leave it out and say so.
3. **Plan all of them together**: one line per word with recipe, hero, main place, town season and the situation that
   shows the meaning. Neighbours in the list, and the first one against the newest of `EARLIER SHORTS`, must not share
   a recipe, hero type or main place.
4. **Make them one at a time, each to the end** (so a stop leaves finished Shorts, not half-made ones). Stay in the
   selected folder and pass paths; for each `<folder>`:
   - write `<folder>/script.json` (Step 2 above, same checklist and quality as a single Short: no shared template text);
   - `build "<folder>/script.json" --dry`, fix every `!!` line, then `build "<folder>/script.json" --music "<track picked for it>"`;
   - `stills "<folder>" --at segments`, look at `_work/stills/sheet.jpg`, fix what is wrong;
   - `render "<folder>"` in the background (5-15 min), then check the mp4 and the 4 thumbnails.
   Never run two `stills` / `render` / `thumbs` at once: they share one engine and delete each other's files. While one
   renders, write and `build` the next script.
5. **Errors**: one Short failing does not stop the batch. Retry once, note it, go on to the next. If the Gemini daily
   quota or the key is the problem, stop the TTS calls, finish the Shorts whose voice is already made, and say which are
   left: calling the skill on the same folder again continues from there.
6. **Report** at the end: a table (word, folder, length, recipe, music, best thumbnail, status), the metadata block for
   each Short (Step 6 above), then skipped and failed folders with the reason.

### New locations (when the story needs a place that does not exist)
Describe it in script.json, no code: a top-level `"rooms"` object, name -> spec, then use the name as a segment's
`place`. The engine builds it like the ready-made sets: a painted back wall (colour, lower band, pattern, windows with
a city or dusk view, a sign across the top, photo frames, a clock, painted shelves of goods / books / jars), side walls,
a floor, and 3D props from the prop kit placed just behind the cast. `"walls": false` makes an open-air place (stone or
lawn ground, trees behind, the sign on two posts). Full field list + prop kit: `english/script-format.md` > New
locations. Steps:
1. Name it after the story place (`salon`, `gym`, `thana`, `rooftop`); not the name of a ready-made place.
2. Give it 1 colour idea (wall + lower band), the floor that place really has, a sign that names it, and 5-10 props
   that make it obvious at a glance (salon: mirrors + tall chairs + a counter with jars; gym: `box` weights + `bench`
   + `mirror` + posters). Keep the middle (x -1.5..1.5, z > -4) free: the cast stands there.
3. `build script.json --dry`, then `stills --at <a time in that scene>`: check the place reads in one look and nothing
   hides a face. `!! place '...' does not exist` / `unknown prop` lines in the build mean a typo.
4. Only if the kit cannot show it (a special object the story turns on), add a prop or a whole set to
   `engine/src/eu/rooms.ts` (a PROP_KIT entry, or a set function + ROOM_SPOTS + the `Place` type in data.ts + the
   PLACES / PROP_KIT lists in eu_cartoon.py), run `setup` to copy the engine, and check it with stills. If a described
   room turns out useful for many stories, promote it to a ready-made set the same way.

### How it looks (change it here, not in generated files)
- `engine/src/eu/stage.ts`: the town (street, pavements, bridge-short houses, trees, lamps), one spot per place
  (`SPOTS`, 14 places, each with its sign + main prop just behind the cast so it reads in medium shots; `spotOf`
  also finds the indoor sets of `rooms.ts` and the rooms a Short describes), its
  dressing, the per-Short look (`townOf`: seed -> house row, facade styles, tree/lamp rhythm; season -> leaf colours),
  story signs (`set` "sign"), sky/fog/sun from `lights.ts`, character cards (+ tears / crumbs on faces).
- `engine/src/eu/acting.ts`: default cast per segment type, reactions (face, small hop, shake, wave, props), walks,
  camera rigs per shot size (`RIGS`: distance, height, lens, blur) and the SHOT PLANNER (`planSegment`): every
  segment is cut into 2-4 s shots that move through the 3D town. A new place (or the story's start after the hook)
  opens on an establishing shot (high, wide, angled 40° down the street, craning down into the scene in ~2 s); a
  strong reaction gets a close-up on that person, then a cut back from the other side; no shot holds > 4.6 s; every
  shot orbits slowly around its subject (12-26°, so houses, trees and lamps slide past in depth) and pushes in;
  card-heavy segments (quiz, outro, intro, meaning, usage, synonyms) get a slow lateral track that cuts to
  the opposite angle halfway when the scene is longer than 6.5 s (the quiz cuts exactly on the answer). The sun is fixed to
  the scene, so shadows stay put while the camera moves. A gentle push on key words, a soft shake on `kick`.
- `engine/src/eu/cast.ts`: the cast's outfits (Indian everyday characters drawn with toon.ts), props (drawn IN the right hand through toon.ts `Hold`), tears / crumbs.
- `engine/src/eu/freeze.tsx` + `data.ts` `sceneTime()`: the freeze (the picture's time runs backwards to the story
  moment, holds, zooms into the face; light cool tint while it runs back, soft dim; nothing else drawn).
- `engine/src/eu/cards.tsx`: the text cards per segment (tight 1.25 line height; the word / phrase cards use
  `WordLines`: one line, or two balanced lines for long phrases, sized to fill the card - no empty bands), drawn as taped slips of ruled notebook paper in Kalam handwriting with a
  highlighter. The freeze / meaning card is the ONE full-screen page (the picture blurs behind it); no small where / when
  or literal chips. They slap in, unfold, flip or drop, and leave torn, peeled, in strips or folded: smooth, never crumpled,
  HUD (progress bar + small channel pill only).
- `engine/src/eu/thumbs.tsx`: the 4 thumbnails (below).

### Thumbnails (4, made at the end of every render; `thumbs` remakes them alone)
Built for click-through: ONE big expressive face in a tight close-up with a blurred background (its own camera,
`CamOverride` in acting.ts), 2-4 huge words, strong contrast (navy / red pen on light paper, saturation
+22 %, soft vignette), a curiosity gap or a visible contrast. Faces come from the Short: `thumbMoments()` scores every acted
reaction (pained / tears 10+3, shock 9, laugh 8, dazed 7, nervous 6 ...) and the 4 designs pick their faces
together: never the same moment twice, preferring a new person (+6), a new scene (+3) and a new expression (+2), so
even a Short with one expressive hero gives 4 different pictures.
Same notebook look as the cards: ruled pages torn along the edge, taped slips, Kalam handwriting, highlighter, red and
green pen. Every text is measured and broken into the lines that let it be written biggest (`layout()`), so a single
word and a long phrase both fill the paper.
1. `thumb_1_word.jpg` word + face: the word highlighted in yellow on a torn page, the Hindi meaning in red pen on a
   yellow taped note, the strongest face below.
2. `thumb_2_question.jpg` curiosity: a yellow torn page with "WORD" + "का सही मतलब?" underlined twice in red pen, over a
   shocked / confused face (another person).
3. `thumb_3_mistake.jpg` wrong vs right, like a checked notebook: headline in red pen, the wrong one crossed and struck
   out, the right one ticked and highlighted green (from the mistake or the quiz).
4. `thumb_4_story.jpg` before / after: the picture torn across; the mistake face with the hook line on a white slip on
   top, the happy face with "WORD / = meaning" on a green slip below.
Override the texts in script.json `"thumbnail"`: `title`, `meaning`, `question`, `mistake_title`, `hook` (top of
4), `after` (bottom of 4). Check all 4 before delivering: faces fully in frame and not covered by text (a slip may touch the hair).
Keep `hook` and `mistake_title` under ~22 characters: short lines are written much bigger.

- `engine/src/eu/captions.tsx`: karaoke captions (navy Kalam on a slightly tilted cream paper strip; a yellow
  highlighter swipes under the spoken word, upcoming words wait faint).
- Layout: the key card in the top band (y ~190-480), characters' heads ~y 600 and feet ~y 1500 in medium shots
  (captions sit over their legs, centred ~1490), nothing else in the bottom ~350 px (Shorts UI).
- Camera: never a flat front-on view of a wall; angled, moving shots that show the street in depth (see the
  shot planner above). Script control: `cam` on a reaction forces a cut to that person; `"camera": "still"` on a
  segment's `cartoon` keeps the old fixed framing.
- Motion (calm, professional): hard cuts between segments (no flashes, no pop-ins: people are already there),
  idle sway and breathing, a light squash on a face change, small hops / shakes / waves, walk-ins; cards move
  like real paper (see cards.tsx above), smoothly; captions highlight the spoken word in yellow (no bounce); creeping
  push-in, a 4 % push on the key word, a soft shake only where the script says `kick`.

### Gotchas (mode 2)
- Golden light is backlit and dark: use it for one emotional example at most, never for the hook.
- A numeric `on` counts from the cut to the scene (`0` = first frame): use it for states that must already be
  there (cake on the face, a held plate) when the scene starts.
- Nobody pops in at a cut; use `enter: "left"` for someone who walks in.
- `on` words must be spelled as in `text` (Devanagari for Hindi words). Similar words ("bursts" / "bursting") are
  matched exactly first, then by ending, searching after that person's previous reaction.
- A cached TTS take (`_work/tts/`) only matches if the TTS model, voice and style are unchanged;
  otherwise the first build makes one TTS request.
- Remotion bundles copy `public/` into the temp folder on every run; the CLI points TEMP at `<engine>/.tmp` and
  empties it after each run, and keeps only the current short in `public/eu/`.
