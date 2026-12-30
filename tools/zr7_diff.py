#!/usr/bin/env python3
"""Difference view: our tile, their tile, amplified absolute difference, red/cyan overlay."""
import sys
from PIL import Image, ImageDraw, ImageFont
import numpy as np

REF = "/downloads/14815-7b0f71b7-c1e67195.jpg"
CROPS = {"settings": (1023, 312), "camera": (765, 312), "phone": (513, 312),
         "messages": (633, 312), "gallery": (892, 312), "clock": (1276, 312)}
ORDER = ["settings", "camera", "phone", "messages", "gallery", "clock"]
S = 132
PAD = 12


def masked(im, radius=0.192):
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * radius), fill=255)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(im.convert("RGBA"), (0, 0), m)
    return out


def main(out="preview/cmp/zr7_diff.png"):
    ref = Image.open(REF)
    cols = ["ours", "theirs", "difference x3", "ours red / theirs cyan"]
    W = PAD + len(cols) * (S + PAD)
    H = PAD + 30 + len(ORDER) * (S + PAD + 16)
    img = Image.new("RGB", (W, H), (18, 20, 26))
    dr = ImageDraw.Draw(img)
    fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    dr.text((PAD, 8), "ZR7PACK vs Fusion: difference view", font=fb, fill=(240, 242, 248))
    for i, c in enumerate(cols):
        dr.text((PAD + i * (S + PAD), 28), c, font=f, fill=(150, 160, 180))
    for r, n in enumerate(ORDER):
        y = PAD + 30 + r * (S + PAD + 16)
        ours = masked(Image.open("preview/cmp/zr7_v2/%s.webp" % n).resize((S, S)))
        x0, y0 = CROPS[n]
        theirs = masked(ref.crop((x0, y0, x0 + 100, y0 + 100)).resize((S, S)))
        a = np.asarray(ours.convert("RGB")).astype(int)
        b = np.asarray(theirs.convert("RGB")).astype(int)
        mask = np.asarray(ours.split()[-1]) > 128
        d = np.abs(a - b).sum(axis=2)
        d = np.clip(d * 3, 0, 255)
        dimg = np.zeros((S, S, 3), dtype=np.uint8)
        dimg[:, :, 0] = d
        dimg[:, :, 1] = (d * 0.35).astype(np.uint8)
        dimg[~mask] = (18, 20, 26)
        overlay = np.zeros((S, S, 3), dtype=np.uint8)
        overlay[:, :, 0] = np.asarray(ours.convert("L"))
        overlay[:, :, 1] = np.asarray(theirs.convert("L"))
        overlay[:, :, 2] = np.asarray(theirs.convert("L"))
        overlay[~mask] = (18, 20, 26)
        for i, im in enumerate((ours, theirs, Image.fromarray(dimg), Image.fromarray(overlay))):
            img.paste(im, (PAD + i * (S + PAD), y), im if im.mode == "RGBA" else None)
        dr.text((PAD, y + S + 2), n, font=f, fill=(200, 205, 215))
        if mask.sum():
            inside = d[mask]
            print("%-9s mean diff %.1f  p90 %.1f" % (n, inside.mean() / 3, np.percentile(inside, 90) / 3))
    img.save(out)
    print("wrote", out)


if __name__ == "__main__":
    main(*sys.argv[1:])
