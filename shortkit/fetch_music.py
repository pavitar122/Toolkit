"""Download this kit's background music (Kevin MacLeod, incompetech.com, CC-BY 4.0) if it is missing.

The audio is not in git (hundreds of MB); each kit keeps the track list in git instead:
  - <music folder>/library.json : every track's "file" (path inside that folder) and "url"
  - <music folder>/CREDITS.txt  : "<file>: ..." lines followed by "Source: <url>" (dockit brands/music)
Tracks already on disk are skipped, so re-running costs nothing. The installers run this before copying the skills.

    python fetch_music.py [<kit folder>]     (default: the kit this file belongs to)

Every kit keeps its own copy of this file (kits share nothing); a fix here must be ported to the other copies.
"""
import json
import os
import re
import sys
import urllib.request

SKIP_DIRS = {"node_modules", ".git", "__pycache__", "out", "_work", "_dk", "_old_skills", "models"}


def kit_dir():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.dirname(here) if os.path.basename(here) == "scripts" else here


def tracks(folder):
    """(file path, url) for every track listed in this music folder."""
    out = []
    lib = os.path.join(folder, "library.json")
    if os.path.exists(lib):
        d = json.load(open(lib, encoding="utf-8"))
        items = [t for mood in d.get("moods", {}).values() for t in mood] if isinstance(d, dict) else d
        out += [(os.path.join(folder, t["file"]), t["url"]) for t in items if t.get("file") and t.get("url")]
    cred = os.path.join(folder, "CREDITS.txt")
    if os.path.exists(cred):
        name = None
        for line in open(cred, encoding="utf-8-sig"):
            m = re.match(r"\s*([^:]+\.(?:mp3|wav|m4a|ogg|flac))\s*:", line, re.I)
            if m:
                name = m.group(1).strip()
            m = re.match(r"\s*Source:\s*(https?://\S+)", line, re.I)
            if m and name:
                out.append((os.path.join(folder, name), m.group(1)))
                name = None
    return out


def music_folders(kit):
    for root, dirs, files in os.walk(kit):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        if os.path.basename(root) == "music" and ("library.json" in files or "CREDITS.txt" in files):
            yield root


def download(url, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    part = dst + ".part"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (toolkit music fetch)"})
    with urllib.request.urlopen(req, timeout=60) as r, open(part, "wb") as f:
        while True:
            chunk = r.read(1 << 16)
            if not chunk:
                break
            f.write(chunk)
    if os.path.getsize(part) < 10_000:   # an error page, not an mp3
        os.remove(part)
        raise IOError("the download was too small to be a track")
    os.replace(part, dst)


def main():
    kit = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else kit_dir()
    want = [(f, u) for folder in music_folders(kit) for f, u in tracks(folder)]
    missing = [(f, u) for f, u in want if not os.path.exists(f)]
    if not want:
        print(f"music: no track list in {kit}")
        return
    if not missing:
        print(f"music: all {len(want)} tracks present")
        return
    print(f"music: downloading {len(missing)} of {len(want)} tracks from incompetech.com ...")
    failed = 0
    for i, (f, u) in enumerate(missing, 1):
        rel = os.path.relpath(f, kit)
        try:
            download(u, f)
            print(f"  [{i}/{len(missing)}] {rel}")
        except Exception as e:
            failed += 1
            print(f"  [{i}/{len(missing)}] {rel}: FAILED ({e})")
    if failed:
        print(f"music: {failed} track(s) failed; run the installer again later (finished tracks are kept)")
    else:
        print("music: done")


if __name__ == "__main__":
    main()
