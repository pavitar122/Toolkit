# Story script (Hindi default) and voiceover

Write **one Hindi script** `short\script_hindi.txt` and make only the Hindi voiceover. No `script_english.txt`
unless the user explicitly asked for an English Short too; then both scripts keep the same story structure and the
same sentences in the same order.

## Story structure (one flowing paragraph, spoken Hindi)
1. **Hook (first 3 s, ≤ 12 words)**: the most shocking fact as a statement or question, tied to the hook shot.
   Never start with "नमस्ते", the channel name or "आज हम बात करेंगे". Examples below.
2. **Setting** (1-2 sentences): place, year, who lived there. Concrete and visual.
3. **The event as a scene** (3-5 short sentences, present tense feels live): "रात के ठीक बारह बजे... दरवाज़े बंद होते हैं..."
4. **Open loop** at ~40% of the voice: promise the answer later ("लेकिन असली राज़ इससे भी अजीब है...").
5. **Myths vs facts** (2-3 pairs): "कहते हैं... लेकिन सच ये है कि..." Each fact names a number, place or object.
6. **Twist / best explanation** = the CLIMAX line (the strongest fact of the Short).
7. **Open question + loop**: what is still unknown, ending on a line that points back to the hook so the replay
   feels seamless. Then one short CTA: "ऐसे ही रहस्यों के लिए जिज्ञासा को सब्सक्राइब करें।"

## Retention rules (the viewer must reach the end)
- A new picture every 1.5-2 s needs a new concrete thing every sentence (a door, a well, a ship, a compass, a number).
- Sentences of 4-12 words. No two slow sentences in a row; after a fact, a short punch ("और फिर... सन्नाटा।").
- Name exact numbers and years (1825, 84 गाँव, 500 साल): numbers become KEY captions.
- Tease, don't tell: pay off the hook only at the twist.
- No filler ("दोस्तों", "आप जानते हैं"), no "comment करें" in the middle, one CTA at the very end.

## Write for pictures (the footage is planned from this voice afterwards)
Every sentence must be filmable: one concrete thing per sentence. Event lines become clip shots; facts must name a
place, object or document a still can show. Avoid abstract lines nothing can show.

## Length
Voice **58.7-88.7 s** (target 70-80 s). Aim **165-195 Hindi words** (whitespace count, e.g.
`((Get-Content -Raw -Encoding UTF8 short\script_hindi.txt) -split '\s+' | ? {$_}).Count`; the parentheses around
Get-Content are needed, and `wc -w` in Git Bash miscounts Devanagari). Count before TTS.
The pace depends mostly on the `--style` direction, not the word count: with the brisk style below Bodi reads
~2.3-2.6 words/s (170 words = 73.8 s; 183 words with "..." pauses = 69.7 s, Nov 2026). A style asking for "a dramatic pause before every reveal, clear pauses between
sentences" slows Bodi to ~1.8 words/s (a ~190-word script came out 95-101 s, far over the limit). Never add pause
directions to the style. If a take still runs long, cut lines; don't remake the same text hoping for a faster read.

(If the user asks for English too: aim **145-175 words** in `script_english.txt`, also 58.7-88.7 s, with sentences in identical order.)

## Language
Natural spoken Hindi (Devanagari) a 12-year-old follows; common English words (ship, signal, radar, compass) may
stay. No emojis, stage directions or timestamps. Names, places and years must be right: the script is also the
caption text. Legends always marked as legends; real deaths/disappearances told with respect, no gore.

## Files and voiceovers
Save as `<project>\short\script_hindi.txt` (UTF-8, text only). Then run:
```
$env:PYTHONUTF8='1'; $env:PYTHONIOENCODING='utf-8'; TK tts "<project>\short" --script script_hindi.txt --style "gripping, mysterious Hindi storyteller for a YouTube Short, brisk energetic pace, suspenseful, only brief pauses before reveals, no long silences"
```
It writes `short\voiceover_hindi.wav`.

(If two languages requested: also run `TK tts` with `--script script_english.txt` to make `voiceover_english.wav`.)

**Always set `PYTHONUTF8=1` (and `PYTHONIOENCODING=utf-8`) in the same command for every TK call** (tts, analyze,
caps, build): the project folder name is usually Hindi, and without UTF-8 mode ffprobe's output is decoded as
cp1252 and tts/analyze crash with `UnicodeDecodeError: 'charmap' codec...` / `JSON object must be str ... not
NoneType` after the audio is already made (re-running with UTF-8 picks up the cached take).
The default voice is **Bodi** on `gemini-3.8-flash-tts` (the style is a direction, not read aloud). Bodi exists only
on that model: if its daily free quota is used up, tts fails with "voice ... exists only on some models": ask the
user whether to wait or use `--speaker Charon` (works on every model). Remake after a text change: add
`--fresh --force`. Key: `{KIT}\gemini_key.txt`. Missing/out of quota → ask the user for a key from
https://aistudio.google.com/apikey and tell them to paste it into that file (never type or echo a key).

## Example hooks
- Kuldhara: "एक ही रात में पूरा गाँव गायब हो गया... और कोई कभी लौटा नहीं।"
- Bermuda Triangle: "समंदर का एक हिस्सा, जहाँ पचास से ज़्यादा जहाज़ बिना निशान गायब हुए।"
- Roopkund: "हिमालय की एक झील, जिसके किनारे पड़े हैं सैकड़ों इंसानी कंकाल।"
- Dancing plague: "1518 में लोग नाचते-नाचते मरने लगे... और कोई रोक नहीं पाया।"
- English (only for a requested English Short; Kuldhara): "In a single night, an entire village vanished... and no one ever came back."
