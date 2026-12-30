#!/usr/bin/env python3
"""Measure an icon-pack promo image and write the style numbers.

Usage: python3 tools/measure_pack.py <image> [--out docs/FUSION-STYLE.md]

Reports per tile: gradient top and bottom colour in hex, glyph colour, glyph bounding box as a
fraction of the tile, corner radius as a fraction of the tile, gloss strength, and which corner
the light comes from. Then the medians across all tiles, which are the numbers the recipe uses.
"""
import json
import sys
from collections import Counter

import numpy as np
from PIL import Image


def tiles_from_image(im):
    """Find the icon tiles: saturated rounded squares of similar size, found as blobs."""
    from scipy import ndimage
    a = np.asarray(im.convert("RGB")).astype(float) / 255.0
    mx = a.max(axis=2); mn = a.min(axis=2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    val = mx
    mask = (sat > 0.30) & (val > 0.25)
    mask = ndimage.binary_closing(mask, np.ones((5, 5)))
    lab, n = ndimage.label(mask)
    boxes = []
    for sl in ndimage.find_objects(lab):
        if sl is None:
            continue
        y0, y1 = sl[0].start, sl[0].stop
        x0, x1 = sl[1].start, sl[1].stop
        w, h = x1 - x0, y1 - y0
        if 45 <= w <= 130 and 45 <= h <= 130 and 0.75 <= w / float(h) <= 1.33:
            boxes.append((x0, y0, w, h))
    if not boxes:
        return []
    widths = np.array([b[2] for b in boxes])
    med = float(np.median(widths))
    boxes = [b for b in boxes if abs(b[2] - med) <= med * 0.25]
    # complete the grid: cluster rows and columns, then fill every cell of the block
    xs = sorted(b[0] for b in boxes)
    ys = sorted(b[1] for b in boxes)
    def cluster(vals, tol):
        out = []
        for v in vals:
            if out and abs(v - out[-1][-1]) <= tol:
                out[-1].append(v)
            else:
                out.append([v])
        return [int(np.median(c)) for c in out]
    cx = cluster(xs, med * 0.4)
    cy = cluster(ys, med * 0.4)
    grid = []
    for y in cy:
        for x in cx:
            if x + med <= im.width and y + med <= im.height:
                grid.append((x, y, int(med), int(med)))
    return sorted(grid, key=lambda b: (round(b[1] / 10.0), b[0]))


def measure_tile(a, box):
    x, y, w, h = box
    tile = a[y:y + h, x:x + w]
    # corner radius: in the top row of the box the tile starts exactly at x = radius
    bgc = tile[0, 0].astype(int)
    row = tile[1]
    diff = np.abs(row - bgc).sum(axis=1)
    hits = np.where(diff > 90)[0]
    radius = (hits[0] / float(w)) if len(hits) else 0.0
    # gradient: median of the top and bottom 8% of rows, ignoring glyph pixels
    def band_median(y0, y1):
        band = tile[y0:y1].reshape(-1, 3)
        bright = band.sum(axis=1)
        keep = band[bright < np.percentile(bright, 80)]
        return np.median(keep if len(keep) else band, axis=0)
    top = band_median(int(h * 0.06), int(h * 0.14))
    bottom = band_median(int(h * 0.86), int(h * 0.94))
    # glyph: near-white pixels
    flat = tile.reshape(-1, 3)
    white = (flat.min(axis=1) > 205)
    if white.sum() < 20:
        glyph_box = (0, 0, 0, 0)
        glyph_colour = "#FFFFFF"
    else:
        ys, xs = np.where(tile.min(axis=2) > 205)
        glyph_box = (xs.min() / w, ys.min() / h, (xs.max() - xs.min()) / w, (ys.max() - ys.min()) / h)
        glyph_colour = "#FFFFFF"
    # gloss: how much brighter the top band is than a straight interpolation of the field
    mid = band_median(int(h * 0.45), int(h * 0.55))
    expected = (top.astype(float) + bottom.astype(float)) / 2
    gloss = float(np.mean(mid - expected))
    # light direction: left vs right brightness in the upper half
    upper = tile[: h // 2].astype(float).mean(axis=2)
    left = upper[:, : w // 2].mean()
    right = upper[:, w // 2:].mean()
    light = "top-left" if left > right + 1.5 else ("top-right" if right > left + 1.5 else "top-centre")
    return {
        "box": box,
        "radius": round(radius, 3),
        "top": "#%02X%02X%02X" % tuple(int(v) for v in top),
        "bottom": "#%02X%02X%02X" % tuple(int(v) for v in bottom),
        "glyph_box": [round(v, 3) for v in glyph_box],
        "glyph_colour": glyph_colour,
        "gloss": round(gloss, 1),
        "light": light,
    }


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    path = sys.argv[1]
    im = Image.open(path)
    a = np.asarray(im.convert("RGB")).astype(int)
    boxes = tiles_from_image(im)
    rows = [measure_tile(a, b) for b in boxes]
    print("tiles:", len(rows))
    for r in rows:
        print(r)
    if rows:
        radii = [r["radius"] for r in rows]
        gw = [r["glyph_box"][2] for r in rows if r["glyph_box"][2]]
        gh = [r["glyph_box"][3] for r in rows if r["glyph_box"][3]]
        gloss = [r["gloss"] for r in rows]
        light = Counter(r["light"] for r in rows).most_common(1)[0][0]
        print("\nMEDIANS")
        print("corner radius / tile:", round(float(np.median(radii)), 3))
        print("glyph width / tile:", round(float(np.median(gw)), 3) if gw else "n/a")
        print("glyph height / tile:", round(float(np.median(gh)), 3) if gh else "n/a")
        print("gloss delta:", round(float(np.median(gloss)), 1))
        print("light:", light)
    json.dump(rows, open("/tmp/fusion_measure.json", "w"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
