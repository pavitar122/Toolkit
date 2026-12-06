# House style rules (every Short, no exceptions)

`shortkit.py` hard-codes everything in **Style**, so only **Content rules** need care for each new Short.

## Inputs (same structure every time)
- Video clips `.mp4` (usually 720x1280 AI, sometimes 360x640). If one is an `Untitled_Scene` compilation of the others, use it as the main timeline.
- Photos `.jpg` (usually 768x1376).
- `voiceover.wav` (any name with 'voice', or the only `.wav`): its length sets the video length. English or Hindi.
  Several voiceovers (e.g. English + Hindi): ask the user whether to make one Short (`--voice`) or one per voiceover
  (`--each`, sub-folders `short_<lang>`); never guess.
- Music: ask the user which track (show `shortkit.py music "<project>" --preview`) unless they named one.
- Background music `.mp3` (or one from `assets/music`).
- Logo: `logo.png` (already round, transparent: used as is) or `Logo.jpg` on a fake checkerboard (cut to a circle automatically).
- Ignore any `.zip` (duplicate of the files).

## Content rules (you decide these in short_config.py)
1. Probe everything, LOOK at the contact sheets and the scene list, and read the transcript.
2. **Caption fixes**: correct misheard proper nouns and historical terms (names, rulers, places, battles, weapons,
   dates) with your own knowledge, and report every correction.
3. **Shot list**:
   - a new shot every 0.6–2 s, cut on word starts;
   - each shot matches the exact words spoken at that moment (object named → that object, action → that action, battle → battle);
   - open on video clips (the first ~3.4 s only clip shots, a cut every 0.8-1.6 s), strongest moving close-up first; end on the most cinematic wide/silhouette shot;
   - don't reuse footage. Split one source shot in two only when nothing else fits, and say so;
   - stretch short sources with slow motion (minterpolate mci) when needed;
   - alternate zoom direction. Video 1.00↔1.06–1.10, photos 1.00→1.12–1.15;
   - ~5 flash / punch cuts on key impacts; every other cut gets a Remotion transition (whip, zoom, spin, wipe, iris, blur, glitch), varied, never the same twice in a row;
   - plan the sections first: count the shots needed against the sources so the battles and the ending don't run out of footage.
4. **Captions**: 2–3 words per chunk, max ~17 characters, break at punctuation; no orphan "AND"/"THE" (use BREAK_AT).
   KEY words (names, places, years, weapons, numbers) are always red.
5. **Hook**: two-line title (2nd line red) + small "TOPIC • YEARS" line.
   **Look**: choose STYLE_PRESET from the topic (horror, mystery, mythology, facts, motivation, story, documentary,
   royal, classic; see README "Looks" and `references/`). Content looks have no subtitle line.
   **Thumbnail**: a 2–5 word curiosity / emotion headline in THUMB_TEXT (not just the title), the headline never over
   a face (THUMB_POS / THUMB_LAYOUT / THUMB_FRAMES), check `_work/thumb_options.jpg`.
6. **CLIMAX**: the time of the climax / twist line, where the music's intense section should land.

## Hindi (and other non-English) narration
1. `analyze` detects Hindi by itself (or force it with `--lang hi`). The draft config gets `STYLE_PRESET = "hindi_royal"`. Word timing is MMS
   only (no Whisper).
   **With a script** (`script_hindi.txt`, or an AI voiceover made from one) the captions are the script's words
   (`।` becomes `.`), so step 2 is only a check of the script itself; skip WORD_FIX unless a word is wrong there.
2. Without a script, Shruti's Hindi spelling (`_work\shruti_transcript.txt`) needs a check. Correct every word against the meaning of the sentence: matras (मालिष→मालिश,
   दषक→दशक), nukta (रोज→रोज़, ज़िम्मेदार), English loanwords (इस्टिंटिया→ईस्ट|इंडिया, रेस्ट्रौम→रेस्टोरेंट),
   numbers spoken as words (सत्रासो उन सध→1759, 18 सो→1800), names (साखे दीन महुमम्मद→साके दीन मोहम्मद), and grammar
   (हुए→हुआ, हैं→है). Use `WORD_FIX = {start_time: "word"}`, because the same wrong spelling often stands for different
   words; `None` deletes a word (e.g. the "सो" after a year). End sentences with `.` `,` `!` `?` (not `।`) so chunks break there.
3. Captions: 4 words / 23 characters per chunk (preset). Run `caps` and use BREAK_AT so no chunk is a lone
   `है,` / `गया.` / `ने!`. Single-word chunks are fine only for punch words (रुकिए!, सोचिए,).
4. KEY = names, places, years, the subject word and its Hindi roots (they turn gold).
5. Title: line 1 Latin (e.g. the English subject word), line 2 Hindi hook (gold). No subtitle.
6. Ask the user which person in the footage is the main character if it is not obvious (Shampoo: the red-coat man is
   Dean Mahomed); put him on screen when his name is spoken.
7. Pick music that fits the topic's mood (assets/music mood folders: mystery, dark, wonder, curious, epic, inspire) with `shortkit.py music`; credit CC-BY tracks in the description.

## Style (fixed in shortkit.py; the look is chosen by STYLE_PRESET, see README)
- 1080x1920, 30 fps, H.264 CRF 17 (high profile), AAC 192k 48 kHz. Length = voiceover + 1.3 s; fade to black over the last 0.7 s.
- Ken Burns slow zoom on every shot, alternating in/out. Video overscan 1.045x hides black borders.
- Transitions: 0.2-0.4 s, starting exactly on the cut (TRANSITIONS = "cut": hard cuts, white flash = 0.18 s fade-in from white).
- Grade: contrast 1.07, saturation 1.1, gamma 0.98, light vignette (PI/5).
- Progress bar across the top, filling over the full length: thin red `#E53935` 12 px (classic) or a saffron→red
  glow with a white head (royal looks).
- Hook title 0–3.4 s, top-centre Impact, white; 2nd line red (classic, + Arial Black 40 subtitle) or gold (royal).
- Captions (classic): Arial Black 76, ALL CAPS, black outline 7 + shadow 4, centred at y=1330, pop in 70%→100%,
  spoken word yellow at 112%, KEY words always red.
- Captions (hindi_royal / royal): Rozha One 94, ivory words, KEY words gold, spoken word bright gold at 120%,
  dark-brown stroke + soft shadow, drawn with drawtext/HarfBuzz so Devanagari joins correctly.
- Logo 190 px, bottom-right, centred on the AI ✦ watermark (found automatically in clips AND photos). Every zoom is
  anchored on that watermark point, so it never moves out from under the logo.
- Audio: voice x1.7, high-pass 80 Hz, light compression; music at 0.42, starts where its loud section hits CLIMAX,
  sidechain-ducked under the voice, fade in 0.4 s / out 2.2 s; loudnorm −14 LUFS, true peak −1.5.

## Technical pitfalls (already handled in shortkit.py: keep them if you edit it)
- `-nostdin` on every ffmpeg call.
- Every segment ends with `scale=out_range=tv,format=yuv420p` (JPGs/fades otherwise break the concat).
- Final pass uses `-reinit_filter 0` + `setpts=N/30/TB` (or the logo/progress bar vanish mid-video).
- Voice gets `apad,atrim` before the sidechain so the music doesn't stop when the voice ends.
- Ken Burns uses `perspective` (sub-pixel, eval=frame), NOT `scale eval=frame` + `crop`: crop keeps the first
  frame's size, so the old method drifted/clamped the zoom anchor and the ✦ slid out from under the logo.
- Shots render in parallel and are cached; caption/music/logo changes only re-run the final pass (`build --final`).

## Verify before handing over
`verify` checks: file/video/audio lengths match, 1080x1920 30 fps, loudness −14 ±1 LUFS, true peak ≤ −1 dBTP, and that
every source's watermark lands inside the logo. Then look at the frame sheet and the 2 fps bottom-right corner strips.
Report: output path, verify numbers, caption corrections, shot choices per section, and compromises (splits, heavy slow-mo).
