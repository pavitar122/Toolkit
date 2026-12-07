

---

## Running this skill in Antigravity

This skill is shared with Claude Code and must give the same video here: follow every step above exactly as written
(same questions, same four turns, same commands, same checks, same files). Only the tools differ.

### Hard rules (Antigravity has tools that would break the skill)
- **No generated media of your own.** Never use `generate_image`, an image or video API, or the Gemini / AI Studio API
  for the voice. Images and clips come from the user's Google Flow downloads (or a footage folder the user names); the
  voice comes from the user's own AI Studio recordings. dockit has no API code and no keys: don't add any.
- **Don't open Google Flow or AI Studio in the browser.** You write `master_prompt.md` and `narration.md`; the user
  runs them. Only if the user explicitly asks you to drive Flow, follow the Flow section of
  `{KIT}\antigravity_flow_note.md` (one prompt at a time, stop at sign-in / CAPTCHA / throttling).
- **No extra stops.** The only stops are the skill's own: Step 0 answers, the story + hook OK, the narration hand-off
  (`narration.md` only) that waits for **voice ready**, and the master-prompt hand-off (written after `DK timing` has
  transcribed the voice) that waits for **assets ready**. Don't make an implementation plan or a task list for the
  user to review, and don't ask "shall I continue?". After "assets ready", run everything through to the final
  video and report.
- **Ending the turn** (where the skill says "end the turn" / "wrap_up"): send your message and stop. Don't wait in a
  loop, sleep, or check the project folder for the user's files.

### Commands (`run_command`, Windows PowerShell 5.1)
- **DK** = `python "{KIT}\dockit.py"`. dockit sets its own UTF-8 output, so Hindi prints correctly; no
  `PYTHONIOENCODING` needed.
- Set `Cwd` to the project folder and put every path in double quotes: project folders have spaces, Hindi and `–`.
  One command per call, or chain them with `;`. `&&` and `||` fail in Windows PowerShell 5.1. Never use `cd /d`.
- How long to wait (`WaitMsBeforeAsync`):
  | command | time | wait |
  |---|---|---|
  | `doctor`, `new`, `narration`, `master`, `check`, `pick`, `thumb`, `meta`, `music --list` | seconds | 60000 |
  | `tts` (trim + lay out the voice, then MMS word timing ~1 s per second of audio) | 1–8 min | 120000, then check its log |
  | `timing` (MMS word timing of every chapter, ~1 s per second of audio, Shruti for misread scenes; cached after) | 1–8 min | 120000, then check its log |
  | `assets` (unzip, paint out marks, review sheets) | 1–5 min | 120000, then check its log |
  | `still` (one call with every time) | 1–2 min | 180000 |
  | `build` (final: ~8–9 min of rendering per minute of video) | long | 10000, then check its log |
  A command still running after that wait keeps going in the background. Read its output from the log Antigravity
  links (or the command's status) every few minutes until it ends: `build` prints `-> <video>.mp4`. Never start a
  second `build`/`still` while one runs, and never cancel a render to "speed it up".
- A command that is waiting for your approval belongs to the user. If they have to approve every command, tell them
  once that Settings → Agent → terminal auto-execution can be set to run commands without asking. Never change
  Antigravity settings yourself.

### Files and images
| The skill says (Claude Code) | Do this in Antigravity |
|---|---|
| read a guide / a file | `view_file` (read both guides once, at the start of Step 2) |
| LOOK at an image, review sheet, still or thumbnail sheet | `view_file` on the `.jpg` (it shows you the image); really look before you pick or say it is fine |
| show the user `look_sheet.jpg` / "send it as a file" | a Markdown image in your reply with the full path of `{KIT}\skill\jigyasa-documentary\references\<theme>\look_sheet.jpg`, written as `![look](file:///<that path with / instead of \>)` (`%20` for spaces) |
| "link it" (`narration.md`, `master_prompt.md`, the video) | a Markdown link with the full path: `[narration.md](file:///D:/Jigyasa/<project>/narration.md)` (use `/`, and `%20` for spaces) |
| write / change `documentary.json` | your file-writing / file-editing tools. Keep it UTF-8 (no BOM) with the Hindi as real characters, not `\u` escapes. For a big change, rewrite the file whole. Then run `DK check` (it stops on broken JSON) |
| research the topic | your web search / read-URL tools; keep only checkable facts, and note what is disputed |
| a shell command, "in the background" | `run_command` as above |
| `references\…` paths | relative to this skill's folder (next to this SKILL.md) |

- Never edit the installed copy of this skill: the source is `{KIT}\skill\<name>\SKILL.md`. Re-install with
  `{KIT}\install_skills.bat`.
- Google sign-in and CAPTCHAs are the user's: never type a password, never solve or bypass a CAPTCHA.
