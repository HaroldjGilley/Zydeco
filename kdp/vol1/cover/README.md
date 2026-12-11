# Volume 1 cover (KDP full wrap, 17.538 × 11.25 in, 128 pages on white paper)

`cover.html` is the design. Rendering it needs these files beside it:
- `fonts/`: Fraunces 900, 700 and 600 italic, and Atkinson Hyperlegible 400 and 700 (woff2, from `@fontsource/*` on npm)
- `img/`, made from the book's `photos/` and the drawings in `out/drawings-*.json`, which are stored in photo order:
  - `hero-photo.jpg`: photo 13, the filling station, 1300 px wide
  - `hero-draw.jpg`: photo 13's drawing, colored region by region with scipy `ndimage.label` and seed points, with the lower right left blank
  - `th-*.jpg`: front strip thumbnails, 600 px square
  - `bp-*.jpg` / `bd-*.jpg`: back grid photo and drawing, 520 × 600

`node render.js` writes `cover.pdf`. Then set the MediaBox to the exact KDP width
(0.25 + 17 + pages × 0.002252 in). Chromium rounds the width up by about 0.005 in.
