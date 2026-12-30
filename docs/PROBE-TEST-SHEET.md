# Phase 1 probe — what to do with the phone

Pack: **Orchard**, six icons: Settings, Camera, WhatsApp (chat bubble), Termux, Calendar, Clock.
Build: `com.zeko.iconpack.orchard`, version 0.1-probe.

The probe exists to answer questions about ZeroLauncher, not to look finished. The look is
provisional until the reference screenshots arrive.

Photograph each step. One screenshot per numbered item is enough, and say what you saw when the
screenshot cannot show it (for example "nothing happened").

## 1. Does the pack appear at all
Home settings → Icons → Icon pack. **Screenshot the list.**
If Orchard is missing, stop here and send that screenshot: it answers the biggest open question.

## 2. Apply it, themed icons OFF
Icon pack: Orchard. Turn **Themed icons off**, LawnIcons off. Icon shape: **Default**.
**Screenshot the home screen** with Settings, Camera, WhatsApp, Termux, Calendar and Clock visible.

## 3. Shapes
Same pack, themed icons still off. Set the icon shape to **Circle**, then **Square**, then
**4-sided cookie**, then **7-sided cookie**, then **Arch**, then **Pebble**, then **Vessel**.
**One screenshot per shape**, same six icons in frame.
Watch for: a white edge or a cut glyph. At 120% icon size (your current setting) a glyph that is
too big shows up here first.

## 4. Themed icons ON
Turn **Themed icons on**, and separately **LawnIcons as themed icons on**.
**Screenshot the same six icons.**
Question to answer: do they turn into flat single-colour shapes, stay as the pack's artwork, or
disappear into a default icon?

## 5. Calendar, dynamic
Look at the Calendar icon. It should show **today's date as a number**, and the number should be
31 different drawables behind the scenes, one per day.
**Screenshot it**, then if you are curious, change the phone date by one day, look again, and change
it back. Report whether the number followed.

## 6. Clock, dynamic
Look at the Clock icon. It should show hands at the current time, not a frozen 10:10.
**Screenshot it, wait a few minutes, screenshot again.** Report whether the minute hand moved and
whether it moved the right amount. If the hands spin wildly, say so, that is a finding.

## 7. Fallback masking
The pack ships a background tile, a mask and a highlight for apps it has not drawn. Open the app
drawer and find an app that is **not** one of the six, for example YouTube Music or Brave.
**Screenshot the drawer.**
Question: does that app's own icon sit inside a light Orchard tile, or is it untouched?

## 8. Icon size
Set icon size back to 100%, then to the maximum the launcher allows. **Screenshot both** with the
six icons in frame. Anything clipped is a defect to fix before Phase 2.

## What is deliberately missing
- Only six apps are drawn. Every other app is the fallback test in item 7.
- Calendar numerals are a placeholder shape, not final artwork.
- The pack's own screen (open the Orchard app) lists the six icons, has a search field, and states
  how to apply the pack. It is a stub for the shared screen, not a finished screen.
