---
name: jigyasa-facts-short
description: Makes a finished 60-90 second vertical Hindi YouTube Short for the Jigyasa (जिज्ञासा) channel about any mystery, strange place or "facts vs myths" topic from just a topic (e.g. "Kuldhara, the village that vanished in one night", "Bermuda Triangle facts vs myths", "Point Nemo"). Two phases. Phase 1 - research, two gripping story scripts with the same story structure (Hindi + English), two Gemini TTS voiceovers, a shot plan from the Hindi voice's real word timings, and ONE master prompt the user pastes into Google Flow's Agent mode to generate every image plus exactly 5 Veo 3.1 Lite clips (50 credits), with exact instructions on where to put the downloaded assets. Phase 2 (user says "assets ready") - intake and matching of the downloads, then the edit with shortkit as TWO Shorts from the same footage - Hindi in the facts look and English in the classic look. Use whenever the user asks for a Jigyasa Short, a Hindi facts / mystery / rahasya / myth-vs-fact Short, a Google Flow agent master prompt for a Short, says "assets ready" for a Jigyasa Short, "make the same for [topic]", or asks to re-render / change music / change look of a Jigyasa Short.
---

# Jigyasa facts Short: research → HI + EN voices → Flow Agent master prompt → (user makes assets) → HI facts + EN classic

**TK** = `python "{KIT}\shortkit.py"`. **Project** = the folder the user runs the skill in (the current working
directory), unless they name another; everything is made inside it: script, voice and the edit in
`<project>\short\`, Flow downloads in `<project>\_flow\`. If that folder already holds another topic's Short, ask
before overwriting (or use a `<Topic_Name>\` sub-folder). Read a reference file only when you reach its step. Run
long commands in the background. Don't re-read files you wrote. Every TK command you need is in this skill and its
references (`TK` with no arguments prints the rest): never open `shortkit.py` to learn how a command works. This
skill's source lives in `{KIT}\skill\jigyasa-facts-short\`; change it there and run `TK install` (never edit the
installed copy). **All TK calls need `$env:PYTHONUTF8='1'; $env:PYTHONIOENCODING='utf-8'`** (Hindi folder names).

| phase | step | output | read |
|---|---|---|---|
| 1 | 0. Research + story spine | (internal) | — |
| 1 | 1. Story scripts, Hindi + English (same structure) | `short\script_hindi.txt`, `short\script_english.txt` | `references/voiceover.md` |
| 1 | 2. Two voiceovers (Gemini TTS) + word timings | `short\voiceover_hindi.wav`, `short\voiceover_english.wav`, `short\short_hi\_work\transcript.txt`, `short\short_en\_work\transcript.txt` | `references/voiceover.md` |
| 1 | 3. Shot plan from the Hindi timings (+ English mapping) | `shot_plan.md` | `references/shotplan.md` |
| 1 | 4. Flow Agent master prompt + hand-off (where to put assets) → **stop, wait** | `master_prompt.md` | `references/template.md`, `references/flow.md` |
| 2 | 5. Intake "assets ready": unzip, match IDs, clean clips | `short\img01_*.jpg …`, `short\clip_1..5.mp4` | `references/flow.md` |
| 2 | 6. Edit both languages (`--each`): HI `facts`, EN `classic` | `short\Final_Short_hi.mp4` + `short\Final_Short_en.mp4` | `references/edit.md` |

## Hard limits
- **Video: Veo 3.1 Lite · Ingredients · 9:16 · 720p · 8 s · 1 output = 10 credits per clip, exactly 5 clips =
  50 credits.** Never Omni Flash (Flow's default, 3 credits/s) or any other model, length or count. The master
  prompt says so in the Agent Instructions and in the clip message, and tells the user what the approval card must
  show (5 videos · Veo 3.1 Lite · 50 credits).
- **Images: as many as the story needs** (Nano Banana 2.1, 0 credits, 1 output each). Every sentence the clips don't
  cover gets its own still; no still holds longer than 2.2 s. Typically 16-22 stills + `REF_world`.
- **Length: 60-90 s** total for EACH Short (each voice 58.7-88.7 s + shortkit's 1.3 s outro). Sweet spot 70-80 s.
- The agent (Claude Code or Antigravity) does **not** drive Flow in the browser (it gets flagged "unusual
  activity" after ~15 automated submits). The user pastes the master prompt into Flow's Agent mode. Only if the user
  explicitly asks the agent to generate the assets itself: `references/flow_browser.md`.

## Defaults
- Languages: **Hindi + English, two Shorts every time** — two scripts with the same story structure and the same
  sentence order (English is a natural retelling, not a word-for-word translation), two voiceovers, ONE set of
  footage (one shot plan, one master prompt, 50 credits). shortkit's `--each` route makes the sub-projects
  `short\short_hi\` and `short\short_en\`, each with its own `short_config.py`.
  "only Hindi" / "only English" → **one-language mode**: one script, one voice, one `short_config.py` directly in
  `short\` (no `--each`); see `references/edit.md`.
- Looks: **Hindi → `facts`** (yellow pop-box captions, yellow bar, collage thumbnail) → `Final_Short_hi.mp4`;
  **English → `classic`** → `Final_Short_en.mp4`. Each language keeps ALL its thumbnails (6 layouts +
  `thumb_options.jpg` + the chosen one) in its own folder, `short\thumbnails_hi\` and `short\thumbnails_en\`
  (`THUMB_DIR`). The user names another look (`hindi_royal`, `royal`, `mystery`, `horror`, `documentary`; `TK
  styles` lists them) → that look for that language; "also the royal look" → the extra-look route in
  `references/edit.md`.
- Logo: **AI Verse only** (`LOGO = "ai_verse_logo.png"`, from `{KIT}\assets\logos\`). Never make or use another logo.
- Hook title: `TITLE = ("LINE 1", "LINE 2")`, line 1 ≤ 14 letters. Hindi: line 1 the subject in English capitals
  ("KULDHARA", "POINT NEMO") or Devanagari, line 2 a Devanagari hook ("एक रात में गायब गाँव"). English: both lines
  English ("KULDHARA", "THE VILLAGE THAT VANISHED"). Check each on a frame at 1.2 s: real letters, never empty boxes (□).
- Music: **never ask** — `TK music "<project>\short" auto` picks the library track that fits the script's taste
  (`references/edit.md`); check its printed taste fits the story, say the track and its match in the report. Never a
  track from the `india\` folder (banned). The user can still name a track or say "no music".
- Voice: Gemini **`Bodi`** (shortkit's default) for both languages, gripping mysterious storyteller style. Another
  voice only if the user names one (`TK tts --voices`; Jigyasa's long videos use `Charon`).

## Phase 1
### 0. Research → story spine
Vague topic → its most famous version, one line. 3-4 web searches: what happened (date, place, numbers), the
popular legend, what records/science actually say, the best current theory, 1-2 details nobody expects. Never
invent facts; label legends as legends ("कहते हैं..."). Spine: hook fact · setting (place, year, people) · the event
as a scene · 2-3 myths each answered by a fact · the twist / best explanation · the question that is still open.
Pick a visual world unique to the topic (place, era, time of day, weather, palette): it becomes `REF_world`.

### 1-2. Script → voice → timings
Write the Hindi story script (structure and retention rules: `references/voiceover.md`), count words (165-195),
then the English script with the same structure and the same sentences in the same order (145-175 words). Show both
in chat. `TK tts` both (one background command, ~2 min; brisk style, no pause directions); each duration must be
58.7-88.7 s (trim/add lines in BOTH scripts, keeping them sentence-for-sentence, and remake if not). Then
`TK analyze "<project>\short" --each` once for `short\short_hi\_work\transcript.txt` and
`short\short_en\_work\transcript.txt` (voice only; it is re-run in phase 2). Set the music now (`TK music "<project>\short" auto`,
picks it by the script's taste and sets it in both configs). If the user gives an AI Studio key in chat, write it to the key file named in
`references/voiceover.md` without repeating it.

### 3. Shot plan
From the **Hindi** word timings build `shot_plan.md`: every sentence → the shots under it, with seconds and an asset
ID (`img01_hook` …, `clip1` … `clip5`, `[REF]` marks). Group the moving moments into 5 clip blocks of 8 s; every
other sentence gets its own still. Then add the English column (each English sentence's time over the same
footage rows). Rules: `references/shotplan.md`.

### 4. Master prompt + hand-off → stop
Write `master_prompt.md` exactly in the layout of `references/template.md`: Flow setup checklist · Agent
Instructions · Message 1 (REF_world) · Message 2 (all stills, one per ID) · Message 3 (5 clips, approval-card check)
· where to put the downloads · single-prompt fallbacks. Then send the hand-off message from `references/flow.md`
(link the file, the 4 pastes in order, the asset folder `<project>\_flow\`, "tell me `assets ready`") and **end
the turn** (Claude Code app: call `wrap_up` first; Antigravity: just end your reply). Don't open the browser,
don't wait in a loop, don't generate anything in Flow yourself.

## Phase 2 ("assets ready", or the user says the assets are made / downloaded)
### 5. Intake → `references/flow.md`
Unzip what is in `_flow\` (and stray downloads in `short\`), match every plan ID to a file by its number prefix
(`img02_…`, `clip3_…`: the Flow Agent often changes the word, e.g. `img02_history` for `img02_geiger`; else by a
contact sheet), look at one contact sheet of the stills and one 0.5 s frame sheet of the clips, copy the stills into
`short\` under their plan IDs, raw clips to `short\clip_N.mp4`.
### 6. Edit → `references/edit.md`
`TK analyze --each` on the raw clips → clean the Veo corner into `short\clip_N.mp4` → `short_hi\short_config.py`
(`facts`) and `short_en\short_config.py` (`classic`), each with SHOTS from the shot plan cut on ITS OWN voice's word
starts → `TK caps` → `TK build "<project>\short"` (builds both). Each build: ALL CHECKS PASSED or only the expected
Veo watermark lines, a clean final-video corner, the hook title and a caption frame in clean letters (Hindi and
English), before you report.

## Report (short)
Both video paths + durations (`short\Final_Short_hi.mp4`, `short\Final_Short_en.mp4`) and both thumbnails (+ the
folders `short\thumbnails_hi\` and `short\thumbnails_en\`, each with all 6 layouts), music (+ its credit line),
stills used, both thumbnail headlines, per language a YouTube title (Hindi: Hindi + English keywords; English:
English; ≤ 70 chars) and a 2-line description with the music credit and 5 hashtags (#Shorts #Jigyasa ...), weak
spots (missing/replaced assets, slow-motion shots).

## Running in Antigravity
Same steps, same files, same result as in Claude Code; the tool mapping is in the note appended below. Two rules
override that note for this skill:
- **No Flow driving.** The note's "Google Flow in the built-in browser: you make every asset yourself" part does
  NOT apply here: phase 1 ends with `master_prompt.md` and the hand-off, and the user generates in Flow's Agent mode.
  Use that part only if the user explicitly asks you to generate the assets (then with `references/flow_browser.md`).
- **Shell:** run every `TK` call through `run_command` in PowerShell with `$env:PYTHONUTF8='1';
  $env:PYTHONIOENCODING='utf-8';` in front; start `TK tts` and `TK build` so they keep running and check their output
  when they finish. Look at contact sheets, `_work\verify_sheet.jpg` and the 1.2 s title frame with `view_file`.
  Web research: your web search tool.

## Another topic
"now do [topic]" → run it in the folder the user is in (a `<Topic_Name>\` sub-folder if the current one is used),
from step 0. Never reuse hooks, settings, palettes or facts.
