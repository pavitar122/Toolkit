---
name: jigyasa-promo-short
description: Makes a 50-75 second vertical Hindi YouTube Short that promotes an existing Jigyasa (जिज्ञासा) long video, built ONLY from that video's own 16:9 images and clips (no image or video generation, no Flow credits). Give it a topic and the footage folder (e.g. "Kailash mountain", D:\Jigyasa\Kailash\_dk\flow). It reads the main video's narration per scene, picks one story thread, writes a gripping Hindi mini-story with a hook and a cliffhanger that points to the main video, makes a new Gemini TTS voiceover, plans shots from the voice timings, reframes the 16:9 footage to 9:16 (crop / pan / blurred fit) and edits it with shortkit in the jigyasa-facts-short look. Use whenever the user asks for a promo / teaser / related / companion Short for a Jigyasa video, "a Short from my video's clips and images", "a Short to get views on my main video", or gives a topic plus a footage path (…\_dk\flow); also to make another promo for the same video or re-render one.
---

# Jigyasa promo Short (main video's footage → Hindi story Short that sends viewers to the main video)

**TK** = `python "{KIT}\shortkit.py"`. **PREP** = `python "{KIT}\skill\jigyasa-promo-short\scripts\prep_vertical.py"`.
**INV** = `python "{KIT}\skill\jigyasa-promo-short\scripts\inventory.py"`. **FACTS** =
`{KIT}\skill\jigyasa-facts-short\references\` (this Short's voice, look and music are exactly that skill's: read only
the sections named below). Every TK command you need is written here or in FACTS (`TK -h` prints the rest): never
open `shortkit.py`. This skill's source lives in `{KIT}\skill\jigyasa-promo-short\`; change it there and run
`TK install` (never edit the installed copy). Run long commands in the background. Don't re-read files you wrote.

## Inputs and folders
- **DATA** = the footage folder the user gives (e.g. `D:\Jigyasa\Kailash\_dk\flow`): `<id>_a.jpg`, `<id>_b.jpg`,
  `<id>_clip_raw.mp4`, all 16:9. Missing or empty → ask for the right path.
- **MAIN** = the main video's project folder: the folder above DATA holding `documentary.json` (scene id →
  narration + prompt), `*.hi.srt`, `YouTube_upload.txt`; for `..\_dk\flow` it is two levels up.
- **PROMO** = `MAIN\promo_short\` (if it already holds a finished Short, use `promo_short_2\`, `_3\` ...: a new
  thread, never overwrite). Inventory in `PROMO\_inv\`, everything shortkit uses in `PROMO\short\`.
- `MAIN\promo_used.txt` lists footage earlier promos used (`<file> <promo folder> <thread>` per line).

## Hard rules
- **No generation**: never open Google Flow, never make images or clips with any tool. Only the files in DATA,
  reframed by PREP. Voiceover is the only thing made new.
- Facts only from the main video's narration. The Short tells one thread and leaves the big answer to the main video.
- Look, logo, captions, music, voice: the same as jigyasa-facts-short (below). Only `LOGO_CENTER` differs.

| step | output | read |
|---|---|---|
| 1. Inventory of the footage + main narration | `PROMO\_inv\inventory.md`, `inv_sheet_*.jpg` | — |
| 2. Thread + Hindi story script | `short\script_hindi.txt` | `references/story.md` |
| 3. Voiceover (Gemini TTS) + timings | `short\voiceover_hindi.wav`, `short\_work\transcript.txt` | FACTS `voiceover.md` → "Files and voiceovers" (Hindi only) |
| 4. Shot plan from the voice timings | `PROMO\shot_plan.md`, `short\prep.json` | `references/shotplan.md` |
| 5. Reframe 16:9 → 9:16 | `short\*.jpg`, `short\clip_N.mp4`, `_work\prep_sheet.jpg` | `references/framing.md` |
| 6. Edit with shortkit (facts look) | `short\Final_Short_hi.mp4` | FACTS `edit.md` + overrides below |

## 1. Inventory
```
INV "<DATA>" "<PROMO>\_inv"
```
Read `inventory.md` (each id: chapter, files, main-video narration, prompt, earlier use) and view the sheets
(`inv_sheet_N.jpg`: images 1 cell, clips 3 cells: start/mid/end). No documentary.json → the sheets and
`prompts.txt` / the `.hi.srt` tell what each id shows. Note the main video's title from `YouTube_upload.txt`.

## 2. Thread + script
Pick the thread and write the script per `references/story.md`; show the thread (1 line) and the script in chat,
then go on (don't wait unless the user asked to approve scripts).

## 3. Voice
Save `short\script_hindi.txt`, then the Hindi TTS command from FACTS `voiceover.md` "Files and voiceovers" (Hindi
only, no English script; voice Bodi, same
style line, same key file and quota handling). Duration must be 48.7-73.7 s (trim/add lines and remake with
`--fresh --force` if not). Then `TK analyze "<PROMO>\short"` once for `_work\transcript.txt` word timings.

## 4-5. Shot plan → reframe
Build `shot_plan.md` from the word timings and the inventory (`references/shotplan.md`), write `prep.json` from it,
run PREP and check `prep_sheet.jpg` (`references/framing.md`). Then `TK analyze "<PROMO>\short"` again (now it
sees the footage: scene ranges + inventory in `short_config.py`).

## 6. Edit = FACTS `edit.md`, with these overrides
Follow FACTS `edit.md` completely (music: `TK music ... auto`, `short_config.py` fields, SHOTS rules, captions,
build, rename to `Final_Short_hi.mp4` / `Thumbnail_hi.jpg`, checks), except:
- A promo is always FACTS `edit.md` **one-language mode** in Hindi (`facts` look, no `--each`, no English Short),
  unless the user asks for an English promo too.
- `LOGO_CENTER = [960, 1780]` (= the prep anchor; never None here). `LOGO = "ai_verse_logo.png"`, `LOGO_SIZE = 190`.
- Music: `TK music "<project>\short" auto` once the promo script is written: it picks the track that fits this mini-story's taste (FACTS `edit.md`, Music); check the printed taste fits. Never the dockit india\ tracks (banned; not in shortkit's library, the auto pick skips them).
- Open on video: the first ~3.4 s are only clip rows (0.8-1.6 s each); `build` warns `hook: ...` otherwise. Keep
  `HOOK_FX` unset (title slam-in, top shade, punch-in cuts in the hook).
- `TITLE`: line 1 the subject (≤ 14 letters, "KAILASH" / "कैलाश"), line 2 this thread's Devanagari hook.
- SHOTS sources are the PREP outputs: photos `"h02b"`, clips `"1"`, `"2"` ... A `pan` clip is one shot: `src_start 0`,
  `src_len` = its length (analyze may list false scene cuts inside a pan; the "crosses scene cut" warning for a
  pan clip can be ignored, for a real clip it cannot). Zoom on pan/fit outputs: 1.00→1.05 at most.
- The last shot (under the CTA) is the most cinematic wide of the subject; `CLIMAX` = the turn / half-answer line.
- Must print ALL CHECKS PASSED; check `verify_sheet.jpg`'s first frame (title in real letters, no □) and a caption
  frame, and that no subject is cut in half by the reframing.

## Finish
Append every DATA file used to `MAIN\promo_used.txt` (`<file> <promo folder name> <thread>`), so the next promo
picks fresh footage.

## Report (short)
Video path + duration, thread, music (+ credit line), how many stills / clips / pans, thumbnail headline, a YouTube
title (Hindi + English keywords, ≤ 70 chars, different from the main video's), a 2-line description with the music
credit and 5 hashtags (#Shorts #Jigyasa ...), and the upload tip: in YouTube Studio set this Short's **Related
video** to the main video (that makes the "लिंक नीचे" CTA true) and pin a comment with the main video's title.
Weak spots (soft upscales, a thin part of the footage).

## Another promo / another video
"one more for the same video" → next `promo_short_N\`, a different thread and hook, prefer unused footage.
Another video → the new DATA path, from step 1. Never reuse hooks or scripts.
