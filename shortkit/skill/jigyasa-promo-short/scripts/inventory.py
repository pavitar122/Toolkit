"""Inventory of a Jigyasa long video's footage folder for a promo Short.

    python inventory.py <data folder> <out folder>

<data folder> holds the main video's 16:9 images and clips (e.g. D:\\Jigyasa\\Kailash\\_dk\\flow: h01_a.jpg,
h01_b.jpg, s05_clip_raw.mp4 ...). The main project's documentary.json (or prompts.txt) is looked up in the data
folder and up to 3 parents; it gives every scene id its narration line and image prompt.
Writes <out>\\inventory.md (one row per scene id: chapter, files, narration, prompt, already used in an earlier promo)
and <out>\\inv_sheet_N.jpg (labelled thumbnails, 5 x 6 per sheet; clips show 3 frames).
"""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

IMG = (".jpg", ".jpeg", ".png", ".webp")
VID = (".mp4", ".mov", ".webm")


def find_up(start, names, levels=3):
    d = os.path.abspath(start)
    for _ in range(levels + 1):
        for n in names:
            if os.path.exists(os.path.join(d, n)):
                return os.path.join(d, n)
        d = os.path.dirname(d)
    return None


def scenes_from(data):
    """{id: dict(chapter, text, prompt)} from documentary.json, else prompts.txt, else {}."""
    out = {}
    doc = find_up(data, ["documentary.json"])
    if doc:
        d = json.load(open(doc, encoding="utf-8"))
        for ch in d.get("chapters", []):
            for s in ch.get("scenes", []):
                out[s["id"]] = dict(chapter=ch.get("title", ""), text=s.get("text", ""), prompt=s.get("prompt", ""),
                                    fact=" / ".join(s.get("fact", []) or []))
        hook = d.get("hook") or d.get("intro") or {}
        for s in (hook.get("scenes", []) if isinstance(hook, dict) else []):
            out.setdefault(s["id"], dict(chapter="hook", text=s.get("text", ""), prompt=s.get("prompt", ""), fact=""))
        return out, doc
    pr = find_up(data, ["prompts.txt"])
    if pr:
        for line in open(pr, encoding="utf-8"):
            if "|" in line:
                k, p = line.split("|", 1)
                out[k.strip()] = dict(chapter="", text="", prompt=p.strip(), fact="")
        return out, pr
    return out, None


def probe(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height:format=duration", "-of", "json", f], capture_output=True, text=True)
    j = json.loads(r.stdout)
    s = j["streams"][0]
    return s["width"], s["height"], float(j["format"]["duration"])


def frame(f, t, w=320):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", f, "-frames:v", "1", "-vf", f"scale={w}:-2",
                        "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    from io import BytesIO
    return Image.open(BytesIO(r.stdout)).convert("RGB")


def font(size):
    for p in (r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\arial.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    data, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    os.makedirs(out, exist_ok=True)
    scenes, meta = scenes_from(data)
    root = os.path.dirname(meta) if meta else os.path.dirname(data)
    used = set()
    up = os.path.join(root, "promo_used.txt")
    if os.path.exists(up):
        used = {l.split()[0] for l in open(up, encoding="utf-8") if l.strip() and not l.startswith("#")}

    files = sorted(f for f in os.listdir(data) if f.lower().endswith(IMG + VID) and not f.lower().startswith("sheet"))
    by_id = {}
    for f in files:
        m = re.match(r"([a-z]+\d+)", f.lower())
        by_id.setdefault(m.group(1) if m else os.path.splitext(f)[0], []).append(f)

    rows = ["# Inventory: " + data, f"meta: {meta or 'none (use the sheets)'} | used before: {up if used else 'none'}",
            "", "| id | chapter | files | narration (main video) | prompt / what it shows |", "|---|---|---|---|---|"]
    tiles = []
    for k in sorted(by_id, key=lambda x: (x[0] != "h", x)):
        s = scenes.get(k, {})
        desc = []
        for f in by_id[k]:
            p = os.path.join(data, f)
            if f.lower().endswith(VID):
                w, h, d = probe(p)
                desc.append(f"{f} ({w}x{h}, {d:.1f}s)")
                tiles.append((f + (" USED" if f in used else ""), [frame(p, t) for t in (0.3, d / 2, d - 0.4)]))
            else:
                desc.append(f)
                im = Image.open(p).convert("RGB")
                im.thumbnail((320, 320))
                tiles.append((f + (" USED" if f in used else ""), [im]))
        txt = s.get("text", "").replace("|", "/")
        if s.get("fact"):
            txt += f" [fact: {s['fact']}]"
        rows.append(f"| {k}{' (used)' if any(f in used for f in by_id[k]) else ''} | {s.get('chapter', '')} | "
                    f"{', '.join(desc)} | {txt} | {s.get('prompt', '')[:160]} |")
    open(os.path.join(out, "inventory.md"), "w", encoding="utf-8").write("\n".join(rows) + "\n")

    # sheets: an image = 1 cell, a clip = 3 cells in a row
    cw, ch, cols, rows_per = 320, 200, 6, 6
    f14 = font(16)
    cells = []
    for name, ims in tiles:
        for i, im in enumerate(ims):
            cells.append((name if i == 0 else f"{name} [{'mid' if i == 1 else 'end'}]", im))
    per = cols * rows_per
    n = 0
    for n, a in enumerate(range(0, len(cells), per), 1):
        sheet = Image.new("RGB", (cols * cw, rows_per * ch), "black")
        dr = ImageDraw.Draw(sheet)
        for i, (name, im) in enumerate(cells[a:a + per]):
            x, y = i % cols * cw, i // cols * ch
            sheet.paste(im.resize((cw - 4, ch - 26)), (x + 2, y + 24))
            dr.text((x + 4, y + 3), name, fill="yellow" if "USED" not in name else "red", font=f14)
        sheet.save(os.path.join(out, f"inv_sheet_{n}.jpg"), quality=85)
    print(f"{len(by_id)} ids, {len(files)} files, {sum(f.lower().endswith(VID) for f in files)} clips; "
          f"narration for {sum(k in scenes for k in by_id)} ids")
    print(f"wrote {os.path.join(out, 'inventory.md')} and {n} inv_sheet_*.jpg")


if __name__ == "__main__":
    main()
