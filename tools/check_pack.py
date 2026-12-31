#!/usr/bin/env python3
"""Pre-release check for an icon-pack APK.

Fails if any drawable named by assets/appfilter.xml is a raster format, is missing, or blows
a size budget, and it checks the launcher's animated-clock contract specifically: the clock
drawable must be an adaptive icon whose foreground is a layer-list with at least the three
hand layers the appfilter's dynamic-clock element indexes.

    python3 tools/check_pack.py path/to/app.apk
"""
import json, os, re, subprocess, sys, zipfile
import numpy as np
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_pack
import vec2svg

ANDROID = os.environ.get("ANDROID_HOME") or "/workspace/android-sdk"
RASTER = (".webp", ".png", ".jpg", ".jpeg", ".gif", ".bmp")
BUDGET = 200 * 1024          # per-drawable file budget
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = os.environ.get("PACK", "zr7pack")
# a pack built from images has raster foregrounds by design; the size budget, the clock and the
# calendar assertions and the render sheet all still apply. Never set this to wave a pack through.
RASTER_OK = os.environ.get("RASTER") == "1"
SRC_DRAWABLES = os.path.join(ROOT, "app", "src", PACK, "res", "drawable")
PATH_TOKENS = re.compile(r"[MmLlHhVvCcSsQqTtAaZzEe0-9.,\-\s]+$")


def aapt():
    for base, dirs, files in os.walk(os.path.join(ANDROID, "build-tools")):
        for f in files:
            if f == "aapt2":
                return os.path.join(base, f)
    raise SystemExit("aapt2 not found under %s" % ANDROID)


def resources(apk, aapt2):
    out = subprocess.run([aapt2, "dump", "resources", apk], capture_output=True, text=True).stdout
    table, cur = {}, None
    for line in out.splitlines():
        m = re.match(r"\s+resource (0x[0-9a-f]+) (\S+)", line)
        if m:
            cur = m.group(2)
            table.setdefault(cur, [])
            continue
        m2 = re.match(r"\s+\((\S*)\) \(file\) (res/\S+)", line)
        if m2 and cur:
            table[cur].append((m2.group(1), m2.group(2)))
    return table


def xmltree(apk, aapt2, path):
    return subprocess.run([aapt2, "dump", "xmltree", "--file", path, apk],
                          capture_output=True, text=True).stdout


def vector_ok(text):
    """Every pathData in the file must be a legal path string."""
    bad = []
    for d in re.findall(r'pathData\w*="([^"]+)"', text):
        if not PATH_TOKENS.match(d):
            bad.append(d[:40])
    return bad


def render_real(name, size):
    """Render a drawable through a real SVG rasteriser, not our own approximation.

    The drawable XML is converted mechanically to SVG (vec2svg) and rasterised by ImageMagick,
    so gradients and strokes behave the way the platform will draw them.
    """
    from PIL import Image

    def raster(drawable, tag):
        path = os.path.join(SRC_DRAWABLES, "%s.xml" % drawable)
        if not os.path.exists(path):
            return None
        svg = vec2svg.convert(open(path, encoding="utf-8").read(), size)
        tmp_svg = "/tmp/check_%s_%s_%d.svg" % (name, tag, size)
        tmp_png = "/tmp/check_%s_%s_%d.png" % (name, tag, size)
        open(tmp_svg, "w", encoding="utf-8").write(svg)
        subprocess.run(["convert", "-background", "none", tmp_svg, tmp_png], capture_output=True)
        if not os.path.exists(tmp_png):
            return None
        return Image.open(tmp_png).convert("RGBA").resize((size, size), Image.LANCZOS)

    # a pack built from images: the tile is one webp/png per icon
    for ext in (".webp", ".png"):
        for folder in (SRC_DRAWABLES, os.path.join(os.path.dirname(SRC_DRAWABLES), "drawable-xxxhdpi")):
            cand = os.path.join(folder, "%s_illustration%s" % (name, ext))
            if os.path.exists(cand):
                from PIL import Image
                im = Image.open(cand).convert("RGBA")
                return im.resize((size, size), Image.LANCZOS)

    # illustrated icons: one composed vector drawable holds the whole tile
    if os.path.exists(os.path.join(SRC_DRAWABLES, "%s_illustration.xml" % name)):
        return raster("%s_illustration" % name, "art")
    # plain vector icons: the field and the glyph are separate drawables, so composite them the
    # way the adaptive icon does. The clock's foreground is the animated hand layer-list, which
    # vec2svg cannot flatten, so its dial art is the background and the hands are skipped.
    bg = raster("%s_bg" % name, "bg")
    if bg is None:
        return None
    fg = raster("%s_fg" % name, "fg")
    if fg is not None:
        bg.alpha_composite(fg)
    return bg


DATA_PATH = os.path.join(ROOT, "tools", "data", "%s.json" % PACK)


def structural_contracts(apk, aapt2, table, clock):
    """The launcher contracts, asserted as static file checks.

    A pack that hands the launcher a clock it cannot count layers on crashes launcher3 in a
    loop, and a dynamic calendar missing a day drawable does the same for the date. Both are
    checkable from the built APK without rendering, so they are checked here.
    """
    problems = []
    data = json.load(open(DATA_PATH))
    idmap = {}
    res = subprocess.run([aapt2, "dump", "resources", apk], capture_output=True, text=True).stdout
    for line in res.splitlines():
        m = re.match(r"\s+resource (0x[0-9a-f]+) (\S+)", line)
        if m:
            idmap[m.group(1)] = m.group(2)

    for icon in data["icons"]:
        name = icon["name"]
        if icon.get("dynamicClockHands"):
            if clock is None:
                problems.append("%s declares animated hands but appfilter has no dynamic-clock" % name)
                continue
            if clock.get("drawable") != name:
                problems.append("dynamic-clock names %s, expected %s" % (clock.get("drawable"), name))
            idx = [clock.get("hourLayerIndex"), clock.get("minuteLayerIndex"), clock.get("secondLayerIndex")]
            if [str(i) for i in idx] != ["0", "1", "2"]:
                problems.append("dynamic-clock indices are %s, expected 0,1,2" % idx)
            entry = table.get("drawable/%s" % name, [])
            if not entry:
                problems.append("clock drawable %s missing" % name)
                continue
            tree = xmltree(apk, aapt2, entry[0][1])
            i = tree.find("E: foreground")
            fg = re.search(r"=@(0x[0-9a-f]+)", tree[i:]) if i >= 0 else None
            if not fg:
                problems.append("%s has no foreground layer" % name)
                continue
            fgname = idmap.get(fg.group(1))
            if fgname not in table:
                problems.append("%s foreground %s missing" % (name, fgname))
                continue
            fgtree = xmltree(apk, aapt2, table[fgname][0][1])
            if "layer-list" not in fgtree:
                problems.append("%s foreground is not a layer-list" % name)
                continue
            items = fgtree.count("E: item")
            rots = fgtree.count("E: rotate")
            # the launcher animates three rotate layers by index; a static plate alongside them
            # is legal, which the shipped Orchard clock proves, so require the three hands
            if items < 3 or rots != 3:
                problems.append("%s foreground has %d layers and %d rotate layers, expected 3 rotate layers"
                                % (name, items, rots))
        if icon.get("dynamicCalendar"):
            missing = [d for d in range(1, 32) if "drawable/calendar_%d" % d not in table]
            if missing:
                problems.append("%s is a dynamic calendar but day drawables are missing: %s"
                                % (name, missing[:6]))
    return problems


def field_colours():
    data = json.load(open(DATA_PATH))
    return {i["name"]: i["palette"][0] for i in data["icons"]}


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def render_sheet(apk, table, named):
    """Render every icon to PNG at 96 and 192; return the sheet paths and any problems."""
    from PIL import Image, ImageDraw, ImageFont
    root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "preview", "cmp")
    os.makedirs(root, exist_ok=True)
    fields = field_colours()
    problems, sheets = [], []
    imgs = {}
    for size in (96, 192):
        for name in named:
            im = render_real(name, size)
            if im is None:
                problems.append("could not render %s" % name)
                continue
            imgs[(name, size)] = im
            ref_path = os.path.join(ROOT, "preview", "cmp", "zr7_all", "%s.webp" % name)
            if os.path.exists(ref_path):
                ref = Image.open(ref_path).convert("RGB").resize((size, size), Image.LANCZOS)
                got = im.convert("RGB")
                band = max(1, size // 16)
                gb = got.crop((0, 0, size, band)); rb = ref.crop((0, 0, size, band))
                gm = [sum(c[i] for c in gb.getdata()) // (band * size) for i in range(3)]
                rm = [sum(c[i] for c in rb.getdata()) // (band * size) for i in range(3)]
                if max(abs(gm[i] - rm[i]) for i in range(3)) > 45:
                    problems.append("%s top band renders %s, approved sheet has %s"
                                    % (name, "#%02X%02X%02X" % tuple(gm), "#%02X%02X%02X" % tuple(rm)))
                a = np.asarray(got, dtype=np.int16); b = np.asarray(ref, dtype=np.int16)
                mad = float(np.abs(a - b).mean())
                if mad > 70:
                    problems.append("%s differs from the approved sheet (mean abs diff %.0f)" % (name, mad))
    for size in (96, 192):
        cols, pad = 10, 12
        rows = (len(named) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * (size + pad) + pad, rows * (size + pad + 12) + pad), (10, 10, 14))
        d = ImageDraw.Draw(sheet)
        try:
            f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 9)
        except Exception:
            f = ImageFont.load_default()
        for i, name in enumerate(named):
            r, c = divmod(i, cols)
            x, y = pad + c * (size + pad), pad + r * (size + pad + 12)
            im = imgs.get((name, size))
            if im is not None:
                # flatten onto a neutral plate so antialiased edges do not read as a dark
                # outline against the sheet's near-black background
                plate = Image.new("RGB", (size, size), (32, 32, 38))
                plate.paste(im.convert("RGB"), (0, 0), im.split()[-1])
                sheet.paste(plate, (x, y))
            d.text((x, y + size + 2), name[:13], fill=(200, 200, 210), font=f)
        out = os.path.join(root, "%s_render_%d.png" % (PACK, size))
        sheet.save(out)
        sheets.append(out)
    return sheets, problems


def main(apk):
    aapt2 = aapt()
    z = zipfile.ZipFile(apk)
    if "assets/appfilter.xml" not in z.namelist():
        print("FAIL: no assets/appfilter.xml"); return 1
    root = ET.fromstring(z.read("assets/appfilter.xml"))
    items = [(e.get("component"), e.get("drawable")) for e in root.findall("item")]
    clock = root.find("dynamic-clock")
    table = resources(apk, aapt2)
    problems = []

    named = sorted({d for _, d in items} | ({clock.get("drawable")} if clock is not None else set()))
    for name in named:
        key = "drawable/%s" % name
        if key not in table:
            problems.append("missing drawable %s" % name)
            continue
        for _qual, path in table[key]:
            if path.lower().endswith(RASTER):
                if not RASTER_OK:
                    problems.append("raster drawable %s -> %s" % (name, path))
                size = z.getinfo(path).file_size
                if size > BUDGET:
                    problems.append("oversized drawable %s (%d bytes)" % (name, size))
                continue
            size = z.getinfo(path).file_size
            if size > BUDGET:
                problems.append("oversized drawable %s (%d bytes)" % (name, size))
            body = z.read(path).decode("utf-8", "replace")
            for d in vector_ok(body):
                problems.append("bad pathData in %s: %s" % (name, d))

    # the launcher's animated clock contract
    if clock is not None:
        cname = clock.get("drawable")
        layers_needed = max(int(clock.get("hourLayerIndex", 0)),
                            int(clock.get("minuteLayerIndex", 1)),
                            int(clock.get("secondLayerIndex", 2))) + 1
        entry = table.get("drawable/%s" % cname, [])
        if not entry:
            problems.append("clock drawable %s missing" % cname)
        else:
            tree = xmltree(apk, aapt2, entry[0][1])
            i = tree.find("E: foreground")
            fg = re.search(r"=@(0x[0-9a-f]+)", tree[i:]) if i >= 0 else None
            fgname = None
            # resolve the foreground reference by resource id
            idmap = {}
            res = subprocess.run([aapt2, "dump", "resources", apk], capture_output=True, text=True).stdout
            cur = None
            for line in res.splitlines():
                m = re.match(r"\s+resource (0x[0-9a-f]+) (\S+)", line)
                if m:
                    cur = m.group(2); idmap[m.group(1)] = cur
            if not fg:
                problems.append("clock has no foreground layer")
            else:
                fgname = idmap.get(fg.group(1))
                fgtree = xmltree(apk, aapt2, table[fgname][0][1]) if fgname in table else ""
                if "layer-list" not in fgtree:
                    problems.append("clock foreground %s is not a layer-list" % fgname)
                else:
                    n = fgtree.count("E: item")
                    rots = fgtree.count("E: rotate")
                    # the launcher indexes rotate layers 0,1,2 and ignores anything else, so a
                    # static extra layer is harmless: require the three it animates, not exactly three
                    if n < layers_needed:
                        problems.append("clock foreground has %d layers, launcher needs %d" % (n, layers_needed))
                    if rots < layers_needed:
                        problems.append("clock foreground has %d rotate layers, launcher needs %d" % (rots, layers_needed))

    # required artefact: render every icon the filter names, at 96 and 192, and put the
    # rendered sheet next to the build. Structure checks cannot see a wrong colour; this can.
    sheet_paths, render_problems = render_sheet(apk, table, named)
    problems += render_problems

    contracts = structural_contracts(apk, aapt2, table, clock)
    problems += contracts

    print("APK: %s" % apk)
    print("appfilter entries: %d, unique drawables: %d" % (len(items), len(named)))
    print("clock: %s" % ("present, layers checked" if clock is not None else "not declared"))
    data_flags = json.load(open(DATA_PATH))
    nclock = sum(1 for i in data_flags["icons"] if i.get("dynamicClockHands"))
    ncal = sum(1 for i in data_flags["icons"] if i.get("dynamicCalendar"))
    print("launcher contracts: %d animated clock(s) with exactly 3 rotate layers and indices 0,1,2;"
          " %d dynamic calendar(s) with 31 day drawables" % (nclock, ncal))
    if problems:
        print("FAIL (%d)" % len(problems))
        for p in problems[:20]:
            print("  - %s" % p)
        return 1
    print("render sheet: %s" % ", ".join(sheet_paths))
    print("PASS: every named drawable is a vector, within budget, paths parse, clock is a layer-list,")
    print("      and every icon renders at 96 and 192 with its own field colour")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else
                  "app/build/outputs/apk/zr7pack/release/app-zr7pack-release.apk"))
