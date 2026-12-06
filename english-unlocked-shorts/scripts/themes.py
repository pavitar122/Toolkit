"""Looks for English Unlocked Shorts: colours + a background pattern per theme.

Every theme fills the CSS variables used by assets/short.css. Dark themes start from DARK, light ones from LIGHT;
a theme only lists what it changes. Reference pictures: assets/themes/<name>.jpg and assets/themes/gallery.jpg
(regenerate with `python scripts/make_theme_gallery.py`).
"""
import math

DARK = dict(text="#ffffff", muted="rgba(255,255,255,.86)", card="rgba(255,255,255,.12)", card_border="rgba(255,255,255,.26)",
            grad_mid="#ffffff", shadow="rgba(0,0,0,.35)", tshadow="0 6px 24px rgba(0,0,0,.5)", vignette="rgba(0,0,0,.55)",
            good="#2ee68c", good_bg="rgba(46,230,140,.16)", bad="#ff4d63", bad_bg="rgba(255,59,80,.18)",
            mark_bg="rgba(255,255,255,.14)", cap_stroke="rgba(8,3,26,.92)", cap_dim="#a9a3bd", blob_op=".5", radius="48px")
LIGHT = dict(text="#1e2238", muted="rgba(30,34,56,.78)", card="rgba(255,255,255,.82)", card_border="rgba(30,34,56,.16)",
             grad_mid="#1e2238", shadow="rgba(60,40,20,.18)", tshadow="none", vignette="rgba(120,90,40,.18)",
             good="#0f9d58", good_bg="rgba(15,157,88,.12)", bad="#d93848", bad_bg="rgba(217,56,72,.10)",
             mark_bg="rgba(0,0,0,.06)", cap_stroke="rgba(20,16,40,.92)", cap_dim="#bdb6cc", blob_op=".35", radius="40px")

THEMES = {
    # ---- original three
    "neon": dict(desc="purple night, yellow + cyan glow (default)", pattern="dots",
                 bg1="#120530", bg2="#28095e", bg3="#0a1f52", accent="#ffd60a", accent2="#19e3ff", blob3="#ff2fa0", ink="#14062e"),
    "sunrise": dict(desc="warm wine to orange, golden accents", pattern="dots",
                    bg1="#2a0a1e", bg2="#7a1c3e", bg3="#c8441f", accent="#ffe066", accent2="#ffb703", blob3="#ff3d81", ink="#2a0a1e"),
    "midnight": dict(desc="deep navy, gold + mint, calm and premium", pattern="dots",
                     bg1="#050a14", bg2="#0b1d3a", bg3="#12294d", accent="#f5c542", accent2="#6ee7c8", blob3="#4f6bff", ink="#050a14"),
    # ---- 10 new looks
    "chalkboard": dict(desc="green school blackboard, chalk dust, yellow chalk", pattern="chalk", blob_op=".18",
                       bg1="#14291f", bg2="#1a3a2c", bg3="#10231a", accent="#ffe873", accent2="#9be7ff", blob3="#3f7a5c",
                       ink="#10231a", card="rgba(255,255,255,.07)", card_border="rgba(255,255,255,.45)", radius="22px"),
    "notebook": dict(desc="light ruled notebook page, blue ink, orange marker", pattern="ruled", light=True, blob_op=".22",
                     bg1="#fbf8ef", bg2="#f7f1e1", bg3="#efe5c9", accent="#e8590c", accent2="#1f5bd8", blob3="#ffd8a8",
                     ink="#ffffff", mark_bg="rgba(232,89,12,.12)", radius="26px"),
    "bollywood": dict(desc="filmy magenta + gold with spotlight rays", pattern="rays",
                      bg1="#3a0418", bg2="#7a0a3a", bg3="#2a0230", accent="#ffc300", accent2="#ff6fb5", blob3="#ff7a00", ink="#3a0418"),
    "ocean": dict(desc="deep sea blues, aqua highlights, soft ripples", pattern="ripples",
                  bg1="#021b2e", bg2="#04395e", bg3="#00617a", accent="#7cf5d6", accent2="#4cc9f0", blob3="#3a86ff", ink="#021b2e"),
    "forest": dict(desc="dark green, lime + sunshine yellow, leafy dots", pattern="dots",
                   bg1="#0b1f12", bg2="#143d24", bg3="#1e5631", accent="#c6f432", accent2="#ffd166", blob3="#2dc653", ink="#0b1f12"),
    "synthwave": dict(desc="80s retro: neon pink + cyan, glowing horizon grid", pattern="synth",
                      bg1="#0d0021", bg2="#2a0845", bg3="#4a0e5c", accent="#2de2e6", accent2="#ff4ecd", blob3="#ff9e00", ink="#12002b", mark_bg="rgba(45,226,230,.16)"),
    "mono": dict(desc="editorial black + white, one red accent, minimal", pattern="grid", blob_op=".12",
                 bg1="#0b0b0b", bg2="#151515", bg3="#1d1d1d", accent="#ff3b30", accent2="#ffffff", blob3="#3a3a3a", ink="#ffffff",
                 card="rgba(255,255,255,.06)", card_border="rgba(255,255,255,.5)", radius="18px", mark_bg="rgba(255,59,48,.18)"),
    "candy": dict(desc="light pastel pink + mint, playful stripes", pattern="stripes", light=True, blob_op=".55",
                  bg1="#ffe3ef", bg2="#ffd9ea", bg3="#d7f3ff", accent="#ff2e88", accent2="#0098b8", blob3="#b8f2e6",
                  ink="#ffffff", text="#2b1636", muted="rgba(43,22,54,.78)", grad_mid="#2b1636", radius="56px"),
    "royal": dict(desc="maroon velvet + gold, classic and rich", pattern="damask",
                  bg1="#1e0508", bg2="#4a0d16", bg3="#2b0710", accent="#f2c14e", accent2="#f7e3af", blob3="#8c1c2c", ink="#1e0508",
                  card="rgba(242,193,78,.08)", card_border="rgba(242,193,78,.45)"),
    "cyber": dict(desc="black terminal, hacker green + cyan, scanlines", pattern="scan", blob_op=".18",
                  bg1="#000805", bg2="#00140c", bg3="#001a10", accent="#39ff14", accent2="#00e5ff", blob3="#00ff9c", ink="#001a0f",
                  card="rgba(57,255,20,.06)", card_border="rgba(57,255,20,.45)", radius="14px", mark_bg="rgba(57,255,20,.14)"),
}

# Background pattern layer (#bg .pattern) per pattern name: CSS, plus optional motion = GSAP tweens for the video
# timeline (a function of the video length D, see build_short.TL).
PATTERNS = {
    "none": ("", None),
    "dots": ("#bg .pattern { opacity: .08; background-image: radial-gradient(#fff 2px, transparent 2.5px); background-size: 54px 54px; }", None),
    "grid": ("#bg .pattern { opacity: .07; background-image: linear-gradient(#fff 1px, transparent 1px), linear-gradient(90deg, #fff 1px, transparent 1px);"
             " background-size: 72px 72px; }", None),
    "chalk": ("#bg .pattern { opacity: .16; background-image:"
              " radial-gradient(ellipse 420px 140px at 25% 22%, rgba(255,255,255,.35), transparent 70%),"
              " radial-gradient(ellipse 380px 120px at 75% 70%, rgba(255,255,255,.28), transparent 70%),"
              " repeating-linear-gradient(-28deg, rgba(255,255,255,.08) 0 2px, transparent 2px 9px); }"
              "#bg { box-shadow: inset 0 0 0 26px #5b3a1e, inset 0 0 0 32px #3e2712; }", None),
    "ruled": ("#bg .pattern { background-image: linear-gradient(90deg, transparent 118px, rgba(217,56,72,.45) 118px 121px, transparent 121px),"
              " repeating-linear-gradient(transparent 0 62px, rgba(31,91,216,.22) 62px 64px); }", None),
    "rays": ("#bg .pattern { left: -50%; top: -50%; width: 200%; height: 200%; opacity: .5; transform-origin: 50% 50%;"
             " background: repeating-conic-gradient(from 0deg at 50% 50%, rgba(255,214,120,.10) 0 6deg, transparent 6deg 15deg); }",
             lambda D: [dict(m="to", s="#bg .pattern", v=dict(rotation=25, duration=D, ease="none"), t=0)]),
    "ripples": ("#bg .pattern { opacity: .12; background-image: repeating-radial-gradient(circle at 50% 115%, transparent 0 46px, rgba(255,255,255,.6) 46px 48px); }", None),
    "stripes": ("#bg .pattern { opacity: .35; background-image: repeating-linear-gradient(45deg, rgba(255,255,255,.7) 0 26px, transparent 26px 70px); }", None),
    "synth": ("#bg .pattern { top: 1180px; height: 1500px; left: -50%; width: 200%; opacity: .55; transform: perspective(520px) rotateX(62deg);"
              " transform-origin: 50% 0; background-image: linear-gradient(#ff4ecd 2px, transparent 2px), linear-gradient(90deg, #2de2e6 2px, transparent 2px);"
              " background-size: 90px 90px; -webkit-mask-image: linear-gradient(transparent, #000 35%); mask-image: linear-gradient(transparent, #000 35%); }"
              "#bg::after { content: ''; position: absolute; left: 360px; top: 950px; width: 360px; height: 360px; border-radius: 50%; opacity: .35;"
              " background: repeating-linear-gradient(#ff9e00 0 26px, transparent 26px 34px), linear-gradient(#ffd23f, #ff2a6d);"
              " background-blend-mode: multiply; -webkit-mask-image: linear-gradient(#000 55%, transparent 64%); mask-image: linear-gradient(#000 55%, transparent 64%); }",
              lambda D: [dict(m="fromTo", s="#bg .pattern", v=dict(backgroundPositionY=0),
                              v2=dict(backgroundPositionY=90 * math.ceil(D), duration=D, ease="none"), t=0)]),
    "damask": ("#bg .pattern { opacity: .09; background-image: radial-gradient(circle at 50% 50%, transparent 20px, #f2c14e 21px 23px, transparent 24px),"
               " radial-gradient(circle at 0 0, transparent 20px, #f2c14e 21px 23px, transparent 24px); background-size: 96px 96px; }", None),
    "scan": ("#bg .pattern { opacity: .5; background-image: repeating-linear-gradient(rgba(57,255,20,.06) 0 2px, transparent 2px 5px),"
             " linear-gradient(rgba(57,255,20,.10) 1px, transparent 1px), linear-gradient(90deg, rgba(57,255,20,.10) 1px, transparent 1px);"
             " background-size: auto, 80px 80px, 80px 80px; }", None),
}


def theme_vars(name):
    t = THEMES[name]
    base = dict(LIGHT if t.get("light") else DARK)
    base.update({k: v for k, v in t.items() if k not in ("desc", "pattern", "light")})
    return "\n".join(f"  --{k.replace('_', '-')}: {v};" for k, v in base.items())


def pattern(name, duration):
    """(CSS, list of tweens) of the theme's background pattern for a video `duration` seconds long."""
    css, motion = PATTERNS[THEMES[name].get("pattern", "dots")]
    return css, (motion(duration) if motion else [])
