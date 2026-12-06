# Edit with shortkit (Hindi Short in `facts` look, AI Verse logo)

`<project>\short\` holds the plan-named stills (`img01_map.jpg` …), the 5 clips, `script_hindi.txt` and `voiceover_hindi.wav`
(intake: `references/flow.md`). By default, edit is run directly in `short\` (no sub-folders or `--each` needed).

## Music (picked by the script's taste, don't ask; files are CC-BY Kevin MacLeod, in shortkit's library)
Root: `{KIT}\assets\music\` (mood folders curious, dark, epic, inspire, mystery, wonder; titles, feel and credit
lines in `library.json` there; `TK music` lists every track). The pick is automatic: shortkit reads the Short's
script (`script_*.txt` next to the footage; else `_work\transcript.txt`),
scores its words for dark / eerie / tense / mystery / mystical / epic / uplifting / calm / playful,
weighs the hook and the ending as much as the middle, and takes the library track whose feel matches best:
```
TK music "<project>\short" auto
```
It prints the script taste and the 5 best tracks with their match, and writes the winner into the config
as `MUSIC = "mystery/Lost Frontier.mp3"` (so the build and the report name a fixed track). Run it once the script
is final (after the first analyze; it can be set while the user makes the assets). Check the printed taste fits the
story; if the top track clearly doesn't (a bouncy track under deaths), a script word is misleading it: pick the best
fitting track from the printed list instead, `TK music "<project>\short" "dark/Spider Eyes.mp3"`. The user names a track
or says "no music" → that wins (none → `MUSIC_VOLUME = 0.0`).
**Never use the dockit `india\` tracks** (Hidden Wonders, Dhaka, Himalayan Atmosphere, Jalandhar, Lotus) as a
Short's background music: the user banned them, not even as a fallback (they are not in shortkit's library and the
auto pick skips them).
Credit line for the YouTube description: `"<Title>" Kevin MacLeod (incompetech.com), Licensed under Creative Commons:
By Attribution 4.0 License, http://creativecommons.org/licenses/by/4.0/`

## Order (all TK calls with `$env:PYTHONUTF8='1'; $env:PYTHONIOENCODING='utf-8'`)
1. **Raw clips in, then analyze.** Copy `_flow\v_clip_N.mp4` (raw, with the "Veo" mark) to `short\clip_N.mp4` and
   run `TK analyze "<project>\short"`. Analyze must see the raw corner: on already-cleaned clips its watermark
   finder crashes (`ValueError: zero-size array ... maximum` in `find_watermark`).
2. **Clean the clips (before the first build).** Veo burns "Veo" into the bottom-right corner (x ≈ 684-706,
   y ≈ 1254-1264 of 720x1280), outside the AI Verse logo; SHOTS zoom does not remove it. Overwrite each
   `short\clip_N.mp4` with a cleaned copy (same size, same timing, so the analyze inventory stays valid):
   `ffmpeg -y -i _flow/v_clip_N.mp4 -vf "crop=676:1204:22:38,scale=720:1280:flags=lanczos" -c:v libx264 -crf 14 -preset slow -c:a copy short/clip_N.mp4`
   Check one frame's corner. Shot segments are cached by their ffmpeg command, not the file content: if a clip file
   is ever replaced after a build, delete `short\_work\seg\` before building again.
3. Write `short\short_config.py` (below) → `TK caps "<project>\short"` →
   fix orphans → `TK build "<project>\short"` (background).

## Hindi config (default: `short\short_config.py`)
```python
STYLE_PRESET = "facts"
THUMB_DIR = "thumbnails"
OUTPUT = "Final_Short.mp4"
THUMB_TEXT = ("KULDHARA", "एक रात में गायब")   # 2-5 words; THUMB_BADGE = "सच या झूठ?" (or "100% सच")
LOGO = "ai_verse_logo.png"; LOGO_SIZE = 190; LOGO_CENTER = None     # AI Verse only, never another logo
MUSIC = "<path from TK music>"; MUSIC_OFFSET = "auto"; MUSIC_VOLUME = 0.25   # none: 0.0 (0.25 keeps the voice clearly on top)
VOICE_GAIN = 1.7; ENCODE = "fast"
TITLE = ("KULDHARA", "एक रात में गायब गाँव")    # or ("कुलधरा", "..."); line 1 ≤ 14 letters
FIX = {}; WORD_FIX = {}; DROP = []
KEY = [...]                         # names, places, years, numbers in Devanagari/digits ("1825", "84", "पालीवाल")
BREAK_BEFORE = []; BREAK_AT = []    # fix orphan chunks ("थे.", "गया,") seen in TK caps
CAPTION_Y = 1330
CLIMAX = <start of the twist / best-explanation line>
SHOTS = [ (end_time, alias, src_start, src_len, zoom_from, zoom_to[, flash]), ... ]
```

## Two languages (skip unless the user explicitly asked for an English Short too)
Default is the Hindi Short alone: never make an English version on your own. Only on request: `TK analyze
"<project>\short" --each` makes sub-projects `short\short_hi\` (the Hindi config above without its `OUTPUT`
line and with `THUMB_DIR = "../thumbnails_hi"`, output `Final_Short_hi.mp4`) and `short\short_en\` (`STYLE_PRESET = "classic"`,
`THUMB_DIR = "../thumbnails_en"`, `SUBTITLE`, `THUMB_BADGE = "FACT OR MYTH?"`, output `Final_Short_en.mp4`; SHOTS
from the plan's `en time` column). `TK caps` and `TK build` on `short\` then run both languages one after the other;
every `short\...` path below becomes `short\short_<lang>\...`.

## Extra look from the same segments (only when the user asks, e.g. "also the royal look")
Each shot segment (`_work\seg\`) is cached by its exact ffmpeg command, and the only look-dependent part of that
command is the colour `GRADE` (+ `FLASH_COLOR`). Building a second look in the same project re-renders every
shot unless both looks share one `GRADE`. The facts preset brings its own grade, hindi_royal uses the kit
default, so **pin one `GRADE` in `short\short_config.py`** → the extra build renders no shots, only the
final pass (captions, bar, title, logo, music: ~2 min instead of ~6-10). Tested Nov 2026: 0 shots re-rendered, 138 s.
```python
GRADE = "eq=contrast=1.07:saturation=1.1:gamma=0.98,vignette=angle=PI/5"   # shared by both looks
```
(the kit default: natural, fits both looks. For a punchier, more saturated pair use the facts grade
`"eq=contrast=1.1:saturation=1.25,vignette=angle=PI/7"`; dark topics may use the mystery grade. One value for both.)
Leave `FLASH_COLOR` unset (white in both looks).

After the normal build, switch the look line of `short\short_config.py` in place:
`STYLE_PRESET = "hindi_royal"; OUTPUT = "Final_Short_royal.mp4"; THUMB_DIR = "thumbnails_royal"`
→ `TK build "<project>\short"` → no "shot NN … done" lines may appear (if they do, the grade differs: check
`GRADE`). Then set the look line back. Builds run one after the other, never at the same time.

**Thumbnail folder (one per Short, always).** `_work\thumb_*.jpg` is overwritten by every build, so the Short
keeps ALL its thumbnails (6 layouts + `thumb_options.jpg` + the chosen thumbnail) in its own `THUMB_DIR` folder,
`short\thumbnails\`. A thumbnail-only redo (`TK thumb "<project>\short" --layout <name>`) refreshes that folder too.

## Writing short_config.py (keep everything from `# ===== INVENTORY` down)
Read `short\_work\transcript.txt` word timings and the scene ranges in the inventory, plus one 0.5 s-step frame
sheet of all 5 clips (Veo dissolves between shots, so the inventory shows fewer scenes than were asked for: time the
shots from the frame sheet; ffmpeg -ss + PIL, no `drawtext`).
Aliases: clips are `"1"`..`"5"` (from `clip_N.mp4`), photos are the file name without `.jpg` (`"img07_atoll"`).
Change only the part above `# ===== INVENTORY` with the file editing tool (replace the `NAME = ...` lines with the
Hindi config above and the `SHOTS = [ ... ]` block in place; the file is UTF-8). Analyze writes
`STYLE_PRESET = "hindi_royal"` for Hindi: set it to `"facts"`. Never pass Hindi text through `python -c`, heredocs
or echo: quoting breaks on it.
### SHOTS rules (copy the shot plan; this is what makes scenes match the voice)
- Each shot_plan.md row → one SHOTS row; re-check its times against the final transcript (word starts). Same
  aliases in the same order.
- One row per 1-2.2 s, every `end_time` = a word start; each shot shows what those words say.
- Clip rows: `src_start` inside the right shot of the frame sheet, `src_start + src_len` ≤ the inventory scene end
  (never cross a scene cut). Photo rows: `0, 0`.
- Open on clip 1 (`"1"`), never a photo: the first ~3.4 s are only clip rows, 0.8-1.6 s each, `True` flash on the
  2nd or 3rd cut. `build` warns `hook: ...` otherwise (fix it). Keep `HOOK_FX` unset (= "punch": title slam-in, top
  shade, punch-in on hook cuts); `HOOK_FX = "plain"` only if the user wants the old soft title. A cut on every reveal word; end on the finale wide (last row `end_time = None`).
- Zoom alternates: clips 1.00↔1.06, photos 1.00→1.12 (myth stills 1.12→1.00 for a pull-back feel).
  ~5-7 `True` flashes on reveal cuts ("लेकिन सच...", numbers, the twist): they become punch / flash transitions.
- Transitions: leave `TRANSITIONS` unset. Every cut gets a Remotion transition picked for it (whips and zooms in the
  hook, then whip / zoom / spin / wipe / iris / blur / glitch varied); build prints the mix (`transitions: N cuts ...`).
  To pick one yourself, put its name as the 7th value: an `"iris"` on the finale reveal, `"glitch"` on a myth, `"cut"`
  for a hard cut. The first build renders the transition frames with Remotion (~1-3 min more); unchanged ones are
  reused. `TRANSITIONS = "cut"` only if the user wants plain hard cuts or Remotion cannot run.
- No reused footage; slow motion (`src_len` < 0.85 × shot) only on 2-4 dramatic shots (renders ~5x slower).
- Write a `# what it shows   "the words"` comment on every row.

### Captions
Run `TK caps` and read the list. One-word chunks at sentence ends ("है.", "थे.", "पहले!", "हैं,") → add the start
time of the word before them to `BREAK_AT` so they pair up ("गुज़रता है."); run caps again.

## Check (each build)
build prints ALL CHECKS PASSED, or only "FAIL watermark of N reaches …px" lines for the Veo clips (they measure the
clip's own corner, not the final video): then crop the final video's bottom-right at two clip times (ffmpeg -ss,
`crop=400:300:680:1620`) — the AI Verse logo and no "Veo" text = fine. Look at `short\_work\verify_sheet.jpg`:
captions show Hindi letters joined; its first frame can be before the title fades in, so grab the frame at 1.2 s for the hook
title — both lines real letters, never empty boxes (□). A build line "note: ... has no glyphs for ..." means a font
was swapped: check that text. Report length, LUFS / true peak, thumbnail layout + headline, and that
the look's thumbnail folder holds all 6 layouts + `thumb_options.jpg` + the chosen thumbnail.
