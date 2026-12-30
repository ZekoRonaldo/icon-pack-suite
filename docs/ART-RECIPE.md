# Art recipe

Every icon is data. `tools/generate.py --pack=<name>` reads `tools/data/<name>.json` and writes
the drawables, appfilter, drawable index, coverage report and, for illustrated icons, one WebP
per icon. Adding an app or changing a look is a data change; the code does not move.

## Icon entry

    {
      "name": "camera",
      "label": "Camera",
      "glyph": "camera.svg",            // monochrome layer, Material Design Icons (Apache 2.0)
      "glyphColor": "#FFFFFF",
      "palette": ["#FBFCFE", "#C9CDD6"],
      "probe": true,
      "components": ["com.android.camera/.Camera"],
      "art": { "layers": [ ... ] }      // optional: illustrated foreground
    }

`components` are the exact `ComponentInfo{package/activity}` entries. Short class names
(`.Camera`) are expanded against the package. The build fails on a duplicate component, a
missing glyph, a missing drawable, an unsupported SVG feature, an illustrated icon with no
monochrome glyph, and, when the pack sets `"coverage": "full"`, on any component in
`tools/data/device-components.txt` that has no icon or any icon that maps a component the
device does not have.

## Layers

Each layer is one shape. Order is paint order: first is behind.

| type | fields | use |
| --- | --- | --- |
| `bg` | `gradient: [top, bottom]` | full-bleed background field |
| `path` | `d`, `fill`, `opacity` | solid shape |
| `gpath` | `d`, `gradient: [a, b]`, `x1 y1 x2 y2` | shape with a linear gradient |
| `rgrad` | `d`, `gradient: [centre, edge]`, `cx cy r` | shape with a radial gradient, for glass and lenses |
| `blur` | `d`, `fill`, `opacity`, `sigma` | blurred copy of a shape |
| `shadow` | `d`, `opacity`, `dy`, `sigma` | cast shadow: blurred copy offset down |
| `spec` | `cx cy rx ry opacity sigma` | soft white highlight, the specular |

Any layer also accepts `transform: { translate: [x, y], rotate: deg, scale: n }`, applied about
the canvas centre for rotation. That is how a 24-grid glyph path becomes an object: 
`translate(21,21) scale(2.6)` puts a 24-unit path across the middle 62 units of the 108 canvas.

## Output

- Vector icons: `<name>_bg.xml`, `<name>_fg.xml`, `<name>_mono.xml`, `<name>.xml` (adaptive).
- Illustrated icons: `<name>_illustration.webp` at 432px plus the adaptive XML pointing at it.
  The WebP path exists for blur, translucency and layered depth that vector drawables cannot do.
- `xml/appfilter.xml`, `xml/drawable.xml`, `assets/appfilter.xml`, `values/icon_index.xml`,
  `docs/COVERAGE.md`.

The composed SVG for each illustrated icon is kept at `app/src/<pack>/art/<name>.svg`, so the
artwork is reviewable as source even though the APK ships the raster.

## Determinism

Two runs over the same data produce byte-identical output; the generator writes no timestamps.
Rasterisation depends on ImageMagick, so the SVG is the source of truth and the WebP is a build
artefact.
