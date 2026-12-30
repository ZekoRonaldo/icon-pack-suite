#!/usr/bin/env python3
"""Render all 67 ZR7PACK icons to the corrected recipe (preview only, no build).

Six icons use the hand-drawn corrected art in zr7_v2_preview.art_for(); the rest are drawn
from the pack data: measured field from the icon's own palette, near-flat gloss, glyph at
0.68 of the tile with bevel and shadow, and the measured glass layer over everything.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import generate as G
import zr7_v2_preview as V
import zr7_objects as O

OUT = os.path.join(ROOT, "preview", "cmp", "zr7_all")
os.makedirs(OUT, exist_ok=True)
DATA = json.load(open(os.path.join(ROOT, "tools", "data", "zr7pack.json")))
SIX = set(V.SIX)
TARGET = 0.68


def glyph_of(icon):
    """Longest path in the icon's art is its glyph."""
    best = None
    for L in icon["art"]["layers"]:
        if L.get("type") in ("path", "gpath") and L.get("d"):
            d = L["d"]
            if best is None or len(d) > len(best):
                best = d
    return best


def darker(hexcol, f=0.78):
    h = hexcol.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % (int(r * f), int(g * f), int(b * f))


def art_all(icon):
    field = tuple(icon["palette"][:2])
    layers = [{"type": "bg", "gradient": list(field)}]
    builder = O.BUILDERS.get(icon["name"])
    if builder:
        layers += builder()
        layers += V.glass_layer()
        return {"name": icon["name"], "art": {"layers": layers}}
    d = glyph_of(icon)
    if d:
        col = icon.get("glyphColor") or "#FFFFFF"
        g = ["#FFFFFF", "#C9D6EA"] if col.upper() == "#FFFFFF" else [col, darker(col)]
        s = TARGET * 108 / 24.0
        tx = 54 - 12 * s
        bev = s * 0.985
        tbx = 54 - 12 * bev
        layers += [
            {"type": "blur", "d": d, "fill": "#0A0A12", "opacity": 0.34, "sigma": 2.2,
             "transform": {"translate": [tx, tx + 2.6], "scale": s}},
            # bevel: a slightly inset darker copy, then the lit body over it
            {"type": "gpath", "d": d, "gradient": [darker(g[0], 0.72), darker(g[1], 0.55)],
             "x1": 0, "y1": 0, "x2": 0.2, "y2": 1,
             "transform": {"translate": [tx, tx + 1.1], "scale": s}},
            {"type": "gpath", "d": d, "gradient": g, "x1": 0, "y1": 0, "x2": 0.25, "y2": 1,
             "transform": {"translate": [tbx, tbx], "scale": bev}},
            # specular: a soft light across the top-left of the object
            {"type": "blur", "d": d, "fill": "#FFFFFF", "opacity": 0.30, "sigma": 3.0,
             "transform": {"translate": [tx - 1.6, tx - 2.2], "scale": s}},
        ]
    layers += V.glass_layer()
    return {"name": icon["name"], "art": {"layers": layers}}


def render_all():
    names = []
    for icon in DATA["icons"]:
        name = icon["name"]
        svg = os.path.join(OUT, "%s.svg" % name)
        webp = os.path.join(OUT, "%s.webp" % name)
        art = V.art_for(name, 3.66) if name in SIX else art_all(icon)
        G.compose_art(art, svg)
        G.rasterise(svg, webp)
        names.append(name)
    return names


def sheet(names, size=96, pad=18, cols=10):
    rows = (len(names) + cols - 1) // cols
    W = cols * (size + pad) + pad
    H = rows * (size + pad + 12) + pad
    canvas = Image.new("RGB", (W, H), (10, 10, 14))
    d = ImageDraw.Draw(canvas)
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 9)
    except Exception:
        f = ImageFont.load_default()
    for i, name in enumerate(names):
        r, c = divmod(i, cols)
        x = pad + c * (size + pad)
        y = pad + r * (size + pad + 12)
        im = Image.open(os.path.join(OUT, "%s.webp" % name)).convert("RGB").resize((size, size), Image.LANCZOS)
        canvas.paste(im, (x, y))
        d.text((x, y + size + 2), name[:13], fill=(200, 200, 210), font=f)
    p = os.path.join(ROOT, "preview", "cmp", "zr7_all_96.png")
    canvas.save(p)
    print("wrote", p, canvas.size)


if __name__ == "__main__":
    names = render_all()
    print("rendered", len(names))
    sheet(names)
