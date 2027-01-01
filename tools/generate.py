#!/usr/bin/env python3
"""Deterministic icon pipeline.

Takes tools/glyphs/*.svg plus tools/data/icons.json and emits every Android asset the
pack needs: adaptive icon XML, background/foreground/monochrome layers, appfilter.xml,
drawable.xml, the in-app icon index and the coverage report.

Adding an icon or a style is a data change. The script fails on duplicate components,
missing glyphs or drawables, and unsupported SVG features.
"""
import json
import vector_art
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = "orchard"
DATA = os.path.join(ROOT, "tools", "data", "orchard.json")
GLYPHS = os.path.join(ROOT, "tools", "glyphs")
RES = os.path.join(ROOT, "app", "src", "orchard", "res")
ASSETS = os.path.join(ROOT, "app", "src", "orchard", "assets")
DOCS = os.path.join(ROOT, "docs")

CANVAS = 108
SAFE = 66
GLYPH_SIZE = 58
# the ink, not the 24-unit box, lands on this fraction of the tile. The adaptive safe zone is
# 72 of 108 (0.667), so anything larger is clipped by a round mask.
INK_TARGET = 0.67

errors = []


def fail(msg):
    errors.append(msg)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


UNSUPPORTED = ["<circle", "<rect", "<ellipse", "<line", "<polygon", "<polyline",
               "<g", "<use", "<text", "transform=", "linearGradient", "radialGradient", "<image"]


_INK_CACHE = None


def ink_box(icon):
    """Cached ink bounds for this icon's glyph, measured once by tools/ink.py."""
    global _INK_CACHE
    import ink
    if _INK_CACHE is None:
        _INK_CACHE = ink.load_cache()
    g = icon.get("glyph")
    if not g:
        return None
    return _INK_CACHE.get(g)


def glyph_path_data(svg_path):
    """Return the single pathData string for a glyph, or record why it cannot be used."""
    if not os.path.exists(svg_path):
        fail("missing glyph: %s" % svg_path)
        return None
    raw = read(svg_path)
    for token in UNSUPPORTED:
        if token in raw:
            fail("unsupported SVG feature %r in %s" % (token, os.path.basename(svg_path)))
            return None
    ds = re.findall(r'<path[^>]*\sd="([^"]+)"', raw)
    if not ds:
        fail("no <path d=...> in %s" % os.path.basename(svg_path))
        return None
    kept = []
    for d in ds:
        norm = d.replace(",", " ").replace(" ", "").lower()
        # drop the full-viewport backing rectangle Material icons ship
        if norm.startswith("m00h24v24h0") or norm.startswith("m0024v240"):
            continue
        kept.append(d.strip())
    if not kept:
        fail("glyph %s contains only a backing rectangle" % os.path.basename(svg_path))
        return None
    return " ".join(kept)


def vector(path_data, color=None, gradient=None, stroke=None, stroke_width=None, extra=None):
    parts = ['<?xml version="1.0" encoding="utf-8"?>',
             '<vector xmlns:android="http://schemas.android.com/apk/res/android"',
             '    xmlns:aapt="http://schemas.android.com/aapt"',
             '    android:width="%ddp" android:height="%ddp"' % (CANVAS, CANVAS),
             '    android:viewportWidth="%d" android:viewportHeight="%d">' % (CANVAS, CANVAS)]
    attrs = ['android:pathData="%s"' % path_data]
    if gradient:
        parts.append('  <path android:pathData="%s">' % path_data)
        parts.append('    <aapt:attr name="android:fillColor">')
        parts.append('      <gradient android:type="linear" android:startX="0" android:startY="0"'
                     ' android:endX="0" android:endY="%d"' % CANVAS)
        parts.append('          android:startColor="%s" android:endColor="%s" />' % (gradient[0], gradient[1]))
        parts.append('    </aapt:attr>')
        parts.append('  </path>')
    elif stroke:
        attrs += ['android:strokeColor="%s"' % stroke,
                  'android:strokeWidth="%s"' % stroke_width,
                  'android:strokeLineCap="round"',
                  'android:strokeLineJoin="round"',
                  'android:fillColor="#00000000"']
        parts.append('  <path %s />' % " ".join(attrs))
    else:
        attrs.append('android:fillColor="%s"' % color)
        parts.append('  <path %s />' % " ".join(attrs))
    for path, fill, alpha in (extra or []):
        parts.append('  <path android:pathData="%s" android:fillColor="%s" android:fillAlpha="%s" />'
                     % (path, fill, alpha))
    parts.append('</vector>')
    return "\n".join(parts) + "\n"


GLASS = "M30,50a24,24 0 1,0 48,0a24,24 0 1,0 -48,0"




ART_DIR = None


def compose_art(icon, out_svg):
    """Build one illustration from the icon's layer recipe and write it as SVG.

    Layer types:
      bg      linear gradient field: gradient [top, bottom]
      path    solid shape: d, fill, opacity
      gpath   gradient shape: d, gradient [a, b], x1/y1/x2/y2 (unit coords), opacity
      rgrad   radial gradient shape: d, gradient [centre, edge], cx/cy/r, opacity
      blur    blurred copy of a shape, for a cast shadow: d, fill, opacity, sigma
      shadow  shorthand: a blurred copy of d offset by dy
      spec    shorthand: soft white highlight ellipse, cx/cy/rx/ry/opacity/sigma
      Any layer may carry transform: {rotate: deg, scale: n, translate: [x, y]}
    """
    layers = icon["art"]["layers"]
    defs, body = [], []
    gi = 0

    def transform(L):
        t = L.get("transform")
        if not t:
            return ""
        bits = []
        if "translate" in t:
            bits.append("translate(%s,%s)" % (t["translate"][0], t["translate"][1]))
        if "rotate" in t:
            bits.append("rotate(%s,54,54)" % t["rotate"])
        if "scale" in t:
            bits.append("scale(%s)" % t["scale"])
        return ' transform="%s"' % " ".join(bits)

    def gradient_id(stops, kind, geom):
        nonlocal gi
        gi += 1
        gid = "g%d" % gi
        if kind == "linear":
            defs.append('<linearGradient id="%s" x1="%s" y1="%s" x2="%s" y2="%s">'
                        '<stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/>'
                        '</linearGradient>' % ((gid,) + geom + tuple(stops)))
        else:
            defs.append('<radialGradient id="%s" cx="%s" cy="%s" r="%s">'
                        '<stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/>'
                        '</radialGradient>' % ((gid,) + geom + tuple(stops)))
        return gid

    for L in layers:
        kind = L.get("type")
        if kind == "bg":
            gid = gradient_id(L["gradient"], "linear", (0, 0, 0, 1))
            body.append('<rect width="108" height="108" fill="url(#%s)"/>' % gid)
        elif kind == "path":
            body.append('<path d="%s" fill="%s" opacity="%s"%s/>'
                        % (L["d"], L["fill"], L.get("opacity", 1), transform(L)))
        elif kind == "gpath":
            gid = gradient_id(L["gradient"], "linear",
                              (L.get("x1", 0), L.get("y1", 0), L.get("x2", 0), L.get("y2", 1)))
            body.append('<path d="%s" fill="url(#%s)" opacity="%s"%s/>'
                        % (L["d"], gid, L.get("opacity", 1), transform(L)))
        elif kind == "rgrad":
            gid = gradient_id(L["gradient"], "radial",
                              (L.get("cx", 54), L.get("cy", 54), L.get("r", 54)))
            body.append('<path d="%s" fill="url(#%s)" opacity="%s"%s/>'
                        % (L["d"], gid, L.get("opacity", 1), transform(L)))
        elif kind == "blur":
            defs.append('<filter id="soft%d" x="-40%%" y="-40%%" width="180%%" height="180%%">'
                        '<feGaussianBlur stdDeviation="%s"/></filter>' % (gi, L.get("sigma", 2)))
            body.append('<path d="%s" fill="%s" opacity="%s" filter="url(#soft%d)"%s/>'
                        % (L["d"], L["fill"], L.get("opacity", 0.35), gi, transform(L)))
            gi += 1
        elif kind == "shadow":
            defs.append('<filter id="soft%d" x="-40%%" y="-40%%" width="180%%" height="180%%">'
                        '<feGaussianBlur stdDeviation="%s"/></filter>' % (gi, L.get("sigma", 3)))
            body.append('<path d="%s" fill="%s" opacity="%s" transform="translate(0,%s)" '
                        'filter="url(#soft%d)"/>'
                        % (L["d"], L.get("fill", "#000000"), L.get("opacity", 0.3),
                           L.get("dy", 4), gi))
            gi += 1
        elif kind == "glass":
            gi += 1
            defs.append('<linearGradient id="g%d" x1="0" y1="0" x2="0" y2="1">'
                        '<stop offset="0" stop-color="#FFFFFF" stop-opacity="%s"/>'
                        '<stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>'
                        % (gi, L.get("sheen", 0.30)))
            body.append('<rect x="0" y="0" width="108" height="%s" fill="url(#g%d)"/>'
                        % (L.get("sheen_h", 60), gi))
            gi += 1
            defs.append('<linearGradient id="g%d" x1="0" y1="0" x2="1" y2="1">'
                        '<stop offset="0" stop-color="#FFFFFF" stop-opacity="%s"/>'
                        '<stop offset="1" stop-color="#FFFFFF" stop-opacity="%s"/></linearGradient>'
                        % (gi, L.get("rim_tl", 0.33), L.get("rim_br", 0.08)))
            body.append('<rect x="1.6" y="1.6" width="104.8" height="104.8" rx="%s" fill="none" '
                        'stroke="url(#g%d)" stroke-width="2"/>' % (L.get("radius", 24), gi))
            gi += 1
            defs.append('<linearGradient id="g%d" x1="0" y1="0" x2="0" y2="1">'
                        '<stop offset="0" stop-color="#000000" stop-opacity="0"/>'
                        '<stop offset="1" stop-color="#000000" stop-opacity="%s"/></linearGradient>'
                        % (gi, L.get("inner", 0.16)))
            body.append('<rect x="2" y="88" width="104" height="18" fill="url(#g%d)"/>' % gi)
            gi += 1
        elif kind == "spec":
            defs.append('<filter id="soft%d" x="-40%%" y="-40%%" width="180%%" height="180%%">'
                        '<feGaussianBlur stdDeviation="%s"/></filter>' % (gi, L.get("sigma", 4)))
            body.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="#FFFFFF" '
                        'opacity="%s" filter="url(#soft%d)"/>'
                        % (L.get("cx", 40), L.get("cy", 34), L.get("rx", 22), L.get("ry", 12),
                           L.get("opacity", 0.28), gi))
            gi += 1
        else:
            fail("unknown art layer type %r in %s" % (kind, icon["name"]))
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="432" height="432" viewBox="0 0 108 108">'
           '<defs>%s</defs>%s</svg>' % ("".join(defs), "".join(body)))
    write(out_svg, svg)
    return svg


def rasterise(svg_path, out_webp):
    """SVG to a single 432px WebP, which is what a blurred or layered illustration needs."""
    proc = subprocess.run(["convert", "-background", "none", "-density", "384", svg_path,
                           "-resize", "432x432", "-define", "webp:lossless=true", out_webp],
                          capture_output=True, text=True)
    if proc.returncode != 0 or not os.path.exists(out_webp) or os.path.getsize(out_webp) < 512:
        fail("rasterise failed for %s: %s" % (os.path.basename(svg_path), proc.stderr.strip()[:200]))

def scaled_glyph(d, color, size=GLYPH_SIZE, alpha=None, glass=None, glass_color="#FFFFFF", ink=None):
    """Glyph on a translucent glass disc: two layers, which is what gives the set depth.

    Sized by the glyph's ink, not by its 24-unit box: most glyphs leave padding inside the box,
    so scaling the box put the ink at whatever fraction the source happened to have (0.46 on
    average, against a 0.67 target). ink is [x0,y0,x1,y1] in glyph units, from tools/ink.py.
    """
    if ink:
        span = max(ink[2] - ink[0], ink[3] - ink[1]) or 24.0
        scale = (INK_TARGET * CANVAS) / span
        icx, icy = (ink[0] + ink[2]) / 2.0, (ink[1] + ink[3]) / 2.0
        tx = CANVAS / 2.0 - icx * scale
        ty = CANVAS / 2.0 - icy * scale
    else:
        scale = size / 24.0
        tx = ty = (CANVAS - size) / 2.0
    glass_layer = ""
    if glass:
        glass_layer = (' <path android:pathData="%s" android:fillColor="%s"'
                       ' android:fillAlpha="%s" />' % (GLASS, glass_color, glass))
    inner = ('<vector xmlns:android="http://schemas.android.com/apk/res/android"'
             ' android:width="%ddp" android:height="%ddp"'
             ' android:viewportWidth="%d" android:viewportHeight="%d">'
             '%s'
             ' <group android:scaleX="%.6f" android:scaleY="%.6f"'
             ' android:translateX="%.4f" android:translateY="%.4f">'
             ' <path android:pathData="%s" android:fillColor="%s"%s />'
             ' </group> </vector>')
    fill_alpha = ' android:fillAlpha="%s"' % alpha if alpha is not None else ""
    return inner % (CANVAS, CANVAS, CANVAS, CANVAS, glass_layer, scale, scale, tx, ty, d, color, fill_alpha)


# --- numerals for the dynamic calendar test -------------------------------------------------
SEG = {
    "a": ((0.18, 0.08), (0.82, 0.08)),
    "b": ((0.82, 0.08), (0.82, 0.50)),
    "c": ((0.82, 0.50), (0.82, 0.92)),
    "d": ((0.18, 0.92), (0.82, 0.92)),
    "e": ((0.18, 0.50), (0.18, 0.92)),
    "f": ((0.18, 0.08), (0.18, 0.50)),
    "g": ((0.18, 0.50), (0.82, 0.50)),
}
DIGITS = {
    "0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc",
    "5": "afgcd", "6": "afgecd", "7": "abc", "8": "abcdefg", "9": "afgbcd",
}


def numeral_path(number):
    box = 42.0
    x0 = (CANVAS - box) / 2.0
    y0 = (CANVAS - box) / 2.0
    out = []
    for ch in str(number):
        for seg in DIGITS[ch]:
            (u1, v1), (u2, v2) = SEG[seg]
            out.append("M%.3f,%.3f L%.3f,%.3f" % (x0 + u1 * box, y0 + v1 * box,
                                                  x0 + u2 * box, y0 + v2 * box))
    return " ".join(out)


def expand(component):
    """Expand a component to the fully qualified ComponentInfo form."""
    raw = component
    if not raw.startswith("ComponentInfo{"):
        raw = "ComponentInfo{%s}" % raw
    m = re.match(r"^ComponentInfo\{([^/]+)/(.+)\}$", raw)
    if not m:
        fail("bad component string: %s" % component)
        return component
    pkg, cls = m.group(1), m.group(2)
    if cls.startswith("."):
        cls = pkg + cls
    elif "." not in cls:
        cls = pkg + "." + cls
    return "ComponentInfo{%s/%s}" % (pkg, cls)


FALLBACK_SCALE = "0.62"


def write_fallback_pngs(out_dir):
    """Tile, mask and highlight as PNGs at launcher-icon size (432px = 108dp at 4x)."""
    from PIL import Image, ImageDraw
    os.makedirs(out_dir, exist_ok=True)
    size = 432
    inset = int(size * 0.06)
    radius = int(size * 0.24)

    def gradient(top, bottom):
        grad = Image.new("RGBA", (1, size))
        for y in range(size):
            t = y / (size - 1)
            grad.putpixel((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)) + (255,))
        return grad.resize((size, size))

    shape = Image.new("L", (size, size), 0)
    ImageDraw.Draw(shape).rounded_rectangle([inset, inset, size - inset - 1, size - inset - 1],
                                            radius=radius, fill=255)

    tile = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    tile.paste(gradient((244, 245, 249), (214, 218, 228)), (0, 0), shape)
    tile.save(os.path.join(out_dir, "iconback.png"))

    mask = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mask.paste(Image.new("RGBA", (size, size), (255, 255, 255, 255)), (0, 0), shape)
    mask.save(os.path.join(out_dir, "iconmask.png"))

    upon = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gloss = Image.new("RGBA", (1, size))
    for y in range(size):
        a = int(70 * max(0.0, 1.0 - y / (size * 0.55)))
        gloss.putpixel((0, y), (255, 255, 255, a))
    upon.paste(gloss.resize((size, size)), (0, 0), shape)
    upon.save(os.path.join(out_dir, "iconupon.png"))


def name_hint(icon):
    return icon.get("name", "?")


def main():
    global fallback, PACK, DATA, RES, ASSETS
    fallback = "none"
    for arg in sys.argv[1:]:
        if arg.startswith("--fallback="):
            fallback = arg.split("=", 1)[1]
        elif arg.startswith("--pack="):
            PACK = arg.split("=", 1)[1]
            DATA = os.path.join(ROOT, "tools", "data", "%s.json" % PACK)
            # each style pack owns its own flavour source set
            RES = os.path.join(ROOT, "app", "src", PACK, "res")
            ASSETS = os.path.join(ROOT, "app", "src", PACK, "assets")
    if fallback not in ("tile", "none"):
        print("unknown fallback mode: %s" % fallback)
        return 2
    data = json.loads(read(DATA))
    pack = data["pack"]
    icons = data["icons"]
    # a style pack can expose its whole palette as one switch, so a look change is one value
    # alternates stay off until the owner asks for them: one flag, then a regenerate
    for icon in icons:
        alt = data.get("alternates", {}).get(icon["name"])
        if alt and alt.get("enabled"):
            icon["glyph"] = alt["glyph"]
    if "palettes" in data and "contrast" in data:
        table = data["palettes"][data["contrast"]]
        for icon in icons:
            if icon["name"] in table:
                top, bottom, glyph = table[icon["name"]]
                icon["palette"] = [top, bottom]
                icon["glyphColor"] = glyph
                icon["glassColor"] = glyph

    # coverage gate: with coverage "full", every launchable component on the device must be mapped,
    # and nothing may be mapped that is not on the device.
    device_file = os.path.join(ROOT, "tools", "data", "device-components.txt")
    if data.get("coverage") == "full" and os.path.exists(device_file):
        device = [c.strip() for c in read(device_file).splitlines() if c.strip()]
        mapped = set()
        for icon in icons:
            for comp in icon["components"]:
                mapped.add(expand(comp))
        missing = [c for c in device if expand(c) not in mapped]
        extra = [c for c in mapped if c not in set(expand(c) for c in device)]
        for c in missing:
            fail("device component has no icon: %s" % c)
        for c in extra:
            fail("icon maps a component the device does not have: %s" % c)

    seen = {}
    for icon in icons:
        for comp in icon["components"]:
            full = expand(comp)
            if full in seen:
                fail("duplicate component %s (%s and %s)" % (full, seen[full], icon["name"]))
            seen[full] = icon["name"]

    drawable_dir = os.path.join(RES, "drawable")
    for stale in os.listdir(drawable_dir) if os.path.isdir(drawable_dir) else []:
        if stale.endswith(".xml"):
            victim = os.path.join(drawable_dir, stale)
            if os.path.exists(victim):
                os.remove(victim)

    shipped = []
    rows = []
    for icon in icons:
        name = icon["name"]
        if icon.get("art") and not icon.get("glyph"):
            fail("illustrated icon %s has no glyph for its monochrome layer" % name_hint(icon))
            continue
        d = glyph_path_data(os.path.join(GLYPHS, icon["glyph"]))
        if d is None:
            continue
        top, bottom = icon["palette"]
        write(os.path.join(drawable_dir, "%s_bg.xml" % name),
              vector("M0,0h108v108h-108z", gradient=(top, bottom),
                     extra=[("M-30,122a84,84 0 1,0 168,0a84,84 0 1,0 -168,0",
                             icon.get("glassColor", "#FFFFFF"), icon.get("fieldAlpha", "0.07"))]))
        write(os.path.join(drawable_dir, "%s_gloss.xml" % name),
              vector("M0,0h108v108h-108z", gradient=("#59FFFFFF", "#00FFFFFF")))
        if icon.get("dynamicCalendar"):
            for day in range(1, 32):
                nd = numeral_path(day)
                write(os.path.join(drawable_dir, "calendar_%d_fg.xml" % day),
                      vector(nd, stroke=icon["glyphColor"], stroke_width="6.4"))
                write(os.path.join(drawable_dir, "calendar_%d.xml" % day),
                      adaptive("%s_bg" % name, "calendar_%d_fg" % day, "calendar_%d_fg" % day))
        gsize = icon.get("glyphSize", GLYPH_SIZE)
        if icon.get("dynamicClockHands"):
            # hands are drawn from the centre upward; the launcher rotates each layer
            write(os.path.join(drawable_dir, "clock_hour.xml"),
                  vector("M54,54 L54,33", stroke="#FFFFFF", stroke_width="7"))
            write(os.path.join(drawable_dir, "clock_minute.xml"),
                  vector("M54,54 L54,25", stroke="#FFFFFF", stroke_width="5"))
            write(os.path.join(drawable_dir, "clock_second.xml"),
                  vector("M54,54 L54,21", stroke=icon["glyphColor"], stroke_width="2.5"))
            write(os.path.join(drawable_dir, "clock_face.xml"),
                  vector("M54,22a32,32 0 1,0 0.01,0", stroke="#FFFFFF", stroke_width="3"))
            write(os.path.join(drawable_dir, "clock_fg_layer.xml"),
                  layer_list([("clock_hour", "0", "360"), ("clock_minute", "0", "360"),
                              ("clock_second", "0", "360")], "clock_face"))
            write(os.path.join(drawable_dir, "%s_fg.xml" % name), layer_list(
                [("clock_hour", "0", "360"), ("clock_minute", "0", "360"),
                 ("clock_second", "0", "360")], None if icon.get("art") else "clock_face"))
        else:
            write(os.path.join(drawable_dir, "%s_fg.xml" % name),
                  scaled_glyph(d, icon["glyphColor"], size=gsize, ink=ink_box(icon),
                               glass=icon.get("glassAlpha", "0.14"),
                               glass_color=icon.get("glassColor", "#FFFFFF")))
        if icon.get("art"):
            art_dir = os.path.join(ROOT, "app", "src", PACK, "art")
            os.makedirs(art_dir, exist_ok=True)
            os.makedirs(os.path.join(RES, "drawable-xxxhdpi"), exist_ok=True)
            svg_path = os.path.join(art_dir, "%s.svg" % name)
            compose_art(icon, svg_path)
            if data.get("vectorArt"):
                if name == "clock":
                    # launcher contract: the dial art is the adaptive background and the
                    # foreground must stay the three-hand layer-list it animates
                    write(os.path.join(drawable_dir, "clock_bg.xml"),
                          vector_art.layers_to_vector(icon["art"]["layers"], name))
                else:
                    write(os.path.join(drawable_dir, "%s_illustration.xml" % name),
                          vector_art.layers_to_vector(icon["art"]["layers"], name))
            else:
                rasterise(svg_path, os.path.join(RES, "drawable-xxxhdpi", "%s_illustration.webp" % name))
        write(os.path.join(drawable_dir, "%s_mono.xml" % name),
              scaled_glyph(d, "#000000", ink=ink_box(icon)))
        if icon.get("probe"):
            fg = "%s_illustration" % name if (icon.get("art") and name != "clock") else "%s_fg" % name
            write(os.path.join(drawable_dir, "%s.xml" % name), adaptive("%s_bg" % name, fg, "%s_mono" % name))
            shipped.append(name)
        rows.append((name, icon["label"], "shipped" if icon.get("probe") else "data only",
                     ", ".join(expand(c) for c in icon["components"])))

    # generated-icon fallback set: raster PNGs the size of a launcher icon, because launchers
    # size the composite from these drawables and a vector's intrinsic size is not reliable here
    if fallback == "tile":
        write_fallback_pngs(os.path.join(RES, "drawable-xxxhdpi"))
    else:
        stale = os.path.join(RES, "drawable-xxxhdpi")
        if os.path.isdir(stale):
            for f in os.listdir(stale):
                if f.startswith(("iconback", "iconmask", "iconupon")):
                    os.remove(os.path.join(stale, f))

    # pack launcher icon
    write(os.path.join(drawable_dir, "pack_icon_bg.xml"), vector("M0,0h108v108h-108z", gradient=("#8FA7C6", "#2E4257")))
    write(os.path.join(drawable_dir, "pack_icon_fg.xml"),
          vector("M32,54a22,22 0 1,0 44,0a22,22 0 1,0 -44,0", stroke="#FFFFFF", stroke_width="8"))
    write(os.path.join(RES, "mipmap-anydpi-v26", "ic_launcher.xml"),
          adaptive("pack_icon_bg", "pack_icon_fg", "pack_icon_fg"))

    # appfilter + drawable index
    af = ['<?xml version="1.0" encoding="utf-8"?>', "<resources>"]
    if fallback == "tile":
        af += ['    <scale factor="%s" />' % FALLBACK_SCALE,
               '    <iconback img1="iconback" />',
               '    <iconmask img1="iconmask" />',
               '    <iconupon img1="iconupon" />']
    for icon in icons:
        if not icon.get("probe"):
            continue
        for comp in icon["components"]:
            af.append('    <item component="%s" drawable="%s" />' % (expand(comp), icon["name"]))
        if icon.get("dynamicCalendar"):
            for comp in icon["components"]:
                af.append('    <calendar component="%s" prefix="calendar_" />' % expand(comp))
        gsize = icon.get("glyphSize", GLYPH_SIZE)
        if icon.get("dynamicClockHands"):
            af.append('    <dynamic-clock defaultHour="10" defaultMinute="10" defaultSecond="30"'
                      ' drawable="clock" hourLayerIndex="0" minuteLayerIndex="1" secondLayerIndex="2" />')
    af.append("</resources>")
    appfilter = "\n".join(af) + "\n"
    write(os.path.join(RES, "xml", "appfilter.xml"), appfilter)
    write(os.path.join(ASSETS, "appfilter.xml"), appfilter)

    dw = ['<?xml version="1.0" encoding="utf-8"?>', "<resources>", '    <category title="Probe" />']
    for icon in icons:
        if icon.get("probe"):
            dw.append('    <item drawable="%s" />' % icon["name"])
    dw.append("</resources>")
    write(os.path.join(RES, "xml", "drawable.xml"), "\n".join(dw) + "\n")

    write(os.path.join(RES, "values", "icon_index.xml"),
          '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <string-array name="icon_names">\n'
          + "".join('        <item>%s</item>\n' % n for n in shipped)
          + "    </string-array>\n</resources>\n")

    # every drawable named in appfilter must exist on disk
    def resource_exists(name):
        for d in os.listdir(RES):
            if d == "drawable" or d.startswith("drawable-"):
                for ext in (".xml", ".png", ".webp"):
                    if os.path.exists(os.path.join(RES, d, name + ext)):
                        return True
        return False

    for m in re.finditer(r'drawable="([^"]+)"', appfilter):
        if not resource_exists(m.group(1)):
            fail("appfilter names %s but no drawable resource matches it" % m.group(1))
    for m in re.finditer(r'img1="([^"]+)"', appfilter):
        if not resource_exists(m.group(1)):
            fail("appfilter names %s but no drawable resource matches it" % m.group(1))
    cal = [i for i in icons if i.get("dynamicCalendar") and i.get("probe")]
    for icon in cal:
        for day in range(1, 32):
            if not os.path.exists(os.path.join(drawable_dir, "calendar_%d.xml" % day)):
                fail("dynamic calendar is missing calendar_%d" % day)

    # coverage report
    lines = ["# Coverage — %s" % pack, "",
             "Generated by tools/generate.py. Do not edit by hand.", "",
             "| Icon | Label | In probe APK | Components |", "| --- | --- | --- | --- |"]
    for name, label, state, comps in rows:
        lines.append("| %s | %s | %s | %s |" % (name, label, state, comps))
    lines += ["", "Dynamic calendar entries: %d of 31 day drawables present."
              % (31 if cal else 0), ""]
    write(os.path.join(DOCS, "COVERAGE.md"), "\n".join(lines))

    if errors:
        print("FAILED:")
        for e in errors:
            print("  - %s" % e)
        return 1
    print("generated %d shipped icons, %d glyphs total, fallback=%s" % (len(shipped), len(icons), fallback))
    return 0


def layer_list(hands, face):
    """RotateDrawable layers plus the face, for a launcher-animated clock."""
    parts = ['<?xml version="1.0" encoding="utf-8"?>',
             '<layer-list xmlns:android="http://schemas.android.com/apk/res/android">']
    for name, start, end in hands:
        parts.append('    <item>')
        parts.append('        <rotate android:drawable="@drawable/%s"' % name)
        parts.append('            android:fromDegrees="%s" android:toDegrees="%s"' % (start, end))
        parts.append('            android:pivotX="50%" android:pivotY="50%" />')
        parts.append('    </item>')
    if face:
        parts.append('    <item android:drawable="@drawable/%s" />' % face)
    parts.append('</layer-list>')
    return "\n".join(parts) + "\n"


def adaptive(bg, fg, mono):
    return ('<?xml version="1.0" encoding="utf-8"?>\n'
            '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
            '    <background android:drawable="@drawable/%s" />\n'
            '    <foreground android:drawable="@drawable/%s" />\n'
            '    <monochrome android:drawable="@drawable/%s" />\n'
            '</adaptive-icon>\n' % (bg, fg, mono))


if __name__ == "__main__":
    sys.exit(main())
