"""Turn the main video's 16:9 images / clips into 9:16 sources for shortkit (no generation, only reframing).

    python prep_vertical.py <short folder>            reads <short folder>\\prep.json, writes the sources + a check sheet

prep.json:
{
  "data":   "D:\\\\Jigyasa\\\\Kailash\\\\_dk\\\\flow",      # where the 16:9 files are
  "anchor": [960, 1780],                                 # = LOGO_CENTER in short_config.py (keep this default)
  "items": [
    {"src": "s05_a.jpg",        "out": "s05a",   "mode": "crop", "x": 0.45},
    {"src": "h01_clip_raw.mp4", "out": "clip_1", "mode": "crop", "x": 0.5, "t0": 0.0, "t1": 8.0},
    {"src": "h02_b.jpg",        "out": "h02b",   "mode": "fit"},
    {"src": "s03_a.jpg",        "out": "clip_2", "mode": "pan", "x0": 0.25, "x1": 0.7, "dur": 2.4}
  ]
}
modes (every output is 1080x1920):
  crop  a 9:16 window of the frame. x / y = window centre (0..1, default 0.5 / 0.5), zoom >= 1 = tighter window.
  fit   the whole frame (watermark corner trimmed) across the width, on a blurred, darkened copy of itself;
        y = centre of the picture on screen (0..1 of 1920, default 0.43, keeps it above the captions);
        scale 1.0-1.8 = picture wider than the screen (sides cut), x = which part stays (0..1, default 0.5).
  pan   a 9:16 window sliding from x0 to x1 (an image becomes a clip of `dur` s; a clip pans over t0..t1).
out: an image (crop/fit) -> <out>.jpg, alias = <out> (letters+digits only, e.g. "s05a");
     a clip or a pan -> must be named clip_N, written as clip_N.mp4, alias "N".
The Flow watermark (bottom-right ✦ / "Veo") is kept out of every window. A small dark disc with a white ✦ is stamped
at `anchor` on every output instead, so shortkit finds one fixed watermark and its logo covers it exactly
(LOGO_CENTER = anchor). Writes <short folder>\\_work\\prep_sheet.jpg: every output with the caption zone and the
logo circle marked; look at it before analyze.
"""
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
WM_X, WM_Y = 0.87, 0.84            # Flow watermark lives right of WM_X and below WM_Y (fractions of the source)
IMG = (".jpg", ".jpeg", ".png", ".webp")
SHARP = "unsharp=5:5:0.55:5:5:0.0"


def run(args):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y"] + args, capture_output=True, text=True)
    if r.returncode:
        sys.exit("ffmpeg failed:\n" + r.stderr[-1500:])


def probe(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height:format=duration", "-of", "json", f], capture_output=True, text=True)
    j = json.loads(r.stdout)
    return j["streams"][0]["width"], j["streams"][0]["height"], float(j["format"].get("duration", 0) or 0)


def make_anchor(path):
    """Dark disc + white 4-point sparkle, 48 px: a fixed, high-contrast 'watermark' for shortkit to lock its logo on."""
    s = 4
    im = Image.new("RGBA", (48 * s, 48 * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((2 * s, 2 * s, 46 * s, 46 * s), fill=(12, 12, 14, 255))
    c, r, k = 24 * s, 16 * s, 3.2 * s
    d.polygon([(c, c - r), (c + k, c - k), (c + r, c), (c + k, c + k), (c, c + r), (c - k, c + k), (c - r, c),
               (c - k, c - k)], fill=(255, 255, 255, 255))
    im.resize((48, 48), Image.LANCZOS).save(path)


def window(w, h, x, y, zoom):
    """9:16 crop window (cw, ch, left, top) centred near (x, y), inside the frame, clear of the watermark corner."""
    ch = h / zoom
    cw = ch * 9 / 16
    if cw > w:                                       # source narrower than 9:16 already
        cw, ch = w / zoom, w / zoom * 16 / 9
    left = min(max(x * w - cw / 2, 0), w - cw)
    top = min(max(y * h - ch / 2, 0), h - ch)
    if left + cw > WM_X * w and top + ch > WM_Y * h:   # would show the watermark: slide left (or up when zoomed)
        if top > 0 and WM_Y * h - ch >= 0 and (top - (WM_Y * h - ch)) < (left + cw - WM_X * w):
            top = WM_Y * h - ch
        else:
            left = max(0, WM_X * w - cw)
    return int(cw) // 2 * 2, int(ch) // 2 * 2, int(left), int(top)


def chain_crop(w, h, it, dur):
    if it["mode"] == "pan":
        a, b = window(w, h, it.get("x0", 0.2), it.get("y", 0.5), it.get("zoom", 1.0)), \
               window(w, h, it.get("x1", 0.8), it.get("y", 0.5), it.get("zoom", 1.0))
        cw, ch, top = a[0], a[1], a[3]
        # eased slide from a.left to b.left over the duration
        e = f"(0.5-0.5*cos(PI*min(t/{dur:.3f},1)))"
        return f"crop={cw}:{ch}:'{a[2]}+({b[2]}-{a[2]})*{e}':{top},scale={W}:{H}:flags=lanczos,{SHARP}"
    cw, ch, left, top = window(w, h, it.get("x", 0.5), it.get("y", 0.5), it.get("zoom", 1.0))
    return f"crop={cw}:{ch}:{left}:{top},scale={W}:{H}:flags=lanczos,{SHARP}"


def chain_fit(w, h, it):
    """[0:v] -> blurred cover background + the frame (watermark corner trimmed, 16:9 kept) across the width."""
    fw, fh = int(w * 0.86) // 2 * 2, int(h * 0.86) // 2 * 2          # trims right 10 % / bottom 12 % (watermark)
    fl, ft = int(w * 0.04), int(h * 0.02)
    sc = min(max(float(it.get("scale", 1.0)), 1.0), 1.8)              # >1: bigger picture, sides cut
    pw, ph = round(W * sc / 2) * 2, round(W * sc * fh / fw / 2) * 2
    px = int(min(max(it.get("x", 0.5) * pw - W / 2, 0), pw - W))
    py = int(min(max(it.get("y", 0.43) * H - ph / 2, 0), H - ph))
    return (f"split[a][b];[a]crop={w // 3 // 2 * 2}:{h}:{w // 3}:0,scale={W}:{H}:flags=bicubic,gblur=sigma=38,"
            f"eq=brightness=-0.12:saturation=0.85[bg];"
            f"[b]crop={fw}:{fh}:{fl}:{ft},scale={pw}:{ph}:flags=lanczos,{SHARP},crop={W}:{ph}:{px}:0[fg];"
            f"[bg][fg]overlay=0:{py}")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    proj = os.path.abspath(sys.argv[1])
    cfg = json.load(open(os.path.join(proj, "prep.json"), encoding="utf-8"))
    data = cfg["data"]
    ax, ay = cfg.get("anchor", [960, 1780])
    wd = os.path.join(proj, "_work")
    os.makedirs(wd, exist_ok=True)
    star = os.path.join(wd, "prep_anchor.png")
    make_anchor(star)
    stamp = f"[v0][1:v]overlay={ax - 24}:{ay - 24}:format=auto,format=yuv420p"
    outs = []
    for it in cfg["items"]:
        src = os.path.join(data, it["src"])
        w, h, d = probe(src)
        is_img = src.lower().endswith(IMG)
        to_clip = it["mode"] == "pan" or not is_img
        name = it["out"]
        if to_clip and not name.startswith("clip_"):
            sys.exit(f"{it['src']}: a clip or pan output must be named clip_N, not {name}")
        if not to_clip and not name.replace("-", "").isalnum():
            sys.exit(f"{it['src']}: image output name must be letters/digits (e.g. s05a), not {name}")
        out = os.path.join(proj, name + (".mp4" if to_clip else ".jpg"))
        if is_img:
            dur = float(it.get("dur", 2.5))
            inp = (["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}"] if to_clip else []) + ["-i", src]
        else:
            t0, t1 = float(it.get("t0", 0)), float(it.get("t1", d))
            dur = t1 - t0
            inp = ["-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", src]
        core = chain_fit(w, h, it) if it["mode"] == "fit" else chain_crop(w, h, it, dur)
        graph = f"[0:v]{core}{',fps=' + str(FPS) if to_clip else ''},setsar=1[v0];{stamp}"
        enc = (["-an", "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p", "-r", str(FPS)]
               if to_clip else ["-frames:v", "1", "-q:v", "2"])
        run(inp + ["-i", star, "-filter_complex", graph] + enc + [out])
        outs.append((name, out, to_clip, it))
        print(f"  {it['src']:<22} {it['mode']:<4} -> {os.path.basename(out)}")

    # check sheet: the middle frame of every output, caption zone + logo circle drawn
    tw, th, cols = 216, 384, 8
    sheet = Image.new("RGB", (cols * tw, math.ceil(len(outs) / cols) * (th + 22)), "black")
    dr = ImageDraw.Draw(sheet)
    try:
        fnt = ImageFont.truetype(r"C:\Windows\Fonts\arialbd.ttf", 14)
    except OSError:
        fnt = ImageFont.load_default()
    k = tw / W
    for i, (name, out, to_clip, it) in enumerate(outs):
        if to_clip:
            fr = os.path.join(wd, "_prep_frame.png")
            run(["-ss", f"{probe(out)[2] / 2:.2f}", "-i", out, "-frames:v", "1", fr])
            im = Image.open(fr).convert("RGB")
        else:
            im = Image.open(out).convert("RGB")
        im = im.resize((tw, th))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 1230 * k, tw - 1, 1450 * k), outline="yellow")                 # caption zone
        d.ellipse(((ax - 95) * k, (ay - 95) * k, (ax + 95) * k, (ay + 95) * k), outline="lime")
        x, y = i % cols * tw, i // cols * (th + 22)
        sheet.paste(im, (x, y + 22))
        dr.text((x + 3, y + 3), f"{name} ({it['mode']})", fill="yellow", font=fnt)
    sheet.save(os.path.join(wd, "prep_sheet.jpg"), quality=88)
    print(f"{len(outs)} sources -> {proj}; check {os.path.join(wd, 'prep_sheet.jpg')}")


if __name__ == "__main__":
    main()
