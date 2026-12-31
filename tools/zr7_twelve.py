#!/usr/bin/env python3
"""The brand redraws: real shapes at the measured size, in the brands' own colours.

These are the tiles his eye goes to first, and the ones where a resized old shape reads wrong:
Instagram's camera, Gmail's envelope, Play Store's and YouTube's marks, Drive's triangle. The
Google family sits on a near-white field because that is how the reference draws them, with the
mark carrying the colour; Instagram keeps its gradient and draws the camera as an outline.
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from zr7_five import cast, cast_soft, body, flat, rgrad, gloss
from zr7_v2_preview import circle, rrect


def field_light(tint):
    from vector_art import alpha_hex
    return {"type": "gpath", "d": "M0,0 H108 V108 H0 Z",
            "gradient": [alpha_hex(tint, 0x26), alpha_hex(tint, 0x00)],
            "x1": 0, "y1": 0, "x2": 1, "y2": 1, "opacity": 0.85}


GLASS = {"type": "glass", "sheen": 0.10, "sheen_h": 26, "rim_tl": 0.22, "rim_br": 0.05,
         "inner": 0.10, "radius": 24}
# on a near-white field the same inner shadow reads as a grey frame, so the light tiles take a
# much weaker one
GLASS_LIGHT = {"type": "glass", "sheen": 0.06, "sheen_h": 22, "rim_tl": 0.10, "rim_br": 0.03,
               "inner": 0.03, "radius": 24}


def instagram():
    """Gradient tile, camera drawn as a white outline with a ring and the lens dot."""
    outer = rrect(12, 12, 96, 96, 26)
    inner = rrect(27, 27, 81, 81, 17)
    hole = circle(54, 56, 13)
    return [
        {"type": "bg", "gradient": ["#B62EA0", "#F04A5C"]}, field_light("#F06AA0"),
        cast(outer, 3.0, 0.22), cast_soft(outer, 4.6, 0.12),
        body(outer, "#FFFFFF", "#F0EAF6"),
        flat(inner, "#C93A8E", 0.96),
        flat(hole, "#FFFFFF", 1.0),
        flat(circle(74, 36, 5.6), "#FFC49A", 1.0),
        flat(circle(72.5, 34.5, 2.4), "#FFFFFF", 0.85),
        GLASS,
    ]


def gmail():
    """Near-white tile, envelope in Google's four colours at 0.80 of the tile."""
    bodyp = "M22,36 h64 a6,6 0 0 1 6,6 v34 a6,6 0 0 1 -6,6 h-64 a6,6 0 0 1 -6,-6 v-34 a6,6 0 0 1 6,-6 z"
    flap = "M18,40 L54,66 L90,40 L90,48 L54,74 L18,48 Z"
    left = "M18,42 L34,42 L34,84 L18,84 Z"
    right = "M74,42 L90,42 L90,84 L74,84 Z"
    fold_l = "M18,82 L34,68 L34,84 Z"
    fold_r = "M90,82 L74,68 L74,84 Z"
    return [
        {"type": "bg", "gradient": ["#FDFDFF", "#DFE3EE"]}, field_light("#FFFFFF"),
        cast(bodyp, 3.0, 0.20), cast_soft(bodyp, 4.6, 0.10),
        body(bodyp, "#FFFFFF", "#EDEFF7"),
        flat(flap, "#EA4335", 1.0),
        flat(left, "#4285F4", 1.0), flat(right, "#34A853", 1.0),
        flat(fold_l, "#FBBC05", 1.0), flat(fold_r, "#FBBC05", 1.0),
        GLASS_LIGHT,
    ]


def playstore():
    """Near-white tile, the four-colour triangle at 0.82."""
    cyan = "M26,16 L62,54 L26,92 Z"
    green = "M26,54 L62,66 L26,92 Z"
    red = "M62,42 L92,54 L62,66 Z"
    yellow = "M26,16 L48,40 L38,54 L26,54 Z"
    return [
        {"type": "bg", "gradient": ["#FFFFFF", "#E4E8F1"]}, field_light("#FFFFFF"),
        cast(cyan, 3.0, 0.18),
        flat(cyan, "#00D2FF", 1.0), flat(green, "#00F076", 1.0),
        flat(red, "#FF3D00", 1.0), flat(yellow, "#FFD400", 1.0),
        GLASS_LIGHT,
    ]


def youtube():
    """Near-white tile, red play button at 0.78."""
    plate = rrect(13, 25, 95, 83, 18)
    play = "M46,38 L74,54 L46,70 Z"
    return [
        {"type": "bg", "gradient": ["#FFFFFF", "#E6E9F1"]}, field_light("#FFFFFF"),
        cast(plate, 3.2, 0.20), cast_soft(plate, 4.8, 0.10),
        body(plate, "#FFFFFF", "#E9ECF4"),
        flat(play, "#FF0000", 1.0),
        GLASS_LIGHT,
    ]


def drive():
    """Near-white tile, the tri-colour triangle at 0.80."""
    top = "M54,18 L86,72 L68,72 L44,32 Z"
    left = "M22,84 L44,44 L60,72 L50,84 Z"
    right = "M86,84 L60,84 L50,72 L68,72 Z"
    return [
        {"type": "bg", "gradient": ["#FFFFFF", "#E4E8F1"]}, field_light("#FFFFFF"),
        cast(top, 3.0, 0.16),
        flat(top, "#FFCF44", 1.0), flat(left, "#11A861", 1.0), flat(right, "#2684FC", 1.0),
        GLASS_LIGHT,
    ]


ART = {"instagram": instagram, "gmail": gmail, "playstore": playstore,
       "youtube": youtube, "drive": drive}


def layers(name):
    return ART[name]()
