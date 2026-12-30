# Fusion style, measured

Source: the promo image he sent (preview only, never committed). Measured by `tools/measure_pack.py`,
which reports numbers per tile and the medians the recipe is built from. Re-run it against any new
reference and the table below is the style's source of truth.

## Medians across 35 measured tiles

| property | measured | used in the recipe |
| --- | --- | --- |
| gradient top colour | light, vivid, one hue family per app | `lighten(base, 0.34)` |
| gradient bottom colour | deeper, same family | `darken(base, 0.10)` |
| glyph colour | white on every non-brand tile | `#FFFFFF` |
| glyph width / tile | 0.687 | 0.63 of the 108dp canvas |
| glyph height / tile | 0.616 | follows the glyph's own aspect |
| corner radius / tile | 0.192 | launcher-owned on Android, kept for previews |
| gloss, top band vs field | +9.5 (0-255) | white specular at 0.16 opacity from the top left |
| light direction | top-left | specular centred up and left |

## Per-tile table

| # | box (x,y,w,h) | top | bottom | glyph w×h | radius | gloss | light |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 513,312,99,99 | #1ADD40 | #017A2C | 0.61×0.55 | 0.091 | -9.3 | top-left |
| 2 | 633,312,99,99 | #0199FB | #0029FA | 0.66×0.60 | 0.232 | +17.4 | top-left |
| 3 | 765,312,99,99 | #EDECF8 | #9790DC | 0.98×0.98 | 0.212 | -177.8 | top-left |
| 4 | 892,312,99,99 | #6F4AF9 | #6164F9 | 0.98×0.84 | 0.202 | -23.7 | top-left |
| 5 | 1023,312,99,99 | #7C8BBF | #30377A | 0.85×0.85 | 0.232 | +9.5 | top-left |
| 6 | 1151,312,99,99 | #27D929 | #017534 | 0.41×0.62 | 0.222 | +12.5 | top-left |
| 7 | 1276,312,99,99 | #E1E0F0 | #615BA1 | 0.95×0.94 | 0.818 | -144.6 | top-left |
| 8 | 513,436,99,99 | #0189FB | #002CF7 | 0.54×0.62 | 0.071 | -6.0 | top-left |
| 9 | 633,436,99,99 | #0261F9 | #014DFA | 0.69×0.34 | 0.192 | +49.0 | top-left |
| 10 | 765,436,99,99 | #FCB616 | #FA5901 | 0.65×0.18 | 0.182 | +30.2 | top-left |
| 11 | 892,436,99,99 | #555A86 | #1C2043 | 0.78×0.73 | 0.182 | +3.0 | top-left |
| 12 | 1023,436,99,99 | #FDC63E | #FD7000 | 0.70×0.73 | 0.192 | +4.0 | top-right |
| 13 | 1151,436,99,99 | #535DA1 | #071E8E | 0.69×0.75 | 0.202 | -8.2 | top-left |
| 14 | 1276,436,99,99 | #FC4E78 | #D90341 | 0.69×0.79 | 0.212 | +3.2 | top-right |
| 15 | 513,564,99,99 | #FC120F | #010322 | 0.92×0.82 | 0.909 | +27.3 | top-left |
| 16 | 633,564,99,99 | #E8E8F9 | #000320 | 0.97×0.82 | 0.040 | +58.6 | top-right |
| 17 | 765,564,99,99 | #F3EBF7 | #010620 | 0.99×0.82 | 0.020 | +82.9 | top-left |
| 18 | 892,564,99,99 | #2976F9 | #01071E | 0.97×0.81 | 0.040 | +138.0 | top-left |
| 19 | 1023,564,99,99 | #F83221 | #02041A | 0.98×0.82 | 0.030 | +75.5 | top-right |
| 20 | 1151,564,99,99 | #E8E1F5 | #02031A | 0.98×0.82 | 0.030 | -7.5 | top-right |
| 21 | 1276,564,99,99 | #F7E8F8 | #020628 | 0.97×0.82 | 0.040 | +14.7 | top-left |
| 22 | 513,662,99,99 | #FB3C62 | #390337 | 0.41×0.59 | 0.051 | +26.7 | top-left |
| 23 | 633,662,99,99 | #8541F8 | #0C053F | 0.68×0.46 | 0.182 | +105.2 | top-right |
| 24 | 765,662,99,99 | #0193FA | #00093D | 0.41×0.17 | 0.172 | +48.3 | top-left |
| 25 | 892,662,99,99 | #06D951 | #001A1E | 0.53×0.58 | 0.192 | +30.0 | top-left |
| 26 | 1023,662,99,99 | #FD6D02 | #290409 | 0.51×0.44 | 0.172 | +52.0 | top-left |
| 27 | 1151,662,99,99 | #F92858 | #220227 | 0.61×0.49 | 0.192 | +49.6 | top-right |
| 28 | 1276,662,99,99 | #027CFA | #010F4C | 0.65×0.38 | 0.182 | +139.0 | top-right |
| 29 | 513,764,99,99 | #F6F2FA | #C5C0F3 | 0.92×0.92 | 0.131 | -142.0 | top-left |
| 30 | 633,764,99,99 | #00A9FB | #0052F5 | 0.59×0.46 | 0.242 | -1.5 | top-centre |
| 31 | 765,764,99,99 | #894DF8 | #840EF7 | 0.49×0.27 | 0.242 | -13.5 | top-left |
| 32 | 892,764,99,99 | #F2F0FB | #BFB7F4 | 0.96×0.91 | 0.253 | -105.5 | top-right |
| 33 | 1023,764,99,99 | #FB303F | #E90215 | 0.43×0.60 | 0.232 | +4.7 | top-left |
| 34 | 1151,764,99,99 | #1980FC | #0138F6 | 0.54×0.47 | 0.212 | -5.0 | top-left |
| 35 | 1276,764,99,99 | #7D4DFB | #411EF2 | 0.56×0.46 | 0.232 | +5.0 | top-right |

## What the numbers do not capture

- The gradient is not a straight two-stop ramp: the top third is brighter than a linear interpolation predicts, which is why the recipe adds a soft specular rather than relying on the gradient alone.
- Brand tiles carry a second colour inside the glyph (Play Store's four colours, Gmail's red, Photos' petals). Those are drawn per app, not derived from the field.
- The corner radius is a property of the marketing tile. On Android the launcher owns the mask, so our icon is full-bleed and the radius only matters in previews.

## Corrected recipe, round 6 (six-icon proof, 30 Dec)

The medians above are the geometry, but the first pack drawn from them alone came out flat and
pastel. Three things the medians do not carry, all of which matter more than the numbers:

1. Depth. Every reference glyph and object has a soft dark drop shadow (about 2.2 units down,
   sigma 2) and a light-to-mid bevel gradient across it. Without those it reads as a symbol.
2. Objects, not symbols. Camera, gallery and clock in the reference are drawn objects that fill
   the tile. A glyph on a field will not match them at any size.
3. Per-tile size. The reference's own glyph boxes run from 0.60 to 0.85, so each icon should be
   sized to its reference twin, not to one pack-wide number.

Measured, ours against the reference tile, same script both sides:

| app      | size ours / theirs | gloss ours / theirs | field ours / theirs |
|----------|--------------------|---------------------|---------------------|
| settings | 0.822 / 0.848      | +6.3 / +9.5         | #7886BA-#373F80 / #7C8BBF-#30377A |
| camera   | 0.870 / 0.980      | -147.8 / -177.8     | #DEDCEF-#928EB2 / #EDECF8-#9790DC |
| phone    | 0.604 / 0.606      | +0.2 / -9.3         | #1DD443-#03812D / #1ADD40-#017A2C |
| messages | 0.623 / 0.657      | +15.8 / +17.4       | #0C93FB-#0033FA / #0199FB-#0029FA |
| gallery  | 0.856 / 0.980      | +4.5 / -23.7        | #7352F9-#5B5BE9 / #6F4AF9-#6164F9 |
| clock    | 0.905 / 0.949      | -127.8 / -144.6     | #D5D4E8-#6B66A7 / #E1E0F0-#615BA1 |

Corner radius 0.192 on both sides. The gloss figure on camera, gallery and clock is dominated by
the object, not the field: on gallery the reference's -23.7 is its mountain sitting across the
sampled middle band, so it is matched by mountain colour and composition, not by the gradient.

Construction notes for the remaining 61:

- Field: vertical gradient between the two measured hexes for that app, nothing else.
- Sheen: one soft white ellipse, cx 34, cy 30-40, rx 48, ry 18-24, sigma 14, opacity 0.12-0.26.
- Glyphs: white with a vertical gradient to #C9D6EA for the bevel, plus a blurred copy of the
  same path offset 2.4 units down at opacity 0.34, sigma 2.
- Gear: eight trapezoid teeth (ht 0.145 rad, k 0.05 rad) on R45/rroot 35, with a raised hub ring
  (r21) and a dark well (r15). The Material gear does not read as machined next to the reference.
- Gallery: pale front mountain 0,94-42,38-86,94; deeper violet back mountain 48,94-76,48-108,94;
  small white sun r9 at 77,34; thin horizon band at y90-94.
- Clock: white body r49, dark dial r42, four ticks at r24-88, hands 3.2 and 2.4 wide, red second
  hand, red centre dot.
- Camera: silver body plate, silver ring r49, black ring r45, glass r22 with a white highlight
  top-left and a purple flare low right.

Two pipeline traps found while drawing these, both worth knowing before the 61:

- the `shadow` layer type ignores the layer `transform`, so a transformed glyph leaves its shadow
  at the untransformed position in the tile's top-left corner. Use a `blur` layer with the offset
  baked into its translate instead.
- `rgrad` cx/cy/r are SVG objectBoundingBox fractions, not tile units. Convert: cx=(x-bx0)/bw,
  cy=(y-by0)/bh, r=r/bw.

Preview renderer: tools/zr7_v2_preview.py (draws the six into preview/cmp/zr7_v2/, never touches
app/src/zr7pack). Sheets: preview/cmp/zr7_six_v2.png, preview/cmp/zr7_six_96.png.

## Glass overlay, measured from the reference (round 7)

The reference has a transparent plate over field and object together. Measured on the six
Fusion tiles before building it:

| tile | sheen at 6px depth | fades to 0 by | rim TL vs field | rim BR vs field |
|---|---|---|---|---|
| settings | +69 | 52/100 | +42 / +35 | +9 / +4 |
| camera | +68 | 52/100 | +20 / +23 | +53 / +49 |
| phone | +61 | 52/100 | +27 / -30 | +26 / +26 |
| messages | +19 | flat ~+20 | +27 / +16 | +7 / 0 |
| gallery | -20 (top is the dark horizon) | - | +40 / +23 | 0 / -13 |
| clock | +210 (dial crosses the strip) | 32/100 | - | +157 |

Rule taken from that: sheen is white at roughly 0.13 alpha at the very top and gone by the
middle of the tile; the rim is a 2-unit stroke at radius 24, 0.24 alpha at the top-left and
0.06 at the bottom-right; a 0.14 inner shadow sits across the bottom 18 units.

Built as its own layer type `glass` in tools/generate.py, appended last, after the field and
after every object layer, so nothing is baked into either. Renderer knob: `GLASS` in
tools/zr7_v2_preview.py.

Effect on the difference metric (mean abs diff x1, lower is better): settings 50.8 -> 55.1,
camera 68.4 -> 68.2, phone 49.4 -> 50.2, messages 43.9 -> 46.6, gallery 59.4 -> 61.2,
clock 62.8 -> 62.7. So as tuned the layer is visually right and metrically neutral to
slightly negative: our sheen is too wide and too weak at the edge where theirs concentrates.
Next: pull the sheen into the top 30 units at higher alpha, then darken the camera lens
interior (theirs is near-black) and add the dark ring around the settings hub well.

## Round 8: tightened sheen, dark lens, machined hub

- Sheen raised to 0.34 alpha over the top 30 units (was 0.13 over 44): hugs the edge, dies fast.
- Camera lens: dark disc (#0A0813) inside a light ring line (#CFC8FF at 0.65) inside the
  gradient glass, flare drawn on top of the dark. Difference mean 68.2 -> 63.8, the biggest
  single gain of the round.
- Settings: dark ring (#2C3068) at r22 around the pale well, well #9AA0D2, small dark centre
  r6, teeth half-width 0.19 (was 0.15).
- Gallery: field ("#6440F2", "#4E51F0"), horizon band 3 units thick, sun r6.
- Clock: dial r37, ticks pulled in to sit on the dial edge.
- Metric vs eye, recorded because it matters for the 61: the mean-abs-diff is dominated by
  overall tone and the reference's JPEG softness, so it is reliable for placement and size
  (it caught the phone handset 7% large and low-left) and unreliable for structure (it
  accepted a whole-icon rescale that shrank everything). Trust the eye for structure.
