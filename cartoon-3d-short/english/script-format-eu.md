# script.json format

```json
{
  "word": "profound",              // the English word or phrase (lowercase), e.g. "burst into tears"
  "kind": "word",                   // "word" | "phrase" (auto: more than one word = phrase)
  "channel": "English Unlocked",
  "voice": "Bodi",                  // Gemini prebuilt voice (optional)
  "style": "...",                   // TTS direction (optional; omit for the built-in dynamic teacher style)
  "language_code": "en-IN",         // TTS locale (optional; default en-IN = Indian English accent)
  "pace": "dynamic",                // dynamic | calm | flat (optional, --pace overrides)
  "tempo": 1.0,                     // 0.95-1.05 global speed on top of the pace profile (optional)
  "thumbnail": {                    // optional: override thumbnail text (all keys optional)
    "title": "PROFOUND",            //   the big word (default: word)
    "meaning": "बहुत गहरा",          //   Hindi meaning chip (default: meaning_hi / literal.real)
    "question": "<b>PROFOUND</b> का सही मतलब?",   // thumbnail 2 (<b> = accent colour)
    "mistake_title": "ये गलती मत करना!",            // thumbnail 3 headline
    "hook": "जीभ जल गई!",                          // cartoon thumbnail 4, top label (default: the hook subtitle)
    "after": "CAUTIOUS = सावधान"                    // cartoon thumbnail 4, bottom label (default: WORD = meaning)
  },
  "segments": [ { ... } ]
}
```

Every segment: `id` (unique), `type`, `text` (spoken AND shown as captions), optional `tts_text` (what TTS reads if
different, e.g. normal-case or phonetic spelling), optional `pause_after` (seconds of silence after the segment;
default comes from the pace profile, ~0.4-0.55), and `display` (what the card shows).

Punctuation drives the pacing and captions:
- `"double quotes"` around English sentences / synonyms -> read slower, start a fresh caption line.
- `—` or `:` before a reveal -> dramatic beat (`Word है — profound.`).
- `.` `!` `?` `।` -> sentence pause; `,` -> short pause. Long TTS silences elsewhere are trimmed.

`display` strings may contain `<b>...</b>` where noted (rendered in the accent colour).

| type | display fields | spoken cue the card waits for |
|------|----------------|-------------------------------|
| hook | `title` (big letters, usually the WORD), `subtitle` (Hindi hook, `<b>` ok) | second spoken word |
| intro | **word:** `word`, `pron` (Hindi pronunciation, e.g. "प्र-फाउन्ड"). **phrase:** `word`, `when` (situation it is used in, `<b>` ok, e.g. "जब कोई <b>अचानक</b> रो पड़े"), optional `tone` (chip, e.g. "Casual · Emotions"), optional `when_cue` (default "जब") - no `pron` for phrases | the word (un-blur), then `pron` (word) / `when_cue` (phrase) |
| meaning | `pos` (e.g. "Adjective (विशेषण)"), `meaning_hi`, `meaning_en` (optional) | "मतलब" (English "means"/"meaning" also work) |
| example | `label` ("Example 1"), `en` (word/phrase auto-highlighted), `hi`, optional `mark` (exact text to highlight, e.g. "got acquainted") | the word in the quote, then "मतलब"/"यानी" |
| mistake | `wrong`, `wrong_word`, `right`, `right_word`, optional `right_cue` (spoken word that brings in the ✓ card, e.g. "सही"), `note` (`<b>` ok) | first word of `wrong`, "गलत", `right_cue`/`right_word`, first word of `note` |
| synonyms | `items` (list, 2-4; phrases ok), `highlight` (item that glows + PRO badge), optional `label` | each item |
| literal | `literal` (word-by-word meaning, shown crossed-out-ish), `real` (true meaning, `<b>` ok), `literal_cue` (default first word of `literal`, use "शब्दशः"), `real_cue` (default "असली"), optional `note`, `label` | `literal_cue`, `real_cue` |
| usage | `pattern` (e.g. "Someone + <b>burst into tears</b>"), `forms` (list of chips, e.g. ["bursts", "burst", "bursting"]), optional `note`, `label` ("How to use") | each form, first word of `note` |
| outro | `next` (teaser, `<b>` ok); channel name + subscribe button are automatic | the channel name ("English Unlocked"), "subscribe" |
| generic | `title`, `body` - for any extra segment (e.g. "Word origin") | segment start |

Extra segments can be inserted between the standard ones (e.g. a `generic` "Did you know?" card or a 4th example)
if the video is shorter than ~60 s.

Timing is automatic: every word is force-aligned to the voice, each scene starts just before its first word and
lasts until the next scene starts.
