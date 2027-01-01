#!/usr/bin/env python3
"""Where the ink actually is inside a glyph, so size stops meaning "size of the box".

The glyphs are 24-unit Material paths, and most of them leave padding inside that box: a
telephone handset fills about 0.78 of it, a small icon much less. Scaling the box to a fixed
number therefore scaled the ink to whatever the original happened to be, which is why the pack
read small. This measures each glyph's ink bounds once and caches them, so the generator can put
the ink itself on the measured fraction of the tile.
"""
import json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "tools", "data", "glyph-ink.json")


def measure(d, units=24.0, px=240):
    """Ink bounds of one path in glyph units, from a real rasterisation of it."""
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
           'viewBox="0 0 %g %g"><path d="%s" fill="#000"/></svg>' % (px, px, units, units, d))
    with tempfile.TemporaryDirectory() as tmp:
        sp = os.path.join(tmp, "g.svg"); pp = os.path.join(tmp, "g.png")
        open(sp, "w").write(svg)
        r = subprocess.run(["convert", "-background", "none", sp, pp],
                           capture_output=True, text=True)
        if r.returncode != 0 or not os.path.exists(pp):
            return None
        from PIL import Image
        im = Image.open(pp).convert("RGBA")
        alpha = im.split()[-1]
        box = alpha.getbbox()
        if not box:
            return None
        k = units / px
        return [round(box[0] * k, 3), round(box[1] * k, 3), round(box[2] * k, 3), round(box[3] * k, 3)]


def load_cache():
    if os.path.exists(CACHE):
        return json.load(open(CACHE))
    return {}


def save_cache(c):
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump(c, open(CACHE, "w"), indent=1, sort_keys=True)


def glyph_ink(svg_path, cache):
    key = os.path.basename(svg_path)
    if key in cache:
        return cache[key]
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    from generate import glyph_path_data
    d = glyph_path_data(svg_path)
    box = measure(d)
    if box:
        cache[key] = box
    return box


def icon_ink_fraction(png_path):
    """Ink fraction of a finished tile: the opaque content box against the whole square."""
    from PIL import Image
    im = Image.open(png_path).convert("RGBA")
    alpha = im.split()[-1]
    box = alpha.getbbox()
    if not box:
        return 0.0
    w, h = im.size
    return max((box[2] - box[0]) / w, (box[3] - box[1]) / h)


if __name__ == "__main__":
    cache = load_cache()
    glyphs = sorted(f for f in os.listdir(os.path.join(ROOT, "tools", "glyphs")) if f.endswith(".svg"))
    for g in glyphs:
        box = glyph_ink(os.path.join(ROOT, "tools", "glyphs", g), cache)
        if box:
            print("%-28s %.2f x %.2f of the 24 box" % (g, (box[2] - box[0]) / 24, (box[3] - box[1]) / 24))
    save_cache(cache)
    print("cached %d glyphs" % len(cache))
