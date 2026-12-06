# shortkit: YouTube Shorts in the house style (English + Hindi, one kit)

Turns a folder of raw AI footage (clips + photos + voiceover + music + logo) into `Final_Short.mp4`, always in the
same style (see `RULES.md`). This kit merges the old `_toolkit` (English) and `shortkit_hindi` (Hindi) into one:
English Shorts come out exactly as before, Hindi Shorts get the royal gold look, and the language is detected for you.

## Setup (once)
1. Put this `shortkit` folder where it will stay (moving it later? just run setup again).
2. Double-click **`setup.bat`**. It downloads the missing music tracks (`fetch_music.py`: `assets\music` is not in
   git, only its `library.json`), checks ffmpeg / Python packages / fonts / Remotion (`doctor`) and installs the
   kit's skills (jigyasa-facts-short, jigyasa-promo-short) for **Claude Code** and **Antigravity** (`install`).
   Open a new chat afterwards.
   (The old make-short skill is retired; the commands below still work from any agent that can run commands.)

## Make a Short (the easy way)
Copy the raw files into a new folder, open that folder in Claude Code, paste the long prompt from
`PROMPT.md` (the make-short skill is retired) and say:

> make a short from this folder

Add words only when you want something specific:

| say | what it does |
|---|---|
| `make a hindi short` | forces Hindi (normally auto-detected) |
| `make both shorts` / `english and hindi` | folder has 2 voiceovers → one Short each: `Final_Short_en.mp4`, `Final_Short_hi.mp4` |
| `use the hindi voiceover` | folder has 2 voiceovers → one Short from that one |
| `... in the gold look` / `royal` | gold captions + saffron bar (also for English) |
| `... classic look` | white/yellow/red captions, thin red bar |
| `... with music 2` / `with music mystery/Crypto.mp3` | picks a track from `assets\music` (otherwise the agent shows you the list + 20 s previews and asks) |
| `... with logo_gold.png` | another logo from `assets\logos` |
| `change the caption at 12 s to ...` | edits `short_config.py`, rebuilds with `build --final` (final pass only, about a minute per 30 s of video) |

More ready-made prompts: `PROMPT.md`. Works the same in any agent that can run commands (paste `PROMPT.md`'s long
prompt).

## Many Shorts at once (jigyasa-facts-short batch mode)
Make one empty folder per topic (`Kuldhara\`, `Point Nemo\`), open the folder that holds them and run
`/jigyasa-facts-short` without a topic. Every empty folder gets its script, voiceover, shot plan and Flow master
prompt. Make the assets in Flow (50 credits per topic), put each topic's downloads in its own `_flow\` folder, say
`assets ready`, and every topic whose assets are in is edited. Folders with other files in them are left alone, and
running it again continues a stopped batch. See what it would make: `python shortkit.py scan "<folder>"`.

## AI voiceover from a script (Gemini TTS, free)
No recording? Write the narration and let Google's Gemini TTS read it (free tier of Google AI Studio).
1. Once: make a free API key at https://aistudio.google.com/apikey and paste it into `shortkit\gemini_key.txt`
   (or set `GEMINI_API_KEY`). The file is git-ignored.
2. Save the narration in the project folder as `script_hindi.txt` and/or `script_english.txt` (UTF-8; Hindi in
   Devanagari). Blank lines = paragraphs, lines starting with `#` are notes and are not spoken.
3. `python shortkit.py tts "<project>"` writes `voiceover_hindi.wav` / `voiceover_english.wav` (the language is read
   from the text), then analyze/build as usual (`--each` when you made both).

| option | what |
|---|---|
| `--speaker Algenib` | another voice (`tts --voices` lists all 31; default `Bodi`, which only gemini-3.8-flash-tts has — `Charon`, informative, works on every model) |
| `--style "calm, mysterious, slow"` | how to read it (default: cinematic Shorts storyteller, slightly fast) |
| `--script my_text.txt` | a script with another name |
| `--model gemini-2.5-flash-preview-tts` | force a model (default tries 3.8 flash TTS, 3.1 flash TTS preview, 2.5 flash TTS) |
| `--fresh` | regenerate (results are cached in `_work\tts`, so re-runs cost no quota) |
| `--force` | overwrite a voiceover .wav that tts did not make |

Free-tier limits are small (a few requests per minute, a daily cap per model). tts waits on per-minute limits and
moves to the next model when one's daily quota is used up. A Short's script is normally a single request.

## Folder layout
```
shortkit\
  setup.bat                          double-click once: fetch_music + doctor + install (Claude Code + Antigravity)
  shortkit.py                        the tool (analyze / caps / build / verify / thumb / styles / music / tts / scan / doctor / install)
  mmsalign.py, musictaste.py         word timing (MMS + Shruti) and music by taste (own copies: the kit is self-contained)
  fetch_music.py                     downloads the tracks listed in assets\music\library.json that are missing
  antigravity_note.md                tool mapping appended to the Antigravity copies of the skills
  skill\jigyasa-facts-short\ ...     the kit's skills (jigyasa-facts-short, jigyasa-promo-short);
                                     install copies it to Claude Code and Antigravity. Edit here, then run setup again
  RULES.md                           house style + content rules (English and Hindi)
  remotion\                          the transitions (src\Transitions.tsx), rendered by the global Remotion install
  references\                        reference images: every look (styles\, style_gallery_*.jpg) and thumbnail
                                     layouts (thumbnails\, thumbnail_*.jpg); _bg*.jpg = their backgrounds
  models\shruti\                     the Shruti model, downloaded on first use (not in git)
  PROMPT.md                          copy-paste prompts
  templates\short_config_template.py
  examples\shampoo_hindi_config.py   Hindi example (hindi_royal look, 125 s, 50 shots)
  assets\logos\                      default logo (used when the project has no logo file)
  assets\music\                      background tracks in mood folders (curious, dark, epic, inspire, mystery, wonder; credits in
                                     library.json): MUSIC = <number | "mystery/Lost Frontier.mp3"> (see `shortkit.py music`)
  assets\fonts\                      Devanagari + Latin display fonts used by the looks
```
Needs: Node 18+ (Remotion transitions; installed globally on first build), Python 3 with `numpy pillow scenedetect torch torchaudio` (torch/torchaudio: MMS word timing; `cactus-compute` too only for a
voiceover without a script: the Shruti transcriber), and `ffmpeg`/`ffprobe` on PATH (gyan.dev *full*
build: libass for English, libharfbuzz for Hindi). Windows fonts Impact, Arial Black, Nirmala UI.
`python shortkit.py doctor` checks all of it.

## Project folder
| file | what |
|---|---|
| `*.mp4` | AI clips (any 9:16 size). An `Untitled_Scene` compilation is flagged in the inventory |
| `*.jpg` | photos (e.g. 768x1376) |
| `script_hindi.txt` / `script_english.txt` | optional: narration text for `tts` (makes the voiceover) |
| `*voice*.wav` (or the only `.wav`) | the narration, English or Hindi. Its length sets the video length (+1.3 s outro) |
| several voiceovers | e.g. `voiceover_english.wav` + `voiceover_hindi.wav` (any file with *voice*/*narrat* or a language word in its name). analyze stops and lists them: pick one with `--voice hindi`, or `--each` for one Short per voiceover (see below) |
| `*.mp3` | background music (optional; otherwise `MUSIC` / `assets\music`) |
| `logo.*` | optional; otherwise `assets\logos` |

A `.zip` of the same files is ignored.

## Commands (what the agent runs for you)
The whole job is **analyze → write `short_config.py` → build**. build renders, then verifies by itself.
```
python shortkit.py analyze "<project>"           # 1. inspect (+ AI voiceover if there is only a script)
python shortkit.py caps    "<project>"           # 2. while writing the config: print the caption chunks
python shortkit.py build   "<project>"           # 3. render + verify; shots are cached and rendered in parallel
python shortkit.py build   "<project>" --final   #    after caption/title/music/logo/look changes: final pass only
python shortkit.py verify  "<project>"           #    re-run the checks alone (build already did)
python shortkit.py analyze "<project>" --voice hindi   # folder with several voiceovers: use this one
python shortkit.py analyze "<project>" --each          # ... or one Short per voiceover (sub-folders)
python shortkit.py music                         # list the music library
python shortkit.py music   --preview             # ... and make 20 s samples to listen to (assets\music\_previews)
python shortkit.py music   "<project>"           # ... plus the project's own .mp3s and its current MUSIC
python shortkit.py music   "<project>" 2         # use track 2 for this Short (then build --final)
python shortkit.py tts     "<project>"           # voiceover_<lang>.wav from script_<lang>.txt (analyze does it too)
python shortkit.py tts     --voices              # list the TTS voices
python shortkit.py thumb   "<project>"           # Thumbnail.jpg in every layout (build runs it at the end)
python shortkit.py scan    "<folder>"            # batch mode: empty folders = topics to make, started Shorts by stage
python shortkit.py styles                       # list the looks + reference images
python shortkit.py styles  "<project>"           # every look on this project's footage (_work/style_previews.jpg)
python shortkit.py doctor                        # check the setup
python shortkit.py install                       # (re)install the skills for Claude Code + Antigravity
```
1. **analyze** writes `<project>\_work\`: contact sheets, `check_watermark.jpg`, `logo_check.png`, `transcript.txt`
   (sentences + word timings), `analysis.json`, and a draft `short_config.py` with an **inventory** at the bottom.
   Every clip is decoded once (scenes, borders, contact sheet, watermark together), all clips in parallel.
   - Only a script and no voiceover audio: the voiceover is made first with Gemini TTS (see above).
   - **Captions from the script**: when the voiceover has a script (made by tts, or `script_hindi.txt` next to
     `voiceover_hindi.wav`), the captions use the script's words, each force-aligned to the voice by the local MMS
     aligner (never skips a sentence, ~1 s per second of audio, one-time ~1.2 GB model download). Sentences the voice
     may not say as written are printed as `check ...` lines.
   - **No Whisper.** Without a script (or with `--no-script`, or when the voice does not read the script) the voice is
     transcribed by **Shruti** (Udgam Labs, Apache-2.0: Hindi / English / Hinglish, Devanagari with English words in
     Latin; local CPU on the Cactus engine, `pip install cactus-compute`; the 29.5 MB model is downloaded on first use
     into `shortkit\models\shruti\`; ~10 s for a Short; telemetry off). The text goes to `_work\shruti_transcript.txt`,
     the MMS aligner times every word and a pause of >= 0.3 s ends a sentence. Check its spelling (numbers come as
     words) and fix it with FIX / WORD_FIX.
   - The language comes from `--lang`, the file name (`voiceover_hindi.wav`) or the script (Devanagari = Hindi), else
     Hindi. Non-English narration gets `STYLE_PRESET = "hindi_royal"` in the draft. The language is remembered.
   - A clip whose watermark detection is weak falls back to the shared position (printed).
   - Re-running analyze keeps your config and refreshes the inventory; `--retranscribe` redoes the transcript.
2. Fill in `short_config.py`; check captions with **caps**.
3. **build** warns about shots crossing a scene cut, reused footage, heavy slow motion, zoom below min_zoom, flashes,
   renders the changed shots (slow-motion ones first), runs the final pass, then **verify**: it must print
   `ALL CHECKS PASSED`. Then look at `_work\verify_sheet.jpg`, `verify_corner_prelogo.jpg` (✦ inside the green ring)
   and `verify_corner_final.jpg` (logo covers it). `--no-verify` skips the checks.
   - **Transitions (Remotion).** `TRANSITIONS = "auto"` (default): every cut gets a transition, drawn by the globally
     installed Remotion (4.0.530, the same install dockit uses; `remotion\src\Transitions.tsx`). Each shot segment is
     rendered a few frames past its cut; Remotion draws only the transition moments (~10 frames per cut, the new shot
     still starts exactly on its word) into `_work\transitions.mp4`, and ffmpeg joins them with the shots frame-exactly.
     Transitions: `whip_left/right/up/down` (fast push with motion blur), `zoom_in`, `zoom_out`, `spin`, `wipe`, `iris`,
     `blur`, `glitch`, `flash`, `punch` (zoom punch + flash). Picked automatically: `True` flash cuts get punch / flash,
     cuts in the hook fast whips and zooms, the rest cycle all of them, never the same twice in a row. Zooms and spins
     pivot on the logo, so an AI watermark stays under it. Choose one cut's transition by putting its name in the shot's
     7th value (`(12.4, "img07", 0, 0, 1.0, 1.12, "iris")`, `"cut"` = hard cut); `TRANSITIONS = ["whip_left", "iris"]`
     cycles only those; `TRANSITIONS = "cut"` = the old hard cuts with ffmpeg flashes (no Remotion). Unchanged
     transitions are not re-rendered (a caption or music change costs nothing extra).
   - The final encode defaults to `ENCODE = "fast"` (x264 veryfast, CRF 16: looks the same, bigger file);
     `ENCODE = "best"` in the config or `build --best` is the old slow encode (smaller file, ~3x slower final pass).

## Two voiceovers, two Shorts (`--each`)
```
<project>\                       clips, photos, music, voiceover_english.wav, voiceover_hindi.wav
<project>\short_en\              _project.json, short_config.py, _work\      (English Short)
<project>\short_hi\              _project.json, short_config.py, _work\      (Hindi Short)
<project>\Final_Short_en.mp4     outputs land in the parent folder
<project>\Final_Short_hi.mp4
```
Each sub-folder is a normal project (its own captions, shots and timings, since the voiceovers differ) that reads the
footage from the parent through `_project.json`, so nothing is copied. `caps` / `build` / `verify` on the parent
folder run every language; on a sub-folder, just that one. `music "<project>" N` sets the track for all of them.
Switching a project to another voiceover makes a fresh transcript automatically (the old one is only reused when the
same file is unchanged); its SHOTS / BREAK_AT / WORD_FIX times then need redoing.

## Looks (STYLE_PRESET)
| preset | captions | top bar | title / grade |
|---|---|---|---|
| `classic` (English default) | Arial Black caps, white + black outline, spoken word yellow x1.12, KEY words red, 3 words/chunk | thin red `#E53935` | Impact white / red + subtitle |
| `hindi_royal` (Hindi default) | Rozha One, ivory words, KEY words gold, spoken word bright gold x1.2, dark-brown stroke + soft shadow, 4 words/chunk, 23 chars | saffron→red glow, white head | Impact white / gold, no subtitle |
| `royal` | same as hindi_royal, 3 words/chunk (English) | saffron glow | Impact white / gold |
| `horror` | Khand caps, bone white, blood-red keywords, red glow on the spoken word | blood red glow | cold desaturated grade, dark-red flashes |
| `mystery` | Sarpanch caps (Khand for Hindi), cyan neon spoken word, amber keywords | neon cyan | cool teal grade |
| `mythology` | Rozha One (Amita for Hindi), cream, saffron keywords, glowing gold spoken word | diya (orange→gold) | warm grade |
| `facts` | Arial Black caps (Khand for Hindi), spoken word on a yellow box, cyan keywords | yellow | punchy colour |
| `motivation` | Impact caps (Yatra One for Hindi), fire-gradient keywords, orange glow | fire | teal-orange grade |
| `story` | Kalam handwriting, purple outline, pink keywords, yellow spoken word | rainbow | bright, saturated |
| `documentary` | Nirmala UI, amber keywords, amber underline under the spoken word | thin white | neutral |

The content looks (horror … documentary) work for English and Hindi: Hindi narration gets 4 words / 23 characters
per chunk automatically. Reference images of every look in English and Hindi: `references\style_gallery_en.jpg`,
`references\style_gallery_hi.jpg`, single frames in `references\styles\`. `python shortkit.py styles` lists the looks;
`styles "<project>"` renders every look on the project's own footage and captions (`_work\style_previews.jpg`);
`styles --render` rebuilds `references\` after a look is changed or added (`CAP_STYLES`, `BARS`, `PRESETS`,
`STYLE_SAMPLES` in shortkit.py). Looks with their own `GRADE` re-render the shots when switched.

Any preset value can be overridden in the config: `CAPTION_MODE` (`"ass"` | `"image"`), `CAP_STYLE`
(`"classic"` | `"royal_gold"`), `BAR_STYLE` (`"classic"` | `"saffron_glow"`), `CAP_SIZE`, `MAX_WORDS`, `MAX_CHARS`,
`SUBTITLE`, `CAP_FONT_FILE`, `TITLE_SIZE`, `TITLE2_SIZE`, `TITLE_Y`.

**Hook (first 3.4 s).** `HOOK_FX = "punch"` (default): each title line slams in (big → overshoot → settle, line 2 a
beat after line 1) over a dark top shade (`HOOK_SHADE`, 0.62; 0 = none), then pushes in slowly; every cut that starts
in the hook gets a punch-in zoom that snaps back in 0.3 s (`HOOK_PUNCH`, 0.12). `HOOK_FX = "plain"` = the old soft
title. Open on video clips: build warns `hook: ...` when a shot in the first 3.4 s is a photo or holds > 1.8 s.
**Hindi and other non-Latin scripts need `CAPTION_MODE = "image"`** (both royal presets have it): libass cannot shape
Devanagari, so those captions are drawn word by word with ffmpeg `drawtext` (HarfBuzz) and overlaid.

## Thumbnail
`build` ends with `thumb` (skip it with `--no-thumb`; re-run alone with `python shortkit.py thumb "<project>"`, a few
seconds). It scores frames from every rendered shot (sharp, contrasty, colourful, subject centred, opening close-up
preferred), takes the best 3 from different shots and makes the thumbnail in every layout:
`_work\thumb_<layout>.jpg` and the sheet `_work\thumb_options.jpg`. The look's layout (or `THUMB_LAYOUT`) is copied to
`Thumbnail.jpg` next to `Final_Short.mp4` (`Thumbnail_<lang>.jpg` for `--each`), 1080x1920, under YouTube's 2 MB.
Thumbnails have no logo: the AI ✦ watermark is painted out of the frames instead (`THUMB_LOGO = True` adds the logo).
The main frame is the opening shot (the strongest close-up by the house rules); the others score best.

| layout | frames | what |
|---|---|---|
| `hero` | 1 | the best frame, punchier grade, big headline on a dark band with an accent glow |
| `collage` | 3 | hero frame + two tilted photo cards |
| `split` | 2 | two frames, slanted glowing seam, headline on the seam |
| `circle` | 2 | zoomed circle inset with an accent ring and a red arrow, over a blurred frame |
| `panels` | 3 | three vertical strips, headline on a slanted accent ribbon |
| `poster` | 1 | framed photo on a blurred, tinted backdrop, ribbon headline |

Examples: `references\thumbnail_layouts_en.jpg` / `_hi.jpg` (all layouts) and `references\thumbnail_gallery.jpg`
(every look with its default layout). Config: `THUMB_TEXT` (default TITLE; last line in the keyword colour),
`THUMB_BADGE`, `THUMB_LAYOUT`, `THUMB_POS` (top / middle / bottom), `THUMB_FRAMES` (seconds in the video),
`THUMB_LOGO`, `THUMB_SIZE`, `THUMB_FONT_FILE`, `THUMB_DIR` (a folder, relative to the project, that also gets every
layout `thumb_<layout>.jpg` + `thumb_options.jpg` + the chosen thumbnail; e.g. one folder per look). Command line: `thumb --layout split`, `--frame 12.4`, `--pos middle`.

## Music and logo
`MUSIC = "auto"` uses an `.mp3` in the project folder, else the first track in `assets\music`. Otherwise give a track
number or file name from `shortkit.py music` (or a full path). Drop new tracks into `assets\music` and they appear in
the list. `MUSIC_OFFSET = "auto"` lines up the track's loudest section with `CLIMAX`; set seconds to override.
Credit CC-BY tracks in the video description (the Shampoo example used Kevin MacLeod's "Jalandhar", which is not in
`assets\music`: add it there to reuse it).

`LOGO = "auto"` uses `logo.*` in the project folder, else the first file in `assets\logos`. A PNG with transparency is
used as is; a JPG on a fake checkerboard is cut to a clean circle. `LOGO_SIZE = 190`, `LOGO_CENTER = None` (auto:
centred over the AI ✦ watermark). One-off overrides: `build "<project>" --final --music 2 --logo logo_gold.png`.

## short_config.py
```python
STYLE_PRESET = "classic"                        # or "hindi_royal" / "royal"
MUSIC = "auto"                                  # or 2, or "mystery/Lost Frontier.mp3"
TITLE = ("KULDHARA", "THE VANISHED VILLAGE")    # 2nd line red (classic) / gold (royal)
SUBTITLE = "RAJASTHAN  •  1825"                 # classic only
FIX = {"Salfas,": "Saophas,", "-led": "+-LED"}  # word -> word everywhere | "+X" glue | "A|B" split
WORD_FIX = {27.92: "ईस्ट|इंडिया", 45.02: None}  # one word by start time (transcript.txt); None deletes it
DROP = []                                       # words to delete
KEY = ["KULDHARA", "PALIWAL", "1825"]           # always highlighted: names, places, years, numbers
BREAK_AT = [15.06, 28.22]                       # start a caption chunk at these word start times
BREAK_BEFORE = ["AND"]                          # ... or before these words
CLIMAX = 31.84                                  # the climax / twist line (music's loud section lands here)
SHOTS = [
  # (end_time, source_alias, src_start, src_len, zoom_from, zoom_to, flash)
    (0.92, "performing_final", 0.00, 0.92, 1.10, 1.00),
    (3.64, "standing_mountain", 0, 0, 1.00, 1.12, True),     # photo: src values ignored; True = flash / punch cut
                                                              # or a transition name: "iris", "whip_up", "cut" ...
    (None, "performing_final", 2.97, 1.02, 1.00, 1.10),       # last shot runs to the end and fades
]
```
Shots are contiguous (each starts where the previous one ended). `src_len` longer than the shot speeds it up;
shorter means slow motion (motion-interpolated below x0.85).
