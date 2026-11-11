"""Background music chosen by the taste of the script (shared by dockit and shortkit).

The script's words (Hindi and English) are scored on ten taste axes (dark, eerie, tense, mystery, mystical, epic,
uplift, calm, playful, india). Every library track gets a vector on the same axes from its "feel" tags in
library.json plus its mood folder. The best track is the one whose vector points the same way as the script's taste
(cosine similarity). dockit scores each stretch of the film from the chapters it covers, so the music follows the
story (a dark middle gets a dark track, an uplifting ending an uplifting one); shortkit scores the whole Short.
"""
import math
import re

AXES = ("dark", "eerie", "tense", "mystery", "mystical", "epic", "uplift", "calm", "playful", "india")

# incompetech "feel" tags -> axes
FEEL = {
    "dark": {"dark": 1}, "somber": {"dark": .6, "calm": .3}, "eerie": {"eerie": 1},
    "unnerving": {"eerie": .5, "tense": .5}, "suspenseful": {"tense": 1}, "mysterious": {"mystery": 1},
    "mystical": {"mystical": 1}, "epic": {"epic": 1.2}, "uplifting": {"uplift": 1}, "bright": {"uplift": .7, "playful": .2},
    "calming": {"calm": 1}, "relaxed": {"calm": .8}, "humorous": {"playful": 1.2}, "bouncy": {"playful": 1},
    "grooving": {"india": .3, "playful": .2},
}
# the mood folder a track sits in says a little more about it
FOLDER = {
    "mystery": {"mystery": .5, "tense": .2}, "dark": {"dark": .5, "eerie": .2}, "epic": {"epic": .6},
    "wonder": {"uplift": .3, "mystical": .4, "calm": .2}, "inspire": {"uplift": .6},
    "curious": {"playful": .6, "mystery": .2}, "india": {"india": 1.6},
}

# (axes, words); a_b is the phrase "a b". An English word matches as a word start (case-insensitive).
_L = [
    ({"dark": 1}, "मौत मृत्यु मरने मारा लाश शव क़ब्र कब्र कत्ल क़त्ल हत्या ख़ून खून बलि श्मशान कंकाल खोपड़ी त्रासदी "
                  "तबाही विनाश नरसंहार यातना फाँसी फांसी अत्याचार ज़हर जहर दर्दनाक मातम ग़ुलाम गुलाम महामारी अकाल "
                  "क्रूर बेरहम कुर्बान क़ुर्बान दफ़न दफन मुर्दा "
                  "death dead died dying kill murder blood corpse skeleton skull grave tomb tragedy disaster "
                  "massacre execution torture poison plague famine slave cruel sacrifice buried"),
    ({"dark": .6, "tense": .4}, "सज़ा सजा क़ैद कैद जेल भयानक खौफनाक ख़ौफ़नाक खौफ ख़ौफ़ डर दहशत punish prison jail "
                               "terrifying horrific fear dread"),
    ({"eerie": 1}, "भूत आत्मा प्रेत चुड़ैल शाप श्राप अभिशप्त शापित भुतहा सन्नाटा वीरान सुनसान उजड़ चीख साया परछाई "
                   "डरावन अंधेर अँधेर रूह haunt ghost spirit curse abandon deserted eerie scream shadow paranormal "
                   "spooky darkness"),
    ({"tense": 1}, "ख़तर खतर हमला हमले तीर जाल साज़िश साजिश षड्यंत्र धोखा जासूस पीछा चेतावनी बच_निकल जानलेवा "
                   "वर्जित प्रतिबंध घुसपैठ भाग_निकल danger deadly attack arrow trap conspira betray spy "
                   "chase warning escape hunt threat forbidden banned intruder"),
    ({"mystery": 1}, "रहस्य राज़ गायब लापता अनसुलझ पहेली अज्ञात छुपा छिपा गुप्त सुराग कोई_नहीं_जानता कोई_नहीं_समझ"
                     " mystery mysterious secret vanish disappear missing unsolved unknown riddle puzzle "
                     "clue hidden unexplained"),
    ({"mystery": .35}, "सवाल आज_तक क्यों कैसे question why"),
    ({"mystical": 1}, "दिव्य देवता देवी भगवान मंदिर पूजा ध्यान साधु ऋषि मंत्र तंत्र अलौकिक चमत्कार आध्यात्म स्वर्ग "
                      "शिव विष्णु पवित्र किंवदंती पौराणिक मिथक पुराण divine god temple sacred holy ritual monk "
                      "miracle spiritual heaven meditation legend"),
    ({"mystical": .4, "epic": .4, "mystery": .2}, "प्राचीन हज़ारों_साल हजारों_साल सदियों पुरान ancient centuries "
                                                  "millennia"),
    ({"epic": 1}, "साम्राज्य सम्राट राजा रानी सेना युद्ध जंग लड़ाई विजय फ़तह किला क़िला सुल्तान सल्तनत बादशाह "
                  "योद्धा तलवार सिंहासन शक्तिशाली विशाल महान गौरव राजवंश empire emperor king queen army war "
                  "battle conquer victory fort sultan kingdom mighty warrior throne colossal dynasty glory"),
    ({"uplift": .6, "mystery": .3}, "खोज आविष्कार वैज्ञानिक विज्ञान ज्ञान discover invent science scientist "
                                    "knowledge"),
    ({"uplift": 1}, "उम्मीद सपना कामयाब सफल प्रेरणा हिम्मत साहस बचा_लिया सुंदर खूबसूरत ख़ूबसूरत अद्भुत विरासत "
                    "गर्व hope dream success inspir courage brave saved beautiful wonder amazing achievement "
                    "heritage pride"),
    ({"uplift": .4, "calm": .2}, "रोशनी रिकॉर्ड light record"),
    ({"tense": .6, "dark": .4, "epic": .3}, "आग लपट ज्वाला नरक गड्ढा धमाका विस्फोट जल_रहा धधक धुआँ धुआं "
                                            "fire flame inferno hell crater explosion blast burning smoke"),
    ({"mystical": .5, "uplift": .5, "calm": .2}, "अंतरिक्ष ग्रह तारा तारे सितार सूरज सूर्य चाँद चांद आकाश ब्रह्मांड "
                                                 "आकाशगंगा शुक्र मंगल नासा समंदर समुद्र महासागर गहराई पहाड़ ग्लेशियर "
                                                 "बर्फ़ बर्फ ज्वालामुखी प्रकृति space planet star sun moon galaxy "
                                                 "universe nasa astronaut orbit ocean sea deep mountain glacier "
                                                 "volcano nature cosmos venus mars"),
    ({"calm": 1}, "शांत सुकून आराम धीरे शांति peace calm serene quiet gentle"),
    ({"playful": .6, "mystery": .3}, "अजीब अनोखा विचित्र strange weird bizarre odd"),
    ({"playful": 1}, "मज़ेदार मजेदार हँसी हंसी अजीबोगरीब क्या_आप_जानते सच_या_झूठ हिचकी "
                     "funny surprising did_you_know myth fact hiccup laugh quirky"),
    ({"playful": .4, "uplift": .3}, "हैरान चौंक अचरज surpris shock"),
    ({"india": 1}, "भारत हिंदुस्तान भारतीय दिल्ली राजस्थान मुग़ल मुगल चोल मौर्य नालंदा वेद संस्कृत गंगा हिमालय "
                   "कैलाश राजपूत अशोक केरल विजयनगर हम्पी एलोरा अजंता कोणार्क ओडिशा बंगाल मगध काशी बनारस "
                   "india indian mughal himalaya ganga ganges sanskrit vedic rajasthan delhi"),
]
# A Hindi word must start a word (so ज्ञान does not hit inside वैज्ञानिक, मारा inside हमारा) and may run on into its
# endings (ख़तर -> ख़तरनाक, राजा -> राजाओं). These must also end the word (जंग is not जंगल, वेद is not वेदना).
_WHOLE = {"जंग", "वेद", "चोल", "जेल", "तारा", "तारे", "डर", "शव", "आग", "जाल", "तीर", "सजा", "नरक"}
LEX = [(w.replace("_", " "), axes) for axes, words in _L for w in words.split()]   # a_b = the phrase "a b"


def _terms_re():
    out = []
    for w, axes in LEX:
        if re.match(r"[a-z]", w):
            out.append((re.compile(r"\b" + re.escape(w), re.I), axes))
        else:
            end = r"(?![ऀ-ॿ])" if w in _WHOLE else ""
            out.append((re.compile(r"(?<![ऀ-ॿ])" + re.escape(w) + end), axes))
    return out


TERMS = _terms_re()
PRIOR = {"mystery": .15}      # a Jigyasa script with no clear taste still wants a curious, mysterious bed


def taste(text):
    """Taste vector of a text: each term's hits count up to 3 times (one repeated word does not take over)."""
    v = dict.fromkeys(AXES, 0.0)
    if not text:
        return v
    for rx, axes in TERMS:
        n = min(3, len(rx.findall(text)))
        for a, w in axes.items():
            v[a] += n * w
    # long scripts have more hits: scale to hits per ~150 words so a chapter and a whole film compare alike
    words = max(60, len(text.split()))
    return {a: x * 150 / words for a, x in v.items()}


def norm(v):
    n = math.sqrt(sum(x * x for x in v.values())) or 1.0
    return {a: x / n for a, x in v.items()}


def mix(*parts):
    """mix((vector, weight), ...) of unit vectors + the prior."""
    out = dict.fromkeys(AXES, 0.0)
    for v, w in parts:
        for a, x in norm(v).items():
            out[a] += w * x
    for a, x in PRIOR.items():
        out[a] += x
    return out


def track_vector(track, folder):
    v = dict.fromkeys(AXES, 0.0)
    for tag in (track.get("feel") or "").split(","):
        for a, w in FEEL.get(tag.strip().lower(), {}).items():
            v[a] += w
    for a, w in FOLDER.get(folder, {}).items():
        v[a] += w
    return v


def score(want, track, folder):
    w, t = norm(want), norm(track_vector(track, folder))
    return sum(w[a] * t[a] for a in AXES)


def tracks(lib, moods=None):
    """[(folder, track)] of the library, only the given mood folders when moods is a list."""
    return [(m, t) for m, ts in lib["moods"].items() if not moods or m in moods for t in ts]


def rank(want, lib, moods=None, exclude=()):
    """[(score, folder, track)] best first."""
    out = [(score(want, t, m), m, t) for m, t in tracks(lib, moods) if t["file"] not in exclude]
    return sorted(out, key=lambda x: (-x[0], x[2]["file"]))


def describe(v, n=4):
    v = norm(v)
    top = sorted(((x, a) for a, x in v.items() if x > 0.05), reverse=True)[:n]
    return ", ".join(f"{a} {x:.2f}" for x, a in top) or "neutral"


def seconds(track):
    mm, ss = (int(x) for x in track["length"].split(":"))
    return mm * 60 + ss


def plan(lib, spans, total, moods=None, bias=None, xfade=4.0):
    """Tracks for a film of `total` seconds.
    spans: [(start, end, text)] of the chapters in film time. Each next track is chosen for the stretch it will play
    under: the taste of the chapters it overlaps (by overlap), mixed with the whole film's taste and the skin's
    bias. A track is not repeated until every candidate has played.
    Returns [(track, folder, score, start, taste_vector)]."""
    whole = taste(" ".join(s[2] for s in spans))
    out, t, used = [], 0.0, set()
    pool = tracks(lib, moods)
    while t < total + 10 and len(out) < 200:
        if len(used) >= len(pool):
            used = set()
        # the next track lasts about a typical track length; score with the chapters in that window
        L = sum(seconds(x) for _, x in pool) / max(1, len(pool))
        win = dict.fromkeys(AXES, 0.0)
        for a, b, text in spans:
            ov = max(0.0, min(b, t + L) - max(a, t))
            if ov > 0:
                for k, x in norm(taste(text)).items():
                    win[k] += x * ov
        parts = [(win, .6), (whole, .4)] if any(win.values()) else [(whole, 1.0)]
        if bias:
            parts.append((bias, .15))
        want = mix(*parts)
        sc, folder, tr = rank(want, lib, moods, used)[0]
        out.append((tr, folder, sc, t, want))
        used.add(tr["file"])
        t += seconds(tr) - xfade
    return out
