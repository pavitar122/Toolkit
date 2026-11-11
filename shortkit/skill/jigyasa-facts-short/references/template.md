# Master prompt for the Google Flow Agent (save as <project>\master_prompt.md)

The user pastes this into Flow's **Agent mode** and Flow makes every image and clip. Claude does not drive the
browser (Flow flags automated submits as "unusual activity"); Claude writes the prompts, the user pastes them.

## Why it is structured this way (what the Flow Agent does and doesn't do)
- The Agent can batch-generate images and videos, take reference images ("add context & references"), follow
  project-wide **Agent Instructions** (a rules box with a reference image), **rename assets and group them into
  Collections**, and it asks before spending credits (an approval card; Settings → "Confirm before generating").
- It may "select the best model" itself and it rewrites vague requests. So: set the model / 9:16 / x1 **defaults in
  Settings first**, repeat them in every message, and tell it to use each prompt **verbatim**.
- Order matters: the world reference image must exist before the stills and clips that use it, and clips are the
  only thing that costs credits. Hence **4 pastes**: Agent Instructions → Message 1 (world reference) → Message 2
  (all stills) → Message 3 (the 5 clips, approved on the card). Agent queries cost no credits but have a daily limit,
  so 3 messages is cheap; one giant message risks a merged, rewritten or half-finished batch.
- **Every asset has an ID** (`REF_world`, `img01_hook` … `img21_finale`, `clip1` … `clip5`) that the Agent uses
  as the asset name. The IDs are the plan ids from `shot_plan.md`, so downloads map straight onto the edit.
- Every prompt is self-contained (never "same as above"): the user can paste any single one by hand if the Agent
  skips or botches it.

Prompt rules: shots are visual only (no plot, dialogue, readable text; maps, documents, signs, screens
"illegible"); no gore (skeletons and ruins fine, no blood, no corpses' faces); generic people, no real named
people, no flags/logos/hate symbols, no religious mockery; legends as moody atmosphere, facts as clear real-looking
objects; negatives exclude wrong era/place, anime, cartoon. Clips have NO voice and NO music (added in the edit);
sound effects fit the setting; the finale may use one low boom. Veo 3.1 Lite softens cuts into dissolves and drops
very short shots: **4-5 shots per clip, each ≥ 1.5 s, "hard cut" written between them**; shot times continuous,
summing to 8 s.

---

## master_prompt.md layout (fill every {{...}}; IDs and times from shot_plan.md)

````
# MASTER PROMPT: {{TOPIC CAPS}} — Google Flow Agent
{{one line: place, era, the version of the story}} · {{N}} images (0 credits) + 5 clips Veo 3.1 Lite (50 credits)

## 0. Set up Flow (once, before pasting)
1. flow.google.com → **+ New project** → name it "{{Topic}} Short".
2. Settings → Image defaults: **9:16 · 1 output (x1) · Nano Banana 2.1**.
   Video defaults: **9:16 portrait · 1 output (x1) · Veo 3.1 Lite**. Confirm before generating: **Always**.
3. Check credits (avatar): **at least 50**. Turn on **Agent** in the prompt box.

## 1. Agent Instructions (paste into the Agent Instructions box at the bottom of the prompt box)
```
This project makes the footage for one 9:16 vertical YouTube Short (Hindi and English versions) about {{topic}}. Rules for every
generation in this project:
- Format: 9:16 portrait, exactly 1 output per prompt. Images: Nano Banana 2.1. Videos: Veo 3.1 Lite only,
  Ingredients to video, 8 seconds, 720p — never Omni Flash, Veo Fast/Quality, another length or more than 1 output.
- Use my prompts exactly as written: do not rewrite, shorten, merge, split or add to them, and never add text,
  captions, titles, logos or watermarks to the media.
- Look of the whole project: {{world: place, era, materials}}, {{time of day, weather}}, {{palette}},
  ultra-realistic cinematic documentary, gritty 35mm film grain, no anime, no cartoon, no gore.
- Name every asset exactly with the ID I give before its prompt (e.g. img01_hook, clip3), nothing else in the name.
- If a generation fails or is blocked, tell me its ID and wait; do not retry or substitute on your own.
```

## 2. Message 1 — world reference (paste, wait for it, look at it)
```
Generate 1 image with Nano Banana 2.1, 9:16 portrait, 1 output, using this prompt exactly, and name it REF_world.
Then add REF_world to the Agent Instructions as the project's reference image.

REF_world: Ultra-realistic cinematic {{wide / establishing}} photograph, 9:16 vertical, of {{PLACE / FIGURE}},
{{REGION}}, {{YEAR / ERA}}. {{key physical details}}. {{time of day, weather}}, {{PALETTE}}, soft volumetric
light, haze, gritty 35mm film look, high detail, mysterious mood. Native 9:16 vertical, no text, no watermark.
Avoid: {{wrong era/place}}, anime, cartoon, gore.
```
Not the right world? Say "Make REF_world again with this change: …" before going on.

## 3. Message 2 — all stills
```
Generate the {{N}} images below with Nano Banana 2.1, 9:16 portrait, exactly 1 output each, one image per ID.
Use each prompt exactly as written. For IDs marked [REF], add the image REF_world as a reference; the others get
no reference. Name each image with its ID. When all are done, put them in a collection named "{{Topic}} stills"
and list the IDs you made and any that failed.

img01_hook: {{prompt}} Native 9:16 vertical, no text, no watermark. Avoid: {{...}}.
img02_{{name}}: {{prompt}} ...
img04_{{name}} [REF]: {{prompt}} ...
...
img{{NN}}_finale [REF]: {{lonely wide, big sky in the top 2/3 for the title}} ...
```

## 4. Message 3 — the 5 clips (50 credits)
```
Now make 5 videos with Veo 3.1 Lite, Ingredients to video, 9:16 portrait, 8 seconds, 720p, exactly 1 output
each (10 credits each, 50 credits total). Do not use Omni Flash or any other model, length or output count. Use
the image REF_world as the ingredient for every clip. Use each prompt exactly as written, name each video with
its ID, put them in a collection named "{{Topic}} clips". No voice, no music, no text in any clip.

clip1: {{GLOBAL STYLE}} SHOTS: 0-1.9 s: {{...}} Hard cut. 1.9-3.6 s: {{...}} Hard cut. ... 6.4-8.0 s: {{...}}
Camera: {{...}}. Sound: {{...}}.
clip2: {{GLOBAL STYLE}} SHOTS: ...
...
clip5: {{GLOBAL STYLE}} SHOTS: ... (last 1.5-2 s a slow pull-back to a lonely wide). Sound: one low boom, wind.
```
**Approval card must say 5 videos, Veo 3.1 Lite, 50 credits** (25 on Ultra). Anything else (Omni Flash, 120+
credits, 10 videos) → Cancel and reply "Use Veo 3.1 Lite, 8 s, 1 output each."

## 5. Download and hand back
{{the asset-placement block from references/flow.md, with this project's path}}

## Single prompts (only if the Agent skipped or botched one: paste it in normal mode with the defaults above)
{{each ID again as its own code block, same text}}
````

`{{GLOBAL STYLE}}` (same text at the start of every clip prompt, spelled out each time, not referenced):
```
Use the reference image as the exact world ({{place details, era, palette}}). Native 9:16 vertical.
Ultra-realistic cinematic mystery documentary, gritty 35mm film grain, {{SETTING}}, {{PALETTE}}, {{ATMOSPHERE}}.
Hard cuts between shots, slow push-ins. NO dialogue, NO voice, NO background music. Sound effects only: {{SFX}}.
NO overlay text, subtitles, logo, blood or gore.
```

## What goes in the slots
- **REF_world**: the place or recurring figure the story keeps returning to (Kuldhara: the sandstone village
  street; Bermuda: the 1940s ship + sea; Point Nemo: endless grey swells under twilight). Mark a still [REF] when it
  shows that place; object macros, maps, documents and other places go without it.
- **Stills** (plan's IMG rows): hook macro (an eerie small detail) · establishing wide · map/document (illegible) ·
  life before · the event moment · each myth (moody) · each fact (clear object/place/evidence) · the twist
  evidence · the open question · finale wide (big sky in the top 2/3, room for the title).
- **Clips** (plan's CLIP blocks): CLIP1 the event · CLIP2 the legend (moody, never gory) · CLIP3 the key moment ·
  CLIP4 the facts / evidence · CLIP5 finale (detail echoing the hook → orbit → crane pull-back to a lonely wide).

## Hook ideas (never repeat across topics)
Abandoned village: oil lamp still burning in an empty doorway · Sea mystery: compass needle spinning wildly ·
Lake of skeletons: skull half under clear ice · Lost city: vines splitting a carved face · Plague/panic: worn shoes
on cobblestones, still twitching · Cursed object: dust lifting off a sealed lid · Remote ocean: one moving light
crossing the stars over an empty sea (Point Nemo, used).
