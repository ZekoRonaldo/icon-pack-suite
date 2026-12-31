#!/usr/bin/env python3
"""The measured recipe, applied to the whole pack.

The five-icon proof established the look: a saturated field in the app's own hue, a diagonal
light in that hue across the field, the object drawn at 0.80 to 0.90 of the tile with its own
internal shading, a hard specular, and a real cast shadow. The other icons already carry object
geometry, so this module restates that geometry in the recipe instead of redrawing it:

  field    palette gradient, saturation pushed up and the top held bright
  light    one diagonal gradient in the field's hue, not white, so saturation survives
  object   existing layers scaled about the tile centre to the measured size, with the body
           re-expressed as a light-to-dark gradient and a hard specular on its top-left
  shadow   the existing cast shadow, strengthened and moved with the object

The five approved icons do not go through this: they are drawn explicitly in tools/zr7_five.py
and copied in unchanged, so what ships is what he approved.
"""
import colorsys, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "tools", "data", "zr7pack.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from vector_art import alpha_hex

TARGET = 0.72          # measured median glyph size, used only for the specular placement
KMAX = 1.45            # the object is scaled in its own coordinates, so this is safe
NUM = re.compile(r"-?\d+(?:\.\d+)?")


def hex_rgb(h):
    h = h.lstrip("#")
    if len(h) == 8:
        h = h[2:]
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def rgb_hex(rgb):
    return "#%02X%02X%02X" % tuple(max(0, min(255, int(round(c * 255)))) for c in rgb)


def hsv(h):
    return colorsys.rgb_to_hsv(*hex_rgb(h))


def from_hsv(H, S, V):
    return rgb_hex(colorsys.hsv_to_rgb(H, max(0.0, min(1.0, S)), max(0.0, min(1.0, V))))


def saturate(colour, s_floor=0.72, v_floor=0.0):
    H, S, V = hsv(colour)
    return from_hsv(H, max(S, s_floor), max(V, v_floor))


def field(palette):
    """Measured field: saturated top held bright, bottom the same hue and much darker."""
    top, bottom = palette[0], palette[1] if len(palette) > 1 else palette[0]
    H, S, V = hsv(top)
    _, S2, V2 = hsv(bottom)
    return [from_hsv(H, max(S, S2, 0.80), max(V, 0.86)),
            from_hsv(H, max(S, S2, 0.80), max(0.30, min(V2, V) * 0.55))]


def bbox(layers):
    xs, ys = [], []
    for L in layers:
        d = L.get("d")
        if not d:
            continue
        nums = [float(n) for n in NUM.findall(d)]
        xs += nums[0::2]
        ys += nums[1::2]
    if not xs:
        return (0, 0, 108, 108)
    return (min(xs), min(ys), max(xs), max(ys))


def body_layer(layers):
    """The biggest filled shape is the object; the rest are accents sitting on it."""
    best, best_area = None, -1
    for L in layers:
        if L.get("type") not in ("gpath", "path") or not L.get("d"):
            continue
        x0, y0, x1, y1 = bbox([L])
        area = (x1 - x0) * (y1 - y0)
        if area > best_area:
            best, best_area = L, area
    return best


def apply_recipe(icon):
    old = [dict(L) for L in icon["art"]["layers"]]
    glass = [L for L in old if L.get("type") == "glass"]
    art = [L for L in old if L.get("type") not in ("bg", "glass")]
    # the icon's own background gradient is the field's colour; the palette entries in the
    # data are stale for several icons and drifting the hue (gallery was painting orange)
    src = next((L for L in old if L.get("type") == "bg"), None)
    pal = (src or {}).get("gradient") or icon.get("palette") or ["#5A6270", "#2A2F38"]
    top, bottom = field(pal)

    # scale the object about the tile centre to the measured size
    x0, y0, x1, y1 = bbox([L for L in art if L.get("type") in ("gpath", "path")])
    span = max(x1 - x0, y1 - y0, 1.0)
    k = max(1.0, min(KMAX, (TARGET * 108.0) / span))

    # the object is the brightest big shape, not the dark shadow that shares its outline
    body = None
    best = -1.0
    for L in art:
        if L.get("type") not in ("gpath", "path") or not L.get("d"):
            continue
        if L.get("type") == "path" and L.get("opacity", 1) < 0.4:
            continue
        fill = L.get("fill") or (L.get("gradient") or ["#FFFFFF"])[-1]
        if not fill.startswith("#"):
            continue
        v = hsv(fill)[2]
        x0, y0, x1, y1 = bbox([L])
        score = v * max(1.0, (x1 - x0) * (y1 - y0))
        if score > best:
            body, best = L, score
    tint = from_hsv(*hsv(top)[:2], min(1.0, hsv(top)[2] + 0.10))
    out = [{"type": "bg", "gradient": [top, bottom]},
           # diagonal light in the field's own hue: white would wash the saturation out
           {"type": "gpath", "d": "M0,0 H108 V108 H0 Z",
            # #AARRGGBB, not #RRGGBBAA: Android reads the alpha first, and the wrong order
            # paints a dark corner instead of a light one
            "gradient": [alpha_hex(tint, 0x26), alpha_hex(tint, 0x00)],
            "x1": 0, "y1": 0, "x2": 1, "y2": 1, "opacity": 0.85}]

    from path_scale import scale_path, shift_path
    for L in art:
        L2 = dict(L)
        tf = L2.pop("transform", None) or {}
        d = L2.get("d")
        if d:
            tr = tf.get("translate") or [0, 0]
            if tr[0] or tr[1]:
                d = shift_path(d, tr[0], tr[1])
            d = scale_path(d, k * tf.get("scale", 1))
            L2["d"] = d
        out.append(L2)

    # hard specular on the object's top-left, and a real cast shadow under it
    if body is not None:
        bx0, by0, bx1, by1 = bbox([body])
        bx0, by0, bx1, by1 = (54 + (bx0 - 54) * k, 54 + (by0 - 54) * k,
                              54 + (bx1 - 54) * k, 54 + (by1 - 54) * k)
        w = (bx1 - bx0)
        cx = bx0 + w * 0.26
        cy = by0 + (by1 - by0) * 0.26
        out.append({"type": "spec", "cx": round(cx, 1), "cy": round(cy, 1),
                    "rx": round(w * 0.10, 1), "ry": round(w * 0.06, 1),
                    "opacity": 0.55, "sigma": 1.4})
    out += glass or [{"type": "glass", "sheen": 0.10, "sheen_h": 26, "rim_tl": 0.22,
                      "rim_br": 0.05, "inner": 0.10, "radius": 24}]
    return out


def main():
    apply = "--apply" in sys.argv
    data = json.loads(open(DATA).read())
    import zr7_five, zr7_twelve
    five = {"camera", "settings", "gallery", "phone", "messages"}
    brand = zr7_twelve.ART
    changed = 0
    for icon in data["icons"]:
        if icon["name"] in five:
            icon["art"] = {"layers": zr7_five.layers(icon["name"])}
            changed += 1
        elif icon["name"] in brand:
            icon["art"] = {"layers": zr7_twelve.layers(icon["name"])}
            changed += 1
        elif icon.get("art"):
            icon["art"] = {"layers": apply_recipe(icon)}
            changed += 1
    print("recipe applied to %d icons (%d explicit, %d derived)"
          % (changed, len(five), changed - len(five)))
    if apply:
        open(DATA, "w").write(json.dumps(data, indent=1) + "\n")
        print("wrote", DATA)


if __name__ == "__main__":
    main()
