# Jigyasa Itihaas — how to write a story documentary that keeps people watching

The Itihaas manuscript look (parchment, typed ink, gold highlights) is the frame; the **story** is what holds the viewer.
Write it like one narrator telling a gripping true story around a fire, not like a list of facts.
Everything in [jigyasa_script_guide.md](jigyasa_script_guide.md) still applies: spoken Hindustani, true facts only,
numbers as words in `text` and digits in `caption`, respect for every community and faith.

## 1. Find the story before writing a line
Answer these five in one line each (write them down, show them to the user with the hooks):
| question | example (Indus Valley) |
|---|---|
| **Who / what is the hero?** a place, a people, a person, an object | the people of Mohenjo-daro |
| **What do they want / what makes them amazing?** | the most advanced cities of their time |
| **What is the mystery or conflict?** | no king, no army, a script nobody can read, then they vanish |
| **What is the twist?** something the viewer does not expect | they never vanished: they are our ancestors |
| **Why should I care today?** | their habits still live in every Indian home |
No mystery, no twist → it is a list, not a story: pick a sharper angle (one person, one night, one object).

## 2. The hook (first 15–30 s): write 3, keep the best
The first sentence decides if the viewer stays. Write **three different hooks**, score them, use the best and show the
user all three with your pick (they may choose another).

Hook types that work:
| type | pattern | example |
|---|---|---|
| **Impossible fact** | a detail that should not be true | "ज़रा सोचिए… पाँच हज़ार साल पहले भारत में ऐसे शहर थे, जहाँ सड़कों के नीचे ढकी हुई नालियाँ बहती थीं।" |
| **Cold open** | drop the viewer into one moment: year, place, action | "साल उन्नीस सौ इक्कीस। एक रेल ठेकेदार की कुदाल किसी ऐसी चीज़ से टकराई, जिसने भारत का इतिहास बदल दिया।" |
| **Contradiction** | two facts that clash | "दुनिया का सबसे उन्नत शहर… और उसमें एक भी राजा नहीं।" |
| **The ending first** | show the result, hide the reason | "पचास लाख लोग… और एक दिन, सब गायब।" |
| **Direct question with stakes** | a question the viewer cannot answer yet | "अगर आपके पूर्वज ऐसी भाषा लिखते थे जिसे आज कोई नहीं पढ़ सकता, तो उसमें क्या छुपा होगा?" |

Score each hook 0–2 on: **specific** (a number, a year, a place), **visual** (an image the viewer can see),
**surprising** (a "wait, what?" moment), **promise** (it opens a question the video answers). Keep the highest; on a tie,
the one with the strongest first 3 seconds wins.

Hook rules:
- First sentence ≤ 14 words, no greeting, no "आज हम बात करेंगे", no channel name (the sting does that).
- Hook chapter = 3–4 scenes: **shock → twist → mystery → promise**. The last line promises what the viewer will
  learn *by the end* and opens a loop the final chapter closes ("…और आखिर में जो सच सामने आएगा, वो आपको हैरान कर देगा").
- Every loop opened in the hook **must be paid off** in the video. If a chapter is cut, rewrite the hook.
- The hook's first image is the strongest picture you have (an animated clip if the budget allows).

## 3. Story structure
| part | job | share of the video |
|---|---|---|
| hook | shock + promise (above) | 10–15 % |
| **setup** (chapter 1) | the world before: who, where, when; plant one detail that matters later | 15 % |
| **rising** (middle chapters) | each chapter reveals a deeper layer and raises a new question; stakes go up | 45 % |
| **twist / climax** (second-last chapter) | the biggest reveal: the thing the hook promised | 15 % |
| **resolution** (last chapter) | what it means today, a callback to the hook's first line, the `comment_question` | 10–15 % |

- **One thread.** Every chapter moves the same story forward. A fact that does not serve the thread is cut.
- **Chapter bridges.** End every chapter with one open-loop line that pulls into the next. With `"chapter_cards": false`
  (the Itihaas default) the bridge *is* the chapter change, so never skip it:
  "लेकिन असली हैरानी अभी बाकी थी…", "और तभी वैज्ञानिकों को कुछ ऐसा मिला, जिसकी किसी ने उम्मीद नहीं की थी…",
  "पर सवाल ये था: इतना बड़ा शहर चला कौन रहा था?"
- **Re-hook every 30–45 s**: a new question, a surprising number, a "लेकिन…", or a direct line to the viewer
  ("सोचिए, अगर आप उस दिन वहाँ होते…").
- **Concrete over abstract**: names, years, places, sizes, sounds, smells. "बारह मीटर लंबा तालाब" beats "बड़ा तालाब".
- **Show, then tell**: the image comes first, the line explains it. Never describe what the picture already shows.
- **Cause and effect**: link scenes with "लेकिन / फिर / इसीलिए / और तभी", never "इसके अलावा / साथ ही".
- **The ending** calls back the hook ("पाँच हज़ार साल पहले जिन शहरों के नीचे नालियाँ बहती थीं…"), lands the twist,
  then one comment question. No long subscribe speech (the pop-ups do that).

## 4. Pace (`"pace"` in documentary.json, asked in Step 0)
| | **fast** | **medium** |
|---|---|---|
| feel | punchy YouTube explainer, no breathing room | calm, cinematic, lets the images land |
| narrator | energetic, quick (speed 1.0) | deep and measured (speed 0.95) |
| pauses inside the narration | ≤ 0.2 s | ≤ 0.3 s |
| scene | ~5–6 s, **12–16 words**, one idea | ~7–9 s, **16–20 words**, one idea + a detail |
| page text on a plate / ribbon | ≤ 6 words | ≤ 8 words |
| narration speed (measured) | ~165 words / min | ~120 words / min |
| best for | Shorts-style energy, 2–8 min | history and slow mysteries, 8–20 min |
Sentences stay short at both paces; medium adds detail, not long sentences.

## 5. The manuscript elements (what each scene can carry)
Use them as **pattern interrupts**: something new on screen every 2–3 scenes, never two of the same kind in a row.
| element | key | use it for | rules |
|---|---|---|---|
| plate | `"layout": "plate"` | a key claim worth reading: the image becomes a framed plate, the `page` text is typed beside it | every 3rd–4th scene; never two plates in a row; no `fact` on a plate |
| page / ribbon | `"page": "भट्टी में पकी *ईंटें*"` | the one line the viewer should remember | 1 `*highlight*` whose word is **spoken in that scene** (it sweeps on when the narrator says it); digits are fine ("*1 : 2 : 4*") |
| note | `"note": "हड़प्पा, पंजाब · 1921"` | place · year, the documentary stamp | when the story moves to a new place or time |
| fact slip | `"fact": ["+2500 साल", "पीछे गया इतिहास"]`, `"fact_at": "<word>"` | the big number of the moment | full-screen scenes only; `fact_at` = a word in the first half of the scene so it stays ≥ 2.5 s (`DK check` warns) |
| clip | `"clip": "clips/s05.mp4"` | the most shocking 3–5 moments | the hook's first scene first |
Keep a `page` short enough to type fast: typing takes at most half the scene.

## 6. Voice-safe writing (AI Studio, made by hand)
- AI Studio sometimes returns no audio for a chapter. It is usually one phrase (e.g. "गंदा पानी" was refused,
  "घरों का पानी" worked). Reword the chapter's suspicious words, keep the meaning.
- Write numbers as words, dates as spoken ("उन्नीस सौ इक्कीस"), and avoid symbols (°, ×, %) in `text`
  (they are fine in `caption`, `page`, `note` and `fact`).
- Keep each chapter's narration under ~400 characters at fast pace and ~650 at medium (for the story's rhythm,
  and short blocks are easier to re-make in AI Studio).

## 7. Before the voiceover: the checklist
- [ ] the first sentence works on its own, with the sound off (read the `caption`)
- [ ] every loop opened in the hook is closed
- [ ] every chapter ends with a bridge line
- [ ] something new on screen every 2–3 scenes (plate / ribbon / note / fact / clip), never the same twice in a row
- [ ] every `*highlight*` word is spoken in its own scene
- [ ] no fact you cannot back up; disputed claims say "माना जाता है"
- [ ] word count within ±10 % of the `DK new` target for the chosen pace
