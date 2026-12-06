---
name: jigyasa-documentary
description: >-
  Makes a Hindi story documentary (2–20 min, fast or medium pace) for the Jigyasa (जिज्ञासा) channel in the theme the user names: itihaas (parchment manuscript, gold highlights), noir (cinematic, muted colour, letterbox, red words), archive (newspaper-clipping explainer) or expedition (explorer's map journal, polaroids). Asks topic, theme, length and pace; writes a story-first Hindi script with the best of three hooks; gives the narration and AI Studio settings for a hand-made voiceover (no API); transcribes it, then writes a Google Flow Agent master prompt timed to it (or reuses a <video>\_dklow folder); renders with Remotion plus Hindi subtitles, thumbnails and YouTube text. Use for any Jigyasa documentary / long story video in any of these styles (history, manuscript, noir, true crime, mystery, explainer, newspaper, journey, travel diary), or to re-edit / re-render / re-theme a project with a documentary.json.
---

# Jigyasa documentary: a story in the theme the user picks (Flow + hand-made AI Studio voice + Remotion)

**DK** = `python "{KIT}\dockit.py"` (run with no arguments for all commands; it prints Hindi in
UTF-8 on its own). Quote every path: project folders have spaces and Hindi.
Read **both** guides before writing: [the story guide]({KIT}\guides\itihaas_story_guide.md) (story,
hooks, pace, the scene elements: this skill's rules; each theme's look for each element is in **Themes** below) and
[the channel script guide]({KIT}\guides\jigyasa_script_guide.md) (Hindi writing rules, topic bank).
Brand settings (name, intro, voice): `{KIT}\brands\jigyasa.json`. Run `DK doctor` first.
A finished example: `D:\Jigyasa\Ancient India Itihaas\documentary.json` (fast pace, 1:51, no chapter cards).

## Themes (the user names one; everything else in this skill is the same for all four)
`<theme>` below is the theme's name, `<skin>` its `skin` value. Every step that differs by theme says so.
| theme (user may say) | `<skin>` | look | `transition_cycle` |
|---|---|---|---|
| **itihaas** (manuscript, parchment, history) | `manuscript` | parchment, plates, typed ink text, gold highlights, ink fact slips, gold frame, warm grade | `["ink","page","burn","ink","fade","page","blur","ink"]`: ink blot, page turn and film burn |
| **noir** (cinematic, dark, thriller, true crime, film) | `noir` | dark film pages, a thin-framed film plate, white typed text with red highlight words, white stamps, big white fact numbers, letterbox, grain + flicker, moody colour grade (never black-and-white) | `["fade","blur","burn","fade","flash","blur","fade","burn"]`: dissolves, blur, film burn, a camera flash |
| **archive** (explainer, newspaper, clipping, collage) | `archive` | newsprint pages, torn-clipping plates with tape, typed text, yellow highlighter + red underline, headline fact clippings, halftone and a light desaturated grade | `["page","slide","wipe","page","fade","slide","blur","page"]`: page turn, slide, wipe |
| **expedition** (journey, travel diary, map, explorer) | `expedition` | map-paper pages with a lat/long grid, polaroid plates with tape, hand-written typed text, tape notes, sticky-note facts, compass, warm grade | `["page","burn","ink","fade","page","blur","burn","ink"]`: page turn, film burn, ink blot |

**Which theme**: the one the user names (any word in the first column). None named → ask in Step 0, with the four
look sheets and a suggestion from the topic: ancient India / history told as a story → itihaas; mysteries,
disappearances, cold cases, haunted or tragic places → noir; history or science explained step by step → archive;
places, mountains, lost cities, migrations, voyages → expedition. An existing project → its `documentary.json`
`"skin"` (manuscript = itihaas). Switching theme on an existing project: `"skin"` and `"transition_cycle"` from the
table (+ the archive row below) → `check` → `still` → `build`; no new voice or images needed.

**The scene elements in each theme** (Step 2.4; pattern interrupts every 2–3 scenes, story guide §5):
- **itihaas**: `"layout": "plate"` + `page` on every 3rd–4th scene (the image as a framed plate, the page typed in
  ink beside it); `page` ribbons; `note` (place · year) when the story moves; `fact` + `fact_at` → an ink fact slip.
  Highlights are gold.
- **noir**: `"layout": "plate"` + `page` → the image in a thin white film frame on black, the `page` typed beside it in
  white under a red "फ़ाइल" rule (every 3rd–4th scene); `page` on a full scene → white typed words low in the frame;
  `note` → a white place · time stamp bottom-left with a red rule ("राजस्थान · 12 मई 1825 · रात 2:14"); `fact` +
  `fact_at` → a huge white number with a red line and a low boom. Highlight words turn red with a red underline.
  The picture stays in colour (muted and moody): never ask for black-and-white images.
- **archive**: `"layout": "plate"` + `page` → the image as a torn newspaper clipping taped to newsprint, the `page`
  typed beside it under a "समाचार" rule (every 3rd–4th scene); `page` on a full scene → a torn newsprint strip at the
  bottom; `note` → a dateline scrap ("हड़प्पा, 1921") with a red rule; `fact` + `fact_at` → a "ताज़ा खुलासा" headline
  clipping (big headline number, highlighted sub-line). Highlights are yellow highlighter + red underline.
  Also set `"paper_sfx": false` (paper / crackling sounds off) in `documentary.json` right after `DK new`.
- **expedition**: `"layout": "plate"` + `page` → the image as a taped polaroid on map paper, the `page` hand-written
  beside it under "डायरी से" (every 3rd–4th scene); `page` on a full scene → a masking-tape strip at the bottom;
  `note` → place · coordinates on tape ("30°28′N 79°30′E · रूपकुंड"); `fact` + `fact_at` → a yellow sticky note.
  No dotted route or map line is drawn on screen (any `route` in an old documentary.json is ignored). Highlights are
  a yellow marker + red pencil underline.

## Reference images (what each theme must look like)
In `{KIT}\skill\jigyasa-documentary\references\<theme>\` (`itihaas`, `noir`, `archive`,
`expedition`; also next to the installed SKILL.md):
| file | shows |
|---|---|
| `look_sheet.jpg` | 8 labelled frames: hook note, plate + typed page + highlight, ribbon, title page, note after the title, a second plate, a fact, a later ribbon |
| `note.jpg` · `plate.jpg` · `ribbon.jpg` · `title.jpg` · `fact.jpg` | each element full size (1280×720) |
| `thumbnails.jpg` | the 5 clickbait thumbnail types (Step 6) |
- **Step 0:** show the user the chosen theme's `look_sheet.jpg` (open it, or send it as a file; Antigravity: a Markdown
  image with its file:/// path) so they see the look before anything is made. No theme chosen yet → show all four
  sheets, labelled with the theme names.
- **Step 5:** LOOK at your stills next to the theme's references: same placement, sizes and colours, text on the
  page / strip and readable, the highlight on the spoken word. Anything that differs is a bug to fix before the final
  build.

## House look (written by `DK new --skin <skin>`; don't ask)
| key | value | effect |
|---|---|---|
| `skin` | `"<skin>"` | the theme's look (**Themes**) |
| `chapter_cards` | `false` | no chapter cards: one chapter runs straight into the next (the script's bridge line carries it) |
| `progress` | `false` | no progress bar at the top |
| `bells` | `false` | no bell on cards, facts, the title or the subscribe pop-up (the text always types silently: no typing sounds) |
| `transition_cycle` | the theme's row in **Themes** | the theme's transitions, in turn |
| `transition_volume` | `0.6` | transition sounds at 60 % |
| `paper_sfx` | archive only: `false` | no paper / crackling sounds (set by hand after `DK new`) |
| `captions` | `false` | nothing burned in; the Hindi `.hi.srt` is written for upload |
| (transcription) | always local | word timing: the script is force-aligned to each recording by the MMS aligner on this PC (~1 s per second of audio, no internet after its one-time model download, no API key, no quota); where the voice does not read a scene, Shruti (local speech-to-text) shows what it really says; no Whisper, there is no online option |
| `subscribe_at` | `[0.42, 0.7]` | subscribe pop-ups after the hook, never inside it; DK moves each one to the nearest clear moment (top-left over a full picture with no place stamp, bottom-right on a plate page, never over a fact) |
| `title_sec` / `outro_sec` | `3.4` / `7` | the ink title page, the end screen |
| (look) | automatic | the comment question and the end screen are drawn in the skin's own paper and type, and the music bed has its dead stops squeezed so there is no silent hole on the title page |
| `music_mood` | `"auto"` | leave it: every track is picked by the taste of the script, chapter by chapter (dark chapter → dark track, uplifting ending → uplifting track); the skin's `music_bias` only nudges it. Pin mood folders (`["epic", "india"]`) only if the user asks for a kind of music |
The user can switch any of these back for one video in its `documentary.json` (e.g. `"chapter_cards": true` brings the
scroll chapter cards back, `"bells": true` the bells, `"progress": true` the bar).

## House voice (always, both paces; don't ask)
The voiceover is always a human YouTube storyteller: energetic but conversational, with real breaths. The toolkit's
own pace delivery (fast `max_pause` 0.2) sounds robotic to the user, so right after `DK new` overwrite it in
`documentary.json` with the row for the chosen pace. Use only these two; there is no other tone.
| pace | `max_pause` | `voice.style` (copy exactly) | words per scene |
|---|---|---|---|
| **fast** | `0.5` | `"इसे एक जोशीले लेकिन इंसानी, बातचीत जैसे YouTube कथावाचक की तरह पढ़ें: हर वाक्य के बाद हल्की साँस जितना ठहराव, '…' पर एक पल रुककर रहस्य बनाइए, चौंकाने वाली बात से ठीक पहले छोटा सा विराम, फिर ज़ोर देकर बोलिए। जल्दबाज़ी नहीं, लेकिन ऊर्जा बनी रहे।"` | 12–16 |
| **medium** | `0.7` | `"इसे एक गहरे, शांत लेकिन इंसानी, बातचीत जैसे YouTube कथावाचक की तरह मध्यम गति से पढ़ें: हर वाक्य के बाद एक साँस जितना ठहराव, '…' पर रुककर रहस्य बनाइए, चौंकाने वाली बात से ठीक पहले विराम, फिर धीमे लेकिन ज़ोर से बोलिए। सुनने वाले से बात करते हुए, जैसे कोई कहानी सुना रहा हो।"` | 16–20 |
```json
"max_pause": 0.5,
"voice": {"style": "<the row's text>"}
```
- Keep `voice_speed` at the pace default (never slow the voice to fill time).
- The pauses add time: write **~10 % fewer words** than the `DK new` target.
- Put `…` in the text where the voice should stop: before every reveal, after a place/date opener, and in the
  middle of a twist ("कोई सबूत ही नहीं मिला" is preceded by "…"). About one `…` in every 2 scenes.

## House story format (always)
The model is `D:\Jigyasa\Door to Hell (Turkmenistan) – 1971 से लगातार जल रहा गड्ढा\documentary.json` (fast, 11:09,
9 chapters, expedition theme; the story format is the same in every theme): read its hook and two chapters before writing.
- **Hook** (4 scenes): the shocking image in one line ("…ज़मीन में एक गड्ढा, जो पचपन साल से…नहीं बुझा") → its name
  / scale → the mystery → the promise ("आज जानिए इसका पूरा सच… नीचे क्या मिला, और…").
- **Chapters** of 12–16 scenes with short Hindi titles that tease ("कहानी में छेद", "नरक में उतरा इंसान").
  Open each chapter on a concrete anchor (a date, a place, a person: "नवंबर, दो हज़ार तेरह।").
- **End every chapter on a question or a cliff line** that the next chapter answers ("लेकिन आखिर उन्होंने… क्यों
  चुना?", "असली चौंकाने वाली खबर तो तब आई…").
- **Talk to the viewer**: "सोचिए…", "आप क्या सोचते हैं…"; short sentences, one idea each.
- **A chapter that questions the famous version** (the disputed date, the legend vs the record), so the video is the
  one that tells the real story; say plainly what is disputed ("कहानी के मुताबिक", "माना जाता है").
- **Order**: the place → the famous origin story → why it happened → the holes in the story → being there → the
  person who went in → the discovery → where it stands today, ending with a callback to the hook and the comment
  question as the last line.

## The turns (always this order: narration first, the Flow prompt only after the voice is transcribed)
1. **First prompt** (topic, maybe the theme) → Step 0 questions → Step 2 story + hooks → the user's OK.
2. **Narration hand-off, stop**: write the script (`documentary.json`), run `DK narration` and give the user ONLY the
   narration (`narration.md`, Step 3) and where to put each chapter's voice file. **No master prompt yet**: the images
   are planned on the real voice timing. Then end the turn.
3. **"voice ready"** (the user has dropped the `Chapter_<N>.wav` files in `_dk\tts\`): `DK tts` → `DK timing`
   (transcribes every chapter) → **Step 3 B: analyse the transcript** and fit the scenes and prompts to it → `DK timing`
   again if scenes changed → `DK master` (Step 4 B) → hand off `master_prompt.md` with its timing map and where to put
   the downloads. Then end the turn. (Reusing footage: pick the images on the timing (Step 4 A) and go straight on to
   turn 4's steps without a stop.)
4. **"assets ready"** (the Flow downloads are in `_flow\`): process everything straight to the final video without
   stopping: `DK assets` (+ picks) → Step 5 check, stills, build → Step 6 thumbnail/text → Step 7 report. Stop only
   for files that are missing or rejected, naming them.

## Step 0 — Ask first, then wait for the answers
Skip a question the user already answered (e.g. "noir documentary on Kuldhara, 8 min, fast").
1. **Topic** (suggest 3 story-shaped topics from the topic bank if the user has none: a place, a people, one night, one object).
2. **Theme**: itihaas, noir, archive or expedition (**Themes**). Not named → show the four look sheets and suggest one for the topic. Named → show that theme's look sheet.
3. **Length** in minutes (2–20).
4. **Pace**: **fast** (~5 s scenes, energetic storyteller with breaths) or **medium** (~8 s scenes, calm storyteller
   with longer breaths); both use the House voice and House story format below. Show the
   pace table from the story guide in two lines. Default fast for ≤ 5 min, medium above.
5. **Footage**: new images and clips from a Google Flow Agent master prompt that the user runs (default), or reuse an existing folder the user names
   (e.g. `D:\Jigyasa\<video>\_dk\flow` with `sNN_a.jpg` images (older projects also `sNN_b.jpg`) and `sNN_clip_raw.mp4` clips, or
   `<video>\images` + `<video>\clips`). Reusing costs no credits.
6. **Animated clips** (new footage only, optional): Veo 3.1 Lite, 8 s, 10 Flow credits each. Ask **how many credits
   to spend on clips** (0 = no clips) and say how many clips that makes (credits ÷ 10, rounded down, e.g. 250 credits =
   25 clips). There is no cap on the number of clips: the budget alone sets it; never exceed it. Pass it to `DK new
   --clip-credits <N>` (stored as `"clip_credits"`; `DK master` refuses more clips than it buys).
7. **Voice** (optional): the brand voice is `Charon` in Google AI Studio; the pace sets the delivery. Another voice → `"voice": {"speaker": "<Name>"}` (`DK voices` lists the 30; the user can hear them in AI Studio). The user makes the voiceover by hand (Step 3).

## Where the project goes
The project is saved in **the folder the user has open**; tell the user the path before starting:
- The open folder already has a `documentary.json` → it is that project: continue it, don't run `DK new`.
- It is empty or holds only unrelated files → use it as it is.
- It holds other projects, or it is the Toolkit folder itself (`{KIT}\..`) → a sub-folder `<open folder>\<Topic_Latin>`
  (in the Toolkit folder: `D:\Jigyasa\<Topic_Latin>`).
- Never inside `{KIT}` (the toolkit). If the user names another folder, use that one.

## Step 1 — Project
```
DK new "<proj>" --name <Topic_Latin> --brand jigyasa --skin <skin> --pace <fast|medium> --minutes <N> --title "<हिंदी शीर्षक>" --clip-credits <credits>
```
Prints the targets: chapters, words of narration, images, words per scene for the pace. Then set `max_pause` and
`voice.style` from **House voice** for that pace (archive: also `"paper_sfx": false`), and take ~10 % off the word target.

## Step 2 — Find the story, choose the hook, write the script
1. **Research** the topic (true, checkable facts; note what is disputed).
2. **Story in five lines** (hero, what makes them amazing, the mystery, the twist, why it matters today), then
   **three hooks** of different types, each scored 0–2 on specific / visual / surprising / promise (story guide §1–2).
3. **Show the user** the five lines and the three hooks with their scores and your pick, plus the chapter titles.
   Wait for OK (they may pick another hook or angle). Don't write the full script before this.
4. **Write `documentary.json`** in the **House story format** (above) on top of the story guide §3: hook chapter (`"hook": true`, 3–4 scenes:
   shock → twist → mystery → promise), setup, rising chapters, the twist, the resolution with a callback to the hook.
   End every chapter with a bridge line. Then the fields:
   - top: `title` (Hindi, the hook line), `subtitle` (typed on the title page, "प्राचीन भारत · इतिहास के पन्ने" style; always one line under the heading, 20–40 characters: a longer one is drawn smaller, never wrapped),
     `name`, `description` (Hindi, 2–3 lines), `hashtags` (first `#जिज्ञासा`), `comment_question`.
   - every scene: `id`, `text` (Hindi narration, numbers as words, no symbols), `caption` (the same with digits,
     for the `.hi.srt`), `prompt` (English image prompt, new footage only), `move` (push_in pull_out pan_left pan_right
     tilt_up tilt_down drift static), optional `fx ["shake"]` for the biggest shock, optional `clip_prompt` (English motion prompt, Step 4 B).
   - the theme's scene elements (**Themes**), as pattern interrupts every 2–3 scenes (story guide §5): `"layout":
     "plate"` + `page` on every 3rd–4th scene, `page` ribbons, `note` when the story moves, `fact` + `fact_at` (a word
     in the first half of a full-screen scene).
   - scene length and words per scene follow the pace (fast 12–16 words, medium 16–20).
5. Run the story-guide checklist (§7) and fix what fails.

## Step 3 — Voice: the user makes it by hand (no API)
**Never generate the voiceover yourself: no TTS API, no API keys (dockit has none).** The user makes every chapter in Google
AI Studio and drops the files in the project.
1. Check `documentary.json` has the **House voice** `max_pause` and `voice.style` for the pace, then run
   `DK narration "<proj>"` → `<proj>\narration.md`: the AI Studio settings (Single-speaker audio, the model, voice
   `Charon` or the chosen one, temperature 1.0) and one block per chapter (the style line + that chapter's text).
2. Hand it off **on its own** (no master prompt yet: that comes after the voice is transcribed). Tell the user, briefly:
   1. `narration.md` is ready (link it): N chapters. In https://aistudio.google.com/generate-speech pick the settings
      in its table, paste one chapter block at a time, the **same voice for every chapter**; generate a chapter again
      if a word is misread.
   2. **Where to put the audio:** save each as `Chapter_<N>.wav` (`Chapter_1.wav` … `Chapter_<last>.wav`; .mp3/.m4a
      also work) in `<proj>\_dk\tts\` (give the real path). **Save each download exactly as AI Studio gives it:** no
      normalising, trimming, denoising, compressing or limiting in another editor, and no joining chapters into one file.
      One recording per chapter is the right unit (the toolkit times each chapter, and one misread word costs one
      re-record); `DK tts` does the cleaning itself: it keeps the full peaks, evens the loudness across chapters and
      fades every seam. Want fewer files? Write fewer, longer chapters in `documentary.json` (the titles are not shown
      while `chapter_cards` is false), never one merged file.
   3. "Then tell me **voice ready**": after that I transcribe the chapters and write the Google Flow prompt timed to them.
   Then **end the turn** (Claude Code app: `wrap_up` first; Antigravity: just send the message). Don't wait in a loop or check the folder.
3. **"voice ready"** (first thing): `DK tts "<proj>"` (no API, a few seconds): takes in `_dk\tts\Chapter_<N>.*`, cleans each chapter (DC and rumble out, 32-bit float so a loud take never clips, ends trimmed with a short fade, pauses squeezed to `max_pause`), levels the chapters to one loudness, joins them with one limiter, writes `voiceover.wav` and prints each chapter's length and the video length.
   - Missing files → it names them and rewrites `narration.md` marking them "still needed": pass those names on and stop.
   - Check the printed video length is within ±10 % of the target; otherwise add/cut lines and ask the user to
     re-make only those chapters (rerun `DK narration`).
   - A chapter whose text changed after it was recorded → `tts` stops and names it: the user re-records it
     (`--force` keeps the old audio only if the user says the wording change doesn't matter).
   - **Run `DK voicecheck "<proj>"` right after `tts` and read it: it must end `voice: OK`.** `HOT` beside a recording
     only says AI Studio peaked above 0 dBFS (the old chain hard-clipped those into a crackle; now harmless).
     `voice: PROBLEMS` → run `DK tts` again, never build on it. The user still hears a crackle after the build →
     `DK voicecheck "<proj>" --video` (clipped samples in the rendered audio → lower `music_volume` / `transition_volume`).

### Step 3 B — Transcribe the chapters and analyse the timing (before any Flow prompt)
1. `DK timing "<proj>"` (local MMS aligner, ~1 s per second of audio the first time, cached after) → `<proj>\timing.md` and
   `_dk\timing.json`: every scene's start / end / length in the final video, the words the voice really says in that
   window, and flags. Read the whole `timing.md`.
2. Fix what the flags say, in `documentary.json`:
   - **long** (over ~1.6 × the pace's scene length) → split the scene in two at a sentence or comma: two scenes with
     ids like `s07` + `s07a`, the `text` and `caption` cut at the same word, a `prompt` for each half. The chapter's
     words stay the same, so **no re-recording**. **short** (< 2 s) → merge it into its neighbour.
   - **voice differs** → the aligner is not sure the voice says that scene's words (its confidence is shown; words it
     doubts are marked `(?)`; with Shruti installed the row shows `[Shruti hears] ...`, what the voice really says). Listen to that scene. A real misread or a skipped / added line → ask the user to re-make
     only that chapter (same voice) and stop until "voice ready" again. Digits ("2018" read as "दो हज़ार अठारह") are
     fine.
   - **no words in this scene** → the scene starts where none of its words are said: check its text against the
     chapter (a scene text the recording does not contain).
   - **clip_prompt on a scene over 8.5 s** → split the scene or move the clip.
   - video length outside ±10 % of the target → add or cut lines; the user re-records only those chapters.
3. **Match every image to its moment**: read each scene's "voice says" words and make its `prompt` show exactly what
   is said in that window (the subject named there, the place / person / object, wide vs close detail as the line
   moves in). If the words change subject half-way through a scene, split it. Put each `fact_at` on a word the
   voice says at least 1.5 s before the scene ends, and `page` highlights on words that are really said.
4. Clips (as many as the credit budget buys, credits ÷ 10): `clip_prompt` on the hook's first scene, then the biggest
   shocks among scenes **5–8.5 s long** (a clip is 8 s), with motion that matches the words said then. A big budget →
   spread the clips over the whole video (never two clip scenes back to back if a still can sit between them); fewer
   suitable scenes than the budget buys → use fewer clips and say so (unspent credits are fine).
5. Scenes split or merged → `DK timing` again until no long / short flags remain (one under the title page is
   expected). Then Step 4 B. The master prompt warns if the scenes changed after `timing`.

## Step 4 — Images and clips
### A. Reusing an existing footage folder (after Step 3 B: choose each image for the words in its window)
1. Contact-sheet the candidates (ffmpeg `xstack`/`tile` with the file name drawn on each tile) and LOOK at them.
2. Pick an image per scene (vary wide → medium → close detail → aerial; reject text/letters, warped hands, repeats),
   copy it to `<proj>\images\<scene id>.jpg`; copy clips to `<proj>\clips\<id>.mp4` and set `"clip"` on the scene.
   Prefer a folder's processed `clips\` over `_dk\flow\*_clip_raw.mp4` (the processed ones have the watermark removed).
3. Write the script's scenes to fit the footage you have, not the other way round.

### B. New footage: one master prompt for Google Flow's Agent mode (the user makes the assets)
**Never open Google Flow or the browser yourself, and never generate anything in Flow.** You write one master prompt; the
user pastes it into Flow's **Agent mode**, downloads the results and drops them in `<proj>\_flow\`. (Flow flags
automated submits as "unusual activity", and the Agent batches the whole video in a few messages.) Only if the user
explicitly asks you to drive Flow in the browser, do it one prompt at a time at a person's pace, and stop at a sign-in
page, a CAPTCHA or any throttling message.

**Phase 1: master prompt, hand-off, stop**
1. Every scene has its English `prompt` (no text, letters, logos or real named people; generic people; no gore; vary
   wide → medium → close detail → aerial; never two neighbouring scenes alike). The skin's `image_style` is added to
   every prompt automatically.
2. Clips (only if the user wants them, Step 0): give `"clip_prompt"` to the hook's first scene and the most shocking
   scenes: an English motion prompt ("camera slowly pushes through the gate, dust swirling, torches flickering"), no
   text, the same subject as the scene's `prompt`. Clips are **Veo 3.1 Lite, 16:9, 8 s, 720p = 10 credits each**:
   as many as the user's credit budget buys (credits ÷ 10), no cap beyond that. Never Omni Flash, Veo Fast or Veo Quality (Fast and
   Quality are retired on 5 Dec 2026). A clip scene is ≤ 8 s of narration.
3. `DK master "<proj>"` (only after `DK timing`; it prints "timed from the voiceover") → `<proj>\master_prompt.md`: a
   **timing map** (each id, when it is on screen and the words said then), Flow setup (16:9 · x1 · Nano Banana 2.1; Veo 3.1 Lite;
   "Confirm before generating: Always"), the **Agent Instructions** box, the images in messages of 20 (each named
   with its scene id, in a "<name> stills" collection), the clips in messages of 10 (each `<id>_clip`, with the
   approval-card check per message), where to put the downloads, and every prompt again on its own as a fallback.
4. Send the hand-off, briefly and in this order:
   1. `master_prompt.md` is ready (link it): N images in M messages (images cost no credits) + K clips in L messages (K × 10 credits, of the B-credit budget),
      each written for the exact words the voice says while it is on screen (the timing map at the top; `timing.md`
      has the full transcript).
   2. In Flow: new project, the Settings defaults above, turn on Agent, paste the Agent Instructions into the Agent
      Instructions box.
   3. Paste the messages in order, each after the previous one has finished. Each clip message's approval card must
      read that message's "k videos · Veo 3.1 Lite · k × 10 credits" (written under it): anything else → Cancel.
   4. **Where to put the assets:** download the stills and clips collections (or ⋮ → Download project) and put the
      files, or the .zip as it is, in `<proj>\_flow\` (give the real path). Don't rename or unzip anything.
   5. "Then tell me **assets ready**."
   Then **end the turn** (Claude Code app: `wrap_up` first; Antigravity: just send the message). Don't wait in a loop or check the folder.

**Phase 2: "assets ready"** (or the user says the assets are downloaded; the voice is already in from turn 3)
1. `DK assets "<proj>"`: unzips what is in `_flow\`, matches every file by its scene id (`s07`, `s07_…`, `s07 (1)`;
   clips `s07_clip`) → `images\<id>.jpg` (Gemini sparkle removed with a star-shaped inpaint mask centred on the mark,
   with centred `delogo` fallback; several for one id → candidates a, b … with
   the newest as a) and `clips\<id>.mp4` (Veo badge removed with a generous 180×80 px box at ≤1080p / 288×120 px at ≥2k,
   audio dropped, `"clip"` set on the scene); writes the
   review sheets `_dk\flow\sheet_*.jpg`; prints the missing ids and the files no id matched.
2. Files Flow named by its caption (no id): LOOK at `_dk\flow\unmatched_sheet.jpg` (numbered like the printed list)
   and assign each by meaning: `DK assets "<proj>" s07 "<file>"`.
3. LOOK at every sheet; `DK pick "<proj>" s07 b` where another candidate fits better. Reject text/letters, warped
   anatomy, the wrong subject, a look repeated from the neighbouring scene.
4. Still missing or rejected → give the user just those ids' single prompts from `master_prompt.md` (Agent off, same
   settings), the same `_flow\` folder, and wait for "assets ready" again (a new file for a scene that already has an
   image: `DK assets "<proj>" <id> "<file>"`). A missing clip → ask: wait for it, or drop `clip_prompt` and use the still.
5. Every scene has an image → go straight on to Step 5, 6 and 7 (no stop, no question).

## Step 5 — Check, preview, render
```
DK music "<proj>" --plan                # the music the script's taste picks, with the time each track starts
DK check "<proj>"                       # every scene, transition, image; warns on short facts and missing images
DK still "<proj>" <sec> <sec> ...       # LOOK: one call with every time you need (1–2 min, background)
DK build "<proj>" --draft --part 0-60   # optional half-size preview of the first minute
DK build "<proj>"                       # final: ~8–9 min of rendering per minute of video on this PC → background
```
- "long: split the line" on the first scene of the hook-following chapter is expected (it sits under the title page).
- Read the `music --plan` output: each track's "for:" taste should fit the chapters it plays under. If one
  clearly doesn't (a playful track under a death, a dark one under a light science part), fix the script's words or
  set `music_mood` to the folders that fit, then run `--plan` again.
- Fix every `WARN fact … only N s` by moving its `fact_at` to an earlier word.
- Stills to LOOK at (take the times from `check`): the hook's first scene ~2 s in (note typed), a plate ~3 s after its
  start (page typed), a ribbon, the title page, each fact ~1 s after it starts, a note / stamp, a chapter change (no
  card, clean transition). Noir: also check that red words are red and text is readable over bright sky. Check that the Devanagari is shaped correctly, page text wraps at a word boundary and does not
  overlap the plate, fact slips don't cover faces, and the highlight is on the right word.
- After the build, confirm no silent stretch: `ffmpeg -i <video> -af silencedetect=n=-45dB:d=0.6 -f null -` should
  print no `silence_start`.
- Run `DK voicecheck "<proj>" --video`: no clipped samples in the video's audio (a crackle in voice, music or
  effects shows up here).

## Re-editing an existing project
The open folder has a `documentary.json` → change only what the request needs, then rebuild. Back up
`documentary.json` first. `build` overwrites `<name>.mp4`, `.hi.srt`, `YouTube_description.txt` and
`YouTube_upload.txt`: tell the user the old video is replaced.
| change | what to edit / run |
|---|---|
| look (plates, page text, notes, facts, transitions, music, cards on/off, sounds, progress bar) | `documentary.json` → `check` → `still` → `build` (no TTS needed) |
| pace | `"pace"` → `DK narration` → the user re-records every chapter → `tts` → `check` → `build` |
| narration words | `DK narration` → the user re-records only the changed chapters (same voice) → `tts` (stops if a changed chapter wasn't re-recorded) → `check` → `build` |
| voice faster / slower without new audio | `"voice_speed"` (e.g. 1.0) → `tts` (re-times the user's recordings) → `check` → `build` |
| a chapter dropped | remove it, rewrite the hook if it promised that chapter, renumber the user's `Chapter_<N>` files to match, `tts` → `check` → `build` |
| an image | its single prompt from `master_prompt.md` (the user runs it in Flow, file into `_flow\`) → `DK assets "<proj>" <id> "<file>"`, or `pick`, or copy from the footage folder → `build` |
| theme | `"skin"` + `"transition_cycle"` from **Themes** (archive: `"paper_sfx": false`) → `check` → `still` → `build` |
| paper / crackling sounds on/off (archive) | `"paper_sfx": false` / `true` → `build` |
| quieter transitions | `"transition_volume"` (0.6 = 60 %) → `build` |
| voice louder / quieter | `"voice_lufs"` (default -16; -15 is louder but limits the peaks more) → `tts` → `voicecheck` → `build` |

## Step 6 — Thumbnail, title, description (made to be clicked)
Add to documentary.json, then `DK thumb "<proj>"` (→ `thumbnail_1..5.jpg`, sheet in `_dk\`) and `DK meta "<proj>"`
(→ `YouTube_upload.txt`; `build` also writes it).
- `"thumbnails"`: **always 5 clickbait variations**, one of each type below, each from a different image, so the
  user (and YouTube's "Test & compare") gets five really different click reasons. Example: the 5 in
  `D:\Jigyasa\Ancient India Itihaas\documentary.json`.
  | # | type | the click reason | build it with |
  |---|---|---|---|
  | 1 | **Hidden secret** | "what is under that box?" | `censor` [x, y, w, h] over a detail (a blurred `???` box) + `question` (giant "?") + `tag` with the age/number; layout `bottom` |
  | 2 | **Contradiction** | two facts that can't both be true | the subject big and bright on the right (`zoom` 1.5–1.7 + `pan` [px, py] slides it clear of the text) + 3 lines ending in a question ("ना राजा / ना सेना / फिर भी?"); layout `left` |
  | 3 | **Big number + proof** | an impossible number, with the evidence zoomed in | `inset` {"at": [x, y, half-size], "src": [fx, fy], "zoom": 1.8–2.2} (a white-framed square zoom box on the detail); the number as the first, `accent` line; layout `left` |
  | 4 | **Versus** | a comparison the viewer wants settled | layout `split` with `img` + `img2`, `tag` "<A> vs <B>", 2 lines with a question, `question` [x, y, size] on the mystery side |
  | 5 | **True story** | it really happened | `badge` "सच्ची घटना" (sticker, `badgeAt` [x, y]) + an `inset` zoom box on the place, the year as `tag`; layout `left` |
  **No circles and no arrows** on thumbnails in any theme (never set `circle` or `arrow`): the subject, the zoom box,
  the `???` box and the "?" do the pointing.
  Entry keys: `{"img": "m03", "img2": (split only), "layout": "left|bottom|split", "tag": "…", "lines":
  [["कोई नहीं","white"],["पढ़ सका!","box"]], "zoom": 1.5, "pan": [px, py], "inset": {…}, "censor": [x, y, w, h],
  "question": true | [x, y, size], "badge": "…", "badgeAt": [x, y], "focus": [x, y]}` (pixels on the 1280×720 frame;
  the channel bug sits top-right, keep x < 1080 there).
  Clickbait rules: ≤ 6 Hindi words in the lines, 2–3 lines of 1–2 short words (the text fills about half the frame),
  one emotion (shock / curiosity / fear), the subject big and bright, never the title's words. **Every promise must
  be answered in the video**: a `censor` box hides something the video shows, a number is the video's number, a
  "true story" badge only on something that happened. Nothing from a dropped chapter.
  LOOK at `_dk\thumbnails_sheet.jpg`: text must not touch the `censor`/`inset`/badge, the subject must sit clear of
  the text, a zoom box must show something readable (not plain ground). Fix and re-run `DK thumb`. Recommend the
  **top 3** for YouTube's "Test & compare" and say why.
- `"youtube"`: `titles` (4 options, ≤ 70 chars, Hindi, curiosity gap + at most 1 emoji), `description` (hook line, 4–5
  emoji bullet points, "आखिर तक देखिए…", subscribe + the comment question), `hashtags` (3–6, first #जिज्ञासा), `tags`
  (10–15 Hindi + Hinglish + English), `pinned_comment`. Only true claims: no clickbait the video doesn't answer.

## Step 7 — Report
Video path + length + theme + pace, `<name>.hi.srt` (upload as Hindi subtitles), `YouTube_upload.txt`, the hook used (and the
two you didn't), the music tracks with their start times and the script taste (`music --plan`), images/clips used and credits spent, facts the user should double-check, the 5 thumbnails
(`thumbnail_1..5.jpg`) with the top 3 for "Test & compare".

The channel intro music is "Investigations" by Kevin MacLeod (CC BY 4.0); the credit line is added to
`YouTube_description.txt` automatically — keep it. The background music is muted during the channel intro (it fades out just
before the intro and back in after it), so only the intro's own music plays there; this is built in — don't add
music under the intro.
