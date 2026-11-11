# Assets: hand-off to the user (Flow Agent) and intake

The user generates everything in Google Flow's Agent mode from `master_prompt.md` (layout: `references/template.md`).
Claude does not open Flow unless the user asks it to generate the assets itself (then: `references/flow_browser.md`).

## The hand-off message (after master_prompt.md is written; then stop and wait)
Tell the user, in this order and briefly:
1. `master_prompt.md` is ready (link it), with N images (0 credits) + 5 Veo 3.1 Lite clips (50 credits).
2. Flow setup: new project, Settings defaults (Image 9:16 · x1 · Nano Banana 2.1; Video 9:16 · x1 · Veo 3.1 Lite;
   Confirm before generating: Always), credits ≥ 50, Agent on.
3. Paste order: Agent Instructions box → Message 1 (REF_world; check it) → Message 2 (all stills) → Message 3
   (clips; the approval card must read 5 videos · Veo 3.1 Lite · 50 credits).
4. **Where to put the assets** (the block below, with the real project path).
5. "Then tell me `assets ready`."

### Asset-placement block (put it in master_prompt.md section 5 and in the hand-off message)
```
Download everything: in Flow, open the "<Topic> stills" and "<Topic> clips" collections (or select all assets
in the project) → Download. Put the files — or the downloaded .zip as it is — into:

    <project>\_flow\

Don't rename or unzip anything; extra images and retries can stay there too. Then tell me "assets ready".
```
(`<project>\short\` also works: the intake moves anything it finds there into `_flow\` first.)

## Intake ("assets ready")
1. Gather: every `*.zip` in `<project>\_flow\` (and stray downloads in `<project>\short\` or `<project>\`) →
   unzip into `_flow\` with Python's `zipfile` (keep the zip); move loose `*.jpg/*.png/*.mp4` from `short\` into
   `_flow\`. Never delete the user's files.
2. Match each plan id to a file:
   - file name starts with the ID (`img07_atoll…jpg`, `clip3…mp4`) → that file (newest if several). Match on the
     number prefix (`img07_`, `clip3_`), not the whole ID: the Flow Agent often renames the word part
     (`img02_history` for `img02_geiger`, `img17_outro` for `img17_finale`). Still look at the contact sheet once;
   - Flow's own captions as names (`Distant_coral_atoll_in_ocean_192579d9.jpg`) → match by meaning: build one
     numbered contact sheet of all stills (PIL, 180x320 tiles, index under each) and a 0.5 s-step frame sheet of
     all clips (ffmpeg -ss per frame + PIL; no `drawtext`, it crashes on this PC), look at them once, assign.
   - Two candidates for one ID → the one that fits the plan row better; keep the other as an alternate.
   - REF_world is not a still unless the plan uses it; a missing still → use the best alternate or REF_world and
     say so; a missing clip → ask the user (or replan that block with stills) before editing.
3. Copy the picks into `short\` under plan names: stills `img01_hook.jpg` … (alias = name without `.jpg`), clips
   as `_flow\v_clip_N.mp4` (raw) → see `references/edit.md` for the Veo watermark clean-up into `short\clip_N.mp4`.
4. Check: every IMG row and CLIP of `shot_plan.md` has a file; all stills 9:16 (768x1376), clips 720x1280 ~7.92 s
   (ffprobe). Then go on with `references/edit.md`.
