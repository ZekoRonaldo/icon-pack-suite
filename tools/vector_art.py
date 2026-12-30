#!/usr/bin/env python3
"""Compile a ZR7PACK layer recipe into an Android VectorDrawable.

No raster anywhere: every layer becomes a <path>, gradients become aapt gradients, and the
blur layers that the preview renderer uses for soft shadows become flat low-alpha shapes,
because VectorDrawable has no blur. The point is a pack that contains paths only.
"""
HEAD = ('<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
        '    xmlns:aapt="http://schemas.android.com/aapt"\n'
        '    android:width="108dp" android:height="108dp"\n'
        '    android:viewportWidth="108" android:viewportHeight="108">\n')
TAIL = "</vector>\n"


def _grad(stops, x1, y1, x2, y2):
    return ('      <aapt:attr name="android:fillColor">\n'
            '        <gradient android:type="linear" android:startX="%s" android:startY="%s"'
            ' android:endX="%s" android:endY="%s" android:startColor="%s" android:endColor="%s"/>\n'
            '      </aapt:attr>\n' % (x1, y1, x2, y2, stops[0], stops[1]))


def _rgrad(stops, cx, cy, r):
    return ('      <aapt:attr name="android:fillColor">\n'
            '        <gradient android:type="radial" android:centerX="%s" android:centerY="%s"'
            ' android:gradientRadius="%s" android:startColor="%s" android:endColor="%s"/>\n'
            '      </aapt:attr>\n' % (cx, cy, r, stops[0], stops[1]))


def _alpha(col, op):
    """Android colours are #AARRGGBB, so the alpha goes FIRST, not last.

    Getting this backwards is what put a yellow cap on every tile in 0.1.1: a trailing
    alpha byte was read as the red channel, so #FFFFFF55 became alpha FF, red FF, green FF,
    blue 55 - a pale yellow band across the top of every icon.
    """
    if op is None or op >= 1:
        return col
    a = max(0, min(255, int(round(op * 255))))
    return "#%02X%s" % (a, col[1:7])


def layers_to_vector(layers, name="icon"):
    out = [HEAD]
    for L in layers:
        t = L.get("type")
        tf = L.get("transform") or {}
        open_g = ""
        close_g = ""
        if tf:
            tr = tf.get("translate") or [0, 0]
            sc = tf.get("scale", 1)
            rot = tf.get("rotate", 0)
            open_g = ('  <group android:translateX="%s" android:translateY="%s"'
                      ' android:scaleX="%s" android:scaleY="%s" android:pivotX="54" android:pivotY="54"'
                      ' android:rotation="%s">\n' % (tr[0], tr[1], sc, sc, rot))
            close_g = "  </group>\n"
        if t == "bg":
            out.append('  <path android:pathData="M0,0h108v108h-108z">\n')
            out.append(_grad(L["gradient"], 0, 0, 0, 108))
            out.append("  </path>\n")
            continue
        if t == "path":
            stroke = L.get("stroke")
            if stroke:
                out.append('  <path android:pathData="%s" android:fillColor="%s"'
                           ' android:strokeColor="%s" android:strokeWidth="%s"/>\n'
                           % (L["d"], _alpha(L.get("fill", "#00000000"), L.get("opacity", 0)),
                              stroke, L.get("stroke_width", 2)))
            else:
                out.append('  <path android:pathData="%s" android:fillColor="%s"/>\n'
                           % (L["d"], _alpha(L.get("fill", "#FFFFFF"), L.get("opacity", 1))))
            continue
        if t == "gpath":
            out.append(open_g + '  <path android:pathData="%s">\n' % L["d"])
            out.append(_grad(L["gradient"], 0, 0, 108 * L.get("x2", 0.25), 108 * L.get("y2", 1)))
            out.append("  </path>\n" + close_g)
            continue
        if t == "rgrad":
            cx, cy, r = L.get("cx", 0.5) * 108, L.get("cy", 0.5) * 108, L.get("r", 0.5) * 108
            out.append(open_g + '  <path android:pathData="%s">\n' % L["d"])
            out.append(_rgrad(L["gradient"], round(cx, 2), round(cy, 2), round(r, 2)))
            out.append("  </path>\n" + close_g)
            continue
        if t in ("blur", "spec"):
            # No blur in a VectorDrawable. Flattening these to flat shapes drew a hard white
            # ring around every glyph, so they are dropped and the depth is rebuilt below with
            # two gradients that do not follow any silhouette.
            continue
        if t == "glass":
            out.append('  <path android:pathData="M0,0h108v%s h-108z">\n' % L.get("sheen_h", 60))
            out.append('      <aapt:attr name="android:fillColor">\n'
                       '        <gradient android:type="linear" android:startX="0" android:startY="0"'
                       ' android:endX="0" android:endY="%s" android:startColor="%s" android:endColor="#00FFFFFF"/>\n'
                       '      </aapt:attr>\n' % (L.get("sheen_h", 60),
                                                  _alpha("#FFFFFF", L.get("sheen", 0.26))))
            out.append("  </path>\n")
            r = L.get("radius", 24)
            out.append('  <path android:pathData="M%s,1.6 h%s a%s,%s 0 0,1 %s,%s v%s a%s,%s 0 0,1 -%s,%s h-%s a%s,%s 0 0,1 -%s,-%s v-%s a%s,%s 0 0,1 %s,-%s z"'
                       ' android:strokeWidth="2" android:strokeColor="%s" android:fillColor="#00000000"/>\n'
                       % (1.6 + r, 104.8 - 2 * r, r, r, r, r, 104.8 - 2 * r, r, r, r, r,
                          104.8 - 2 * r, r, r, r, r, 104.8 - 2 * r, r, r, r, r,
                          _alpha("#FFFFFF", L.get("rim_tl", 0.3))))
            out.append('  <path android:pathData="M2,88 h104 v18 h-104 z">\n')
            out.append('      <aapt:attr name="android:fillColor">\n'
                       '        <gradient android:type="linear" android:startX="0" android:startY="88"'
                       ' android:endX="0" android:endY="106" android:startColor="#00000000"'
                       ' android:endColor="%s"/>\n      </aapt:attr>\n'
                       % _alpha("#000000", L.get("inner", 0.14)))
            out.append("  </path>\n")
            continue
    # depth, rebuilt as gradients: a bottom cast shadow and a highlight over the upper left
    out.append('  <path android:pathData="M0,70h108v38h-108z">\n')
    out.append('      <aapt:attr name="android:fillColor">\n'
               '        <gradient android:type="linear" android:startX="0" android:startY="70"'
               ' android:endX="0" android:endY="108" android:startColor="#00000000"'
               ' android:endColor="#4D000000"/>\n      </aapt:attr>\n')
    out.append("  </path>\n")
    out.append('  <path android:pathData="M0,0h108v108h-108z">\n')
    out.append('      <aapt:attr name="android:fillColor">\n'
               '        <gradient android:type="radial" android:centerX="38" android:centerY="32"'
               ' android:gradientRadius="62" android:startColor="#26FFFFFF" android:endColor="#00FFFFFF"/>\n'
               '      </aapt:attr>\n')
    out.append("  </path>\n")
    out.append(TAIL)
    return "".join(out)
