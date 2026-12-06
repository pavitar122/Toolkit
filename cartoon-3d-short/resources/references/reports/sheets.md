# What the 20 reference sheets show (private study, 2026-11-30)

Source: `resources/references/sheets/short01..20_sheet.jpg` (60 frames each, one every ~1 s, caption word under each).
Study material only: we copy patterns (how a story is built, how a world changes), never stories, characters, props or
shots. Used by `english/script-format.md` > "Episode recipes".

## 1. Every Short is a different world
No two of the 20 share a place. Each one builds ONE themed world and stays in it, with 3-6 sub-locations:

| # | world | sub-locations | light arc |
|---|---|---|---|
| 01 | ship at sea | deck, galley, storm sea, other ship | day -> storm night -> golden |
| 02 | old racetrack town | betting hall, street, hill with easel, track | day -> sunset -> night hall |
| 03 | walled ring town | central button, ladder, bedroom, field | day -> night -> morning |
| 04 | western street | street duel, saloon, telegraph office | noon -> sunset -> night |
| 05 | rainy night city | memory shop, deli street, lake flashback, hospital | night, warm flashback |
| 06 | lottery office | desk, store counter, card factory, map, call centre | warm lamp -> office day |
| 07 | snowy village | graveyard (cut-away underground), bedroom, porch, garden | dusk -> night -> sunrise |
| 08 | bait shop | counter, daydream boat, car, prize office, winners wall | day, moonlit daydream |
| 09 | office tower | desk, empty "career room", city at night | day -> night windows |
| 10 | family house | living room, kitchen, bedroom (top-down), porch | night -> day |
| 11 | palace | throne hall, gate, village, castle wall, night jail | day -> golden -> night |
| 12 | pirate coast | deck, island forge, sea battle, fort | day -> sunset -> fire |
| 13 | medieval market | pardon stall, river cart, forest road | day -> night -> golden |
| 14 | border field | bridge, battle line, tent, forge, blueprint | day -> week passing -> night |
| 15 | inside the body | kitchen, stomach "spa", blood tunnel, "house" of rooms | metaphor world in red |
| 16 | neon night street | pachinko hall, prize counter, back-alley window | night neon / warm hall |
| 17 | casino | slot row, inside the machine, reel list | warm red throughout |
| 18 | theme park | drop tower, brain-office, support group, lab blueprint | bright day |
| 19 | desert city | bank, elevator, tower, audit room, jail | day -> golden |
| 20 | dark study | chair on a target rug, x-ray body, sleep "ocean", corkboard | lamp-lit night |

Lessons: (a) the world is chosen to fit the story's single idea; (b) 3-6 places inside it, never 10 unrelated ones;
(c) the light changes with the story (day for setup, sunset / night for the turn, morning for the payoff).

## 2. Eight story engines (each Short uses one)

| engine | shorts | shape |
|---|---|---|
| **Mocked, then proven right** | 01, 02, 11 | hero does something odd, a crowd laughs (crowd shots, laughing faces), then the odd thing saves the day |
| **Loophole / clever trick** | 06, 13, 16 | a rule, a smart person finds the gap, it works step by step, an ironic last line |
| **Reversal / caught out** | 07, 08, 10 | one person schemes, the twist shows who really had the upper hand |
| **Escalation / arms race** | 10, 12, 14 | each try is bigger than the last (rule of three), until it breaks or flips |
| **"Imagine you..." (second person)** | 04, 09, 17, 20 | the viewer is the hero ("You put in $100..."), everyday analogy |
| **Inside view / metaphor world** | 15, 17, 20, 18 | the camera goes INSIDE (machine, body, brain) and shows the idea as a place |
| **Fable with a price** | 03, 05 | a temptation, a cost, a quiet emotional ending |
| **Experiment / test** | 18, 20 | set up a test, run it, the surprising result |

## 3. Picture devices that repeat
- **Named places**: every place carries a big sign that says what it is (PARDONS, PRIZE COUNTER, OUR WINNERS,
  CAREER DEVELOPMENT ROOM, BAIT · GAS). The sign IS the setting line.
- **Counters and scoreboards** that change on screen (YEARS AT WAR 099 -> 100 -> DAYS OF PEACE 001, stopwatch
  0047 -> 0048, jackpot meter): time and stakes shown, not said.
- **Hero prop inserts**: a big close-up of the one object (scratch card, pardon paper, cheque, soup bowl).
- **Crowd reaction**: 3-6 people laughing or staring at the hero; the same crowd silent at the end.
- **High / top-down angles** for "where is everything" (ring town, bed from above, office desks, tower).
- **Frames inside frames**: porthole, magnifier, iris circle, window, keyhole.
- **Cut-away / x-ray**: underground coffin, inside the slot machine, brain in a glass head.
- **Daydream insert**: what the hero imagines (boat, beach) in different light, then back to reality.
- **Light arc**: noon -> sunset -> night blue -> morning, one change per story turn.
- **Recurring hero look**: one hat / hair / colour that reads at thumbnail size (chef hat, cowboy hat, orange hair).

## 4. What this means for English Unlocked cartoon Shorts
- Pick the engine from the word (table in `english/script-format.md` > Episode recipes) and never use the same
  engine two Shorts in a row.
- Give each Short its own world: a town seed + season (`town`), a main place picked for the story, 2-3 more places
  for the examples / quiz / outro, and story-specific signs (`set: [{"name": "sign", "text": "..."}]`).
- Show stakes with signs and props, use one light change (golden) for the turn, a `high` angle to open a place,
  a crowd (3-4 cast) for "mocked" stories, `close` on the hero prop moment.
- Not available in the engine yet (would need new work): night light, interiors, cut-aways, insert close-ups of
  props without a person, daydream inserts, animated counters.
