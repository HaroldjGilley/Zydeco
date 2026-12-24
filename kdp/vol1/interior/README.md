# Interior v3: bestseller format (138 pages, 8.5 x 11 WITH BLEED, black ink)

Modeled on top-selling large-print senior coloring books:
- **Full-page coloring art (v3).** Each drawing runs off all four edges of an 8.625 x 11.25 in bleed page, with no frame and no title. `fit.py` fits each drawing to the page: wherever the top or bottom edge is clear sky or ground it extends it with white (150 px), then trims the sides only as much as needed (0–16%, centered). Lines are upscaled to at least 328 ppi. Every coloring page is on a right-hand page with a blank back.
- **Large-print photo pages**: 36pt title, 16pt place line, and 16pt conversation starters.
- **Hand-lettered bonus pages**: "Home Sweet Home" at the front and "The Good Old Days" at the end.
- **Front matter**: title page, copyright, "This Book Belongs To", the caregiver guide, and Try Your Colors.
- **A memory page in every scene slot.** It's a lined page with "Colored by / Date". It sits in the right-hand page that was blank before, so there's no fully blank spread. The first one is "My Hometown", a fill-in page.

Each scene takes 4 pages:
1. the memory page for the previous scene (right-hand);
2. the photo (left-hand);
3. the coloring page (right-hand);
4. a blank back.

## Build steps
1. Upscale the line art into `d/NN.png` (2.4x, crisp threshold; see `../cover/halfcolor.py`).
2. Run `python3 make_html.py ../order.json <photos dir> interior.html`, then `node render.js`. That writes `body.pdf` (134 pages).
3. Run `python3 ../../tools/backmatter.py ../order.json ../sources.json 612 792 back.pdf`, then join `body.pdf` and `back.pdf` with pypdf. The result is 138 pages.

The cover must match the page count. At 138 pages the spine is 0.3108 in and the full cover is 17.5608 x 11.25 in.

v3 build: `python3 fit.py` (writes the preview `crops.png`), upscale into `d2/`, `make_html.py`, `render.js`, `backmatter.py ... 621 810 back.pdf`, then `join.py` (sets every page to exactly 621 x 810 pt).

## Full-page photo pages (v4)
Photo pages are full bleed as well. `pfit.py` crops each photo to the page shape and upscales it to 2588 x 3375 px (300 ppi) in `p2/NN.jpg`.
- The title, place, year and conversation starters sit in one white box at the bottom of the photo.
- `pov.json` holds the hand-tuned settings: the horizontal crop position for each photo (0–1, default 0.5), and `NNp: "t"` to move the text box to the top (used for 16 and 28).

## v6 coloring pages: full page, with the photos' own words
`fill.py` replaces `fit.py` and builds every coloring page edge to edge.
1. **No white padding.** Each drawing is cropped straight to the page shape, so the art runs off all four edges.
2. **Outdoor scenes get scenery.** Clouds and a sun go in the empty sky, and flowers go on empty ground, all as outlined shapes to color. Indoor scenes (`INDOOR`) are left as drawn.
3. **Sign words from the photos.** `signs.json` lists each blank sign in a drawing (a seed point at 1408 × 1536 line-art scale) and the words the photo shows: HARDWARE, BARBER, MONTY'S DINER, 'M' SYSTEM BAKERY, CHAMPAIGN COUNTY FAIR GROUNDS. Drawing 13 already had TOURIST WELCOME.
4. **Print size.** `hires()` writes `d2/NN.png` at 3103 × 4046 px.

Run `python3 fill.py $(seq 1 30)` from a folder that holds `alfa.ttf` (Alfa Slab One), with `../cover4/line/` and `../int2/d2/` beside it.

## v7: realistic "bold & easy" redraws (all 30 pages)

Each page was redrawn from its Library of Congress photo by vidIQ image generation
(default model, 9:16, the LOC `...r.jpg` as reference image, 12 credits each,
420 credits in total: 6 sample images, 27 pages, and 2 redos of pages 20 and 29 with fewer people).

Prompt pattern: "BOLD AND EASY adult coloring book for seniors ... very thick, smooth,
uniform black outlines on pure white, no shading/gray/hatching/texture lines ...
realistic and grown-up, not cartoon ... keep everything important in the middle
three-quarters of the tall frame ... [only words: SIGN] / no writing. Scene: ..."
Sign words kept: HARDWARE (04), BARBER (10), TOURIST WELCOME (13), MONTY'S DINER (15),
'M' SYSTEM BAKERY (18), CHAMPAIGN COUNTY FAIR GROUNDS (24).

`realistic_pages.py` crops each 1152x2048 drawing to the page shape (auto crop top =
least ink cut away; overrides used: 07:40 19:230 20:240 26:250 29:150, and earlier
01:200 15:330 21:262), keeps ink <150, drops specks <25 px, thickens lines
2 px, and upscales to 3103x4046 (300 ppi full-bleed), written to `int2/d2/NN.png`.
fill.py's clouds and flowers are no longer used. Interior output: 138 pages,
621x810 pt, images 300 ppi, fonts embedded.

## v8: traced lines, true print resolution

The v7 pages had enough pixels (3103x4046 = 360 ppi) but were enlarged from 1152 px
drawings, so line edges showed stair-steps at print size. `vectorize_pages.py` now
does the same crop, speck removal and 2 px thickening at the drawing's own size,
then traces the lines into smooth curves with potrace (`-a 1.2 -O 0.6 -t 10`) and
redraws them anti-aliased straight at 3103x4046 (360 ppi). No enlarging step is left.
Usage: `python3 vectorize_pages.py <dir with sNN.jpg> <out dir> '{"NN": crop_top, ...}'`
(needs `apt-get install potrace`). Interior output: 138 pages, 621x810 pt, every
image 300 ppi or more, fonts embedded.

## v9: Bold & Easy close-ups, June Hollis / Moonbeam Manuscripts LLC
- 22 pages (01 02 03 04 05 06 08 10 11 12 13 15 17 18 20 23 24 26 27 28 29 30) were
  redrawn as close-ups by the `kdp/BOLD-EASY-STANDARD.md` prompt; 07 09 14 16 19 21 22 25 kept.
  `python3 bold_pages.py <dir of sNN.jpg> d3 "$(cat bold_tops.json)"` crops, traces
  (potrace, 3103 x 4046 at 360 ppi) and fills pockets under 0.04 sq in and slivers
  under 1/8 in black. `W` is the warm-up "Home Sweet Home" porch page.
- Photo pages come from the LOC TIFF masters: `kdp/tools/remaster_photo.py` registers
  each old page to its master and resamples it. 19 masters give 314 to 1081 ppi of real
  detail; 11 (04 07 08 13 14 19 20 21 23 24 29) give 188 to 270
  and get one Real-ESRGAN x4 pass first. Tones are matched to the earlier pages.
- Front matter: title art is drawing 25, byline JUNE HOLLIS, MOONBEAM MANUSCRIPTS LLC;
  copyright "© 2026 June Hollis, Published by Moonbeam Manuscripts LLC"; Try Your Colors
  has 6 big boxes. Cover: pen name on front and spine, moon mark and MOONBEAM MANUSCRIPTS
  on the back.

## v10: proofed
- Proofed word by word with the `kdp-proof` skill (`kdp/tools/proof_book.py`). Fixed:
  - the `&#x27;` misprint on page 108 (from the escaping in `make_html.py`);
  - 13 captions that didn't match their photos or the LOC record (#19 is now "Choosing the Fruit");
  - the #12 drawing, now showing the photo's P.O. BOTTO sign;
  - the cartoon "Good Old Days" page, redrawn in the bold style (`d3/G.png`);
  - digits in body text now use the same weight as the words (add `fraunces-latin-400-normal.woff2`
    and `-400-italic` from `@fontsource/fraunces` to `fonts/`).
- The copyright page has an ISBN line from `order.json` → `isbn`. The custom-book order/QR page is
  off unless `order.json` sets `"promo": true`; a blank page keeps the count at 138.

## v15: large print
All reader text is 16 pt or larger, so the cover's "Large-Print" claim and KDP's Large Print box hold:
conversation prompts 18 pt, tips 18 pt, guide 17 pt, place/date lines 17 pt, title, copyright and
"Colored by" lines 16 pt, and the introduction on the photo credits page 16 pt. Only the credit entries themselves (12 pt) are smaller.
Title page subtitle: "A Large-Print Coloring Book for Seniors" (same on the cover and in the listing).
