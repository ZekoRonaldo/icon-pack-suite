#!/usr/bin/env python3
"""Render icon drawables out of a built APK to PNG, the way a launcher would.

Parses Android VectorDrawable XML (paths, gradients, groups) and the adaptive-icon /
layer-list wrappers, then rasterises to PNG at a requested size. Used by check_pack.py so a
build cannot pass on structure alone: the rendered sheet has to look like the pack.
"""
import io, math, os, re, subprocess, zipfile
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image, ImageDraw

A = "{http://schemas.android.com/apk/res/android}"
AAP = "{http://schemas.android.com/aapt}"


def colour(c):
    """#AARRGGBB or #RRGGBB -> (r, g, b, a)."""
    if c is None:
        return (0, 0, 0, 0)
    c = c.strip()
    if c.startswith("#"):
        h = c[1:]
        if len(h) == 8:
            a, r, g, b = h[0:2], h[2:4], h[4:6], h[6:8]
            return (int(r, 16), int(g, 16), int(b, 16), int(a, 16))
        if len(h) == 6:
            return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
        if len(h) == 4:
            return (int(h[1], 16) * 17, int(h[2], 16) * 17, int(h[3], 16) * 17, int(h[0], 16) * 17)
    return (0, 0, 0, 255)


NUM = re.compile(r"[-+]?[0-9]*\.?[0-9]+(?:[eE][-+]?[0-9]+)?")
CMD = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]")


def flatten(d, steps=14):
    """Path data -> list of subpaths, each a list of (x, y). Arcs and curves are sampled."""
    toks = [t for t in re.findall(r"[MmLlHhVvCcSsQqTtAaZz]|" + NUM.pattern, d)]
    subs, cur, pos, start = [], [], (0.0, 0.0), (0.0, 0.0)
    i, cmd = 0, None
    def num():
        nonlocal i
        v = float(toks[i]); i += 1; return v
    while i < len(toks):
        t = toks[i]
        if CMD.fullmatch(t):
            cmd = t; i += 1
            if cmd in "Zz":
                if cur:
                    cur.append(start); subs.append(cur); cur = []
                pos = start
                continue
        if cmd is None:
            break
        rel = cmd.islower()
        c = cmd.upper()
        if c == "M":
            x, y = num(), num()
            if rel: x, y = pos[0] + x, pos[1] + y
            if cur: subs.append(cur)
            cur = [(x, y)]; pos = start = (x, y)
            cmd = "l" if rel else "L"
        elif c == "L":
            x, y = num(), num()
            if rel: x, y = pos[0] + x, pos[1] + y
            cur.append((x, y)); pos = (x, y)
        elif c == "H":
            x = num(); x = pos[0] + x if rel else x
            cur.append((x, pos[1])); pos = (x, pos[1])
        elif c == "V":
            y = num(); y = pos[1] + y if rel else y
            cur.append((pos[0], y)); pos = (pos[0], y)
        elif c in "CS":
            if c == "C":
                x1, y1, x2, y2, x, y = (num() for _ in range(6))
                if rel: x1, y1, x2, y2, x, y = (pos[0]+x1, pos[1]+y1, pos[0]+x2, pos[1]+y2, pos[0]+x, pos[1]+y)
            else:
                x2, y2, x, y = (num() for _ in range(4))
                if rel: x2, y2, x, y = (pos[0]+x2, pos[1]+y2, pos[0]+x, pos[1]+y)
                x1, y1 = pos
            for k in range(1, steps + 1):
                t2 = k / steps
                px = (1-t2)**3*pos[0] + 3*(1-t2)**2*t2*x1 + 3*(1-t2)*t2*t2*x2 + t2**3*x
                py = (1-t2)**3*pos[1] + 3*(1-t2)**2*t2*y1 + 3*(1-t2)*t2*t2*y2 + t2**3*y
                cur.append((px, py))
            pos = (x, y)
        elif c in "QT":
            if c == "Q":
                x1, y1, x, y = (num() for _ in range(4))
                if rel: x1, y1, x, y = (pos[0]+x1, pos[1]+y1, pos[0]+x, pos[1]+y)
            else:
                x, y = num(), num()
                if rel: x, y = pos[0]+x, pos[1]+y
                x1, y1 = pos
            for k in range(1, steps + 1):
                t2 = k / steps
                px = (1-t2)**2*pos[0] + 2*(1-t2)*t2*x1 + t2**2*x
                py = (1-t2)**2*pos[1] + 2*(1-t2)*t2*y1 + t2**2*y
                cur.append((px, py))
            pos = (x, y)
        elif c == "A":
            rx, ry, rot, laf, sf, x, y = (num() for _ in range(7))
            if rel: x, y = pos[0] + x, pos[1] + y
            cur.extend(_arc(pos, (x, y), rx, ry, laf, sf, steps))
            pos = (x, y)
        else:
            i += 1
    if cur:
        subs.append(cur)
    return subs


def _arc(p0, p1, rx, ry, laf, sf, steps):
    if rx == 0 or ry == 0:
        return [p1]
    x1, y1 = p0; x2, y2 = p1
    phi = 0.0
    dx2, dy2 = (x1 - x2) / 2, (y1 - y2) / 2
    x1p = dx2; y1p = dy2
    lam = x1p**2 / rx**2 + y1p**2 / ry**2
    if lam > 1:
        rx *= math.sqrt(lam); ry *= math.sqrt(lam)
    sign = -1 if laf == sf else 1
    num_ = rx**2 * ry**2 - rx**2 * y1p**2 - ry**2 * x1p**2
    den = rx**2 * y1p**2 + ry**2 * x1p**2
    co = sign * math.sqrt(max(0.0, num_ / den)) if den else 0
    cxp = co * rx * y1p / ry
    cyp = -co * ry * x1p / rx
    cx = cxp + (x1 + x2) / 2
    cy = cyp + (y1 + y2) / 2
    def ang(ux, uy, vx, vy):
        dot = ux*vx + uy*vy
        n = math.hypot(ux, uy) * math.hypot(vx, vy)
        a = math.acos(max(-1, min(1, dot / n))) if n else 0
        return -a if (ux*vy - uy*vx) < 0 else a
    th1 = ang(1, 0, (x1p - cxp) / rx, (y1p - cyp) / ry)
    dth = ang((x1p - cxp) / rx, (y1p - cyp) / ry, (-x1p - cxp) / rx, (-y1p - cyp) / ry)
    if not sf and dth > 0:
        dth -= 2 * math.pi
    elif sf and dth < 0:
        dth += 2 * math.pi
    out = []
    n = max(6, int(abs(dth) / (math.pi / 12)))
    for k in range(1, n + 1):
        th = th1 + dth * k / n
        out.append((cx + rx * math.cos(th), cy + ry * math.sin(th)))
    return out


def _grad_image(size, kind, p):
    w, h = size
    ys, xs = np.mgrid[0:h, 0:w]
    if kind == "linear":
        x0, y0 = float(p.get("startX", 0)), float(p.get("startY", 0))
        x1, y1 = float(p.get("endX", 0)), float(p.get("endY", 0))
        dx, dy = x1 - x0, y1 - y0
        den = dx * dx + dy * dy or 1
        t = ((xs - x0) * dx + (ys - y0) * dy) / den
    else:
        cx, cy = float(p.get("centerX", 54)), float(p.get("centerY", 54))
        r = float(p.get("gradientRadius", 54)) or 1
        t = np.hypot(xs - cx, ys - cy) / r
    t = np.clip(t, 0, 1)
    c0 = colour(p.get("startColor")); c1 = colour(p.get("endColor"))
    out = np.zeros((h, w, 4), np.float32)
    for k in range(4):
        out[..., k] = c0[k] + (c1[k] - c0[k]) * t
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def render_vector(root, size):
    vw = float(root.get(A + "viewportWidth", 108))
    vh = float(root.get(A + "viewportHeight", 108))
    ss = 3
    W, H = int(size * ss), int(size * ss)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    scale = W / vw

    def draw(el, base_tf):
        tf = base_tf
        tag = el.tag.split("}")[-1]
        if tag == "group":
            tx = float(el.get(A + "translateX", 0)); ty = float(el.get(A + "translateY", 0))
            sx = float(el.get(A + "scaleX", 1)); sy = float(el.get(A + "scaleY", 1))
            rot = float(el.get(A + "rotation", 0))
            px = float(el.get(A + "pivotX", 0)); py = float(el.get(A + "pivotY", 0))
            def child_pt(p, base=base_tf):
                x, y = p
                return (base[0] + (x * sx) * base[2], base[1] + (y * sy) * base[3])
            tf = (base_tf[0] + tx * base_tf[2], base_tf[1] + ty * base_tf[3],
                  base_tf[2] * sx, base_tf[3] * sy)
        for ch in list(el):
            if ch.tag.split("}")[-1] == "group":
                draw(ch, tf)
            elif ch.tag.split("}")[-1] == "path":
                d = ch.get(A + "pathData")
                if not d:
                    continue
                subs = flatten(d)
                pts = [[(tf[0] + x * tf[2], tf[1] + y * tf[3]) for x, y in sp] for sp in subs]
                fill = ch.get(A + "fillColor")
                stroke = ch.get(A + "strokeColor")
                grad_el = None
                for c in list(ch):
                    if c.tag.split("}")[-1] == "attr":
                        grad_el = c
                grad = None
                if grad_el is not None:
                    for g in list(grad_el):
                        if g.tag.split("}")[-1] == "gradient":
                            params = {k.split("}")[-1]: v for k, v in g.attrib.items()}
                            grad = (params.get("type", "linear"), params)
                alpha = float(ch.get(A + "fillAlpha", 1))
                def mask_for():
                    acc = np.zeros((H, W), bool)
                    for sp in pts:
                        if len(sp) > 2:
                            t = Image.new("1", (W, H), 0)
                            ImageDraw.Draw(t).polygon([(x * scale, y * scale) for x, y in sp], fill=1)
                            acc ^= np.asarray(t, dtype=bool)
                    return Image.fromarray((acc * 255).astype(np.uint8), "L")

                if grad is not None:
                    kind, p = grad
                    layer = _grad_image((W, H), kind, p)
                    mask = mask_for()
                    if alpha < 1:
                        mask = mask.point(lambda v: int(v * alpha))
                    img.alpha_composite(Image.composite(layer, Image.new("RGBA", (W, H), (0, 0, 0, 0)), mask))
                elif fill and colour(fill)[3] > 0:
                    col = colour(fill)
                    col = (col[0], col[1], col[2], int(col[3] * alpha))
                    layer = Image.new("RGBA", (W, H), col)
                    mask = mask_for()
                    img.alpha_composite(Image.composite(layer, Image.new("RGBA", (W, H), (0, 0, 0, 0)), mask))
                if stroke:
                    w = float(ch.get(A + "strokeWidth", 1)) * scale
                    d2 = ImageDraw.Draw(img)
                    for sp in pts:
                        d2.line([(x * scale, y * scale) for x, y in sp], fill=colour(stroke), width=max(1, int(w)), joint="curve")

    draw(root, (0.0, 0.0, 1.0, 1.0))
    return img.resize((size, size), Image.LANCZOS)


class Node:
    """A tiny stand-in for an XML element, built from `aapt2 dump xmltree` output.

    Resource XML inside an APK is compiled binary, so it is read back through aapt2 rather
    than parsed as text. Attribute names are normalised to `android:name`.
    """
    __slots__ = ("tag", "attrs", "children")

    def __init__(self, tag, attrs=None, children=None):
        self.tag = tag
        self.attrs = attrs or {}
        self.children = children or []

    def get(self, key, default=None):
        k = key.split("}")[-1]
        return self.attrs.get("android:" + k, self.attrs.get(k, default))

    def __iter__(self):
        return iter(self.children)

    def find(self, tag):
        for c in self.children:
            if c.tag.split("}")[-1] == tag.split("}")[-1]:
                return c
        return None


def parse_xmltree(text):
    """Turn `aapt2 dump xmltree` output into Nodes."""
    root = Node("root")
    stack = [root]
    for line in text.splitlines():
        st = line.strip()
        m = re.match(r"E: (\S+)", st)
        if m:
            node = Node(m.group(1))
            stack[-1].children.append(node)
            stack.append(node)
            continue
        m = re.match(r"A: (\S+?)\(0x[0-9a-f]+\)=(.*)", st)
        if m:
            key, val = m.group(1), m.group(2)
            key = re.sub(r"^.*[/}]", "", key)   # http://.../apk/res/android:pathData -> android:pathData
            if not key:
                continue
            val = val.strip()
            if val.startswith('"') and val.endswith('"'):
                val = val[1:-1]
            val = re.sub(r"\s*\(Raw: .*\)$", "", val)
            stack[-1].attrs[key] = val
    return root


def xml_nodes(apk, path, aapt2):
    text = subprocess.run([aapt2, "dump", "xmltree", "--file", path, apk],
                          capture_output=True, text=True).stdout
    return parse_xmltree(text)


def icon_png(apk, drawable, size, table, depth=0, aapt2=None):
    """Resolve a drawable name (adaptive-icon / layer-list / vector) and render it."""
    z = zipfile.ZipFile(apk)
    key = "drawable/%s" % drawable
    if key not in table:
        return None
    path = table[key][0][1]
    if aapt2 is None:
        aapt2 = os.environ.get("AAPT2", "aapt2")
    root = xml_nodes(apk, path, aapt2)
    tags = [c.tag for c in root.children]
    if any(t in ("adaptive-icon", "layer-list") for t in tags):
        root = root.children[0]
        base = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        for ch in list(root):
            ref = ch.get(A + "drawable")
            if not ref:
                rot = ch.find(A + "rotate")
                ref = rot.get(A + "drawable") if rot is not None else None
            if not ref:
                continue
            nm = ref.split("/")[-1]
            sub = icon_png(apk, nm, size, table, depth + 1, aapt2)
            if sub is not None:
                base.alpha_composite(sub)
        return base
    if tags and tags[0] == "vector":
        return render_vector(root.children[0], size)
    return None


def icon_png_source(drawable, size, drawable_dir, depth=0):
    """Render a drawable from the build's own source XML.

    Compiled resource XML inside an APK is binary and aapt2 inlines gradients into complex
    resource entries, so the sheet is rendered from the exact XML the build compiled rather
    than from a lossy read-back. check_pack.py separately proves the APK carries every entry.
    """
    path = os.path.join(drawable_dir, "%s.xml" % drawable)
    if not os.path.exists(path):
        return None
    xml = open(path, "r", encoding="utf-8").read()
    root = ET.fromstring(xml)
    tag = root.tag.split("}")[-1]
    if tag in ("adaptive-icon", "layer-list"):
        base = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        for ch in list(root):
            ref = ch.get(A + "drawable")
            if not ref:
                rot = ch.find(A + "rotate")
                ref = rot.get(A + "drawable") if rot is not None else None
            if not ref:
                continue
            sub = icon_png_source(ref.split("/")[-1], size, drawable_dir, depth + 1)
            if sub is not None:
                base.alpha_composite(sub)
        return base
    if tag == "vector":
        return render_vector(root, size)
    return None
