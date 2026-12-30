#!/usr/bin/env python3
"""Preview-only renderer for the corrected ZR7PACK six (proof sheet, not a pack build).

Reads the six glyphs from tools/data/zr7pack.json, rebuilds their art with the corrected
numbers (measured field colours, gloss halved, glyph 0.62-0.72, bevel + drop shadow, and
camera / gallery / clock drawn as objects), renders 432px tiles into preview/cmp/zr7_v2/
and prints the measured numbers for each tile using tools/measure_pack.py.
"""
import json, os, sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import generate as G
from measure_pack import measure_tile

OUT = os.path.join(ROOT, "preview", "cmp", "zr7_v2")
os.makedirs(OUT, exist_ok=True)

DATA = json.load(open(os.path.join(ROOT, "tools", "data", "zr7pack.json")))
ICONS = {i["name"]: i for i in DATA["icons"]}
SIX = ["settings", "camera", "phone", "messages", "gallery", "clock"]

# measured top / bottom field colours, straight from the reference tiles
FIELD = {
    "settings": ("#7C8BBF", "#30377A"),
    "camera":   ("#EDECF8", "#9790DC"),
    "phone":    ("#1ADD40", "#017A2C"),
    "messages": ("#0CA8FF", "#0029FA"),
    "gallery":  ("#6440F2", "#4E51F0"),
    "clock":    ("#E1E0F0", "#615BA1"),
}
GLYPH_TARGET = {"phone": 0.606}


def rrect(x0, y0, x1, y1, r):
    return ("M%s,%s L%s,%s A%s,%s 0 0,1 %s,%s L%s,%s A%s,%s 0 0,1 %s,%s "
            "L%s,%s A%s,%s 0 0,1 %s,%s L%s,%s A%s,%s 0 0,1 %s,%s Z") % (
        x0 + r, y0, x1 - r, y0, r, r, x1, y0 + r, x1, y1 - r, r, r, x1 - r, y1,
        x0 + r, y1, r, r, x0, y1 - r, x0, y0 + r, r, r, x0 + r, y0)


def circle(cx, cy, r):
    return "M%s,%s A%s,%s 0 1,0 %s,%s A%s,%s 0 1,0 %s,%s Z" % (
        cx - r, cy, r, r, cx + r, cy, r, r, cx - r, cy)


def gear_path(cx, cy, R, rroot, teeth=8, ht=0.10, k=0.055):
    """Closed gear outline, teeth as trapezoids, points in tile units."""
    import math
    step = 2 * math.pi / teeth
    pts = []
    for i in range(teeth):
        a = i * step - math.pi / 2
        for ang, rad in ((a - ht, R), (a + ht, R), (a + ht + k, rroot), (a + step - ht - k, rroot)):
            pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    return "M" + " L".join("%.2f,%.2f" % p for p in pts) + " Z"


def rgrad_layer(d, Cx, Cy, R, cx, cy, r, stops):
    """Radial gradient with centre and radius in tile units (SVG defaults to bbox units)."""
    x0, y0, w, h = Cx - R, Cy - R, 2 * R, 2 * R
    return {"type": "rgrad", "d": d, "gradient": stops,
            "cx": round((cx - x0) / w, 4), "cy": round((cy - y0) / h, 4), "r": round(r / w, 4)}


def bar(cx, cy, w, h, ang):
    """A rounded bar centred at cx,cy, rotated ang degrees about (54,54)."""
    return {"d": rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, w / 2),
            "transform": {"rotate": ang}}


def glyph_layers(d, scale, field):
    """Bevel + soft drop shadow + gradient-filled glyph, all at one scale."""
    tx = 54 - 12 * scale
    base_t = {"translate": [tx, tx], "scale": scale}
    shadow_t = {"translate": [tx, tx + 2.4], "scale": scale}
    return [
        {"type": "blur", "d": d, "fill": "#0A0A12", "opacity": 0.34, "sigma": 2.0,
         "transform": shadow_t},
        {"type": "gpath", "d": d, "gradient": ["#FFFFFF", "#C9D6EA"], "x1": 0, "y1": 0,
         "x2": 0.25, "y2": 1, "opacity": 1, "transform": base_t},
    ]


SHEEN = {"settings": (40, 22, 0.24), "messages": (38, 24, 0.26), "phone": (30, 18, 0.12),
         "camera": (24, 16, 0.14), "gallery": (26, 18, 0.12), "clock": (24, 16, 0.12)}


GLASS = {"sheen": 0.34, "sheen_h": 30, "rim_tl": 0.24, "rim_br": 0.06, "inner": 0.14,
         "radius": 24}


def glass_layer():
    """The transparent plate the reference lays over field and object alike."""
    return [dict(GLASS, type="glass")]


def base(field, name=None):
    return [{"type": "bg", "gradient": list(field)}]


def art_for(name, scale=None):
    field = FIELD[name]
    layers = base(field, name)
    _glass = glass_layer()
    if name == "settings":
        gear = gear_path(54, 54, 47, 38, ht=0.150, k=0.075)
        hole = circle(54, 54, 15)
        hub = circle(54, 54, 19.5)
        ring = circle(54, 54, 22.0)
        tx = 0
        layers += [
            {"type": "blur", "d": gear, "fill": "#0A0A12", "opacity": 0.34, "sigma": 2.0,
             "transform": {"translate": [0, 2.6]}},
            {"type": "gpath", "d": gear, "gradient": ["#FFFFFF", "#C9D6EA"], "x1": 0, "y1": 0, "x2": 0.25, "y2": 1},
            {"type": "path", "d": ring, "fill": "#2C3068", "opacity": 1},
            {"type": "gpath", "d": hub, "gradient": ["#FFFFFF", "#D3DEEE"], "x1": 0, "y1": 0, "x2": 0.2, "y2": 1},
            {"type": "path", "d": hole, "fill": "#9AA0D2", "opacity": 1},
            {"type": "path", "d": circle(54, 54, 6.0), "fill": "#2A2E5E", "opacity": 1},
        ]
    elif name == "messages":
        bub = circle(54, 48, 35.5)
        layers += [
            {"type": "blur", "d": bub, "fill": "#001B66", "opacity": 0.34, "sigma": 2.2,
             "transform": {"translate": [0, 2.6]}},
            {"type": "gpath", "d": bub, "gradient": ["#FFFFFF", "#C9DCF4"], "x1": 0, "y1": 0, "x2": 0.1, "y2": 1},
            {"type": "path", "d": "M34,74 L40,94 L56,78 Z", "fill": "#EEF4FB", "opacity": 1},
            {"type": "path", "d": circle(40, 47, 5.0), "fill": "#0A63F0", "opacity": 1},
            {"type": "path", "d": circle(54, 47, 5.0), "fill": "#0A63F0", "opacity": 1},
            {"type": "path", "d": circle(68, 47, 5.0), "fill": "#0A63F0", "opacity": 1},
        ]
    elif name in GLYPH_TARGET:
        d = [L for L in ICONS[name]["art"]["layers"] if L["type"] == "path"][0]["d"]
        layers += glyph_layers(d, scale, field)
    elif name == "camera":
        plate = rrect(6, 6, 102, 102, 18)
        layers += [
            {"type": "shadow", "d": plate, "fill": "#2B2450", "opacity": 0.30, "sigma": 2.6, "dy": 2.4},
            {"type": "gpath", "d": plate, "gradient": ["#F4F3F9", "#9591AA"], "x1": 0, "y1": 0, "x2": 0, "y2": 1},
            rgrad_layer(circle(54, 55, 49), 54, 55, 49, 40, 36, 74, ["#FBFAFE", "#8A87A6"]),
            rgrad_layer(circle(54, 55, 45), 54, 55, 45, 54, 55, 49, ["#46465F", "#09090F"]),
            rgrad_layer(circle(54, 55, 23), 54, 55, 23, 46, 46, 30, ["#8F7CFF", "#06050C"]),
            {"type": "path", "d": circle(54, 55, 22.8), "fill": "#EFEBFF", "opacity": 0.92},
            {"type": "path", "d": circle(54, 55, 21.4), "fill": "#0A0813", "opacity": 1},
            {"type": "blur", "d": circle(48, 49, 5), "fill": "#FFFFFF", "opacity": 0.92, "sigma": 1.4},
            {"type": "blur", "d": circle(60, 62, 4.0), "fill": "#D2B0FF", "opacity": 0.85, "sigma": 1.6},
            {"type": "blur", "d": circle(37, 39, 6.5), "fill": "#FFFFFF", "opacity": 0.55, "sigma": 2.2},
            {"type": "blur", "d": circle(72, 76, 11), "fill": "#8B63FF", "opacity": 0.85, "sigma": 3.6},
        ]
    elif name == "gallery":
        back = "M42,94 L78,46 L116,94 Z"
        front = "M-4,94 L48,44 L96,94 Z"
        band = "M0,94 L0,91 Q54,88.5 108,91 L108,94 Z"
        layers += [
            {"type": "blur", "d": circle(78, 33, 5.5), "fill": "#FFFFFF", "opacity": 0.97, "sigma": 0.6},
            {"type": "shadow", "d": back, "fill": "#2A1A6B", "opacity": 0.30, "sigma": 3.0, "dy": 2.5},
            {"type": "gpath", "d": back, "gradient": ["#9A88F8", "#6A55E0"], "x1": 0, "y1": 0, "x2": 0, "y2": 1},
            {"type": "shadow", "d": front, "fill": "#2A1A6B", "opacity": 0.22, "sigma": 2.6, "dy": 2.0},
            {"type": "gpath", "d": front, "gradient": ["#FFFFFF", "#D6CDF6"], "x1": 0, "y1": 0, "x2": 0, "y2": 1},
            {"type": "gpath", "d": band, "gradient": ["#8C93FA", "#4A5FE6"], "x1": 0, "y1": 0, "x2": 0, "y2": 1, "opacity": 0.95},
            {"type": "blur", "d": "M0,91.6 L108,91.6 L108,93.4 L0,93.4 Z", "fill": "#B9BFFF", "opacity": 0.55, "sigma": 0.8},
        ]
    elif name == "clock":
        body = circle(54, 54, 51)
        dial = circle(54, 54, 37)
        layers += [
            {"type": "shadow", "d": body, "fill": "#1B1638", "opacity": 0.30, "sigma": 2.8, "dy": 2.8},
            {"type": "gpath", "d": body, "gradient": ["#FFFFFF", "#E6E4F2"], "x1": 0, "y1": 0, "x2": 0, "y2": 1},
            rgrad_layer(dial, 54, 54, 37, 44, 38, 54, ["#343B4E", "#0E1119"]),
            {"type": "blur", "d": circle(90, 52, 10), "fill": "#FFFFFF", "opacity": 0.30, "sigma": 5.0},
        ]
        for cx, cy, w, h in ((54, 26, 3.0, 8), (54, 82, 3.0, 8), (26, 54, 8, 3.0), (82, 54, 8, 3.0)):
            layers.append({"type": "path", "d": rrect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, min(w, h) / 2),
                           "fill": "#FFFFFF", "opacity": 0.85})
        for ang, cx, cy, w in ((-40, 54, 44, 3.2), (40, 54, 38, 2.4)):
            b = bar(cx, cy, w, 30, ang)
            layers.append({"type": "path", "d": b["d"], "fill": "#FFFFFF", "opacity": 0.97,
                           "transform": b["transform"]})
        b = bar(54, 38, 1.3, 40, 125)
        layers.append({"type": "path", "d": b["d"], "fill": "#E8453C", "opacity": 0.95,
                       "transform": b["transform"]})
        layers.append({"type": "path", "d": circle(54, 54, 2.4), "fill": "#FFFFFF", "opacity": 1})
        layers.append({"type": "path", "d": circle(54, 54, 1.5), "fill": "#E8453C", "opacity": 1})
    return {"name": name, "art": {"layers": layers + _glass}}


# fitted from the difference view: scale and shift of the drawn content against the reference tile
FIT = {}


def apply_fit(icon):
    k, dx, dy = FIT.get(icon["name"], (1.0, 0.0, 0.0))
    if k == 1.0 and dx == 0 and dy == 0:
        return icon
    tx, ty = 54 * (1 - k) + dx, 54 * (1 - k) + dy
    for L in icon["art"]["layers"]:
        if L["type"] in ("bg", "spec", "glass"):
            continue
        t = L.get("transform") or {}
        t2x, t2y = (t.get("translate") or [0, 0])
        k2 = t.get("scale", 1)
        L["transform"] = {"translate": [tx + k * t2x, ty + k * t2y], "scale": k * k2}
        if "rotate" in t:
            L["transform"]["rotate"] = t["rotate"]
    return icon


def render(name, scale=None):
    svg = os.path.join(OUT, "%s.svg" % name)
    webp = os.path.join(OUT, "%s.webp" % name)
    G.compose_art(apply_fit(art_for(name, scale)), svg)
    G.rasterise(svg, webp)
    return webp


def ink_width(webp):
    a = np.asarray(Image.open(webp).convert("RGB")).astype(float)
    white = a.min(axis=2) > 205
    if white.sum() < 20:
        return 0.0
    xs = np.nonzero(white)[1]
    return (xs.max() - xs.min()) / float(a.shape[1])


def _main():
    results = {}
    for name in SIX:
        if name in GLYPH_TARGET:
            target = GLYPH_TARGET[name]
            s = 3.6
            for _ in range(3):
                w = ink_width(render(name, s))
                if w == 0:
                    break
                s *= target / w
            w = ink_width(render(name, s))
            results[name] = (round(s, 2), round(w, 3))
        else:
            render(name)
            results[name] = (None, round(ink_width(os.path.join(OUT, "%s.webp" % name)), 3))
    
    def object_extent(webp, field):
        a = np.asarray(Image.open(webp).convert("RGB")).astype(float)
        ft = np.array([int(field[0][i:i+2], 16) for i in (1, 3, 5)], float)
        fb = np.array([int(field[1][i:i+2], 16) for i in (1, 3, 5)], float)
        h, w, _ = a.shape
        ramp = (np.arange(h) / (h - 1.0))[:, None, None]
        fieldimg = ft[None, None, :] * (1 - ramp) + fb[None, None, :] * ramp
        d = np.abs(a - fieldimg).sum(axis=2)
        m = d > 70
        if m.sum() < 50:
            return 0.0, 0.0
        ys, xs = np.nonzero(m)
        return (xs.max() - xs.min()) / float(w), (ys.max() - ys.min()) / float(h)
    
    print("rendered ->", OUT)
    for n, (s, w) in results.items():
        m = measure_tile(np.asarray(Image.open(os.path.join(OUT, "%s.webp" % n)).convert("RGB")), (0, 0, 432, 432))
        ow, oh = object_extent(os.path.join(OUT, "%s.webp" % n), FIELD[n])
        print("%-9s scale %-5s ink %.3f | glyphW %.3f glyphH %.3f objW %.3f objH %.3f gloss %+.1f top %s bot %s" % (
            n, s, w, m["glyph_box"][2], m["glyph_box"][3], ow, oh, m["gloss"], m["top"], m["bottom"]))


if __name__ == "__main__":
    _main()
