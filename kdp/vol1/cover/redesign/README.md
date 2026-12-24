# Front cover redesign mock-up (not yet chosen)
- `regions.py NN` labels the white regions of coloring page NN (`reg NN.png` shows the ids);
  `color.py NN mNN.json out.png` flat-colors them (unlisted regions take the nearest color).
  Run from a folder beside `int2/` (the drawings) and `cover9/fonts`.
- `front.html` is the 8.625 x 11.25 in front panel (with bleed); `shot.js` renders it, `safe2.js`
  lists text closer than 0.375 in to the trim.
