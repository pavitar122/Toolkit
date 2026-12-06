# short_config.py - everything that changes per Short. Read by shortkit.py (see README.md in the shortkit folder).

# ---- look -----------------------------------------------------------------------------------
STYLE_PRESET = "classic"   # "classic"     Arial Black caps, yellow spoken word, red keywords, thin red top bar
                           # "hindi_royal" gold/ivory Rozha One captions, bright-gold spoken word, saffron glow bar,
                           #               4 words per chunk, no subtitle line (analyze picks this for Hindi)
                           # "royal"       the same gold look for English narration
                           # content looks (English and Hindi; `shortkit.py styles` shows reference images):
                           # "horror" "mystery" "mythology" "facts" "motivation" "story" "documentary"
# Any preset value can be overridden here, e.g. CAP_SIZE = 90, MAX_WORDS = 3, BAR_STYLE = "classic",
# CAP_STYLE = "classic" (white/yellow/red drawn as images), CAPTION_MODE = "ass" | "image", GRADE = "eq=...",
# FLASH_COLOR = "white".

# ---- thumbnail (made by build / `shortkit.py thumb`) ---------------------------------------
# THUMB_TEXT = ("LINE ONE", "HOOK LINE")  # default: TITLE. Last line in the keyword colour (or on a ribbon)
# THUMB_BADGE = "TRUE STORY"             # optional pill above the headline
# THUMB_LAYOUT = "collage"               # hero | collage | split | circle | panels | poster (default: the look's)
# THUMB_POS = "top"                      # headline position for hero / collage / panels: top | middle | bottom
# THUMB_FRAMES = [12.4, 3.1, 30.0]       # seconds in the video to use (default: the best-scoring shots)
# THUMB_LOGO = False                     # no logo on thumbnails (AI watermark painted out); True adds it

# ---- branding / audio options --------------------------------------------------------------
LOGO = "auto"          # "auto" = logo.* in the project folder, else assets\logos\ai_verse_logo.png
LOGO_SIZE = 190
LOGO_CENTER = None     # None = auto (centred over the AI watermark). Or [x, y] in the 1080x1920 frame
MUSIC = "auto"         # "auto" = the .mp3 in the project folder, else the first track in assets\music.
                       # Or a track number / file name from `shortkit.py music` (e.g. MUSIC = 1).
MUSIC_OFFSET = "auto"  # "auto" = music's intense section lands on CLIMAX. Or seconds into the track
MUSIC_VOLUME = 0.42    # Shampoo (sitar under Hindi voice) used 0.36
VOICE_GAIN = 1.7
ENCODE = "fast"        # final encode: "fast" (default, looks the same) or "best" (smaller file, ~3x slower)

# ---- hook title (first 3.4 s) ---------------------------------------------------------------
TITLE = ("LINE ONE", "LINE TWO")   # line 2 is red (classic) or gold (royal presets)
# HOOK_FX = "punch"               # default: title slams in over a dark top shade, hook cuts punch in; "plain" = old soft title
# HOOK_SHADE = 0.62; HOOK_PUNCH = 0.12   # top shade darkness (0 = none) / extra zoom at each hook cut
# SUBTITLE = "TOPIC  •  YEARS"    # small line under the title (Latin letters only); off in hindi_royal

# ---- captions -------------------------------------------------------------------------------
FIX = {}               # transcript word -> corrected word everywhere.  "+X" glues X onto the previous word,
                       # "AT|MUKDEN," splits one word into two
WORD_FIX = {}          # {start_time: "word"} fixes ONE word (times from _work\transcript.txt); None deletes it.
                       # Best for Hindi, where one misheard spelling can stand for different words.
DROP = []              # transcript words to remove
KEY = []               # always-highlighted keywords: names, places, years, weapons, numbers (no punctuation)
BREAK_BEFORE = []      # start a new caption chunk at these words
BREAK_AT = []          # ... or at these word start times
CAPTION_Y = 1330

# ---- shots ----------------------------------------------------------------------------------
CLIMAX = 20.0          # narration time of the first battle / climax line

# TRANSITIONS = "auto"            # default: a Remotion transition at every cut; "cut" = hard cuts; or a list to cycle
# (end_time, source, src_start, src_len, zoom_from, zoom_to, flash)
#  flash: True = flash / punch cut, or a transition name ("iris", "whip_up", "spin", "cut" ...) for this cut
#  source = clip alias or photo alias from the inventory below. Shots are contiguous: each starts where the
#  previous ended. src_len > shot length = speed-up, < = slow motion (minterpolate). Photos: src_start/src_len = 0.
#  The last shot always runs to the end (voiceover + 1.3 s) and fades to black.
SHOTS = [
]
