#!/usr/bin/env python3
"""The five proof icons, rebuilt to the measured reference: saturated field, object with its
own colour and internal shading, a hard specular, and a real cast shadow. Vector only."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from zr7_v2_preview import circle, rrect, gear_path

# measured from the Fusion tiles: field saturation and value (HSV, 0-100)
FIELD = {
    "camera":   ("#26273A", "#05050A"),   # full-bleed lens: tile is the barrel
    "settings": ("#3A4AB4", "#0E1348"),   # S43 V63
    "gallery":  ("#7A3BFF", "#4B4EF5"),   # S64 V98
    "phone":    ("#00C81E", "#006614"),   # S98 V64
    "messages": ("#009CF5", "#001FEE"),   # S99 V98
}


def cast(d, dy=3.2, op=0.22):
    return {"type": "path", "d": d, "fill": "#0A0A18", "opacity": op,
            "transform": {"translate": [0, dy]}}


def cast_soft(d, dy=4.6, op=0.12):
    return {"type": "path", "d": d, "fill": "#0A0A18", "opacity": op,
            "transform": {"translate": [0, dy]}}


def body(d, top, bot):
    return {"type": "gpath", "d": d, "gradient": [top, bot], "x1": 0, "y1": 0, "x2": 0.15, "y2": 1}


def flat(d, col, op=1.0):
    return {"type": "path", "d": d, "fill": col, "opacity": op}


def rgrad(d, c, e, cx, cy, r):
    return {"type": "rgrad", "d": d, "gradient": [c, e],
            "cx": cx / 108.0, "cy": cy / 108.0, "r": r / 108.0}


def gloss(width=108, h=40, op=0.30):
    return {"type": "gpath", "d": "M0,0 h%d v%d h-%d z" % (width, h, width),
            "gradient": ["#%02XFFFFFF" % int(op * 255), "#00FFFFFF"],
            "x1": 0, "y1": 0, "x2": 0, "y2": 1}


def camera():
    """Full-bleed lens: the barrel is the tile, rim to rim, no white phone body."""
    return [
        body(circle(54, 54, 58), "#2E2F40", "#030305"),
        rgrad(circle(54, 54, 52), "#1B1C2A", "#010103", 44, 40, 62),
        rgrad(circle(54, 54, 44), "#F6F6FC", "#6C6E86", 42, 38, 52),
        flat(circle(54, 54, 41), "#07070C", 1.0),
        rgrad(circle(54, 54, 36), "#1E4E96", "#03060F", 46, 42, 46),
        flat(circle(54, 54, 24), "#0C1A34", 1.0),
        rgrad(circle(54, 54, 20), "#2F6BBE", "#050B1C", 50, 46, 26),
        flat(circle(54, 54, 9), "#02060F", 0.92),
        flat(circle(43, 41, 5.4), "#FFFFFF", 0.95),
        flat(circle(44, 42, 2.5), "#FFFFFF", 1.0),
        flat(circle(70, 70, 4.0), "#8F6BFF", 0.50),
    ]


def settings():
    gear = gear_path(54, 54, 50, 39, ht=0.165, k=0.075)
    hub = circle(54, 54, 24)
    well = circle(54, 54, 19)
    return [
        cast(gear, 3.0, 0.24), cast_soft(gear, 4.6, 0.12),
        body(gear, "#F4F8FF", "#8CA3D8"),
        body(hub, "#39406E", "#1B2044"),
        rgrad(well, "#DCE5F8", "#7285C4", 50, 50, 20),
        flat(circle(54, 54, 6), "#232A52", 0.95),
        flat(circle(44, 40, 9), "#FFFFFF", 0.35),
        gloss(108, 34, 0.22),
    ]


def gallery():
    back = "M40,94 L78,44 L116,94 Z"
    front = "M-6,94 L42,46 L92,94 Z"
    band = "M0,94 L0,90 Q54,87 108,90 L108,94 Z"
    return [
        flat(circle(79, 31, 10), "#FFFFFF", 0.28),
        flat(circle(79, 31, 7.4), "#FFF6E2", 0.97),
        cast(back, 2.6, 0.20),
        body(back, "#8E7BF2", "#4636B4"),
        cast(front, 2.2, 0.16),
        body(front, "#FFFFFF", "#DCD6F7"),
        flat("M-6,94 L42,46 L42,94 Z", "#E9E4FB", 0.55),
        {"type": "gpath", "d": band, "gradient": ["#C3C8FF", "#4A5FE6"],
         "x1": 0, "y1": 0, "x2": 0, "y2": 1, "opacity": 0.95},
        flat("M0,90 Q54,87 108,90 L108,92 Q54,89 0,92 Z", "#DDE0FF", 0.75),
        gloss(108, 30, 0.20),
    ]


def phone():
    hand = ("M33,20 C40,18 47,25 49,32 C50,37 43,42 41,45 C45,58 53,67 64,73 "
            "C68,71 73,64 79,66 C86,68 93,75 90,82 C88,90 76,94 68,91 "
            "C49,83 28,60 22,40 C20,32 26,22 33,20 Z")
    big = {"scale": 1.14}
    return [
        dict(cast(hand, 3.4, 0.24), transform=big), dict(cast_soft(hand, 5.0, 0.12), transform=big),
        dict(body(hand, "#FFFFFF", "#C4D2E6"), transform=big),
        dict(flat("M34,24 C40,23 44,28 45,32 C40,30 36,28 34,24 Z", "#FFFFFF", 0.75), transform=big),
        gloss(108, 32, 0.18),
    ]


def messages():
    bub = circle(54, 46, 35)
    tail = "M30,72 L34,92 L54,76 Z"
    big = {"scale": 1.06}
    return [
        dict(cast(bub, 3.2, 0.22), transform=big), dict(cast_soft(bub, 4.8, 0.10), transform=big),
        body(bub, "#FFFFFF", "#D3E2F5"),
        flat(tail, "#E8F1FB", 1.0),
        flat(circle(40, 45, 5.2), "#0A63F0", 1.0),
        flat(circle(54, 45, 5.2), "#0A63F0", 1.0),
        flat(circle(68, 45, 5.2), "#0A63F0", 1.0),
        flat(circle(40, 43, 2.0), "#7FB4FF", 0.8),
        gloss(108, 30, 0.20),
    ]


ART = {"camera": camera, "settings": settings, "gallery": gallery,
       "phone": phone, "messages": messages}


# a light of the field's own hue, not white, so the diagonal does not wash saturation out
LIGHT = {"settings": "#B9C2F2", "gallery": "#C9B4FF", "phone": "#3CFF70", "messages": "#8FD4FF"}


def field_light(name):
    tint = LIGHT.get(name)
    if not tint:
        return []
    return [{"type": "gpath", "d": "M0,0 H108 V108 H0 Z",
             "gradient": [tint[:1] + "26" + tint[1:], "#00" + tint[1:]],
             "x1": 0, "y1": 0, "x2": 1, "y2": 1, "opacity": 0.90}]


def layers(name):
    return [{"type": "bg", "gradient": list(FIELD[name])}] + field_light(name) + ART[name]() + [
        {"type": "glass", "sheen": 0.10, "sheen_h": 26, "rim_tl": 0.22, "rim_br": 0.05,
         "inner": 0.10, "radius": 24}]
