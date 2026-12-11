# Interior v2: bestseller format (138 pages, 8.5 x 11, no bleed, black ink)

Modeled on top-selling large-print senior coloring books:
- **Coloring pages** hold one big drawing and nothing else: no title, a thick rounded frame, 7.3 in wide, lines upscaled to over 300 ppi. Every coloring page is on a right-hand page with a blank back.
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
