---
name: jigyasa-facts-short
description: Makes a finished 60-90 second vertical Hindi YouTube Short for the Jigyasa (जिज्ञासा) channel about any mystery, strange place or "facts vs myths" topic from just a topic (e.g. "Kuldhara, the village that vanished in one night", "Bermuda Triangle facts vs myths", "Point Nemo"). Two phases. Phase 1 - research, gripping Hindi story script, Gemini TTS voiceover, shot plan from the Hindi voice's real word timings, and ONE master prompt the user pastes into Google Flow's Agent mode to generate every image plus exactly 5 Veo 3.1 Lite clips (50 credits), with exact instructions on where to put the downloaded assets. Phase 2 (user says "assets ready") - intake and matching of the downloads, then the edit with shortkit in the facts look. Makes only the Hindi Short by default: no English script, voice or Short unless the user explicitly asks for an English version. Use whenever the user asks for a Jigyasa Short, a Hindi facts / mystery / rahasya / myth-vs-fact Short, a Google Flow agent master prompt for a Short, says "assets ready" for a Jigyasa Short, "make the same for [topic]", or asks to re-render / change music / change look of a Jigyasa Short. Batch mode - called on a selected folder with no topic given, it scans for empty folders and makes one Short per empty folder, the folder name being the topic; also "make all the shorts in this folder".
---

# Jigyasa facts Short: research → Hindi voice → Flow Agent master prompt → (user makes assets) → Hindi facts Short

**TK** = `python "{KIT}\shortkit.py"`. **Project** = the folder the user runs the skill in (the current working
directory), unless they name another; everything is made inside it: script, voice and the edit in
`<project>\short\`, Flow downloads in `<project>\_flow\`. If that folder already holds another topic's Short, ask
before overwriting (or use a `<Topic_Name>\` sub-folder). Read a reference file only when you reach its step. Run
long commands in the background. Don't re-read files you wrote. Every TK command you need is in this skill and its
references (`TK` with no arguments prints the rest): never open `shortkit.py` to learn how a command works. This
skill's source lives in `{KIT}\skill\jigyasa-facts-short\`; change it there and run `TK install` (never edit the
installed copy). **All TK calls need `$env:PYTHONUTF8='1'; $env:PYTHONIOENCODING='utf-8'`** (Hindi folder names).

**No topic given** (the skill is called on a folder, or "make all", "scan this folder") → don't ask for a topic: run
`TK scan "<selected folder>"` first. If it lists empty folders or unfinished Shorts, follow `references/batch.md`:
one Short per empty folder, the folder name is the topic. "assets ready" said in a folder that holds several topic
folders → the same file. Only if the scan finds nothing, ask for the topic.

| phase | step | output | read |
|---|---|---|---|
| 1 | 0. Research + story spine | (internal) | — |
| 1 | 1. Story script in Hindi | `short\script_hindi.txt` | `references/voiceover.md` |
| 1 | 2. Voiceover (Gemini TTS) + word timings | `short\voiceover_hindi.wav`, `short\_work\transcript.txt` | `references/voiceover.md` |
| 1 | 3. Shot plan from the Hindi timings | `shot_plan.md` | `references/shotplan.md` |
| 1 | 4. Flow Agent master prompt + hand-off (where to put assets) → **stop, wait** | `master_prompt.md` | `references/template.md`, `references/flow.md` |
| 2 | 5. Intake "assets ready": unzip, match IDs, clean clips | `short\img01_*.jpg …`, `short\clip_1..5.mp4` | `references/flow.md` |
| 2 | 6. Edit Hindi Short: `facts` look | `short\Final_Short.mp4` | `references/edit.md` |

## Hard limits
- **Video: Veo 3.1 Lite · Ingredients · 9:16 · 720p · 8 s · 1 output = 10 credits per clip, exactly 5 clips =
  50 credits.** Never Omni Flash (Flow's default, 3 credits/s) or any other model, length or count. The master
  prompt says so in the Agent Instructions and in the clip message, and tells the user what the approval card must
  show (5 videos · Veo 3.1 Lite · 50 credits).
- **Images: as many as the story needs** (Nano Banana 2.1, 0 credits, 1 output each). Every sentence the clips don't
  cover gets its own still; no still holds longer than 2.2 s. Typically 16-22 stills + `REF_world`.
- **Length: 60-90 s** total for the Short (voice 58.7-88.7 s + shortkit's 1.3 s outro). Sweet spot 70-80 s.
- The agent (Claude Code or Antigravity) does **not** drive Flow in the browser (it gets flagged "unusual
  activity" after ~15 automated submits). The user pastes the master prompt into Flow's Agent mode. Only if the user
  explicitly asks the agent to generate the assets itself: `references/flow_browser.md`.

## Defaults
- Language: **Hindi only (one Short)**. One script `short\script_hindi.txt`, one voiceover
  `short\voiceover_hindi.wav`, one `short_config.py` directly in `short\`, one `short\Final_Short.mp4`. Never write
  `script_english.txt`, make an English voiceover or run `--each` on your own, and don't ask whether an English
  version is wanted. Only if the user explicitly asks for an English Short ("English too", "both shorts") use the
  two-language mode in `references/edit.md`.
- Look: **Hindi → `facts`** (yellow pop-box captions, yellow bar, collage thumbnail) → `Final_Short.mp4`.
  Thumbnails (6 layouts + `thumb_options.jpg` + chosen one) kept in `short\thumbnails\` (`THUMB_DIR`).
  The user names another look (`hindi_royal`, `royal`, `mystery`, `horror`, `documentary`; `TK styles` lists them)
  → that look instead; "also the royal look" → extra-look route in `references/edit.md`.
- Logo: **AI Verse only** (`LOGO = "ai_verse_logo.png"`, from `{KIT}\assets\logos\`). Never make or use another logo.
- Hook title: `TITLE = ("LINE 1", "LINE 2")`, line 1 ≤ 14 letters. Line 1 the subject in English capitals
  ("KULDHARA", "POINT NEMO") or Devanagari, line 2 a Devanagari hook ("एक रात में गायब गाँव").
  Check on a frame at 1.2 s: real letters, never empty boxes (□).
- **Hook visuals = video, not stills.** The Short opens on `clip1` (the hook moment in motion): the first ~3.4 s
  are only clip shots, a hard cut every 0.8-1.6 s, a flash on the first reveal cut. shortkit makes the hook hit
  by itself (`HOOK_FX = "punch"`, the default): the title lines slam in over a dark top shade and every cut in the
  hook punches in. `build` prints `WARN hook: ...` when a hook shot is a photo or holds too long: fix the SHOTS.
- Music: **never ask** — `TK music "<project>\short" auto` picks the library track that fits the script's taste
  (`references/edit.md`); check its printed taste fits the story, say the track and its match in the report. Never a
  track from the `india\` folder (banned). The user can still name a track or say "no music".
- Voice: Gemini **`Bodi`** (shortkit's default), gripping mysterious storyteller style. Another
  voice only if the user names one (`TK tts --voices`; Jigyasa's long videos use `Charon`).

## Phase 1
### 0. Research → story spine
Vague topic → its most famous version, one line. 3-4 web searches: what happened (date, place, numbers), the
popular legend, what records/science actually say, the best current theory, 1-2 details nobody expects. Never
invent facts; label legends as legends ("कहते हैं..."). Spine: hook fact · setting (place, year, people) · the event
as a scene · 2-3 myths each answered by a fact · the twist / best explanation · the question that is still open.
Pick a visual world unique to the topic (place, era, time of day, weather, palette): it becomes `REF_world`.

### 1-2. Script → voice → timings
Write the Hindi story script (structure and retention rules: `references/voiceover.md`), count words (165-195).
Show it in chat. `TK tts` (one background command, ~1 min; brisk style, no pause directions); duration must be
58.7-88.7 s (trim/add lines and remake if not). Then `TK analyze "<project>\short"` once for
`short\_work\transcript.txt`. Set the music now (`TK music "<project>\short" auto`, picks it by the script's
taste and sets it in config). If the user gives an AI Studio key in chat, write it to the key file named in
`references/voiceover.md` without repeating it.

### 3. Shot plan
From the **Hindi** word timings build `shot_plan.md`: every sentence → the shots under it, with seconds and an asset
ID (`clip1` …, `img01_map` …, `[REF]` marks). The hook sentence(s) go on `clip1`; group the other moving moments
into clips 2-5 (8 s each); every other sentence gets its own still. Rules: `references/shotplan.md`.

### 4. Master prompt + hand-off → stop
Write `master_prompt.md` exactly in the layout of `references/template.md`: Flow setup checklist · Agent
Instructions · Message 1 (REF_world) · Message 2a, 2b … (the stills, **at most 20 per message**: Flow's Agent
refuses more than 24 items per request) · Message 3 (5 clips, approval-card check)
· where to put the downloads · single-prompt fallbacks. **Every prompt policy-safe** (template.md "Policy-safe
wording": no weapons or combat, no death or bodies on screen, real people generic and calm, no gunfire sounds):
check each prompt against that list before saving; Flow blocks a whole clip on one risky word. A prompt the user
reports as blocked → rewrite just that one (same timing), update both files, give it back in a code block.
Then send the hand-off message from `references/flow.md`
(link the file, the pastes in order, the asset folder `<project>\_flow\`, "tell me `assets ready`") and **end
the turn** (Claude Code app: call `wrap_up` first; Antigravity: just end your reply). Don't open the browser,
don't wait in a loop, don't generate anything in Flow yourself.

## Phase 2 ("assets ready", or the user says the assets are made / downloaded)
### 5. Intake → `references/flow.md`
Unzip what is in `_flow\` (and stray downloads in `short\`), match every plan ID to a file by its number prefix
(`img02_…`, `clip3_…`: the Flow Agent often changes the word, e.g. `img02_history` for `img02_geiger`; else by a
contact sheet), look at one contact sheet of the stills and one 0.5 s frame sheet of the clips, copy the stills into
`short\` under their plan IDs, raw clips to `short\clip_N.mp4`.
### 6. Edit → `references/edit.md`
`TK analyze "<project>\short"` on the raw clips → clean the Veo corner into `short\clip_N.mp4` →
`short\short_config.py` (`facts` look) with SHOTS from the shot plan cut on voice word starts →
`TK caps` → `TK build "<project>\short"`. Build: ALL CHECKS PASSED or only the expected Veo watermark lines,
a clean final-video corner, the hook title and a caption frame in clean Hindi letters, before you report.

## Report (short)
Video path + duration (`short\Final_Short.mp4`), thumbnail (+ the folder `short\thumbnails\` with all 6 layouts),
music (+ its credit line), stills used, thumbnail headline, YouTube title (Hindi + English keywords; ≤ 70 chars)
and a 2-line description with the music credit and 5 hashtags (#Shorts #Jigyasa ...), weak spots (missing/replaced
assets, slow-motion shots).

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
from step 0, again Hindi only unless the user asks for English. Never reuse hooks, settings, palettes or facts.
