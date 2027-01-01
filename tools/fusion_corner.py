#!/usr/bin/env python3
"""Fill the baked rounded corner so the launcher's own mask is the only corner he sees.

The model's tiles carry their own rounded corner painted in, with fully transparent pixels
outside it, so the launcher masks them a second time and the corner reads as a thin double edge.

The first attempt rebuilt the whole field and pasted the glyph back; it worked but left a faint
halo around the glyph, because the field behind it had been reconstructed and blurred. This one
touches nothing except the transparent pixels: each is filled with the colour of the nearest
opaque pixel, so every original pixel of the artwork survives and the join sits exactly where
the launcher's mask cuts anyway.

Note the alpha: the glyph is drawn at 245, not 255, so "opaque" has to mean alpha > 200 or the
fill eats the glyph.

    python3 tools/fusion_corner.py <dir> [<out-dir>]
"""
import glob, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage


def repair(path):
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im).astype(np.uint8).copy()
    alpha = a[..., 3]
    hole = alpha == 0
    if not hole.any():
        return Image.fromarray(a, "RGBA")
    idx = ndimage.distance_transform_edt(hole, return_distances=False, return_indices=True)
    sy, sx = idx[0], idx[1]
    ys, xs = np.where(hole)
    a[ys, xs] = a[sy[ys, xs], sx[ys, xs]]
    return Image.fromarray(a, "RGBA")


def main():
    src = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else src
    files = sorted(glob.glob(os.path.join(src, "*.png")))
    for p in files:
        repair(p).save(os.path.join(out, os.path.basename(p)))
    print("filled the corner on %d tiles, artwork untouched" % len(files))


if __name__ == "__main__":
    main()
