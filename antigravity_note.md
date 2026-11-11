

---

## Running this skill in Antigravity

This skill is shared with Claude Code and must give the same result here: follow every step above exactly as
written (same questions, same commands, same Flow settings, same pace, same checks). Only the tools differ.

### Google Flow in the built-in browser: you make every asset yourself
(Only where the skill above has YOU generate in Flow. A skill that says "no Flow credits / no generation", or whose
default is a master prompt the user pastes into Flow themselves (jigyasa-facts-short), skips this part unless the
user explicitly asks you to generate the assets.)
- **Use Antigravity's built-in browser** (the Browser panel of the Antigravity app; it keeps its Google sign-in
  between sessions) through your own browser tools: `new_page`, `navigate_page`, `take_snapshot`, `click`,
  `type_text`, `press_key`, `evaluate_script`, `take_screenshot`, `upload_file`, `list_pages` / `select_page`.
  Never use a separate Chrome, a new or isolated profile/context, or an image / video API.
- **Open Flow:** `list_pages` → reuse a Flow tab if one is open, else `new_page` `https://flow.google.com`
  (it may redirect to `labs.google/fx/…/flow`: same app). Landing page → "Create with Google Flow".
- **Generate all of it, start to finish, in this conversation.** After the user's single OK (the skill's step
  that tells the image count / credits / time), go through every batch: setup → all image prompts → collect →
  grab → re-prompt the failures → clips (only within the agreed credit budget) → `DK clip` / `curl`. Never stop
  after one batch to ask "shall I continue?", never hand prompts to the user to generate by hand, never end the turn
  while a planned image or clip is missing. Only stop for: a Google sign-in page, a CAPTCHA, a throttling message
  (the skill's 15 min rule), a credit cost above the budget, or Flow being down. Give a one-line progress note per
  batch ("batch 3/5 sent, 18/32 images in").
- **Settings first** (once per project, then check before every batch): open the settings chip in the prompt box
  (`take_snapshot`, click it by its label, e.g. "Image · 16:9 · x1" / "Nano Banana"), set exactly what the skill
  says: Image or Video, the aspect ratio (16:9 documentaries, 9:16 Shorts), the model, and **x1 outputs** (one image
  per prompt; the panel often resets to x2: set it back). `press_key` `Escape` closes the panel. Re-snapshot and read
  the chip text to confirm.
- **One prompt** = `evaluate_script` `() => dk.focus()` → `type_text` the prompt (no `submitKey`; real typing,
  never `fill`) → `take_snapshot` → `click` the "Start generation" button (arrow button next to the box; Enter is
  unreliable) → `evaluate_script` `() => dk.unsent()` must be `0`, else click again → wait the skill's gap.
- **Ingredients** (reference image in the Shorts skills): click "+" next to the box, `take_snapshot`, click the
  reference tile by its caption; confirm it attached with the skill's JS check. `upload_file` on the "+"/upload
  control attaches a local image when the skill says to upload one.
- **Collect** with `flow_collect.js`: `view_file` it, then `evaluate_script` `() => { <whole file text>; return
  typeof window.dk; }` → `"object"` (re-run after any reload). `dk.merge()` after every batch (scroll the grid with
  `press_key` `PageDown` / `End` first so finished tiles render). For `dk.dump()` / `dk.videos()` pass
  `filePath: "<proj>\_dk\flow\dump_<n>.txt"` so long output lands in a file, then map captions → scene ids and
  write `flow_images.txt` (or the Short's list) exactly as the skill says, and run `DK grab` / `curl` right away
  (signed links expire after a few hours).
- **Clips:** one at a time; read "Generating will use N credits" in a `take_snapshot` before every submit and keep
  the running tally the skill asks for; wait with the waits below and poll `take_snapshot` until it finishes, then
  `dk.videos()`.
- **Waits:** `wait_for` only waits for text; for a timed gap run `run_command`
  `powershell -NoProfile -Command Start-Sleep -Seconds <n>` (vary n as the skill says: 20–40 s between prompts,
  2–3 min between batches).
- **Approvals:** if Antigravity asks to allow a site or a script, the user answers it. Tell them once, at the start
  of the Flow step: for an unattended run, set Settings → Browser: always allow `flow.google.com`, `labs.google`
  and `flow-content.google`, and Browser JavaScript execution "Always Proceed" (otherwise every `evaluate_script`
  waits for a click). Never change those settings yourself.
- **Fallback:** if you have no browser tools in this conversation, hand the work to the browser subagent
  (`/browser`, `invoke_subagent`). It does not see this skill: give it one batch at a time with every step above
  written out (URL, settings incl. x1, the exact prompts, the `flow_collect.js` text, "return the whole `dk.dump()`
  output"), plus the pace, sign-in and CAPTCHA rules; then keep going with the next batch yourself.

### Other tools
| The skill says (Claude Code) | Do this in Antigravity |
|---|---|
| a shell command (`DK …`, `TK …`, `python`, `ffmpeg`, `curl`), "in the background" | `run_command` (long renders / stills: start them so they keep running, then check their output) |
| read a file, LOOK at an image / contact sheet / still | `view_file` (it shows images to you; really look before picking) |
| write / change a file ("the file tool") | `write_file` / `edit_file` |
| ask the user (questions, an OK, a key, a sign-in) | ask in chat and wait for the answer |
| "the built-in browser", "Claude in Chrome", `preview_start`, `navigate`, `tabs_context_mcp` | the Antigravity built-in browser: `list_pages` / `new_page` / `select_page` / `navigate_page` |
| run JavaScript in the page (`javascript_tool`, `javascript: …`, "run `dk.merge()`") | `evaluate_script` with `() => { …; return <value>; }`; `async () => …` for code that awaits |
| type a prompt (`computer type`, the browser's `type` action) | `dk.focus()`, then `type_text` |
| click (coordinates like `≈ 685,673`), `find "<text>"` | `take_snapshot`, find the element by its text / label, `click` its uid (ignore the pixel coordinates) |
| screenshot / `zoom` | `take_screenshot` (or `take_snapshot` to read text) |
| the browser's `wait` action | `run_command` `Start-Sleep` (above) |
| `browser_batch`, `ToolSearch`, `scale: 0.5` | not needed here: just call the tools one after another |
| network requests (signed Flow links) | `list_network_requests` / `get_network_request`, or the skill's own capture via `evaluate_script` |

- Google sign-in and CAPTCHAs are the user's: stop and ask; never type a password, never solve or bypass a CAPTCHA,
  never submit a Flow prompt by script (typing + clicking only).
- There is no Flowkit extension or Flowkit server any more: never look for `flowkit`, `window.flowkit` or port 8777.
- `references\…` paths are relative to this skill's folder (next to this SKILL.md).
