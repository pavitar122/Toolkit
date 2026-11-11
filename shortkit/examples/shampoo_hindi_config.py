# shampoo_hindi_config.py - worked example: "SHAMPOO असल में हिंदी है!" (Hindi narration, 125 s, 50 shots).
# Built with: analyze --lang hi, STYLE_PRESET "hindi_royal", Jalandhar (Kevin MacLeod, CC BY 4.0: credit in description).
# Whisper skipped 29.9-34.4 s and 77.3-93.9 s; those words were recovered (fill_gaps now does this automatically) and
# ~90 misheard words corrected (मालिष->मालिश, इस्टिंटिया->ईस्ट|इंडिया, साखे दीन महुमम्मद->साके दीन मोहम्मद, सत्रासो उन सध->1759 ...).
# For a new Short put such per-word fixes in WORD_FIX = {start_time: "word"}.
# Dean Mahomed = the young man in the red coat (young_wearing, young_man, standing_military); older man = later life.

STYLE_PRESET = "hindi_royal"
LOGO = "auto"
LOGO_SIZE = 190
LOGO_CENTER = None
MUSIC = "jalandhar_india_sitar_kevinmacleod.mp3"
MUSIC_OFFSET = 0.0     # track's loud sections (13-49 s, 85-121 s) land on the story and the royal climax
MUSIC_VOLUME = 0.36
VOICE_GAIN = 1.7

# ---- hook title (first 3.4 s) ---------------------------------------------------------------
TITLE = ("SHAMPOO", "असल में हिंदी है!")

# ---- captions -------------------------------------------------------------------------------
FIX = {}
DROP = []
KEY = ["शैम्पू", "हिन्दी", "चाँपना", "चाँपो", "चंपी", "मुग़ल", "ईस्ट", "इंडिया", "1700", "साके", "दीन", "मोहम्मद",
       "1759", "पटना", "लंदन", "1814", "ब्राइटन", "शैम्पूइंग", "बाथ्स", "जॉर्ज", "विलियम", "सर्जन", "1800", "1900"]
BREAK_BEFORE = []
BREAK_AT = [12.20, 45.74, 51.34, 55.36, 93.30]
CAPTION_Y = 1330

# ---- shots ----------------------------------------------------------------------------------
CLIMAX = 84.72         # "शैम्पूइंग सर्जन" - royal appointment

SHOTS = [
    # A hook
    (1.84, "man_lathers", 2.35, 1.60, 1.10, 1.00),            # shocked lathered close-up: "रुकिए!"
    (3.16, "man_lathers", 0.00, 1.32, 1.00, 1.06),            # lathering: "रोज़ जो शब्द बोलते हैं"
    (4.54, "holding_shampoo", 0, 0, 1.00, 1.12, True),        # "शैम्पू"
    (6.42, "shocked_face", 0, 0, 1.14, 1.00),                 # "क्या आप जानते हैं, ये अंग्रेजी नहीं"
    (9.24, "posing_portrait", 0, 0, 1.00, 1.12),              # "बल्कि हिन्दी शब्द है?"
    # B the word
    (11.72, "hair_oil", 0.00, 1.40, 1.08, 1.00),              # oil bowl: "कहानी शुरू होती है भारत से"
    (13.18, "men_bath", 4.98, 1.46, 1.00, 1.06),              # "हिन्दी में एक शब्द है"
    (14.42, "nobleman_receiving", 2.92, 1.24, 1.08, 1.00, True),  # hands press: "चाँपना यानी"
    (16.72, "nobleman_receiving", 4.16, 1.76, 1.00, 1.08),    # "दबाना, मसलना"
    (18.12, "men_bath", 7.44, 0.76, 1.08, 1.00),              # back massage: "मालिश करना"
    (21.08, "pointing_camera", 0, 0, 1.00, 1.14),             # "चाँपो ... मालिश करो!"
    # C Mughal champi
    (22.86, "nobleman_receiving", 0.00, 1.50, 1.08, 1.00),    # palace, oil poured: "मुग़ल जमाने में"
    (24.54, "nobleman_receiving", 1.50, 1.36, 1.00, 1.06),    # "तेल मालिश बहुत आम थी"
    (27.20, "nobleman_receiving", 5.98, 2.00, 1.08, 1.00),    # "आज भी चंपी कहते हैं"
    # D East India Company
    (30.12, "young_man", 0.00, 2.90, 1.00, 1.08),             # ship: "ईस्ट इंडिया कंपनी के अंग्रेज़ भारत आए"
    (32.40, "british_officer", 0, 0, 1.14, 1.00),             # officer massaged: "मालिश इतनी पसंद आई"
    (34.40, "hair_oil", 1.45, 1.75, 1.00, 1.08),              # "शब्द भी अपने साथ ले गए"
    # E books
    (37.68, "open_leather", 0, 0, 1.00, 1.15),                # "अंग्रेजी किताबों में ... 1700"
    # F Sake Dean Mahomed
    (40.52, "men_bath", 2.50, 2.40, 1.08, 1.00),              # emerges from steam: "असली पहचान दिलाई"
    (44.34, "young_wearing", 0, 0, 1.00, 1.14, True),         # red coat = Dean Mahomed: "एक भारतीय ने, साके दीन मोहम्मद"
    # G life
    (46.68, "patna_street", 0, 0, 1.14, 1.00),                # "1759 में पटना में जन्मे"
    (50.12, "standing_military", 0, 0, 1.14, 1.00),           # "कंपनी की सेना में काम किया"
    (52.64, "young_man", 3.00, 2.50, 1.00, 1.08),             # "इंग्लैंड जाकर बस गए"
    # H book + restaurant
    (55.92, "writing_book", 0, 0, 1.14, 1.00),                # "अंग्रेजी में किताब लिखने वाले"
    (59.94, "host_welcoming", 0, 0, 1.00, 1.14),              # "पहला भारतीय रेस्टोरेंट"
    # I Brighton
    (65.16, "1810s_brighton", 0, 0, 1.15, 1.00, True),        # "1814 ... ब्राइटन शहर में खोला"
    (67.30, "men_bath", 0.00, 1.60, 1.00, 1.08),              # "शैम्पूइंग बाथ्स"
    (68.86, "men_bath", 1.60, 0.84, 1.08, 1.00),              # "भाप स्नान"
    (71.10, "glass_shampoo", 0, 0, 1.00, 1.14),               # "भारतीय तेलों से मालिश"
    (72.94, "men_bath", 8.22, 1.08, 1.08, 1.00),              # Mahomed proud: "लोग दावा करते थे"
    (75.46, "british_officer", 0, 0, 1.00, 1.14),             # REUSE: "दर्द और थकान गायब"
    (79.24, "people_queuing", 0, 0, 1.14, 1.00),              # queue: "पूरे इंग्लैंड में मशहूर"
    # J royal
    (81.66, "man_bowing", 0.00, 2.00, 1.00, 1.08),            # "शोहरत इतनी बढ़ी"
    (84.72, "man_bowing", 2.00, 2.40, 1.08, 1.00),            # king on throne: "राजा जॉर्ज चौथे"
    (86.88, "wearing_formal", 0, 0, 1.00, 1.14, True),        # "शैम्पूइंग सर्जन"
    (88.64, "man_bowing", 4.60, 1.40, 1.08, 1.00),            # "सोचिए, एक भारतीय"
    (91.50, "man_bowing", 6.00, 1.98, 1.00, 1.08),            # "राजाओं की मालिश का ज़िम्मेदार!"
    # K meaning changes
    (93.88, "hair_oil", 3.30, 1.90, 1.08, 1.00),              # soap -> bottle: "मतलब बदलता गया"
    (95.94, "men_bath", 7.44, 0.76, 1.00, 1.08),              # REUSE: "शरीर की मालिश"
    (98.36, "nobleman_receiving", 3.00, 1.40, 1.08, 1.00),    # REUSE: "सिर की मालिश"
    (99.66, "wearing_1820s", 0, 0, 1.12, 1.00),               # REUSE: "1800 के बीच तक"
    (101.64, "man_lathers", 1.32, 0.96, 1.00, 1.08),          # "बाल धोना"
    (103.72, "hair_oil", 5.50, 1.50, 1.08, 1.00, True),       # bottle: "1900 के दशक में"
    (105.62, "hair_oil", 7.00, 0.98, 1.00, 1.06),             # "बोतल वाले शैम्पू"
    (108.26, "glass_shampoo", 0, 0, 1.14, 1.00),              # REUSE: "पूरी दुनिया में फैल गया"
    # L payoff
    (110.46, "holding_shampoo", 0, 0, 1.14, 1.00),            # REUSE: "जब आप शैम्पू करें"
    (113.54, "nobleman_receiving", 6.00, 1.90, 1.00, 1.08),   # REUSE: "भारत की चंपी से निकला"
    (116.96, "young_wearing", 0, 0, 1.14, 1.00),              # REUSE: "पहुँचाया एक भारतीय ने!"
    # M call to action
    (120.30, "pointing_camera", 0, 0, 1.14, 1.00),            # REUSE: "सब्सक्राइब करें"
    (None, "patna_street", 0, 0, 1.00, 1.12),                 # REUSE bookend, fades: "अगला शब्द कौन सा?"
]
