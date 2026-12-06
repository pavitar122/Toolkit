# English Unlocked cartoon: script.json

## Default episode: the STORY format (use it unless the user asks for the old lesson format)

Viewers did not learn from the lesson format (hook, intro, meaning, three unrelated examples, mistake, synonyms):
ten places and ten casts in 70 s, people standing and talking, the meaning said but never seen. The story format
teaches the way people remember. The viewer SEES the word happen to one character. The picture stops on that
moment and names it. The same characters then use the word again, and finally the viewer is tested.

The story is built like the bridge short (`resources/SCRIPT_example.md`; the script formula all 20 reference shorts
follow is in `resources/references/STYLE_BIBLE.md` > Script formula). A viewer only stays for the word if they want
to know how the story ends, so the story comes first and the word is its punchline.

| bridge short beat | English Unlocked beat | segment |
|---|---|---|
| **Hook**: the climax stated as a fact, no setup ("Seventy-four soldiers knocked down an iron bridge just by walking across it.") | the funniest / worst moment of the story stated as a fact with stakes, then one specific curiosity line | `hook` |
| **Setting**: year, place, pride | who, where, what they WANT, and the rule or risk ("Don't touch it!") | `story` 1 |
| **Action**: escalation over 3-4 beats, each a little bigger | the rule of three ("एक उंगली... फिर एक चम्मच... फिर पूरा piece!"), each beat bigger than the last | `story` 2(-3) |
| **Snap**: the moment it breaks | the moment the word HAPPENS: the peak of the story, on a close-up | last `story` |
| **Deadpan double line** ("Luckily... / Unluckily...") | one dry two-part joke ("Chintu को लगा, किसी को पता नहीं चलेगा। पता तो सबको चल गया।") | snap or `freeze` |
| **"You see," + an everyday analogy** | "रुको!" The picture rewinds and names the word; the meaning is said in words that describe what we just saw | `freeze` |
| **Consequence**: the rule it created | what happens because of it: the other person says the word to the protagonist | `example` 1 |
| **Callback twist** ("...cross every bridge like a crowd of tourists") | the tables turn: the protagonist uses the word on someone else (Papa caught with laddoo crumbs), then an ironic last line | `example` 2 + `outro` |

| # | type | length | what happens |
|---|---|---|---|
| 1 | `hook` | 3-5 s | cold open on the climax (the snap) in one close-up face. The voice states it as a fact with stakes ("पूरे मुँह पर cake लगा है, फिर भी Chintu कहता है — \"I didn't eat it!\""), then ONE specific curiosity line that promises the word ("इस झूठ के लिए English में एक perfect word है।"). A bare "इसे English में क्या कहेंगे?" with no stakes line before it is too weak. Card = the word. |
| 2-5 | `story` x 3-4 | 4-8 s each | setup (want + rule), then escalation (each beat bigger), then the snap (the word happens). Same 2 characters, same place, told in Hinglish the way a friend tells it. Something visible happens in every beat (a prop, a face, a walk-in, a cut to a close-up). The word is NOT explained yet; an English line in quotes may already use it. `display.scene` chip ("शाम · घर", "10 minute बाद"). |
| 6 | `freeze` | 6-9 s | "रुको!" The picture rewinds to the snap, freezes on the character and creeps into the face, while the voice names the word and gives the meaning in words that describe what we just saw ("Chintu का झूठ बिना बताए साफ़ दिख रहा है ना? इसे कहते हैं — obvious. मतलब — साफ़, ज़ाहिर, जो सबको दिख जाए."). Cards: the word (+ pronunciation), the Hindi meaning, one plain line (`simple`), optional English meaning. |
| 7-8 | `example` x 2 | 6-9 s each | the story goes on. Example 1 = the consequence: the other person says the word to the protagonist. Example 2 = the reversal: the protagonist uses the word on someone else, or the same thing now happens to the other person. Card: the full English sentence, word highlighted, Hindi meaning under it. |
| 9 | `quiz` | 8-11 s | "अब आपकी बारी!" a fill-the-blank / which-is-right question, 2-3 options read out, a thinking pause, "सही जवाब — B ...", then the reason (`why` card). Use it for the common mistake (obvious vs obviously, bursted vs burst). |
| 10 | `outro` | 5-8 s | ONE ironic callback line that ends the story ("अब घर में दो cake चोर हैं — और दोनों के मुँह पर सबूत!"), then the comment prompt + subscribe. Cards: "याद रखो" recap (word = meaning + example 1, automatic), comment prompt, SUBSCRIBE. Use `shot: "quiz"` so the cards have room. |

Optional between 6 and 7 when needed: `literal` (phrases whose words mislead: "Burst मतलब फटना — पर यहाँ कुछ नहीं
फटा!"), `usage` (verb forms), `mistake`. Skip `synonyms` in this format (one new idea per Short). Total 60-80 s.
Complete examples: [`examples/obvious-story.json`](examples/obvious-story.json) (word) and
[`examples/burst-into-tears-story.json`](examples/burst-into-tears-story.json) (phrase, with a `literal` beat).

### Finding the story (before writing any line)
The word must be the punchline of a situation a kid could act out with faces, props and walks. Ask "at which moment
would a real person say this word?", then build the story backwards from that moment: snap first, then the want and
the rule that lead to it, then the escalation between them.

| word kind | the situation that shows it | example |
|---|---|---|
| feeling / reaction (burst into tears, furious, relieved) | a small want, then something takes it away (or gives it back), then the face | the ice cream saved up for all week falls on the ground |
| quality / adjective (obvious, stubborn, generous) | a contrast everyone can see: what someone says vs what we see, or a choice nobody else would make | cake on the face + "I didn't eat it!" |
| action / phrasal verb (give up, show off, run out of) | a goal and three tries that get bigger; the word is the last try or the end of trying | three tries to open a jar of pickle, then he gives up |
| idiom (break the ice, piece of cake) | the literal picture is a joke (a `literal` beat), the real meaning is the story | two shy kids at a party, one tells a silly joke |
| abstract (opportunity, consequence, patience) | a tiny cause and a visible effect, told as a mini fable | homework skipped three times, then the test |

Test the idea: if the hook line is not funny or surprising on its own, or the snap cannot be shown in ONE close-up,
pick another situation.

### Episode recipes: make every Short different
The 20 reference Shorts (study: `resources/references/reports/sheets.md`) never repeat a world, and they rotate
through eight story engines. Do the same: pick the engine that fits the word, and never use the same engine, the
same protagonist type or the same main place in two Shorts in a row. Write the recipe name in a top-level
`"recipe"` field (the build prints it, so it is easy to see what the last Shorts used).

| recipe | shape (story beats -> where the word lands) | fits words like | world + cast + picture |
|---|---|---|---|
| `mocked` (mocked, then proven right) | hero does something odd -> others laugh -> it gets worse -> the odd thing wins | stubborn, confident, patient, persevere, have the last laugh | `ground` / `station`, a crowd of 3-4 (`friend`, `student`, `man`), `high` shot of the laughing crowd, the same crowd `shock` at the snap |
| `loophole` (clever trick) | a rule ("No phones in class!") -> the hero finds the gap -> it works, step by step -> the rule-maker's face | clever, sneaky, technically, find a way, outsmart | `school` / `library`, a `sign` with the rule, `boss` or `host` as the rule-maker, `over` shots |
| `caught` (reversal) | someone schemes -> it looks like it worked -> the twist shows who really knew | obvious, caught red-handed, suspicious, give away | `home` / `sweets`, a prop that gives it away (crumbs, cake), `close` on the guilty face |
| `escalate` (arms race) | three tries, each bigger -> it breaks or flips | give up, overdo, go overboard, make matters worse, last straw | `market` / `chai`, props that grow (cup -> plate -> cake), `low` shots, a `kick` at the snap |
| `you` ("Imagine you...") | second person: "आप bus stop पर खड़े हो..." -> the everyday moment -> the word | awkward, embarrassed, relieved, procrastinate, déjà vu | `busstop` / `street`, the protagonist is "आप" (the `friend` or `student`), close-ups on the face |
| `fable` (a want and its price) | a temptation -> the price -> a quiet last line | greedy, regret, grateful, content, bittersweet | `park` / `square`, `golden` light for the turn, `elder` as the wise one |
| `test` (experiment) | "Let's test it!" -> set up -> run -> surprising result | curious, hypothesis, prove, figure out, try out | `library` / `clinic`, a `sign` naming the test, a `student` scientist, `high` angle on the setup |
| `misunderstood` (literal vs real) | someone takes the phrase literally -> chaos -> the real meaning | idioms: break the ice, piece of cake, cost an arm and a leg, under the weather | any world, a `literal` beat where the `host` goes `dazed`, then the story |

How the reference makes each world feel complete, done with this engine:
- **One world, 3-4 places**: the story at its main place, then the examples / quiz / outro at 2-3 other places in
  the same town. A `town` seed + `season` makes the whole town look different from the last Short
  (`"town": {"season": "autumn"}`; default: picked from the word).
- **Named places**: put a story sign at the main place: `"set": [{"name": "sign", "text": "CAKE SHOP", "color":
  "#c0353a"}]` (English or Hindi, short; it shrinks to fit). The sign tells the setting so the narration does not.
- **A light change at the turn**: `light: "golden"` on the freeze or the emotional beat, day everywhere else.
- **Angles**: `high` to open a place or show a crowd, `low` for kids and drama, `over` for dialogue, `close` for
  the snap.
- **A recurring hero look**: the same protagonist type and prop in every scene (the cap, the cake plate), so the
  thumbnail face is recognisable.

Writing rules (story format):
- One named protagonist (Chintu, Riya, Pinky, Golu...) and one other person. Kids and family situations work best.
  A tiny want (cake, ice cream, a cricket ball, the TV remote) gives the story stakes in one line.
- The situation must show the meaning WITHOUT words: cake on the face = obvious; a dropped ice cream = burst into
  tears; a dozing man = tired. If you cannot show it with faces, props and walks, pick another situation.
- Escalate: every story beat is bigger than the one before. The word happens at the peak, never in the middle.
- Never say what the viewer already sees ("Chintu खुश है"). Say what they cannot see: what he wants, what he
  thinks, what happens next. Every sentence is still acted on screen.
- Fast and tight like the bridge voice: short sentences (6-12 words), no filler ("तो दोस्तों", "आज हम सीखेंगे").
  The only long pauses are the freeze's "रुको!" and the quiz's thinking time.
- Hinglish narration, story energy. Characters' own lines are short English quotes in the narration (the captions
  show them; there are no speech bubbles).
- No explaining in the story beats. The freeze is the explanation, in one or two short lines.
- One deadpan two-part joke per Short and one ironic twist at the end.
- **Different characters every Short.** Do not default to boy + woman: rotate the protagonist and the other person
  through the whole cast (`boy`, `girl`, `kid`, `student`, `man`, `woman`, `elder`, `boss`, `friend`, `host`) and
  name them fresh (Chintu, Riya, Golu, Pinky, Bunty, Dadaji, Sharma ji, Neha Didi...). Inside one Short the
  protagonist stays, and each later scene may bring in ONE new face (Papa in example 2, Dadi in the outro), so
  the reversal and the twist happen to someone new.
- **Different places.** The story beats stay at one place (it is one moment), but the examples, the quiz and the
  outro each move to a new place (`home` -> `school` -> `park` -> `market` -> `street` -> `office` -> `square`):
  every new place opens on an establishing crane shot. Use `light: "golden"` for one emotional beat at most.
- **Different camera angles.** Give each story beat its own `shot`, never the same one twice in a row: setup `wide`
  or `two`, escalation `over` / `low` (kids, drama), snap `close` (`cam: "close"` on the reaction), examples `two`
  / `over`. Put `cam` on reactions to cut to a person with a new framing (`"cam": "low"` on a kid's jump,
  `"cam": "over"` on the person listening). The planner already cuts to a close-up on strong reactions and rotates
  the cut-backs through over-the-shoulder, low, high, medium and two-shot angles (`"vary": false` in `cartoon` turns that
  off for one segment).
- Something changes on screen in the first second of every segment (a walk-in, a face, a prop, a cut).
- No thought clouds: show what someone wants with a face or a prop (`lick` looking at the cake).
- Text cards explain; decoration does not. Use the cards below (word, meaning, plain line, sentence + Hindi, quiz
  reason, recap). Do not add rings, arrows, badges or other on-screen graphics.

Checklist before the first TTS call (read the script out loud):
1. Does the first sentence alone make you want to see the rest?
2. Is each story beat bigger than the last, and does the word happen at the top?
3. Could a viewer with the sound off guess the meaning from the faces and props?
4. Do both examples continue the SAME story (consequence, then reversal)?
5. Does the last line before the comment prompt land a twist or a callback?
6. Are the characters different from the last Short, does each later scene have a new place, and does no `shot`
   repeat twice in a row?

### story-format segment types

| type | display | cues the build finds |
|------|---------|---------------------|
| story | `scene` (small place/time chip, `<b>` ok), optional `mark` (exact form of the word used here) | `hit` (the word, if spoken) |
| freeze | `word`, `meaning_hi`, `simple` (one plain Hindi line, `<b>` ok), optional `en_meaning` (short English meaning), `pron` (single words), `stop` (chip before the reveal, default "रुको!") | `reveal` (the word), `m` ("मतलब"/"यानी"/"means"), `simple` (its first word) |
| example | as in the lesson format: `en` (full sentence, word auto-highlighted, `mark` for an exact form), `hi` | `q`, `hit`, `hi` |
| quiz | `q` (question / sentence with ___, `<b>` ok), `options` (2-3), `answer` (0/1/2, "A"/"B"/"C" or the text), `why` (the reason, `<b>` ok), optional `answer_cue` (default "जवाब"), `why_cue` (default "क्योंकि"), `opt_cues` (spoken word per option when it differs from the option text) | `opts`, `ans`, `why` |
| outro | + `comment` (comment prompt, `<b>` ok), `comment_cue` (default "comment"), `recap` (`false` = off, or `{"label", "word", "meaning", "example"}` to override the automatic one) | `cm` |

`freeze` has no cast: its `cartoon` says what to replay: `{"replay": "<story segment id>", "at": "<spoken word in
that segment | cue name | seconds>", "spot": "<who | cast index>"}`. Defaults: the last story segment, the moment
the word is said there (else its last reaction), and the person reacting then. The picture holds 0.5 s after `at`
(`hold_after`). The only freeze effects are a light tint while it rewinds, a soft dim around the face and the slow zoom. When the quiz shows "___", say "blank" in `tts_text`.

Pacing: story beats are a little quicker, the freeze slower; the last "?" of a quiz gets 1.7 s of thinking time.

## Old LESSON format

Same file as English Unlocked ([`script-format-eu.md`](script-format-eu.md), kept in this skill: word / phrase, segments, `text`,
`tts_text`, `display`, quotes and `—` for pacing). Copy that format exactly; this mode only ADDS acting directions:
an optional top-level `"light"` and an optional `"cartoon"` block per segment. A segment without `cartoon` gets a
sensible default (the host explains, reacts on the card's key word).

```json
{
  "word": "burst into tears", "kind": "phrase", "channel": "English Unlocked", "voice": "Bodi",
  "light": "day",
  "segments": [
    {
      "id": "ex2", "type": "example",
      "text": "Example two: \"The little boy burst into tears when his ice cream fell.\" — यानी आइसक्रीम गिरी, और बच्चा तुरंत रो पड़ा।",
      "display": { "label": "Example 2", "en": "The little boy burst into tears when his ice cream fell.", "hi": "आइसक्रीम गिरी, और बच्चा तुरंत रो पड़ा।" },
      "cartoon": {
        "place": "park", "shot": "low",
        "cast": [
          { "who": "boy", "x": -0.3, "expr": "grin", "prop": "icecream",
            "react": [ { "on": "fell", "expr": "shock", "prop": "none", "kick": true },
                       { "on": "आइसक्रीम", "expr": "pained", "fx": "tears", "jump": true } ] },
          { "who": "elder", "x": 0.75, "expr": "smile", "react": [ { "on": "रो", "expr": "nervous", "fx": "sweat" } ] }
        ],
        "fx": [ { "on": "fell", "fx": "puff", "x": -0.1, "y": 0.35, "size": 0.7 } ]
      }
    }
  ]
}
```

## `cartoon` fields

| field | values | default |
|---|---|---|
| `place` | `street` `square` (fountain) `park` (trees, benches) `market` (fruit stalls, BAZAAR sign) `school` (blackboard with the word, SCHOOL sign) `home` (bench, bushes) `office` (desk, OFFICE sign) `river` (= park) `station` (platform, track, STATION board) `chai` (tea stall, benches) `busstop` (shelter, BUS STOP sign) `ground` (open cricket ground, stumps) `library` (desk, LIBRARY sign) `clinic` (bench, CLINIC sign) `sweets` (two stalls, MITHAI sign); indoor sets: `workspace` (office floor, cubicles, city windows) `cabin` (boss's cabin: desk with BOSS nameplate, bookshelf, plant) `livingroom` (sofa, rug, TV, family photos) `wedding` (SHAADI MUBARAK drapes, stage, marigolds, tables) `classroom` (the word on the blackboard, benches) `kitchen` (counter, stove, pressure cooker, fridge) `bedroom` (bed, study table, posters) `cafe` (menu board, counter, round tables) `doctor` (exam bed, eye chart, doctor's desk) `kirana` (shelves of packets, glass counter, sacks). Indoor-only `set` items: `plant` (potted plant), `notice` with `text` (a notice pinned on the back wall) | by type: hook street, intro/meaning/synonyms square, literal park, usage/mistake school, story home; examples and the quiz: places picked by the town seed (different every Short) |
| `shot` | `close` (one face, big reaction) `medium` (1-2 people, default) `two` (two people, camera to one side) `wide` (establishing, no blur) `low` (low angle, small kids, drama) `over` (tilted, over one shoulder) `high` (looking down ~35° on the group: open a place, show a crowd) `quiz` (people low in the frame, the cards own the top half) | hook close, literal/examples two, rest medium |
| `light` | `day` `golden` (sunset, backlit, warmer and darker: use for 1 emotional moment at most) | top-level `light`, else day |
| `cast` | 1-3 people (4 max), see below | host only (examples: girl + man) |
| `set` | extra props near the cast: `bench` `stall` `fountain` `board` `desk` `tree` `lamp` `bush`, a story sign `{"name": "sign", "text": "CAKE SHOP", "color": "#c0353a"}`, or exactly placed: `{"name": "bench", "x": -0.5, "z": -0.35}` (behind someone with `mode: sit`) | none |
| `camera` | `auto` (the shot planner: establishing shot on a new place, close-ups on strong reactions, reverse angles, slow orbits / tracks) or `still` (one fixed framing) | auto |
| `vary` | `false` = cut-backs return to `shot` instead of rotating through over-the-shoulder / low / high / medium / two-shot angles | true |

## New locations: `"rooms"` (top level)

When the story happens somewhere no ready-made place fits, describe the place and use its name as `place`:

```json
"rooms": {
  "salon": {"wall": "#f7d6e0", "lower": "#d4576b", "lowerH": 1.0, "floor": "tiles", "floorColors": ["#ffffff", "#f2e6ea"],
            "pattern": "stripes", "windows": 1, "sign": "STYLE SALON", "signColor": "#8c1d3a", "clock": true,
            "props": [{"name": "mirror", "x": -3.2}, {"name": "tallchair", "x": -3.2, "z": -5.6, "color": "#2b2f3a"},
                      {"name": "mirror", "x": 3.2}, {"name": "tallchair", "x": 3.2, "z": -5.6, "color": "#2b2f3a"},
                      {"name": "counter", "x": -8.5, "z": -6.2, "w": 4, "color": "#fffdf4", "color2": "#d4576b"},
                      {"name": "jars", "x": -8.5, "z": -6.2, "n": 5, "y": 1.13}, {"name": "poster", "x": 0, "text": "NEW LOOK", "color": "#6b4a9a"},
                      {"name": "plant", "x": 7.5, "z": -6}, {"name": "bench", "x": 8, "z": -3, "color": "#d4576b"}]},
  "temple": {"walls": false, "floor": "stone", "sign": "MANDIR", "signColor": "#e0762c",
             "props": [{"name": "stage", "z": -9, "w": 8, "h": 0.9}, {"name": "pillar", "x": -3.6, "z": -8}, {"name": "pillar", "x": 3.6, "z": -8},
                       {"name": "lights", "z": -5, "y": 5}, {"name": "bench", "x": -6, "z": -3}]}
}
```
then a segment: `"cartoon": {"place": "salon", ...}`.

| room field | values | default |
|---|---|---|
| `walls` | `false` = open air (no walls; trees behind and at the sides; the sign stands on two posts) | true |
| `floor` | `tiles` `wood` `lightwood` `darkwood` `carpet` `lawn` `stone` `marble`; `floorColors` [a, b] recolours it | tiles |
| `wall`, `lower`, `lowerH` | wall colour, the lower band's colour and height in metres | cream, tan, 1.1 |
| `pattern` | `none` `dots` `stars` `stripes` `brick` `drapes` (wedding cloth + marigolds) | none |
| `windows`, `view` | 0-4 windows at the sides of the back wall (the middle stays free), `city` or `dusk` sky | 2, city |
| `sign`, `signColor` | the place's name across the top of the back wall | none |
| `frames`, `clock` | photo frames in the middle of the wall, a wall clock | 0, false |
| `shelves` | painted shelves across the back wall: `packets` (shop) `books` (library) `jars` (pantry) | none |
| `props` | 3D props, see the kit below | none |

Props: `{"name", "x", "z", ...}`. x = metres from the room centre (the cast stands at x -1..1, z 0); z from -6.8
(against the back wall) to -1.5 (beside the cast); wall things (`board` `notice` `poster` `mirror`) only use x. Keep the
cast's middle free. Optional: `w` `h` `d` (size, m), `y` (height off the floor), `r` (radius), `color` `color2`,
`text`, `n` (how many), `size` (scale).

| prop | what it is |
|---|---|
| `desk` | office desk with a monitor, files, phone and a nameplate (`text`, default BOSS) |
| `table`, `roundtable` | plain table (`w` `d` `h` `color`), round table with a cloth and plates |
| `chair`, `tallchair`, `bench`, `sofa`, `bed` | seats (`color`; sofa `w`, `color2` cushions; bed `color` quilt) |
| `counter`, `cabinet`, `bookshelf`, `fridge` | shop / kitchen counter (`w` `h` `color` `color2` top), cupboard, books, fridge |
| `stove`, `sink`, `jars`, `sacks` | gas stove with a cooker and kadhai, sink + tap, glass jars of sweets (`n`, `y` = on a counter: 1.13), grain sacks (`n`) |
| `computer`, `cubicle`, `cooler`, `tv`, `lamp` | monitor (`y`), office cubicle with chair, water cooler, TV on a unit, floor lamp |
| `plant`, `tree` | potted plant, small tree (`size`) |
| `rug` | floor rug (`w` `d`, `color` or the patterned one) |
| `stage`, `pillar`, `lights` | raised stage (`w` `h` `color` `color2` edge), marigold pillar (`h`), a string of fairy lights across the room (`y`) |
| `board`, `notice`, `poster`, `mirror` | on the back wall: blackboard with chalk `text`, pinned notice (`text`), coloured poster (`text` `color` `size`), mirror |
| `box`, `cylinder`, `ball` | plain shapes for anything else (`w` `h` `d` / `r` `h`, `y`, `color`): weights, a shrine, an ATM, a counter screen |

Kit props can also go into one scene's `set` (`{"name": "jars", "x": 2, "z": -3}`), like the street props.

## cast member

| field | values |
|---|---|
| `who` | `host` (the channel's teacher: orange kurta, moustache), `girl`, `boy` (kid, red cap), `man`, `woman`, `kid`, `elder` (white hair), `boss` (suit), `friend`, `student` (kid, white shirt) |
| `x` | metres from the spot centre (-1.4 .. 1.4); default spreads the cast evenly |
| `expr` | face at the start: `neutral` `smile` `smile_closed` `grin` `laugh` `shock` `nervous` `pained` (crying face) `relief` `relief_open` `dazed` (spiral eyes) `stern` `whistle` `lick` |
| `prop` | held from the start: `icecream` (drawn in hand) `book` `phone` `cup` `gift` `flower` `bag` `cake` `plate` `umbrella` `letter` `trophy` `ball` `laptop` `bat` (cricket bat) |
| `enter` | `left` / `right`: walks in from off-screen at the scene start |
| `facing` | -1 / 0 / 1 (default: toward the other people) |
| `mode` | `stand` (default) or `sit` |
| `size` | scale (default 1) |
| `react` | list of reactions in spoken order (see below) |

## react (one change on one spoken word)

`on` is a word that is SPOKEN in this segment's `text` (Hindi or English, exactly as written, several words =
that run of words), or a card cue name, or a number of seconds after the cut to this scene (`0` = from the first
frame, e.g. cake already on the face). Words are searched after
the same person's previous reaction, so list reactions in the order they are spoken. The build prints
`!! cartoon cue '...' is not spoken` when a word is not found.

Card cue names per type: hook `sub`; intro `reveal` `when`; meaning `m`; example `q` (quote starts) `hit` (the
word/phrase is said) `hi` (the Hindi explanation); mistake `wrong` `galat` `right` `note`; literal `lit` `real`;
story `hit`; quiz `ans` `why`; outro `brand` `sub` `cm`.

| field | effect |
|---|---|
| `expr` | new face from this word on |
| `to` | walk to this x (metres) from this word (`dur` seconds, default 0.7): approach, run away, hide |
| `cam` | the camera cuts to this shot (`close` `medium` `two` `wide` `low` `over` `high`) framed on THIS person from this word on (`"close"` on the reaction that matters, `"low"` / `"over"` for a fresh angle) |
| `fx` | only physical things on a face: `tears` (keep falling) or `crumbs` (food smeared round the mouth). Nothing else is drawn. |
| `jump` / `shake` / `wave` | small hop, nervous shake, waving arm |
| `kick` | a soft camera shake on that word (a real shock or impact only) |
| `prop` | swap the held prop (`"none"` drops it) |
| `delay` | seconds added to the word time |

## Acting rules (what makes it teach)

- The picture and the text cards teach together: every idea is visible as acting (a face, a prop, a walk) AND
  the cards spell out the word, its meaning, the example sentence with its Hindi, the quiz reason and the recap.

- Each example is a tiny silent film of its sentence: who does it, where, and the moment the word/phrase is said is
  the moment the character DOES it (`on` = the key word of the phrase or the verb: "burst", "fell", "news").
- One clear reaction per beat, 1-3 reactions per person per segment. More reads as noise.
- The hook shows the phrase happening in one face (`shot: close`), on its first Hindi word.
- literal: the host goes `dazed` on "शब्दशः", `relief_open` on "असली".
- mistake: `shock` + `shake` on "गलत", `relief` + `jump` on the right word (the card shows wrong -> right).
- Kids are `boy` / `kid` / `student`; give kids `low` shots. Use 2 people for dialogues (one asks, one reacts).
- Clean look: NO floating symbols (ticks, crosses, !, ?, bulbs, hearts, stars, sparkles, zzz, rain, confetti,
  thought clouds), NO speech bubbles, NO sound effects. The build prints `is not drawn` for any `fx` other than
  `tears` / `crumbs`, any `say`, and any `cartoon.fx`: remove them. Show feelings with the face (`expr`), the body
  (`jump`, `shake`, `wave`, `mode: sit`, walks) and props in the hand.
