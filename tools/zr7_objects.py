#!/usr/bin/env python3
"""Object art for ZR7PACK icons drawn as things, not symbols.

Each builder returns a list of compose_art layers drawn in tile units (108x108) on top of
the field. The glass plate is added by the caller, last, so nothing here bakes it in.
"""
from zr7_v2_preview import circle, rrect, rgrad_layer, bar


def shadow(d, op=0.32, sigma=2.6, dy=2.4, col="#0A0A12"):
    return {"type": "blur", "d": d, "fill": col, "opacity": op, "sigma": sigma,
            "transform": {"translate": [0, dy]}}


def body(d, top, bot):
    return {"type": "gpath", "d": d, "gradient": [top, bot], "x1": 0, "y1": 0, "x2": 0.2, "y2": 1}


def flat(d, col, op=1.0):
    return {"type": "path", "d": d, "fill": col, "opacity": op}


def playstore():
    """Four-colour play prism."""
    return [
        shadow("M32,26 L76,54 L32,82 Z"),
        flat("M32,26 L62,46 L32,54 Z", "#00C3FF"),
        flat("M32,54 L62,62 L32,82 Z", "#00E676"),
        flat("M32,26 L52,54 L32,82 Z", "#FFFFFF", 0.0),
        flat("M62,46 L76,54 L62,62 Z", "#FF3D00"),
        flat("M32,26 L46,42 L40,54 L32,54 Z", "#FFC107", 0.0),
        body("M32,26 L76,54 L62,62 Z", "#42E8FF", "#00A8E8"),
        body("M32,82 L76,54 L62,62 Z", "#7CFF9E", "#00C853"),
    ]


def youtube():
    """White play plate on a red field."""
    plate = rrect(22, 36, 86, 72, 10)
    return [shadow(plate), body(plate, "#FFFFFF", "#E3E8F2"),
            flat("M48,45 L70,54 L48,63 Z", "#E02020")]


def gmail():
    """Envelope with the four-colour M."""
    env = rrect(20, 32, 88, 76, 7)
    return [shadow(env), body(env, "#FFFFFF", "#E6E9F1"),
            flat("M22,34 L54,58 L86,34 L86,40 L54,64 L22,40 Z", "#EA4335", 0.95),
            flat("M22,34 L36,34 L36,72 L22,72 Z", "#4285F4", 0.95),
            flat("M72,34 L86,34 L86,72 L72,72 Z", "#34A853", 0.95),
            flat("M22,70 L36,58 L36,72 Z", "#FBBC05", 0.95),
            flat("M86,70 L72,58 L72,72 Z", "#FBBC05", 0.95)]


def chrome():
    """Chrome ball: three colour wedges round a blue centre."""
    outer = circle(54, 54, 33)
    return [shadow(outer),
            body(outer, "#F2F5FA", "#C9D2E2"),
            flat("M54,54 L28,34 A33,33 0 0,1 80,34 Z", "#EA4335", 0.92),
            flat("M54,54 L80,34 A33,33 0 0,1 80,74 Z", "#FBBC05", 0.92),
            flat("M54,54 L80,74 A33,33 0 0,1 28,34 Z", "#34A853", 0.92),
            rgrad_layer(circle(54, 54, 15), 54, 54, 15, 48, 48, 20, ["#7FB4FF", "#1A73E8"]),
            flat(circle(54, 54, 15), "#1A73E8", 0.0)]


def whatsapp():
    """Speech bubble with a handset."""
    bub = circle(54, 50, 32)
    return [shadow(bub), body(bub, "#FFFFFF", "#E4EAF3"),
            flat("M32,78 L38,92 L52,80 Z", "#FFFFFF"),
            flat("M40,38 A14,14 0 1,0 68,66 L60,58 A8,8 0 1,1 48,46 Z", "#25D366", 0.95)]


def telegram():
    """Paper plane."""
    return [shadow("M24,54 L86,30 L64,84 L54,64 Z"),
            body("M24,54 L86,30 L64,84 L54,64 Z", "#FFFFFF", "#DCE6F5"),
            flat("M24,54 L54,64 L86,30 Z", "#E8F0FF", 0.55)]


def instagram():
    """Camera outline: rounded square, lens ring, flash dot."""
    sq = rrect(28, 28, 80, 80, 18)
    return [shadow(sq),
            {"type": "gpath", "d": sq, "gradient": ["#FFFFFF", "#E7ECF5"], "x1": 0, "y1": 0,
             "x2": 0, "y2": 1, "opacity": 1},
            flat("M54,54 m-16,0 a16,16 0 1,0 32,0 a16,16 0 1,0 -32,0 Z", "#C13584", 0.9),
            flat("M54,54 m-10,0 a10,10 0 1,0 20,0 a10,10 0 1,0 -20,0 Z", "#FFFFFF", 1.0),
            flat(circle(72, 38, 4), "#F77737", 1.0)]


def calculator():
    """Body, screen, key grid."""
    b = rrect(26, 20, 82, 88, 9)
    keys = [rrect(33 + c * 13, 56 + r * 12, 42 + c * 13, 64 + r * 12, 2.5)
            for r in range(2) for c in range(4)]
    out = [shadow(b), body(b, "#FFFFFF", "#DDE3EE"),
           flat(rrect(33, 28, 75, 46, 4), "#2A3550", 0.95)]
    for k in keys:
        out.append(flat(k, "#8C97AB", 0.85))
    return out


def calendar():
    """White page, coloured header, two rings."""
    p = rrect(24, 26, 84, 84, 8)
    return [shadow(p), body(p, "#FFFFFF", "#E7EAF2"),
            flat(rrect(24, 26, 84, 42, 8), "#E8453C", 0.95),
            flat(rrect(38, 20, 43, 32, 2.5), "#C9CFDB"), flat(rrect(65, 20, 70, 32, 2.5), "#C9CFDB"),
            flat(rrect(36, 52, 50, 62, 2), "#4A5670", 0.8),
            flat(rrect(58, 52, 72, 62, 2), "#4A5670", 0.8),
            flat(rrect(36, 68, 50, 78, 2), "#4A5670", 0.8)]


def folder():
    """Back tab plus front panel."""
    back = "M20,34 L46,34 L52,42 L88,42 L88,80 L20,80 Z"
    front = rrect(18, 44, 90, 84, 7)
    return [shadow(back), body(back, "#F2B24A", "#C8811A"),
            shadow(front, 0.26, 2.0, 1.6), body(front, "#FFD06B", "#E09A22")]


def page():
    """Sheet with a folded corner and ruled lines."""
    s = "M30,22 L68,22 L82,36 L82,86 L30,86 Z"
    return [shadow(s), body(s, "#FFFFFF", "#E4E9F2"),
            flat("M68,22 L82,36 L68,36 Z", "#C3CBD9"),
            flat(rrect(38, 46, 72, 50, 1.5), "#9AA6BC", 0.9),
            flat(rrect(38, 56, 72, 60, 1.5), "#9AA6BC", 0.9),
            flat(rrect(38, 66, 62, 70, 1.5), "#9AA6BC", 0.9)]


def cloud():
    """Three lobes as one body."""
    c = ("M32,74 A14,14 0 0,1 34,46 A18,18 0 0,1 68,40 A15,15 0 0,1 78,74 Z")
    return [shadow(c), body(c, "#FFFFFF", "#DCE4F1")]


def music_note():
    """Beamed note."""
    return [shadow("M44,30 L74,24 L74,66 A8,8 0 1,1 66,58 L66,40 L52,43 L52,76 "
                   "A8,8 0 1,1 44,68 Z"),
            body("M44,30 L74,24 L74,66 A8,8 0 1,1 66,58 L66,40 L52,43 L52,76 "
                 "A8,8 0 1,1 44,68 Z", "#FFFFFF", "#DFE6F2")]


def download():
    """Arrow into a tray."""
    return [shadow("M48,24 L60,24 L60,58 L72,58 L54,78 L36,58 L48,58 Z"),
            body("M48,24 L60,24 L60,58 L72,58 L54,78 L36,58 L48,58 Z", "#FFFFFF", "#DDE5F1"),
            flat(rrect(30, 80, 78, 88, 4), "#FFFFFF", 0.95)]


def shield():
    """Security shield with a check."""
    s = "M54,20 L82,32 L82,54 C82,72 68,84 54,90 C40,84 26,72 26,54 L26,32 Z"
    return [shadow(s), body(s, "#FFFFFF", "#DDE4F0"),
            flat("M40,54 L50,64 L70,42 L75,48 L50,74 L35,60 Z", "#2FBF5A", 0.95)]


BUILDERS = {
    "playstore": playstore, "youtube": youtube, "gmail": gmail, "brave": chrome,
    "search": chrome, "whatsapp": whatsapp, "telegram": telegram, "instagram": instagram,
    "calculator": calculator, "calendar": calendar, "filemanager": folder, "files": folder,
    "notely": page, "drive": cloud, "backup": cloud, "ytmusic": music_note,
    "poweramp": music_note, "downloads": download, "safety": shield, "integrity": shield,
}


def facebook():
    """White disc, blue f."""
    d = circle(54, 54, 30)
    return [shadow(d), body(d, "#FFFFFF", "#DFE6F2"),
            flat("M58,86 L58,58 L68,58 L70,46 L58,46 L58,40 C58,36 60,34 64,34 L70,34 "
                 "L70,24 L62,24 C52,24 48,30 48,40 L48,46 L40,46 L40,58 L48,58 L48,86 Z",
                 "#1877F2", 0.98)]


def tiktok():
    """Note with the cyan and red offsets."""
    d = ("M46,34 L58,34 L58,62 A12,12 0 1,1 46,50 L46,40 L58,40 Z")
    return [shadow(d), body(d, "#FFFFFF", "#E2E8F3"),
            flat("M50,30 L62,30 L62,58 A12,12 0 1,1 50,46", "#25F4EE", 0.75),
            flat("M42,38 L54,38 L54,66 A12,12 0 1,1 42,54", "#FE2C55", 0.7)]


def amazon():
    """Bag with a smile."""
    b = "M26,40 L82,40 L78,86 L30,86 Z"
    return [shadow(b), body(b, "#FFD9A0", "#E08A22"),
            flat(rrect(26, 40, 82, 46, 3), "#C4741A", 0.9),
            flat("M40,40 C40,28 68,28 68,40", "#FFFFFF", 0.0),
            {"type": "blur", "d": "M38,70 Q54,82 70,70", "fill": "#B45F0A", "opacity": 0.85, "sigma": 1.2}]


def firefox():
    """Flame body."""
    f = ("M54,20 C70,26 82,40 82,56 C82,74 70,88 54,88 C38,88 26,74 26,56 "
         "C26,44 32,34 40,28 C38,40 44,46 50,48 C46,38 48,28 54,20 Z")
    return [shadow(f), body(f, "#FFB03A", "#E23A16"),
            rgrad_layer(circle(54, 58, 18), 54, 58, 18, 50, 52, 22, ["#FFE08A", "#FF8A1E"])]


def contacts():
    """Card with a person."""
    c = rrect(22, 26, 86, 82, 8)
    return [shadow(c), body(c, "#FFFFFF", "#DFE6F2"),
            flat(circle(54, 46, 12), "#5C7CF0", 0.95),
            flat("M36,76 C36,62 72,62 72,76 Z", "#5C7CF0", 0.95)]


def gamepad():
    """Body with two sticks and a d-pad."""
    g = rrect(20, 40, 88, 76, 16)
    return [shadow(g), body(g, "#FFFFFF", "#DCE4F1"),
            flat(circle(40, 58, 8), "#8E9AB2", 0.9), flat(circle(68, 58, 8), "#8E9AB2", 0.9),
            flat(rrect(30, 68, 50, 72, 2), "#8E9AB2", 0.9),
            flat(rrect(38, 60, 42, 80, 2), "#8E9AB2", 0.9)]


def mic():
    """Studio mic."""
    m = rrect(44, 20, 64, 60, 10)
    return [shadow(m), body(m, "#FFFFFF", "#DDE4F1"),
            flat("M36,52 A18,18 0 0,0 72,52", "#FFFFFF", 0.0),
            flat(rrect(51, 60, 57, 80, 3), "#E6EBF4"),
            flat(rrect(40, 80, 68, 86, 3), "#E6EBF4")]


def keyboard():
    """Key grid."""
    k = rrect(18, 34, 90, 76, 8)
    out = [shadow(k), body(k, "#FFFFFF", "#DDE4F1")]
    for r in range(3):
        for c in range(5):
            out.append(flat(rrect(24 + c * 13, 40 + r * 11, 33 + c * 13, 47 + r * 11, 2), "#94A0B6", 0.85))
    out.append(flat(rrect(30, 73, 78, 79, 2), "#94A0B6", 0.85))
    return out


def remote():
    """Handset body with buttons."""
    b = rrect(38, 18, 70, 90, 12)
    out = [shadow(b), body(b, "#FFFFFF", "#DCE3F0"),
           flat(circle(54, 34, 6), "#8E9AB2", 0.9)]
    for i in range(3):
        out.append(flat(rrect(46, 48 + i * 12, 62, 54 + i * 12, 3), "#8E9AB2", 0.85))
    return out


def sim():
    """SIM card with a chamfer and contacts."""
    s = "M32,22 L64,22 L82,40 L82,86 L32,86 Z"
    return [shadow(s), body(s, "#FFFFFF", "#DCE3F0"),
            flat("M64,22 L82,40 L64,40 Z", "#C7CFDD"),
            flat(rrect(42, 50, 72, 58, 2), "#8E9AB2", 0.85),
            flat(rrect(42, 64, 72, 72, 2), "#8E9AB2", 0.85)]


def car():
    """Car front."""
    c = ("M24,68 L30,50 C32,44 38,40 46,40 L64,40 C72,40 78,44 80,50 L84,68 "
         "L84,80 L24,80 Z")
    return [shadow(c), body(c, "#FFFFFF", "#DDE4F1"),
            flat(rrect(34, 52, 50, 62, 3), "#8FA6D8", 0.9),
            flat(rrect(58, 52, 74, 62, 3), "#8FA6D8", 0.9),
            flat(circle(34, 78, 6), "#5A657A", 0.9), flat(circle(74, 78, 6), "#5A657A", 0.9)]


def sparkle():
    """Four-point star."""
    s = "M54,18 C58,40 68,50 90,54 C68,58 58,68 54,90 C50,68 40,58 18,54 C40,50 50,40 54,18 Z"
    return [shadow(s), body(s, "#FFFFFF", "#E2E8F4")]


def infinity():
    """Two loops."""
    s = ("M40,54 C40,42 56,42 54,54 C52,66 68,66 68,54 C68,42 52,42 54,54 "
         "C56,66 40,66 40,54 Z")
    return [shadow("M34,54 C34,38 60,38 58,54 C56,70 74,70 74,54 C74,38 48,38 50,54 "
                   "C52,70 34,70 34,54 Z"),
            body("M34,54 C34,38 60,38 58,54 C56,70 74,70 74,54 C74,38 48,38 50,54 "
                 "C52,70 34,70 34,54 Z", "#FFFFFF", "#DDE4F1")]


def key():
    """Key with a bit."""
    return [shadow(circle(42, 54, 18)),
            body(circle(42, 54, 18), "#FFFFFF", "#DDE4F1"),
            flat(circle(42, 54, 7), "#8E9AB2", 0.95),
            flat("M58,50 L86,50 L86,58 L78,58 L78,66 L70,66 L70,58 L58,58 Z", "#FFFFFF", 0.97)]


def headphones():
    """Band plus earcups."""
    return [shadow("M28,66 A26,26 0 0,1 80,66"),
            {"type": "blur", "d": "M28,66 A26,26 0 0,1 80,66", "fill": "#FFFFFF", "opacity": 0.95,
             "sigma": 3.2},
            body(rrect(20, 60, 36, 86, 7), "#FFFFFF", "#DDE4F1"),
            body(rrect(72, 60, 88, 86, 7), "#FFFFFF", "#DDE4F1")]


def seven_ring():
    return [shadow(circle(54, 54, 30)), body(circle(54, 54, 30), "#FFFFFF", "#DDE4F1"),
            {"type": "path", "d": circle(54, 54, 21), "fill": "#00000000", "opacity": 0,
             "stroke": "#5C7CF0", "stroke_width": 3},
            flat("M48,42 L68,54 L48,66 Z", "#5C7CF0", 0.95)]


BUILDERS.update({
    "facebook": facebook, "firefox": firefox,
    "contacts": contacts, "karaoke": mic,
    "swiftkey": keyboard, "indriver": car,
    "authenticator": key,
    "gemini": sparkle,
})


def ring_flower(petals=6, r=13, rad=22):
    """Ring of overlapping petals: reads as the AI knots at small size."""
    import math
    out = []
    for i in range(petals):
        a = 2 * math.pi * i / petals - math.pi / 2
        out.append({"type": "path", "d": circle(54 + rad * math.cos(a), 54 + rad * math.sin(a), r),
                    "fill": "#FFFFFF", "opacity": 1})
    out.append({"type": "path", "d": circle(54, 54, 13), "fill": "#FFFFFF", "opacity": 1})
    return out


def starburst(rays=8, inner=10, outer=34, w=5.0):
    import math
    out = []
    for i in range(rays):
        a = math.pi * i / rays
        x1, y1 = 54 - outer * math.cos(a), 54 - outer * math.sin(a)
        x2, y2 = 54 + outer * math.cos(a), 54 + outer * math.sin(a)
        out.append({"type": "path", "d": rrect(min(x1, x2) - w / 2, min(y1, y2) - w / 2,
                                               max(x1, x2) + w / 2, max(y1, y2) + w / 2, w / 2),
                    "fill": "#FFFFFF", "opacity": 1})
    return out


def bag():
    b = "M28,42 L80,42 L76,86 L32,86 Z"
    return [shadow(b), body(b, "#FFD9A0", "#DE8A1E"),
            flat("M40,44 A14,14 0 0,1 68,44", "#FFFFFF", 0.0),
            {"type": "blur", "d": "M36,68 Q54,80 72,68", "fill": "#A85A06", "opacity": 0.9, "sigma": 1.4},
            {"type": "blur", "d": "M42,42 C42,30 66,30 66,42", "fill": "#C87A12", "opacity": 0.55, "sigma": 2.0}]


def note():
    d = ("M58,26 L70,26 L70,62 A11,11 0 1,1 60,51 L60,42 L46,45 L46,72 "
         "A11,11 0 1,1 36,61 L36,34 Z")
    return [shadow(d), body(d, "#FFFFFF", "#E2E8F3")]


def cube():
    top = "M54,24 L82,40 L54,56 L26,40 Z"
    left = "M26,40 L54,56 L54,86 L26,70 Z"
    right = "M82,40 L54,56 L54,86 L82,70 Z"
    return [shadow(top), body(top, "#FFFFFF", "#D9E1EF"), body(left, "#E8EDF6", "#C3CDDE"),
            body(right, "#F4F7FB", "#D2DBE9")]


def screen_bars():
    b = rrect(22, 30, 86, 80, 8)
    return [shadow(b), body(b, "#FFFFFF", "#DCE4F1"),
            flat(rrect(30, 40, 42, 70, 3), "#5C7CF0", 0.95),
            flat(rrect(48, 52, 60, 70, 3), "#8FA6D8", 0.95),
            flat(rrect(66, 44, 78, 70, 3), "#5C7CF0", 0.95)]


def turbo():
    b = circle(54, 54, 30)
    return [shadow(b), body(b, "#FFFFFF", "#DDE4F1"),
            flat(circle(54, 54, 18), "#8E9AB2", 0.35),
            flat("M54,30 L54,44 M54,64 L54,78 M30,54 L44,54 M64,54 L78,54", "#FFFFFF", 0.0),
            {"type": "blur", "d": circle(54, 54, 9), "fill": "#B9C4D6", "opacity": 0.9, "sigma": 1.2}]


def two_d():
    a = "M26,32 L54,32 C74,32 84,44 84,54 C84,64 74,76 54,76 L26,76 Z"
    b = "M26,32 L40,32 C54,32 60,44 60,54 C60,64 54,76 40,76 L26,76 Z"
    return [shadow(a), body(a, "#FFFFFF", "#DDE4F1"), flat(b, "#000000", 0.0),
            {"type": "path", "d": b, "fill": "#1A1F2B", "opacity": 0.35}]


def palette():
    b = circle(54, 54, 30)
    out = [shadow(b), body(b, "#FFFFFF", "#E3E9F3")]
    for dx, dy, c in ((-10, -8, "#E8453C"), (8, -12, "#4285F4"), (14, 4, "#34A853"),
                      (-6, 10, "#FBBC05"), (-14, 2, "#8B5CF6")):
        out.append(flat(circle(54 + dx, 54 + dy, 6), c, 0.95))
    return out


BUILDERS.update({
    "chatgpt": lambda: ring_flower(6, 12, 21),
    "claude": lambda: starburst(8, 10, 32, 6),
    "tiktok": note, "amazon": bag, "sandbox": cube, "scores": screen_bars,
    "engine": turbo, "dolby": two_d, "themedicons": palette,
    "seven": seven_ring,
})


def translate_glyph():
    """The two-character translate mark: light panel, dark character."""
    p = rrect(22, 26, 78, 74, 6)
    return [shadow(p), body(p, "#FFFFFF", "#E4E9F2"),
            flat("M36,40 L56,40 L46,60 Z", "#4285F4", 0.9),
            flat(rrect(56, 56, 84, 84, 5), "#FFFFFF", 1.0),
            flat("M60,64 L80,64 L70,80 Z", "#EA4335", 0.95)]


def terminal():
    """Terminal window with a prompt."""
    w = rrect(20, 28, 88, 82, 7)
    return [shadow(w), body(w, "#2C313A", "#14171C"),
            flat("M32,42 L42,50 L32,58", "#7CFF9E", 0.95),
            flat(rrect(46, 56, 68, 60, 1.5), "#7CFF9E", 0.9)]


def sim_card():
    s = "M34,20 L62,20 L80,38 L80,88 L34,88 Z"
    return [shadow(s), body(s, "#FFFFFF", "#DCE3F0"),
            flat("M62,20 L80,38 L62,38 Z", "#C7CFDD"),
            flat(rrect(44, 48, 70, 54, 2), "#8E9AB2", 0.85),
            flat(rrect(44, 62, 70, 68, 2), "#8E9AB2", 0.85),
            flat(circle(58, 78, 5), "#8E9AB2", 0.85)]


def handset_badge():
    """Handset with a small badge."""
    d = ("M36,26 C40,24 46,30 48,36 C49,40 44,44 42,46 C46,56 54,64 64,68 "
         "C66,66 70,61 74,62 C80,64 86,70 84,74 C82,80 74,84 68,82 "
         "C52,76 32,56 26,40 C24,34 30,28 36,26 Z")
    return [shadow(d), body(d, "#FFFFFF", "#DDE4F1"),
            flat(circle(74, 36, 10), "#2FBF5A", 0.95),
            flat("M68,36 L72,41 L81,30", "#FFFFFF", 0.0)]


BUILDERS.update({
    "translate": translate_glyph, "termux": terminal, "sim": sim_card,
    "truecaller": handset_badge,
})


def pad():
    b = rrect(18, 42, 90, 74, 14)
    out = [shadow(b), body(b, "#FFFFFF", "#DBE3F0"),
           flat(rrect(30, 50, 46, 66, 5), "#8E9AB2", 0.9),
           flat(rrect(62, 50, 78, 66, 5), "#8E9AB2", 0.9),
           flat(rrect(44, 54, 64, 58, 2), "#8E9AB2", 0.9),
           flat(rrect(52, 46, 56, 66, 2), "#8E9AB2", 0.9)]
    return out


def cups():
    band = "M26,64 A28,28 0 0,1 82,64"
    return [{"type": "blur", "d": band, "fill": "#FFFFFF", "opacity": 0.9, "sigma": 2.4},
            body(rrect(18, 58, 36, 88, 8), "#FFFFFF", "#DCE4F1"),
            body(rrect(72, 58, 90, 88, 8), "#FFFFFF", "#DCE4F1")]


def seven_ring():
    return [shadow(circle(54, 54, 30)), body(circle(54, 54, 30), "#FFFFFF", "#DDE4F1"),
            {"type": "path", "d": circle(54, 54, 21), "fill": "#00000000", "opacity": 0,
             "stroke": "#5C7CF0", "stroke_width": 3},
            flat("M48,42 L68,54 L48,66 Z", "#5C7CF0", 0.95)]


def loop8():
    d = ("M34,54 A12,12 0 1,1 58,54 A12,12 0 1,1 34,54 Z "
         "M50,54 A12,12 0 1,1 74,54 A12,12 0 1,1 50,54 Z")
    return [shadow(d), body(d, "#FFFFFF", "#DCE4F1")]


def remote_full():
    b = rrect(36, 16, 72, 92, 14)
    out = [shadow(b), body(b, "#FFFFFF", "#DCE3F0"),
           flat(circle(54, 34, 7), "#8E9AB2", 0.9)]
    for i in range(4):
        out.append(flat(circle(48, 50 + i * 10, 3), "#8E9AB2", 0.85))
        out.append(flat(circle(60, 50 + i * 10, 3), "#8E9AB2", 0.85))
    return out


def person_waves():
    return [shadow(circle(44, 42, 12)), body(circle(44, 42, 12), "#FFFFFF", "#DCE4F1"),
            body("M24,84 C24,64 64,64 64,84 Z", "#FFFFFF", "#DCE4F1"),
            {"type": "path", "d": "M70,36 A12,12 0 0,1 70,54", "fill": "#00000000", "opacity": 0,
             "stroke": "#FFFFFF", "stroke_width": 3},
            {"type": "path", "d": "M78,28 A22,22 0 0,1 78,62", "fill": "#00000000", "opacity": 0,
             "stroke": "#FFFFFF", "stroke_width": 3}]


BUILDERS.update({"game": pad, "soundcore": cups, "oneui": loop8,
                 "tvremote": remote_full, "assistant": person_waves})


def card_tag():
    t = "M30,32 L64,32 L84,54 L64,76 L30,76 Z"
    return [shadow(t), body(t, "#FFFFFF", "#DDE4F1"),
            flat(circle(40, 54, 5), "#8E9AB2", 0.95)]


def shield_check(col):
    def f():
        s = "M54,20 L82,32 L82,54 C82,72 68,84 54,90 C40,84 26,72 26,54 L26,32 Z"
        return [shadow(s), body(s, "#FFFFFF", "#DDE4F0"),
                flat("M40,54 L50,64 L70,42 L75,48 L50,74 L35,60 Z", col, 0.95)]
    return f


def browser_globe():
    d = circle(54, 54, 30)
    return [shadow(d), body(d, "#FFFFFF", "#DCE4F1"),
            flat(circle(54, 54, 21), "#5C7CF0", 0.0),
            {"type": "path", "d": circle(54, 54, 21), "fill": "#5C7CF0", "opacity": 0.18},
            flat(rrect(33, 50, 75, 58, 3), "#5C7CF0", 0.55),
            flat(rrect(50, 33, 58, 75, 3), "#5C7CF0", 0.45)]


def mixer():
    b = rrect(22, 30, 86, 80, 8)
    out = [shadow(b), body(b, "#FFFFFF", "#DDE4F1")]
    for i, x in enumerate((34, 50, 66)):
        out.append(flat(rrect(x - 2, 38, x + 2, 72, 2), "#8E9AB2", 0.75))
        out.append(flat(circle(x, 46 + i * 10, 5), "#5C7CF0", 0.95))
    return out


BUILDERS.update({
    "tagger": card_tag, "fawry": mixer, "kernelsu": shield_check("#F0A020"),
    "via": browser_globe, "auraicons": palette, "powerampunlock": mixer,
    "spark": lambda: starburst(6, 8, 30, 6), "shizuku": shield_check("#5C7CF0"),
})


def phone_gear():
    b = rrect(30, 16, 78, 92, 9)
    return [shadow(b), body(b, "#FFFFFF", "#DCE4F1"),
            flat(rrect(36, 26, 72, 62, 3), "#5C7CF0", 0.25),
            rgrad_layer(circle(54, 72, 11), 54, 72, 11, 50, 68, 14, ["#8E9AB2", "#5C6A82"]),
            flat(circle(54, 72, 4), "#FFFFFF", 0.9)]


def radar():
    b = circle(54, 54, 30)
    out = [shadow(b), body(b, "#FFFFFF", "#DDE4F1")]
    for r in (10, 19, 28):
        out.append({"type": "path", "d": circle(54, 54, r), "fill": "#5C7CF0", "opacity": 0.0})
        out.append({"type": "blur", "d": circle(54, 54, r), "fill": "#5C7CF0", "opacity": 0.30,
                    "sigma": 0.9})
    out.append(flat(circle(54, 54, 4), "#5C7CF0", 0.95))
    return out


def list_rows():
    out = []
    for i in range(4):
        y = 30 + i * 13
        out.append(flat(rrect(28, y, 80, y + 8, 3), "#FFFFFF", 0.95 if i % 2 == 0 else 0.7))
    return [shadow(rrect(24, 24, 84, 84, 8)), body(rrect(24, 24, 84, 84, 8), "#FFFFFF", "#DCE4F1")] + out


def folder_pen():
    back = "M20,34 L46,34 L52,42 L88,42 L88,80 L20,80 Z"
    front = rrect(18, 44, 90, 84, 7)
    return [shadow(back), body(back, "#F2B24A", "#C8811A"),
            shadow(front, 0.26, 2.0, 1.6), body(front, "#FFD06B", "#E09A22"),
            body("M62,64 L70,58 L78,66 L70,74 Z", "#FFFFFF", "#DCE4F1")]


def stack():
    out = []
    for i, y in enumerate((26, 36, 46)):
        out.append(shadow(rrect(30, y, 78, y + 26, 5), 0.22, 1.6, 1.2))
        out.append(body(rrect(30, y, 78, y + 26, 5), "#FFFFFF", "#DCE4F1"))
    return out


BUILDERS.update({"akbon": phone_gear, "detector": radar, "tra": list_rows,
                 "mtmanager": folder_pen, "zerolog": stack})


def cups_bold():
    band = "M24,68 A30,30 0 0,1 84,68 L84,76 A30,30 0 0,0 24,76 Z"
    return [body(band, "#FFFFFF", "#D8E0EE"),
            body(rrect(12, 54, 36, 92, 10), "#FFFFFF", "#C9D3E4"),
            body(rrect(72, 54, 96, 92, 10), "#FFFFFF", "#C9D3E4"),
            flat(rrect(17, 60, 31, 86, 6), "#FFFFFF", 0.55),
            flat(rrect(77, 60, 91, 86, 6), "#FFFFFF", 0.55)]


def two_d_bold():
    a = "M28,30 L54,30 C76,30 86,44 86,54 C86,64 76,78 54,78 L28,78 Z"
    inner = "M28,30 L42,30 C58,30 64,44 64,54 C64,64 58,78 42,78 L28,78 Z"
    return [shadow(a), body(a, "#FFFFFF", "#DDE4F1"),
            {"type": "path", "d": inner, "fill": "#1A1F2B", "opacity": 0.45}]


def radar_bold():
    b = circle(54, 54, 30)
    return [shadow(b), body(b, "#FFFFFF", "#DDE4F1"),
            flat(circle(54, 54, 22), "#5C7CF0", 0.30),
            flat(circle(54, 54, 13), "#5C7CF0", 0.42),
            flat("M54,54 L54,24 A30,30 0 0,1 80,40 Z", "#3E5BC0", 0.55),
            flat(circle(54, 54, 4.5), "#2C3F86", 0.95)]


def phone_cog():
    b = rrect(30, 16, 78, 92, 10)
    return [shadow(b), body(b, "#FFFFFF", "#DCE4F1"),
            flat(rrect(36, 26, 72, 60, 3), "#5C7CF0", 0.30),
            rgrad_layer(circle(54, 74, 13), 54, 74, 13, 50, 70, 16, ["#C9D2E0", "#7A879E"]),
            flat(circle(54, 74, 5), "#FFFFFF", 0.95)]


def stack_lines():
    out = []
    for i, y in enumerate((24, 36, 48)):
        out.append(shadow(rrect(28, y, 80, y + 28, 5), 0.20, 1.6, 1.2))
        out.append(body(rrect(28, y, 80, y + 28, 5), "#FFFFFF", "#DCE4F1"))
        if i == 2:
            out.append(flat(rrect(36, y + 8, 66, y + 11, 1.5), "#8E9AB2", 0.8))
            out.append(flat(rrect(36, y + 15, 60, y + 18, 1.5), "#8E9AB2", 0.8))
    return out


BUILDERS.update({"soundcore": cups_bold, "dolby": two_d_bold, "detector": radar_bold,
                 "akbon": phone_cog, "zerolog": stack_lines,
                 "instinct": lambda: starburst(4, 10, 34, 7)})


def playstore_big():
    """Play prism, larger, four brand colours, with a lit edge."""
    tri = "M28,20 L82,54 L28,88 Z"
    return [shadow(tri, 0.34, 3.0, 3.0),
            flat("M28,20 L58,44 L28,54 Z", "#00D2FF"),
            flat("M28,54 L58,64 L28,88 Z", "#00F076"),
            flat("M58,44 L82,54 L58,64 Z", "#FF3D00"),
            flat("M28,20 L46,40 L38,54 L28,54 Z", "#FFD400", 0.95),
            {"type": "blur", "d": "M28,20 L58,44 L58,52 L28,30 Z", "fill": "#FFFFFF",
             "opacity": 0.35, "sigma": 2.0}]


def chatgpt_knot():
    out = ring_flower(6, 13, 20)
    out = [shadow(circle(54, 54, 30))] + out
    out.append({"type": "blur", "d": circle(54, 54, 12), "fill": "#10A37F", "opacity": 0.55, "sigma": 3.0})
    return out


def claude_mark():
    out = starburst(8, 10, 32, 7)
    out = [shadow(circle(54, 54, 20), 0.26, 2.2, 2.0, "#7A3A1E")] + out
    for i, L in enumerate(out):
        if L.get("fill") == "#FFFFFF":
            out[i] = dict(L, fill="#FFF1EA")
    return out


def contacts_card():
    c = rrect(20, 24, 88, 84, 9)
    return [shadow(c), body(c, "#FFFFFF", "#DCE4F1"),
            flat(rrect(20, 24, 88, 40, 9), "#4C7DF0", 0.95),
            flat(circle(54, 58, 11), "#4C7DF0", 0.95),
            flat("M38,80 C38,68 70,68 70,80 Z", "#4C7DF0", 0.95)]


def calculator_dark():
    b = rrect(24, 18, 84, 90, 10)
    out = [shadow(b), body(b, "#3A4458", "#1D2432"),
           flat(rrect(31, 26, 77, 44, 4), "#9FD8C0", 0.95)]
    for r in range(2):
        for c in range(4):
            col = "#F0A020" if c == 3 else "#5E6B82"
            out.append(flat(rrect(32 + c * 13, 52 + r * 14, 41 + c * 13, 62 + r * 14, 3), col, 0.95))
    return out


def calendar_red():
    p = rrect(22, 24, 86, 86, 9)
    out = [shadow(p), body(p, "#FFFFFF", "#E4E8F0"),
           flat(rrect(22, 24, 86, 42, 9), "#E8453C", 0.97),
           flat(rrect(36, 18, 42, 30, 2.5), "#B9C1D0"), flat(rrect(66, 18, 72, 30, 2.5), "#B9C1D0"),
           flat(circle(54, 62, 13), "#E8453C", 0.95),
           flat("M48,62 L53,67 L61,57", "#FFFFFF", 0.0)]
    return out


def cube_violet():
    top = "M54,20 L84,38 L54,56 L24,38 Z"
    left = "M24,38 L54,56 L54,90 L24,72 Z"
    right = "M84,38 L54,56 L54,90 L84,72 Z"
    return [shadow(top, 0.3, 2.8, 2.6), body(top, "#E9E2FF", "#B9A6FF"),
            body(left, "#8E74F0", "#5B44C8"), body(right, "#B9A6FF", "#7E63E8")]


def engine_orange():
    b = circle(54, 54, 29)
    blades = [bar(54, 40, 7, 18, 0), bar(54, 68, 7, 18, 0), bar(40, 54, 18, 7, 0), bar(68, 54, 18, 7, 0)]
    out = [shadow(b), body(b, "#FFC98A", "#E0701A")]
    for L in blades:
        out.append({"type": "path", "d": L["d"], "fill": "#8A3A08", "opacity": 0.45,
                    "transform": L["transform"]})
    out.append(flat(circle(54, 54, 9), "#FFE7C4", 0.95))
    return out


def key_gold():
    return [shadow(circle(40, 52, 17)),
            body(circle(40, 52, 17), "#FFE9A8", "#E0A22A"),
            flat(circle(40, 52, 6.5), "#8A5C08", 0.9),
            body("M56,48 L88,48 L88,56 L80,56 L80,64 L72,64 L72,56 L56,56 Z", "#FFD966", "#D9992A")]


BUILDERS.update({"playstore": playstore_big, "chatgpt": chatgpt_knot,
                 "contacts": contacts_card, "calculator": calculator_dark,
                 "calendar": calendar_red, "sandbox": cube_violet, "engine": engine_orange,
                 "authenticator": key_gold})
