#!/usr/bin/env python3
"""Build a pack from a folder of images, the way a designer or a model hands them over.

    python3 tools/pack_from_images.py --images ~/icons --dry-run
    python3 tools/pack_from_images.py --images ~/icons --out app/src/zr7raster/res

It maps each file to an app by name, never by guess: exact icon name first, then the app label,
then the component's package, then a close fuzzy match, and anything it cannot place is
reported and left alone rather than dropped into the wrong tile. The clock and the calendar are
never taken from images: the launcher animates the clock by layer index and indexes 31 calendar
day drawables, so both stay exactly as the vector pack builds them.
"""
import argparse, difflib, json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "tools", "data", "zr7pack.json")
COMPONENTS = os.path.join(ROOT, "tools", "data", "device-components.txt")
SIZES = (432,)
KEEP_VECTOR = {"clock", "calendar"}


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def load():
    data = json.load(open(DATA))
    icons = data["icons"]
    by_key = {}
    for ic in icons:
        for key in {norm(ic["name"]), norm(ic.get("label", "")),
                    norm(ic["name"].replace("_", " "))}:
            if key:
                by_key.setdefault(key, ic["name"])
    # component packages from the device list, so "com.android.camera" finds the camera tile
    if os.path.exists(COMPONENTS):
        for line in open(COMPONENTS):
            line = line.strip()
            if not line or "/" not in line:
                continue
            pkg = line.split("/")[0]
            tail = pkg.split(".")[-1]
            for ic in icons:
                if any(c.startswith(pkg + "/") for c in ic.get("components", [])):
                    by_key.setdefault(norm(tail), ic["name"])
                    by_key.setdefault(norm(pkg), ic["name"])
    return icons, by_key


VENDOR = ("google", "microsoft", "samsung", "xiaomi", "huawei", "android", "mi")


def match(stem, by_key, names):
    key = norm(stem)
    for v in VENDOR:
        if key.startswith(v) and len(key) > len(v) + 2:
            trimmed = key[len(v):]
            if trimmed in by_key:
                return by_key[trimmed], "exact, vendor prefix dropped"
            key = trimmed
            break
    if key in by_key:
        return by_key[key], "exact"
    close = difflib.get_close_matches(key, list(by_key), n=1, cutoff=0.82)
    if close:
        return by_key[close[0]], "fuzzy %.2f" % difflib.SequenceMatcher(None, key, close[0]).ratio()
    close = difflib.get_close_matches(key, names, n=1, cutoff=0.9)
    if close:
        return close[0], "name fuzzy"
    return None, "no match"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", required=True)
    ap.add_argument("--out", default=os.path.join(ROOT, "app", "src", "zr7raster", "res"))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    icons, by_key = load()
    names = [ic["name"] for ic in icons]
    files = sorted(f for f in os.listdir(args.images)
                   if f.lower().endswith((".png", ".webp", ".jpg", ".jpeg")))
    if not files:
        print("no images in %s" % args.images)
        return 2

    placed, unknown, seen = {}, [], set()
    for f in files:
        stem = os.path.splitext(f)[0]
        name, how = match(stem, by_key, names)
        if not name:
            unknown.append((f, how))
            continue
        if name in seen:
            unknown.append((f, "duplicate of %s" % name))
            continue
        seen.add(name)
        placed[name] = (f, how)

    missing = [n for n in names if n not in placed]
    print("%d images, %d mapped, %d unplaced" % (len(files), len(placed), len(unknown)))
    for n in sorted(placed):
        f, how = placed[n]
        print("  %-16s <- %-28s %s%s" % (n, f, how, "  (stays vector)" if n in KEEP_VECTOR else ""))
    for f, why in unknown:
        print("  UNPLACED  %-28s %s" % (f, why))
    if missing:
        print("icons with no image (%d): %s" % (len(missing), ", ".join(missing[:12]) + (" ..." if len(missing) > 12 else "")))
    if args.dry_run:
        print("dry run: nothing written")
        return 0

    draw = os.path.join(args.out, "drawable-xxxhdpi")
    os.makedirs(draw, exist_ok=True)
    for name, (f, _how) in placed.items():
        if name in KEEP_VECTOR:
            continue
        src = os.path.join(args.images, f)
        out = os.path.join(draw, "%s_illustration.webp" % name)
        r = subprocess.run(["convert", src, "-resize", "%dx%d" % (SIZES[0], SIZES[0]),
                            "-define", "webp:lossless=true", out], capture_output=True, text=True)
        if r.returncode != 0:
            print("FAILED %s: %s" % (f, r.stderr.strip()[-120:]))
    print("wrote %d images to %s" % (len(placed), draw))
    print("clock and calendar stay vector: the launcher animates the clock by layer index and")
    print("indexes 31 calendar day drawables, so neither can come from a single image")
    return 0


if __name__ == "__main__":
    sys.exit(main())
