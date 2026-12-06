# Batch mode: one Short per empty folder

The user makes empty folders named for topics (`Kuldhara\`, `Point Nemo\`), selects the folder that holds them and calls
the skill. Every empty folder becomes one Short, and that folder is its **Project**: `<topic folder>\short\`,
`<topic folder>\_flow\`, `<topic folder>\master_prompt.md`. All rules of SKILL.md hold for each Short.

## 1. Scan (read-only)
`TK scan "<selected folder>"` (the path the user gave, else the current working directory) prints:
- `TO MAKE`: empty folders, also inside group folders that hold only folders. → phase 1
- `UNFINISHED PHASE 1`: started, no `master_prompt.md`. Continue these first; keep the script and voice that exist.
- `ASSETS IN`: downloads are there, no video yet. → phase 2
- `WAITING FOR ASSETS`: the user still has to make them in Flow. Only remind them.
- `DONE`, `SKIPPED`: leave alone; tell the user the skipped ones that need a rename. Never guess a topic.

Folders with other files in them are never touched, and no folder is ever renamed.

## 2. Folder name → topic
The name is the topic and often its angle (`Library of Alexandria का रहस्य` = the mystery of the library). Hindi copied
from a PDF is often broken (`लिेता` = `लेता`, `मे ं` = `में`, `रहय` = `रहस्य`): read it for its meaning and use correct
spelling in the script, title and captions. Pass the folder path exactly as the scan printed it. A name that is clearly
not a topic (`Old videos`), or that could mean two very different things → leave it out and say so at the end.

## 3. Phase 1 for every topic, no questions
Say in one line which topics you are making, with the total Flow credits (50 each), and start: calling the skill on the
folder is the go-ahead for all of them.
- **Plan them together first**: one line per topic with hook type, visual world and palette. Neighbours must differ.
- **One topic at a time, to the end of step 4** (research → script → voice → music → shot plan → `master_prompt.md`),
  so a stop leaves finished topics. Create the empty `_flow\` folder too. While one voice is being made, research the
  next topic. Never run two `TK tts` at once (free-tier limits).
- `TK music ... auto` per topic; if it picks a track already used in this batch, take the next fitting one by name.
- Do not stop after a topic to hand off or to ask "shall I continue?". One hand-off at the end.

## 4. One hand-off at the end, then stop
A table: topic · `master_prompt.md` (linked) · images · clips · credits · that topic's full `_flow\` path. Then once, not
per topic: the Flow setup and paste order from `references/flow.md`, and these batch notes:
- a **new Flow project for each topic** (asset IDs like `img01` repeat, so one shared project mixes them up);
- each topic's downloads go into **that topic's own `_flow\`**;
- they can do some now and some later: "assets ready" edits every topic whose assets are in.

## 5. "assets ready"
Scan again. Edit every `ASSETS IN` topic (steps 5-6 of SKILL.md), one at a time; never two `TK build` at once. The scan
only counts files: if the intake finds clips or many stills missing, don't ask in the middle. Leave that topic, go on,
and list what is missing at the end. Name the topics still waiting.

## 6. Errors and report
One topic failing does not stop the batch: retry once, note it, go on. Gemini daily quota or key problem → stop the TTS
calls, finish the topics whose voice exists, and say which are left; calling the skill on the same folder again
continues from there. Final report: a table (topic, video path, length, music, status), the YouTube title / description /
hashtags for each finished Short, then the skipped and failed folders with the reason.
