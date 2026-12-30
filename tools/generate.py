#!/usr/bin/env python3
"""Deterministic icon pipeline.

Takes tools/glyphs/*.svg plus tools/data/icons.json and emits every Android asset the
pack needs: adaptive icon XML, background/foreground/monochrome layers, appfilter.xml,
drawable.xml, the in-app icon index and the coverage report.

Adding an icon or a style is a data change. The script fails on duplicate components,
missing glyphs or drawables, and unsupported SVG features.
"""
import json
import os
import re
import shutil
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


def scaled_glyph(d, color, size=GLYPH_SIZE, alpha=None, glass=None, glass_color="#FFFFFF"):
    """Glyph on a translucent glass disc: two layers, which is what gives the set depth."""
    scale = size / 24.0
    tx = (CANVAS - size) / 2.0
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
    return inner % (CANVAS, CANVAS, CANVAS, CANVAS, glass_layer, scale, scale, tx, tx, d, color, fill_alpha)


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
    if "palettes" in data and "contrast" in data:
        table = data["palettes"][data["contrast"]]
        for icon in icons:
            if icon["name"] in table:
                top, bottom, glyph = table[icon["name"]]
                icon["palette"] = [top, bottom]
                icon["glyphColor"] = glyph
                icon["glassColor"] = glyph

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
            os.remove(os.path.join(drawable_dir, stale))

    shipped = []
    rows = []
    for icon in icons:
        name = icon["name"]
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
                 ("clock_second", "0", "360")], "clock_face"))
        else:
            write(os.path.join(drawable_dir, "%s_fg.xml" % name),
                  scaled_glyph(d, icon["glyphColor"], size=gsize,
                               glass=icon.get("glassAlpha", "0.14"),
                               glass_color=icon.get("glassColor", "#FFFFFF")))
        write(os.path.join(drawable_dir, "%s_mono.xml" % name),
              scaled_glyph(d, "#000000"))
        if icon.get("probe"):
            write(os.path.join(drawable_dir, "%s.xml" % name), adaptive("%s_bg" % name, "%s_fg" % name, "%s_mono" % name))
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
