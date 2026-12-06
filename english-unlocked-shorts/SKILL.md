---
name: english-unlocked-shorts
description: Builds a 60-90 second vertical YouTube Short (1080x1920 MP4) that teaches one English word OR one English phrase / idiom / phrasal verb (e.g. "burst into tears", "get acquainted with", "break the ice") in Hinglish (Hindi + English, Indian accent) for the "English Unlocked" channel. Writes the Hindi+English script, generates narration with Gemini TTS (Google AI Studio API key), force-aligns the script to the voice for frame-exact word-by-word karaoke captions, re-paces the voice (fast Hindi talk, slow clear English examples, dramatic beats), lets the user pick background music, and renders animated scenes with Remotion. Phrases get their own episode format (literal-vs-real meaning card, how-to-use card with verb forms). Pick from 13 visual themes with reference pictures; every build also makes 4 matching thumbnails (word, question hook, common mistake, study card). Use this whenever the user gives an English word or phrase (e.g. "profound", "resilient", "burst into tears", "get the hang of") and wants a short, reel, video, "word of the day", vocabulary video, English Unlocked content, Verbify content (old channel name), idiom / phrase of the day, or says "make the next word/phrase" / "do the same for <word>" - even if they never mention TTS, Remotion or Shorts. Batch mode - called on a selected folder with no word given, it scans for empty folders and makes one Short per empty folder, the folder name being the word or phrase, with script, music and theme approved automatically; also "make all the shorts in this folder".
---

# English Unlocked - English Word & Phrase Shorts

One input (an English word or phrase) -> one finished `<slug>.mp4` Short, 60-90 s, Hinglish voice-over (Hindi + English, Indian accent),
animated cards synced to the voice, word-by-word captions, ducked background music.

```
word -> script.json -> Gemini TTS (1 request) -> trim
     -> forced alignment of the script to the voice (MMS, every word timed, ~1 min on CPU, cached)
     -> pacing pass: cut at natural pauses, per-phrase speed + designed pauses (word times carried through)
     -> captions + scene cues from those times -> ducked music bed -> Remotion composition -> render MP4
```

## Where things go (important)
- **SKILL_DIR** = the folder that contains this SKILL.md (e.g. `~/.gemini/config/skills/english-unlocked-shorts` in
  Antigravity, `~/.claude/skills/english-unlocked-shorts` in Claude Code). It holds the scripts and assets; never write
  into it.
- **Workspace** = the folder the user has open / selected when they call the skill. Run every command from there.
  Everything for one Short goes into `<workspace>/<slug>/` (slug = word or phrase in kebab-case, e.g.
  `burst-into-tears`): `script.json`, `narration.wav`, `music_bed.mp3`, `_work/` scratch (incl. the Remotion props) and the video `<slug>.mp4`.
- Always call scripts by their full path: `python "<SKILL_DIR>/scripts/build_short.py" ...` (quote it; it may
  contain spaces). Scripts: `build_short.py` (pipeline), `mmsalign.py` (word timing), `gemini_tts.py` (TTS),
  `themes.py` (looks), `thumbs.py` (thumbnails), `remotion_env.py` (Remotion install + render),
  `make_theme_gallery.py` (theme pictures). The video itself is the Remotion project in `<SKILL_DIR>/remotion/`.

## Setup (check once, fix only what is missing)

1. **Node.js >= 18** (with npm), **FFmpeg**, **Python 3.9+** on PATH. Remotion 4.0.530, React 18 and GSAP are used
   from the global npm folder (shared with shortkit / dockit); the first build installs whatever is missing
   (`npm install -g ...`) and Remotion's Chrome Headless Shell (~100 MB) once. Pillow (`pip install pillow`) for thumbnails.
2. Python packages: `pip install numpy torch torchaudio` (MMS forced aligner, required). `pip install cactus-compute huggingface_hub`
   (Shruti: when a take does not read the script it prints what the voice really says; optional).
3. **Gemini API key** from Google AI Studio (https://aistudio.google.com/apikey). Put it in `.env`
   inside this skill folder (copy `.env.example`) or export `GEMINI_API_KEY`. Never print the key.
4. First build downloads the MMS forced-alignment model once (~1.2 GB, free, from dl.fbaipublicfiles.com, cached in
   `~/.cache/torch`). Ask the user before the first download if it is not cached yet.
5. Music: 5 royalty-free tracks (Kevin MacLeod, CC-BY 4.0) are pre-installed in `assets/music/curious/`: Doobly Doo, Investigations, Marty Gots a Plan, Sneaky Snitch, Wallpaper (see `assets/music/README.md`).

If the user has no key yet, stop and tell them how to get one - do not fake the audio.

## Workflow

### Step 1 - Gather the inputs
Needed: the **word or phrase**. Called on a folder with no word (or "make all the shorts in this folder")
-> **Batch mode** below: skip these questions. More than one word (or an idiom / phrasal verb) = **phrase mode** (Step 2b).
Everything else has a default. If the user hasn't said, ask these in ONE message:
- **Script**: use theirs as-is, or should you write it (default: you write it in the English Unlocked format)?
- **Background music**: run `python "<SKILL_DIR>/scripts/build_short.py" music`, show the numbered list, let them pick (or "none").
- **Look (theme)**: run `python "<SKILL_DIR>/scripts/build_short.py" themes` and show the user the reference picture
  `<SKILL_DIR>/assets/themes/gallery.jpg` (all 13 side by side; one theme in 4 moments: `<SKILL_DIR>/assets/themes/<name>.jpg`).
  neon (default), sunrise, midnight, chalkboard, notebook (light), bollywood, ocean, forest, synthwave, mono,
  candy (light), royal, cyber. If the gallery is missing, regenerate it: `python "<SKILL_DIR>/scripts/make_theme_gallery.py"`.
- **Pace**: `dynamic` (default - fast Hindi chat, slow English examples, dramatic beats before reveals),
  `calm` (gentler contrast, a little slower), `flat` (TTS delivery untouched, only dead air trimmed).
- **Voice**: default `Bodi` (warm Indian accent). Others: `Kore` (clear, confident), `Puck` (upbeat), `Aoede` (breezy),
  `Charon` (deep), `Fenrir` (excitable), `Leda` (youthful), `Sulafat` (warm).

### Step 2 - Write `script.json`
Save to `<workspace>/<slug>/script.json`. Full schema and rules: `<SKILL_DIR>/references/script-format.md`. Working example:
`<SKILL_DIR>/assets/examples/profound.json` - copy its structure.

The fixed episode structure (do not reorder; it matches the channel format):

| id | type | what is spoken |
|----|------|----------------|
| hook | hook | `WORD - <one emotional Hindi line>!` |
| intro | intro | "आज सीखेंगे एक powerful word ... Word है - X. इसे बोलते हैं: <हिंदी उच्चारण>।" |
| meaning | meaning | part of speech (English + Hindi) and the meaning in simple Hindi, with "मतलब" |
| ex1-ex3 | example | `Example one: "<English sentence>" - मतलब, <Hindi explanation>।` |
| mistake | mistake | a real common mistake: wrong sentence in quotes, "ये गलत है!", correct word, rule of thumb |
| synonyms | synonyms | 2-3 synonyms in quotes + one "impress people" upgrade |
| outro | outro | teaser of the next word + "English Unlocked को subscribe करो!" |

### Step 2b - Phrase mode (idioms, phrasal verbs, expressions)
Set `"word": "burst into tears"` and `"kind": "phrase"`. Working example: `<SKILL_DIR>/assets/examples/burst-into-tears.json`.
Labels switch to "Phrase of the day" / "आज का phrase", the hook title wraps one word per line, the whole phrase is
highlighted in examples (any verb ending: burst/bursts/bursting), and two phrase-only cards are available:

| id | type | what is spoken |
|----|------|----------------|
| hook | hook | `PHRASE - <one emotional Hindi line>!` |
| intro | intro | "आज सीखेंगे एक ऐसा phrase ... Phrase है - X. ये तब use होता है, जब <situation>।" - **no pronunciation line for phrases** (no "इसे बोलते हैं", no `pron`); say WHEN to use it instead (`display.when`, optional `display.tone` chip like "Casual · Emotions" / "Formal · Office") |
| literal | literal | "शब्दशः देखो, तो ... यानी <funny literal meaning>? नहीं! असली मतलब है - <real meaning>।" |
| usage | usage | the sentence pattern + its forms in quotes (`"bursts"`, past `"burst"`, `"bursting"`), prepositions it needs |
| ex1-ex3 | example | same as words; if the phrase changes shape (get -> got acquainted), set `display.mark` |
| mistake | mistake | the real learner error with this phrase (wrong form, wrong preposition, literal translation) |
| similar | synonyms | 2-3 similar phrases in quotes + one classy upgrade (label shows "Similar phrases") |
| outro | outro | "अगला phrase और भी ... - English Unlocked को subscribe करो!" |

Phrase rules: explain the **literal vs real** gap (that is what makes idioms memorable); show how it fits a sentence
(who does it, tense forms, which preposition: "acquainted **with**"); the mistake must be one Indians really make
(e.g. "bursted", "discuss about", "get acquainted to"). Verify every usage claim before writing it.

Writing rules (words and phrases):
- **Length**: 200-250 spoken words gives about 70-90 s after pacing. The build prints raw and paced length; if the
  video is outside 60-100 s, add/trim a sentence or an example, or set `"tempo"` (0.95-1.05), and rebuild.
- Language: Hinglish, spoken in an Indian accent. Hindi (Devanagari) for explanation, English (Latin) for every
  English word/sentence - never transliterate English into Devanagari in `text` (captions and alignment both rely
  on the Latin spelling).
- **Put English example sentences, the wrong sentence and synonyms in "double quotes"**: quoted words are read
  slower and get their own caption line, and the cards light up exactly when those words are spoken.
- End the line before a reveal with `—` or `:` (e.g. `Word है — profound.`): the pacing pass puts a dramatic beat there.
- Keep the cue words the scenes listen for: "मतलब" (meaning + example Hindi line), "गलत" (mistake card shakes),
  the `right_word` (or `right_cue`), each synonym, "शब्दशः" + "असली" (literal card), each usage form,
  "English Unlocked" and "subscribe" (outro). Missing cues fall back to fixed offsets.
- Short sentences, spoken rhythm, one idea per sentence. Three examples in three different everyday contexts.
- The mistake must be one real Indian learners make; verify the correction is true before writing it.
- ALL-CAPS words are read as acronyms by TTS: put a normal-case copy in `tts_text` (e.g. `Profound - ...`).
- If TTS mispronounces something, add `tts_text` with phonetic spelling; captions still use `text`.
- If the user supplied a script, keep their wording exactly; only split it into segments.

### Step 3 - Build
```bash
python "<SKILL_DIR>/scripts/build_short.py" build <slug>/script.json --out <slug> --music <name|number|none> --theme neon
```
Flags: `--pace dynamic|calm|flat`, `--voice Kore`, `--music-volume 0.12`, `--force-tts` (new voice take),
`--out <folder>` (default `<slug>` in the current folder),
`--render` (build + render `<slug>.mp4` in one go), `--no-thumbs` (skip the thumbnails).

Fills `<workspace>/<slug>/` (`narration.wav`, `music_bed.mp3`, `thumbnails/`, and `_work/` with `voice_raw.wav`, the cached
alignment, `timeline.json` = every word's time, and `remotion/short_props.json` = everything the Remotion composition
draws: scene markup, theme CSS and the GSAP animation timeline). TTS and alignment are cached,
so changing pace, look or music rebuilds in seconds.

Read the build output: `[align] engine=mms: N/N words placed directly` is the healthy line. A `!! the voice does not
match the script` warning means TTS added/skipped words or read the style aloud - listen to `_work/voice_raw.wav`
and rerun with `--force-tts`. `engine=linear` means captions are estimated: fix Setup step 2.

### Step 4 - Check, then render
```bash
python "<SKILL_DIR>/scripts/build_short.py" stills <slug> --at 0,3,9,15,22,50,62,68   # PNGs in <slug>/_work/stills
python "<SKILL_DIR>/scripts/build_short.py" render <slug> --quality high              # 1080x1920 MP4 -> <slug>/<slug>.mp4
```
Look at the stills before rendering. Check: every Hindi character renders (no boxes), nothing sits in the
bottom ~350 px or top ~170 px except the captions/pill (YouTube's UI covers those), the highlighted word in each
example is visible, the caption under each frame matches the card above it. `--quality draft` for fast review renders.

### Step 4b - Thumbnails
Every build also renders 4 vertical (1080x1920) thumbnails in the video's theme into `<workspace>/<slug>/thumbnails/`:

| file | what it shows |
|------|---------------|
| `1_word.jpg` | WORD / PHRASE OF THE DAY, the word huge, its Hindi meaning in a chip |
| `2_question.jpg` | "<WORD> का सही मतलब?" question hook with a giant faded question mark |
| `3_mistake.jpg` | "ये गलती मत करना!": the wrong sentence crossed out vs the right one (meaning card if no mistake segment) |
| `4_card.jpg` | study card: word, pronunciation, part of speech, meaning, example (phrases: literal vs real meaning) |

`all.jpg` shows the four side by side: show it to the user and let them pick. Remake them (e.g. in another theme,
or after editing the script) without rebuilding the video:
```bash
python "<SKILL_DIR>/scripts/build_short.py" thumbs <slug> [--theme candy]
```
Text comes from the script; override it with an optional `"thumbnail"` object in script.json (see
`references/script-format.md`), e.g. a stronger question or mistake headline. Keep claims true (no invented
statistics like "90% लोग ...").

### Step 5 - Deliver
Give the user the full path to `<workspace>/<slug>/<slug>.mp4`, the `thumbnails/` folder (point at `all.jpg`) and a
ready-to-paste metadata block (title, description, hashtags):
- Title: `<WORD> Meaning in Hindi | English Word of the Day | English Unlocked #shorts` (under 100 chars)
- Description: 2 lines of Hindi hook + meaning, the 3 example sentences, "Subscribe to English Unlocked",
  then hashtags (`#shorts #englishwords #learnenglish #spokenenglish #vocabulary #englishunlocked`).
- Mention the actual duration and which music/voice/theme/pace were used so they can ask for tweaks.

### Batch mode: one Short per empty folder
The user makes empty folders named for words or phrases (`Obvious/`, `Break the ice/`, `02. Get_the_hang_of/`),
selects the folder that holds them and calls the skill (no word given, or "make all the shorts in this folder").
Every empty folder becomes one finished Short, made INSIDE that folder.
1. **Scan** (read-only): `python "<SKILL_DIR>/scripts/build_short.py" scan "<selected folder>"`. The selected folder is
   the path the user gave, else the current working directory. It prints:
   - `TO MAKE`: the empty folders, also inside group folders that hold only folders (`Words/`, `Phrases/`).
     A name with more than one word is a phrase (Step 2b).
   - `UNFINISHED`: a `script.json` but no video, from a stopped batch. Continue them first; keep their `script.json`.
   - `SKIPPED`: e.g. "New folder" (not renamed yet) or a name that is not English. Tell the user, never guess a word.
   - `EARLIER SHORTS`: theme and music the Shorts already made here used.
   Folders with files in them are never changed (except `UNFINISHED`). Nothing to make -> say so and stop.
2. **Go, with no questions.** Calling the skill on the folder is the go-ahead for every Short in the list: scripts,
   music, theme, pace and voice are all approved automatically - do NOT ask Step 1's questions. Say in one line which
   words you are making and start at once. Defaults: you write every script; `--music auto` and `--theme auto` (each
   Short gets the track / theme used least by the Shorts next to it, so neighbours look and sound different); pace
   `dynamic`; voice `Bodi`. If the user named a theme, music, pace or voice when calling, use it for all of them.
   Fix an obvious spelling slip in a folder name in the script's `word` and report it; never rename the folder. If a
   name is not a word or phrase at all (`Old videos`), leave it out and say so.
3. **Make them one at a time, each to the end** (so a stop leaves finished Shorts, not half-made ones). Stay in the
   selected folder and pass full paths; for each `<folder>`:
   - write `<folder>/script.json` (Step 2 / 2b, same rules and quality as a single Short; three new examples and a
     real mistake per word, no shared template text between Shorts);
   - `build "<folder>/script.json" --out "<folder>" --music auto --theme auto` (fix any `!!` line: length, a voice that
     does not read the script -> `--force-tts`);
   - `stills "<folder>"`, look at the PNGs in `<folder>/_work/stills`, fix what is wrong and build again;
   - `render "<folder>" --quality high` in the background (several minutes), then check the mp4 exists and is
     60-100 s and look at `<folder>/thumbnails/all.jpg`.
   The video is `<folder>/<folder name>.mp4`. Never run two `stills` / `render` / `thumbs` at once (each one starts a
   Chrome render that takes the whole CPU). While one renders, write and `build` the next script.
4. **Errors**: one Short failing does not stop the batch. Retry once, note it, go on to the next. If the Gemini daily
   quota or the key is the problem, stop the TTS calls, finish the Shorts whose voice is already made, and say which are
   left: calling the skill on the same folder again continues from there (`UNFINISHED`).
5. **Report** at the end: a table (word, folder, length, theme, music, status), the Step 5 metadata block for each
   Short, then skipped and failed folders with the reason.

## How the video is styled (so you can adjust it on request)
- 1080x1920, 30 fps; animated gradient background with soft moving blobs, dot grid, vignette.
- Top: progress bar, channel pill, "WORD OF THE DAY" tag that turns into the word itself once it is revealed.
- Middle: one card per segment, each element entering when the narrator says it: the hook word is on screen from
  frame 0; the intro word card un-blurs on the reveal; example cards highlight the word as it is spoken and show the
  Hindi line on "मतलब"; the wrong sentence shakes on "गलत" and the right card lands on the right word; synonym chips
  pop in one by one (the upgrade word gets a PRO badge); outro brand + subscribe button on their words.
- Lower third (above the Shorts UI): karaoke captions, up to 4 words, upcoming words dim, the spoken word lights up.
- Music is looped/trimmed, faded, and side-chain ducked under the voice (it swells slightly in the pauses).
Visual changes live in `<SKILL_DIR>/assets/short.css` (CSS) and `scene_html` / `scene_tweens` in `scripts/build_short.py`
(markup + GSAP tweens keyed to word times; `remotion/src/Short.tsx` replays them frame by frame);
pacing numbers live in `PACES` there, themes (colours + background patterns) in `scripts/themes.py`
(add a theme there, then `python "<SKILL_DIR>/scripts/make_theme_gallery.py" --only <name>` for its picture). Edit those, not the generated project.

## Troubleshooting
- **`API key` / HTTP 403**: key missing, wrong, or Gemini API not enabled for that project.
- **HTTP 429 / quota**: free-tier TTS limits are low. Wait and re-run; finished audio is cached.
- **HTTP 404 on model**: Google renames preview TTS models. Pass `--tts-model gemini-2.5-flash-preview-tts`
  (or the current name from https://ai.google.dev/gemini-api/docs/speech-generation).
- **Voice reads the style instruction aloud**: the build warns; rerun `--force-tts`, or set a shorter `"style"`.
- **Wrong English pronunciation**: add `tts_text` for that segment with phonetic spelling, `--force-tts`.
- **Captions off**: check the `[align]` line. `engine=linear` = aligner missing (Setup step 2). Low confidence
  warning = the audio doesn't match the script (new TTS take). Word times are in `_work/timeline.json`.
- **Accent not Indian enough** (English sentences drift American): the default style puts the Indian accent first and
  the request sends `languageCode: "en-IN"`. If it still drifts, rerun `--force-tts` for a new take, or set a custom
  `"style"` that leads with the accent. `"language_code": "hi-IN"` (or `""` for none) changes the locale.
- **Pacing feels rushed / too slow**: `--pace calm`, or `"tempo": 0.97` in the script, or edit `PACES`.
- **Hindi shows as boxes**: the render copies `<SKILL_DIR>/assets/fonts` into `_work/remotion/public/fonts`; check
  those files exist, then render again.
- **Remotion render fails**: `npm root -g` must work; delete the half-installed package from that folder and run
  the build again (it reinstalls Remotion 4.0.530 / gsap 3.12.5). Chrome Headless Shell: `npx remotion browser ensure`.

## Notes
- Do not commit or echo the API key. Music must be royalty-free / properly licensed for monetised YouTube.
- One word per run, or a whole folder of empty word folders in batch mode (see Batch mode).
