# Volume 1 cover (KDP full wrap, 17.538 × 11.25 in, 128 pages on white paper)

`cover.html` is the design. Rendering it needs these files beside it:
- `fonts/`: Fraunces 900, 700 and 600 italic, Atkinson Hyperlegible 400 and 700, and Alfa Slab One (woff2, from `@fontsource/*` on npm)
- `img/`, made from the book's `photos/` and the drawings in `out/drawings-*.json`, which are stored in photo order:
  - `hero-photo.jpg`: photo 13, the filling station, 1300 px wide
  - `hero-draw.jpg`: photo 13's drawing, colored region by region with scipy `ndimage.label` and seed points, with the lower right left blank
  - `th-*.jpg`: front strip thumbnails, 600 px square
  - `bp-*.jpg` / `bd-*.jpg`: back grid photo and drawing, 520 × 600

`node render.js` writes `cover.pdf`. Then set the MediaBox to the exact KDP width
(0.25 + 17 + pages × 0.002252 in). Chromium rounds the width up by about 0.005 in.

## Design (v3, December 2026), modeled on bestselling senior and "bold & easy" coloring books
- **Bright and sunny, not dark.** Cream-to-yellow background with sunburst rays.
- **The search words are the biggest text.** "COLORING BOOK" is set in a chunky slab, then "for Seniors & Adults with Dementia".
- **The cover shows finished, colored pages,** not bare line art: the hero is `c-13-171.jpg`, plus tiles `c-09-379`, `c-18-334`, `c-25-243` and `c-27-520`.
  They were colored region by region (scipy `ndimage.label`), with a hand-picked color for each region number.
- **Round badges:** LARGE PRINT, BOLD & EASY, and the decade cue "1930s & '40s".
- **The real 1938 photo appears as a snapshot tucked against the hero page,** which is what sets this book apart.

## v4 (current): bestseller "color band" format

Modeled on the layout of top-selling large-print coloring books, built with our own art, fonts and colors:

- **Front.** White cover with a half-colored drawing above and below a teal title band. The title band reads LARGE PRINT / Memories of Home / red COLORING BOOK ribbon / "for Seniors · Dementia-Friendly" / VOLUME 1. Also on the front:
  - a pencil, so the cover reads as a page being colored;
  - the real 1938 snapshot;
  - a conversation-starter speech bubble;
  - a red corner tab: "Main Street & Hometown · 30 scenes from real 1930s–'40s photos".
- **Back.** Three steps (1 look at the real photo, 2 color the matching page, 3 talk and remember), using the Filling Station spread. Also on the back:
  - a "one-sided pages" callout;
  - a three-item checklist;
  - the barcode box.
- **Images.** `halfcolor.py` builds the half-colored images. It loads the line art and the hand-colored version, colors only the regions whose center falls left of a tilted line, and upscales 2.4× with crisp line edges. Every image is ≥300 ppi.
- **v3** is kept as `cover-v3.html`.

## v5 (current)

- **Front.** A row of three fully colored scenes (soda jerk, horse, bakery truck) sits above a bold teal title band. Colors are about 40% more saturated than before.
  - The band has a bigger title, a mustard VOLUME 1 pill, the red COLORING BOOK ribbon, and "for Seniors · Dementia-Friendly".
  - Below the band is the Filling Station: half colored, split at the gap between TOURIST and WELCOME, with a pencil, the real 1938 snapshot and a larger red tab.
- **Back.** A tagline runs under the title band. Then:
  - three larger steps that use real pages from the new interior;
  - two crossed pencils;
  - the one-sided callout;
  - a colored horse medallion;
  - the speech bubble;
  - the barcode box.
- **Build.** `mk5.py` makes the images. In `cover.src.html`, `{PENCIL}` is replaced with the pencil SVG defs (the same defs as `cover-v3`/v4).
- **Size.** 138 pages, spine 0.3108 in, full cover 17.5608 x 11.25 in (MediaBox 1264.38 x 810 pt).

## v6 (current): one large colored interior page
The front is the Filling Station coloring page from the interior, fully colored and filling the whole front edge to edge. The sky is extended 301 px so the full "TOURIST WELCOME" sign fits. A teal title band sits over the sky at the top, and the red "Main Street & Hometown" tab sits in the bottom corner. The spine and back are unchanged from v5, which is kept as `cover-v5.src.html`.

## v7 (current): the horse
The front now shows the horse-in-the-stall coloring page (scene 25), fully colored. It runs edge to edge below the teal title band, which sits at the top. The red tab moved to the bottom-left so it doesn't cover the horse's face. On the back, the round picture now shows the soda jerk, so the horse isn't repeated.

## v8 (current): editorial style, after the author's *Spot the Scam* cover
- **Front.** Deep navy. "MEMORIES OF" is set in spaced white caps between thin gold rules, with a huge gold Fraunces "HOME" below. A white subtitle and a gold italic volume line follow. The colored horse page (upscaled 2.4×, 577 ppi) sits in a gold keyline frame, with the author's name in spaced caps at the bottom.
- **Spine.** Navy, with gold and white text.
- **Back.** A cream card on navy with a teal top bar. It has a question headline ("Do you remember Main Street?"), a short paragraph, two line-art samples, a bold feature line, a supporting line, the tagline "Look. Remember. Color. Share." and the barcode box.
- **Build.** `cover.html` is standalone; render it with `render.js`, then set the MediaBox to 1264.38 x 810 pt.

## v9 (current): "large-letter" vintage postcard
A cover in the style of the linen "large-letter" postcards of the 1930s–50s, which readers who grew up then will recognize.
- **Front.** The letters of HOME are each filled with a hand-tinted photo from the book: the general store (01), ice cream cones (21), the Pledge of Allegiance at school (29) and Monty's Diner (15). "Memories of" is in script above, and the ribbon reads "Main Street & Hometown · 1930s–'40s". A red band at the top reads "LARGE PRINT COLORING BOOK / for Seniors & Adults with Alzheimer's". Below are a photo → coloring-page pair and the author's name.
- **Back.** The message side of a postcard, with a "POST CARD" header, a stamp (the horse) with a postmark, a "Dear Friend" note, address lines, a checklist of what's inside, a photo → page pair, and the barcode box.
- **Build.**
  1. `python3 tint.py 01s 13 15 21 25 29` makes `tNN.jpg` from `int2/p2/NN.jpg` (an `s` suffix also tints the sky blue).
  2. Put the fonts (Anton, Pacifico, Alfa Slab One, Fraunces, Atkinson) in `fonts/`.
  3. Copy the line art `l13s.png` and `l21s.png` (900 px wide, from `d2/`).
  4. Run `node render.js`, then set the MediaBox to 1264.38 x 810 pt.

## Current cover: v17 (chosen 2026-12-24)
`cover.html` is v17: v16 with a large front photo (photo 21, 344 ppi of real detail) and the colored-in page as an
overlapping card. Details and the photo crop recipe are in `redesign-v17/README.md`. v16 is kept as `cover-v16.html`,
v12 as `cover-v12.html`. Build: put the images and fonts beside cover.html, `node render.js`, then reset the
MediaBox/CropBox to 1264.38 x 810 pt for KDP, and run `kdp/tools/proof_book.py`.

## Current cover: v18 (chosen 2026-12-25)
`cover.html` is v18: the large postcard photo of the two boys alone on the front, and that scene as a blank page and
colored in on the back. Details in `redesign-v18/README.md`. v17 is kept as `cover-v17.html`.

## Current cover: v19 (chosen 2026-12-25)
`cover.html` is v19: v18 plus the Postcards from Yesterday series seal (front, back, gold volume disc on the spine).
Details in `redesign-v19/README.md`; series rules in `kdp/SERIES-STYLE-GUIDE.md`. v18 is kept as `cover-v18.html`.

## Current cover: v21 (chosen 2026-12-26)
`cover.html` is Mock-up A (`redesign-v20a/`) with the volume number taken off the spine: scalloped snapshot edge on the
front photo, "Memories of" in Yellowtail, "HOME" in Ultra with a red 3D shadow, Art Deco rules with stars, series seal on
the front and back. Spine: title and author only. New font files and licenses in `fonts/`. v19 kept as `cover-v19.html`.
