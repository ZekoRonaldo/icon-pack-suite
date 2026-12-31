# Images in, pack out

What the icons need to be, if they are drawn or generated outside the repo.

## The images

- **Square, 432 x 432 px.** 512 is fine, we resize down; anything under 432 will look soft on
  his screen.
- **PNG with a transparent background** if the icon has a shape of its own. If it is a full
  tile, fill the whole square edge to edge and no transparency is needed.
- **No rounded corner and no drop shadow outside the tile.** Android's launcher draws the mask
  and the shape; a corner baked into the image gets clipped twice and reads as a border.
- **No padding.** The artwork should touch the edges of the square where it is meant to be
  full bleed; we do not add margins.
- **One file per app**, named with the app as it appears on his phone: `Play Store.png`,
  `File Manager.png`, `Gmail.png`. Package names work too (`com.android.camera.png`).
- A folder of files is enough. No zip layout, no manifest.

## What we do with them

`tools/pack_from_images.py --images <folder> --dry-run` prints exactly which file goes to which
app and which ones it cannot place. Nothing is guessed: a file whose name does not match is
listed as unplaced and left out, and the app keeps its current icon. Run without `--dry-run` to
resize to 432 and write the pack.

## What cannot come from images

- **The clock.** The launcher animates it by layer index: three rotate layers, indices 0, 1 and
  2. An image cannot express that, and a single flat clock picture is what crash-looped his
  launcher once. The clock stays vector and layered in every pack we build.
- **The calendar.** The launcher indexes 31 day drawables for the date. Those are generated,
  not drawn, so the calendar also stays as it is.
