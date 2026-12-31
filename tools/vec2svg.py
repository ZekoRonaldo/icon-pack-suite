#!/usr/bin/env python3
"""Mechanical VectorDrawable -> SVG conversion, for rendering with a real SVG rasteriser.

No cleverness: same viewport, same paths, same gradients, same strokes. Android colours are
#AARRGGBB and SVG wants fill + fill-opacity, so the alpha is split out.
"""
import re
import xml.etree.ElementTree as ET

A = "{http://schemas.android.com/apk/res/android}"
AAP = "{http://schemas.android.com/aapt}"


def split_colour(c):
    c = (c or "#00000000").strip()
    if not c.startswith("#"):
        return c, 1.0
    h = c[1:]
    if len(h) == 8:
        return "#" + h[2:], int(h[0:2], 16) / 255.0
    if len(h) == 6:
        return "#" + h, 1.0
    if len(h) == 4:
        return "#" + h[1] * 2 + h[2] * 2 + h[3] * 2, int(h[0], 16) / 15.0
    return c, 1.0


def convert(xml_text, size=96, size2=None):
    root = ET.fromstring(xml_text)
    vw = float(root.get(A + "viewportWidth", 108))
    vh = float(root.get(A + "viewportHeight", 108))
    h = size2 or size
    defs, body, n = [], [], [0]

    def grad(el, kind):
        n[0] += 1
        gid = "g%d" % n[0]
        c0, a0 = split_colour(el.get(A + "startColor"))
        c1, a1 = split_colour(el.get(A + "endColor"))
        if kind == "linear":
            defs.append('<linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="%s" y1="%s" x2="%s" y2="%s">'
                        '<stop offset="0" stop-color="%s" stop-opacity="%.3f"/>'
                        '<stop offset="1" stop-color="%s" stop-opacity="%.3f"/></linearGradient>'
                        % (gid, el.get(A + "startX", 0), el.get(A + "startY", 0),
                           el.get(A + "endX", 0), el.get(A + "endY", 0), c0, a0, c1, a1))
        else:
            defs.append('<radialGradient id="%s" gradientUnits="userSpaceOnUse" cx="%s" cy="%s" r="%s">'
                        '<stop offset="0" stop-color="%s" stop-opacity="%.3f"/>'
                        '<stop offset="1" stop-color="%s" stop-opacity="%.3f"/></radialGradient>'
                        % (gid, el.get(A + "centerX", 54), el.get(A + "centerY", 54),
                           el.get(A + "gradientRadius", 54), c0, a0, c1, a1))
        return "url(#%s)" % gid

    def walk(el, tf=""):
        tag = el.tag.split("}")[-1]
        if tag == "group":
            tx = el.get(A + "translateX", "0"); ty = el.get(A + "translateY", "0")
            sx = el.get(A + "scaleX", "1"); sy = el.get(A + "scaleY", "1")
            rot = el.get(A + "rotation", "0"); px = el.get(A + "pivotX", "0"); py = el.get(A + "pivotY", "0")
            t = "translate(%s,%s) rotate(%s,%s,%s) scale(%s,%s)" % (tx, ty, rot, px, py, sx, sy)
            for c in list(el):
                walk(c, (tf + " " + t).strip())
            return
        if tag != "path":
            return
        d = el.get(A + "pathData")
        if not d:
            return
        attrs = ['d="%s"' % d]
        fill = el.get(A + "fillColor")
        grad_el = None
        for c in list(el):
            if c.tag.split("}")[-1] == "attr":
                grad_el = c
        grad = None
        if grad_el is not None:
            for g in list(grad_el):
                if g.tag.split("}")[-1] == "gradient":
                    grad = (g.get(A + "type", "linear"), g)
        if grad:
            attrs.append('fill="%s"' % grad_(grad))
        elif fill:
            c, a = split_colour(fill)
            attrs.append('fill="%s"' % c)
            attrs.append('fill-opacity="%.3f"' % a)
        else:
            attrs.append('fill="none"')
        stroke = el.get(A + "strokeColor")
        if stroke:
            c, a = split_colour(stroke)
            attrs.append('stroke="%s"' % c)
            attrs.append('stroke-opacity="%.3f"' % a)
            attrs.append('stroke-width="%s"' % el.get(A + "strokeWidth", 1))
        fa = el.get(A + "fillAlpha")
        if fa:
            # fillAlpha multiplies whatever the fill already carried; never emit a second
            # fill-opacity attribute, which makes the SVG invalid and the rasteriser refuse it
            if any(a.startswith("fill-opacity=") for a in attrs):
                attrs = [a for a in attrs if not a.startswith("fill-opacity=")]
                c, a0 = split_colour(fill) if fill else ("#000000", 1.0)
                attrs.append('fill-opacity="%.3f"' % (a0 * float(fa)))
            else:
                attrs.append('fill-opacity="%s"' % fa)
        body.append('<path %s%s/>' % (" ".join(attrs), (' transform="%s"' % tf) if tf else ""))

    def grad_(g):
        kind, el = g
        return grad(el, kind)

    for c in list(root):
        walk(c)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %g %g">'
            '<defs>%s</defs>%s</svg>' % (size, h, vw, vh, "".join(defs), "".join(body)))
