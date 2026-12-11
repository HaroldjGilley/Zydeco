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
