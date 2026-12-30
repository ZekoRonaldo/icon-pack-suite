#!/usr/bin/env python3
"""Build the ZR7PACK proof sheets: 150px two-column and 96px pairs on dark."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = "/downloads/14815-7b0f71b7-c1e67195.jpg"
CROP = {"settings": (1023, 312), "camera": (765, 312), "phone": (513, 312),
        "messages": (633, 312), "gallery": (892, 312), "clock": (1276, 312)}
SIX = ["settings", "camera", "phone", "messages", "gallery", "clock"]
OURS = os.path.join(ROOT, "preview", "cmp", "zr7_v2")
OUT = os.path.join(ROOT, "preview", "cmp")


def tile(name, size):
    im = Image.open(os.path.join(OURS, "%s.webp" % name)).convert("RGB")
    return im.resize((size, size), Image.LANCZOS)


def ref(name, size):
    im = Image.open(REF).convert("RGB")
    x, y = CROP[name]
    return im.crop((x, y, x + 100, y + 100)).resize((size, size), Image.LANCZOS)


def sheet(size, pad, bg, out):
    cols = 2 * size + 3 * pad
    rows = 6 * size + 7 * pad
    canvas = Image.new("RGB", (cols, rows), bg)
    d = ImageDraw.Draw(canvas)
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", max(9, pad // 2))
    except Exception:
        f = ImageFont.load_default()
    for i, name in enumerate(SIX):
        y = pad + i * (size + pad)
        canvas.paste(tile(name, size), (pad, y))
        canvas.paste(ref(name, size), (pad * 2 + size, y))
        d.text((pad, y - pad + 2), "%s  ours | theirs" % name, fill=(210, 210, 220), font=f)
    canvas.save(out)
    print("wrote", out)


sheet(150, 26, (14, 14, 18), os.path.join(OUT, "zr7_six_v2.png"))
sheet(96, 22, (10, 10, 14), os.path.join(OUT, "zr7_six_96.png"))
