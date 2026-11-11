# Prompts

Copy the raw files into a new folder and open that folder in Claude Code.
The make-short skill is retired: paste the long prompt below first, then the short prompts work.

## Short prompts (skill installed)
```
make a short from this folder
```
```
make a hindi short from this folder, gold look, music 2
```
```
make a short from this folder, classic look, music mystery/Crypto.mp3, logo_gold.png
```
A look for the type of content (each works in English and Hindi; pictures in `references\`):
```
make a hindi horror short from this folder
```
```
make a short from this folder, mythology look
```
```
show me the styles on my footage, then make the short
```
Thumbnails (made automatically after every build; all layouts in `_work\thumb_options.jpg`):
```
make the thumbnail a split layout with the text "GHOST VILLAGE" / "NOBODY RETURNS"
```
```
use the circle thumbnail, the frame at 12 s, badge "TRUE STORY"
```
Folder with an English AND a Hindi voiceover:
```
make both shorts from this folder (english and hindi)
```
```
make a short from the hindi voiceover only
```
Choose the music yourself (the agent lists the tracks with 20 s previews and waits for your pick):
```
make a short from this folder, let me choose the music
```
No recording, just a script (Hindi and/or English, saved as script_hindi.txt / script_english.txt):
```
make a short from this folder with an AI voiceover from my script
```
```
make both shorts, AI voiceover, deep gravelly voice (Algenib)
```
Fixes after the first render (fast, only the final pass re-runs):
```
change the title to "SAMURAI" / "THE LAST STAND"
```
```
the caption at 23 s should say "Bayinnaung", and make KEY words of all the years
```
```
try music 3 instead
```
```
use music 2 for the hindi short and music 4 for the english one
```
```
replace the shot at 14 s with the elephant clip
```

## Long prompt (any agent, skill not installed)
Replace `<KIT>` with the folder this file is in.

---

Make an engaging YouTube Short from the raw files in this folder with the shortkit toolkit at `<KIT>`.
Read `<KIT>\skill\SKILL.md` and follow it step by step (it points to README.md, RULES.md and the examples).

1. Run `python "<KIT>\shortkit.py" analyze "<this folder>"` (language is auto-detected; if there is only a script
   `script_hindi.txt` / `script_english.txt`, it makes the AI voiceover first). LOOK at the contact sheets,
   `check_watermark.jpg` and `logo_check.png`, and read `transcript.txt`.
2. Write `short_config.py`: fix misheard names and terms unless analyze said "captions use the script text" (tell me
   every correction), set KEY words, TITLE and CLIMAX, and build the shot list following RULES.md.
3. Run `python "<KIT>\shortkit.py" build "<this folder>"` in the background. It renders and then verifies by itself:
   it must print ALL CHECKS PASSED. Look at the verify sheets.
4. Look = `<auto | classic | hindi_royal | royal>`, logo = `<auto or file>`, music = `<auto or number/name from shortkit.py music>`.

Save the result as Final_Short.mp4 in this folder and give me a summary of the shot choices, the caption corrections
and any compromises.
