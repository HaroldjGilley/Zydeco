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
