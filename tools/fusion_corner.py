#!/usr/bin/env python3
"""Take the baked rounded corner out of a set of finished tiles.

The images his model produced have their own rounded corner painted in, so the launcher masks
them a second time and the corner reads as a thin double edge. The fix is not to shrink or crop
the art: rebuild the field so it fills the square, then put the original glyph back at its own
size.

    field   the glyph area is replaced with the field colour interpolated across its own row,
            then the whole field is scaled by K about its centre, which pushes the painted
            corner outside the launcher's mask
    glyph   the original tile is pasted back through a mask of its light ink, so the glyph keeps
            the size it was drawn at and no ghost of a larger glyph appears behind it

K = 1.25 is the smallest factor that clears the corner on all 69 tiles; below that a transparent
sliver survives at the corners, above it the field zooms for no gain.
"""
import glob, os, subprocess, sys
from PIL import Image, ImageFilter
import numpy as np

K = 1.25


def fix(path, k=K):
    orig = Image.open(path).convert("RGBA")
    a = np.asarray(orig).astype(int)
    rgb, alpha = a[..., :3], a[..., 3]
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    ink = (mx > 210) & ((mx - mn) < 40) & (alpha > 60)
    mask = Image.fromarray((ink * 255).astype("uint8")).filter(
        ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(2))

    field = a.copy()
    h, w = ink.shape
    xs = np.arange(w)
    for y in range(h):
        left, right = rgb[y, :6].mean(axis=0), rgb[y, -6:].mean(axis=0)
        line = (left[None, :] * (w - 1 - xs)[:, None] + right[None, :] * xs[:, None]) / (w - 1)
        field[y][ink[y], :3] = line[ink[y]]
    fi = Image.fromarray(field.astype("uint8"), "RGBA").filter(ImageFilter.GaussianBlur(3))
    fi.save("/tmp/_field.png")
    subprocess.run(["convert", "/tmp/_field.png", "-resize", "%d%%" % round(k * 100),
                    "-gravity", "center", "-crop", "%dx%d+0+0" % (w, h), "+repage",
                    "/tmp/_bg.png"], check=True, capture_output=True)
    bg = Image.open("/tmp/_bg.png").convert("RGBA")
    bg.paste(orig, (0, 0), mask)
    return bg


def main():
    src = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else src
    files = sorted(glob.glob(os.path.join(src, "*.png")))
    for p in files:
        fix(p).save(os.path.join(out, os.path.basename(p)))
    print("fixed %d tiles at k=%.2f" % (len(files), K))


if __name__ == "__main__":
    main()
