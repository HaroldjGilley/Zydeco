# Postcards from Yesterday: series style guide

Publisher: Moonbeam Manuscripts LLC. Author (pen name): June Hollis. Series started with
Vol. 1, *Memories of Home* (cover v21, chosen 2026-12-26).

Every volume is built from this guide so the books read as one set on a shelf or in an
Amazon results list. Change it only on purpose, and record the date and the change at the end.

## 0. Volumes

Every volume uses the same subtitle: **A Large-Print Coloring Book for Seniors**. The title is
"Memories of" plus one big word on the cover.

| Vol. | Title | Cover's big word | Ground color | Status |
| --- | --- | --- | --- | --- |
| 1 | Memories of Home | HOME | Navy #1f4260 | Files final (cover v21); KDP draft in progress |
| 2 | Memories of the Farm | FARM | Forest green #2f4a34 (dark band #263c2a) | Built 2026-12-28: 30 photos 1935 to 1942, line art, interior, cover; awaiting owner approval and a printed proof |

Vol. 2 subject: farm life from the same Library of Congress FSA/OWI collection (the chosen photos run from 1935 to 1942):
barns, tractors and horses, chickens, gardens, canning, harvest, the farm kitchen. Check the photos
against Vol. 1 so no scene repeats.

## 1. The series seal (the brand mark)

- An original postmark: double ring, "POSTCARDS FROM" arched over the top, "YESTERDAY" under
  the bottom, a dot at 3 and 9 o'clock, "VOL." and the volume number in the middle.
- Lettering: Atkinson Hyperlegible Bold (ring text, tracked), Fraunces Black (the number).
- Proportions (viewBox units): outer ring r 57, stroke 3.4; inner ring r 35, stroke 2.2;
  ring text 11.5, "VOL." 9, number 34.
- Artwork: `kdp/brand/series-seal-red.png`, `-navy.png`, `-black.png` (1289 px square,
  transparent), rebuilt with `node seal.js` from `seal-red.html` (change the number for each volume).
- Keep it vector on covers (inline SVG). Don't add texture filters: Chromium turns them into a
  300 ppi picture and the lettering softens.
- Never stretch, recolor outside the palette, outline, or put the seal on a busy area where
  the ring text can't be read.

| Where | How |
| --- | --- |
| Front | Red #a3271f, ring 1.41 in across, rotated about -8 degrees, stamped on the top-right corner of the postcard photo, with four cancellation waves running left onto the photo. Must sit inside the photo and at least 0.375 in from the trim. |
| Back | Brick red #a9342c, no waves, top right beside the series line, rotated about +8 degrees. |
| Spine | None. The spine carries only the title and author (decided 2026-12-26); the volume shows on the front and back seals and the back series line. |

## 2. Fixed layout (every volume)

Full wrap for 8.5 x 11 in trim with 0.125 in bleed; spine width from the page count.

- **Front:** "Memories of"-style kicker in Yellowtail script (gold, 66 pt) between two Art Deco
  double rules with a star at the inner end; the one-word title in Ultra (118 pt, cream) with a
  stepped 3D shadow in red (#a9342c into #8c2a23, 15 steps of 0.006 in); a cream subtitle band
  "A Large-Print Coloring Book for Seniors" (Fraunces Black, navy text); a gold feature line
  "Bold outlines · Easy to color · One picture per page" (Atkinson Bold 19 pt); one large
  postcard photo on white snapshot paper (#fbf8f0) with a scalloped deckle edge (vector outline,
  scallops about 0.13 in apart and 0.028 in deep) and a navy shadow of the same shape, tilted
  about -1.4 degrees, caption "Original photograph" left
  and place · year right; the seal; author name tracked at the bottom.
- **Back:** series line (red, tracked caps), two-line headline (Fraunces Black 32 pt, navy),
  red rule, two short paragraphs at 17 pt on 24 pt, the navy feature strip, the same scene as
  a blank coloring page and colored in with the red arrow between them, then
  "Look. Color. Share." and MOONBEAM MANUSCRIPTS LLC level with the barcode area.
  The barcode area (2 x 1.2 in, lower right) stays empty.
- **Spine:** title in Fraunces Black caps and author in tracked caps, nothing else;
  every glyph at least 1/16 in from each fold.

## 3. Color

| Role | Value |
| --- | --- |
| Front and spine ground (Vol. 1) | Navy #1f4260 (spine #183449) |
| Cream type and bands | #f8edd8; card paper #fffaf0 |
| Gold accents | #e3b553 |
| Red accents and seal | #a9342c (front seal #a3271f) |
| Body text on the back | #1f2a36 |

Each new volume changes only the ground color, keeping the muted vintage family and enough
contrast for cream type: for example forest green, oxblood or slate. Everything else stays.
Avoid bright pastels, which look like the big mass-market coloring brands.

## 4. Type

Period display faces, front cover only: Yellowtail (script kicker, Apache 2.0) and Ultra (block
title, SIL OFL), files and licenses in `kdp/vol1/cover/fonts/`. Keep scripts large and short; never
use them for reader text. Everything else: Fraunces (headings and every digit) and Atkinson
Hyperlegible (all other text). Atkinson's
zero is slashed, so numbers are always set in Fraunces. Interior reader text is 16 pt or larger.

## 5. Images

- Photos come from public-domain archives (Library of Congress), cut from the master file and
  at least 300 ppi of real detail as printed (Vol. 1 front: 507 ppi). Check every cover photo at
  300 dpi and 100% before calling a cover ready.
- Coloring pages follow `kdp/BOLD-EASY-STANDARD.md`.

## 6. Protecting the brand (to confirm with an IP attorney)

- What is distinctive and ownable is the series name, the seal and this consistent design.
  The archive photos are public domain, and AI-generated images may carry little or no
  copyright on their own.
- Before relying on it, have a trademark clearance search done for "Postcards from Yesterday"
  (and the seal), then consider registering both, and "Moonbeam Manuscripts".
- Register each volume's copyright (text, cover design, selection and arrangement).
- Keep this guide and the dated cover files in the repo as a record of the design.

## Change log

- 2026-12-25: guide written; seal designed (v19 mock-up of Vol. 1).
- 2026-12-26: period look adopted (v21): deckle-edged photo, Yellowtail + Ultra title, Deco rules; volume number removed from the spine.
- 2026-12-27: Vol. 2 title chosen: Memories of the Farm (same subtitle, forest green ground).
- 2026-12-28: Vol. 2 ground set to #2f4a34 / #263c2a; front photo is the barn and windmill (Dawson County, Nebraska, 1938); the back pair is the same scene's page.
