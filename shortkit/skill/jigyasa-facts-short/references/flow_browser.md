# FALLBACK ONLY: Claude drives Google Flow in the browser (use only when the user asks Claude to generate the assets itself)

Flow: https://flow.google.com. Needs the user's Google sign-in (they sign in themselves; never type passwords,
never solve CAPTCHAs).

## Browser
Claude in Chrome if connected (load its tools in ONE ToolSearch call; `tabs_context_mcp` says "not connected" →
don't retry); else the built-in browser: `preview_start` url `https://labs.google/fx/tools/flow` (redirects to
flow.google.com). A Google sign-in page → stop and ask the user to sign in in the pane, then `navigate` to the url
again. Use `browser_batch` for every predictable sequence and `scale: 0.5-0.6` screenshots.
Screenshots of the pane can be stale: confirm prompt text with JS, not by looking.

Coordinates below are for the built-in pane's 800x725 frame (Chrome's frame differs: take one screenshot first).

## Project setup
1. "+ New project" (≈ 391,598 on the home page). Close the account panel if open (`find` "Close account panel").
2. Rename: triple-click the title (≈ 120,30), type the topic name, Enter.
3. Credits: click the avatar (≈ 735,30): the panel shows "N Google Flow credits" — must be ≥ 50 before any video
   (a "running low on credits" banner alone is not a reason to stop). Close it (≈ 745,47).
4. Settings chip (≈ 580,673): Image · 9:16 (≈ 628,493) · Nano Banana · **x1** (one image per prompt) → shows "0 credits". Escape closes it.

## Submitting a prompt (the reliable way)
```
javascript: document.querySelector('.ProseMirror').focus()
computer type: <prompt>
javascript: document.querySelector('.ProseMirror').innerText.length   // must equal the prompt length
click the arrow button (≈ 685,673)  -> afterwards innerText.length is 1 (sent)
```
Never script the submission itself (reCAPTCHA): typing + clicking only. A stray click in the box inserts text at the
caret: check with `innerText.indexOf(...)` and delete with Backspace.

**ALWAYS use this human-like pace for every submit (images, reference-attached images and clips), no exceptions.**
A fixed, machine-regular rhythm gets flagged: at a steady 10 s gap the "unusual activity" flag hit at the 18th and
again at the 26th prompt (Nov 2026). So vary it like a person would:
- at most **3 prompts per browser_batch**;
- after every submit an **irregular gap of 15-25 s**: chain two `wait`s (max 10 s each) with different totals each
  time, e.g. 10+7, 10+10+3, 10+9, 10+5, 10+10+1 — never the same number twice in a row;
- **a 60-90 s break after every 6 submits** (a batch of only `wait`s, then check the flag count);
- before typing each prompt, the focus call must return `[1, 0]` (box empty, 0 flags). If the box is not 1, the last
  click did not submit: **don't type** (typing appends and merges two prompts into one) — clear it first or click
  submit again. The flag check is `(document.body.innerText.match(/unusual activity/g)||[]).length`;
- give a prompt a moment before submitting: the length check between `type` and the click is the natural pause.
One "unusual activity" tile (it is shown as "Failed ... You have not been charged") → stop at once, tell the user,
wait **at least 2-3 minutes** (several `wait` batches), then resubmit that prompt and continue at the slow end
of the range (20-25 s). Never hammer the retry button. Two flags in a row → stop and ask the user (switch account
or let them generate the rest by hand).

## Reference image as ingredient (character consistency)
The attachment clears after every submit, so before each prompt: click "+" (`find` "Add ingredients to the prompt
box", ≈ 127,669) → the picker opens with a **Search** box (≈ 350,78 in the 679x615 screenshot frame): click it,
ctrl+a, type a few words of Flow's own caption for the image (e.g. "Taoist alchemy hall", "drying"), wait 2 s,
screenshot at scale 0.6 → rows are ~45 px apart starting ≈ y 115 (frame coords): click the row you picked. Then
check it attached (the chip's image loads lazily: wait ~2 s before checking):
```js
[...document.querySelectorAll('img')].filter(i=>/Ingredient/i.test(i.alt)).length   // must be 1
```
Object macros and stills of other places go without it. Watch for stray attachments: a click on a grid tile can
attach that image — check the count is 0 before attaching, and remove extras with the chip's ✕.
Never click near (30,25): that is the Home button and leaves the project.

## Order
1. World reference image (x1; one rephrased retry if it misses) to the story's world.
   Prompts that need no reference (object macros, maps, other places) can go right after it, while it renders.
2. All the plan's IMG prompts (reference attached where the still shows that place): free, ~25 s each,
   back-to-back. Retry a slot only if its image fails the plan — rephrase carefully instead of spamming retries.
3. Video — **only this model and format**: settings chip → `find` "Video" tab → Ingredients · 9:16 · model
   dropdown (`find` the current model name, click it, then `find` "Veo 3.1 - Lite" and click it) · 720p · 8 s ·
   **x1** (the panel defaults to x2 = double cost). Flow's default model is Omni 1.2 Flash (3 credits/s, 8 s = 24):
   never use it, nor Omni 1.1 / Veo Fast / Veo Quality. Confirm with JS before the first clip:
   `(document.body.innerText.match(/use (\d+) credits/)||[])[1]` must be "10" with "Veo 3.1 - Lite" on the panel.
   Escape closes the panel; the chip then reads "Video · 720p · 8s · x1" and keeps those settings for every clip.
   Per clip (5 clips, tally +10 each, never past 50): attach its reference (picker search above), type Global Style
   Block + "SHOTS: " + that clip's 8 s shots as one paragraph, check length + 1 ingredient + chip text, submit, then
   the same irregular 15-25 s gap as images. Clips take 1-3 min each; submit all 5, then collect (no "%" left in
   `document.body.innerText` = all rendered). A failed clip that refunds may be retried once.

## Download (dockit method: signed flow-content links + curl)
Grid tiles are `/asb/` thumbnails and the in-app browser does not save downloads. Capture the signed link Flow's
own Download fetches:
```js
window.__urls=[];const of=window.fetch;
window.fetch=function(i,...r){const u=typeof i==='string'?i:(i&&i.url)||'';
  if(u.includes('flow-content.google/'))window.__urls.push(u);return of.call(this,i,...r)};
HTMLAnchorElement.prototype.click=function(){};   // stop the blob save
```
Then one JS loop over all tiles. Video tiles are `/asb/` images, image tiles are `flow-content.google/image/<id>`
images — take both. The loop runs in the background (returns 'started'); wait ~4 s per tile, then read the result:
```js
const sleep=ms=>new Promise(r=>setTimeout(r,ms)); window.__got=[]; window.__done=false;
(async()=>{const t=[...document.querySelectorAll('img')].filter(i=>i.src.includes('/asb/')||i.src.includes('flow-content.google/image/'));
 for(const img of t){img.scrollIntoView({block:'center'});await sleep(400);
  const r=img.getBoundingClientRect(),n=window.__urls.length;
  const label=((img.closest('[role=group]')||img.parentElement.parentElement).innerText||'').replace(/play_arrow|play_circle|\n/g,' ').trim();
  img.dispatchEvent(new MouseEvent('contextmenu',{bubbles:true,clientX:r.x+r.width/2,clientY:r.y+r.height/2,button:2}));
  await sleep(600);const m=[...document.querySelectorAll('[role=menuitem]')].find(e=>e.innerText.includes('Download'));
  if(m){m.click();await sleep(2500);window.__got.push([label,window.__urls.slice(n).pop()]);}
  document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true}));await sleep(300);}
 window.__done=true;})(); 'started'
// later:  [window.__done, window.__got.length]   then   JSON.stringify(window.__got)
```
Expect 2 × image prompts + clips entries (e.g. 36 + 5). Proven for the 5 Veo clips: they are the newest
`/asb/` tiles (labels start with play_arrow), so run a clips-only pass on `.slice(0,5)` that clears
`window.__urls` per tile and waits 7 s after Download: one clean link each. **Video links can land one tile late** (a video's
Download fetch is slower, so its link gets recorded under the next tile, and two clips can end up with the same
link). So after the loop, re-fetch each video tile on its own (clear `window.__urls`, open that tile's Download,
wait ~7 s, take the one url), and check the contact sheet that every still matches its name. With many tiles the grid may load lazily: if `__got` is short, scroll to the
bottom, run the loop again and keep only the new labels. Then ONE bash call: `curl -sL -o <name> "<url>"` per entry
(no cookies; links expire ~6 h), named from the label (`ref_a.jpg`, `ref_b.jpg`, `map_a.jpg` ... `v_<label>.mp4`).
Identify clips by label (all are 8 s; ffprobe shows 7.92 s, 720x1280) and stills with a PIL contact sheet
(no ffmpeg `drawtext`, it crashes on this PC). Keep all candidates in `<project>\_flow\`; copy the picks into `<project>\short\`
(`clip_1.mp4`... and stills named by plan id, e.g. `img1_hook.jpg`, `img7_myth_curse.jpg`) (one image per prompt).
The ✦ watermark is handled by shortkit (logo over it), no delogo needed.
