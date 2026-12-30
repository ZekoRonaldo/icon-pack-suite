"""Recipes for the iOS-manner pack. Adding an app is one row here, then regenerate."""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "tools", "data", "ios-liquid.json")
GLYPHS = os.path.join(ROOT, "tools", "glyphs")


def rr(x, y, w, h, r):
    return ("M%.2f,%.2f h%.2f a%.2f,%.2f 0 0 1 %.2f,%.2f v%.2f a%.2f,%.2f 0 0 1 -%.2f,%.2f h-%.2f "
            "a%.2f,%.2f 0 0 1 -%.2f,-%.2f v-%.2f a%.2f,%.2f 0 0 1 %.2f,-%.2f z") % (
        x + r, y, w - 2 * r, r, r, r, r, h - 2 * r, r, r, r, r, w - 2 * r, r, r, r, r, h - 2 * r, r, r, r, r)


def circle(cx, cy, r):
    return "M%.2f,%.2f a%.2f,%.2f 0 1,0 %.2f,0 a%.2f,%.2f 0 1,0 -%.2f,0" % (cx - r, cy, r, r, 2 * r, r, r, 2 * r)


def ell(cx, cy, rx, ry):
    return "M%.2f,%.2f a%.2f,%.2f 0 1,0 %.2f,0 a%.2f,%.2f 0 1,0 -%.2f,0" % (cx - rx, cy, rx, ry, 2 * rx, rx, ry, 2 * rx)


def glyph(name):
    raw = open(os.path.join(GLYPHS, name)).read()
    parts = [p for p in re.findall(r'<path[^>]*\sd="([^"]+)"', raw)
             if not p.replace(",", " ").replace(" ", "").lower().startswith("m00h24v24h0")]
    return " ".join(parts)


def lighten(hex_colour, amount):
    h = hex_colour.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    r = int(r + (255 - r) * amount); g = int(g + (255 - g) * amount); b = int(b + (255 - b) * amount)
    return "#%02X%02X%02X" % (r, g, b)


def plate(top="#FCFDFF", bottom="#C7CBD4"):
    """Full-bleed glass plate: the launcher owns the shape, so nothing is inset."""
    return [
        {"type": "bg", "gradient": [top, bottom]},
        {"type": "spec", "cx": 40, "cy": 24, "rx": 44, "ry": 16, "opacity": 0.5, "sigma": 8},
    ]


def glass(colour, _bottom=None):
    """Coloured glass plate, same treatment everywhere: colour in, light out."""
    return [
        {"type": "bg", "gradient": [lighten(colour, 0.30), colour]},
        {"type": "spec", "cx": 40, "cy": 24, "rx": 44, "ry": 16, "opacity": 0.38, "sigma": 8},
    ]


def object_from_glyph(name, colour="#FFFFFF", scale=2.4, shadow=0.22, spec=None):
    d = glyph(name)
    off = (108 - 24 * scale) / 2.0
    t = {"translate": [round(off, 2), round(off, 2)], "scale": scale}
    layers = [
        {"type": "shadow", "d": d, "opacity": shadow, "dy": 3, "sigma": 3, "transform": t},
        {"type": "path", "d": d, "fill": colour, "transform": t},
    ]
    if spec:
        layers.append({"type": "spec", "cx": spec[0], "cy": spec[1], "rx": spec[2], "ry": spec[3],
                       "opacity": 0.42, "sigma": 4})
    return layers
