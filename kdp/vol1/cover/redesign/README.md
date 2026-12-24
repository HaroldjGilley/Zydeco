# Front cover redesign mock-up (not yet chosen)
- `regions.py NN` labels the white regions of coloring page NN (`reg NN.png` shows the ids);
  `color.py NN mNN.json out.png` flat-colors them (unlisted regions take the nearest color).
  Run from a folder beside `int2/` (the drawings) and `cover9/fonts`.
- `front.html` is the 8.625 x 11.25 in front panel (with bleed); `shot.js` renders it, `safe2.js`
  lists text closer than 0.375 in to the trim.

## Chosen (v11)
The redesign is now the cover: `../cover.html` (full wrap; `render.js` makes `cover.pdf`, then reset
MediaBox/CropBox to 1264.38 x 810 pt for `cover-kdp.pdf`). Images it needs beside it: `c09w.jpg`, `c13w.jpg`
(from `color.py`), `ph13.jpg` (photo 13 at 1300 px wide), plus `t21.jpg`, `t25.jpg`, `l21s.png` and `fonts/`.
Changes from the mock-up: softer airmail blue (#5b80a8), the line "A gift for parents & grandparents",
"Caregiver guide inside", and the same airmail frame round the sepia postcard back.
The old postcard cover is kept as `../cover-v10-postcard.html`.
