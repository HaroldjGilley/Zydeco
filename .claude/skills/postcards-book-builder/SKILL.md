---
name: postcards-book-builder
description: Build the next volume of the Postcards from Yesterday large-print coloring series for seniors (June Hollis, Moonbeam Manuscripts LLC) from a chosen title to KDP-ready interior, cover and listing, in about three owner touches. Use when the owner asks to start, build or continue a volume (Vol. 2 Memories of the Farm onward).
---

# Postcards from Yesterday: volume builder

Goal: the owner chooses the title, approves one credit spend, and approves the finished book.
Everything else is done here, then checked by the `postcards-editorial-board` skill and the
`kdp-proof` skill. Never deliver a volume that has not passed both.

## Owner touches (only these)
1. **Title** (already recorded in `kdp/SERIES-STYLE-GUIDE.md` section 0).
2. **Credit approval** for the line art: quote the total vidIQ credits (count x price from
   `vidiq_generation_models_list` for the model used on Vol. 1, plus about 15% for redos) and the
   current balance, then wait for a yes. Do not choose a different model unless the owner names one.
3. **Final approval**: one message with the front, a contact sheet, the board summary and the
   upload files. Then the owner uploads to KDP (or uses `KDP-CHROME-PROMPT.txt`) and orders a printed proof.
Anything else is decided here using the series guide; list judgment calls in the board summary instead of asking.

## Inputs every volume reuses
- Series rules: `kdp/SERIES-STYLE-GUIDE.md` (layout, seal, fonts, colors, spine, subtitle).
- Drawing rules: `kdp/BOLD-EASY-STANDARD.md` and `kdp/tools/check_coloring.py`.
- Vol. 1 as the template: `kdp/vol1/` (order.json, sources.json, interior scripts, cover/cover.html = v21).
- Print rules: `/CLAUDE.md` (every image at least 300 ppi of real detail; trace line art; Real-ESRGAN only for photos).

## Steps
Work in `kdp/volN/` (copy Vol. 1's structure) with scratch output in the session scratchpad.

1. **Photos (30 + 8 backups).** Harvest the LOC FSA/OWI collection with subject queries
   (`kdp/tools/harvest.py` pattern; `www.loc.gov` and `tile.loc.gov`; retry 429s). Keep only
   "no known restrictions" items with a master TIFF. Reject crowds, hardship, sad or demeaning
   scenes, and every LOC id already used in an earlier volume's `sources.json`. One hero subject
   per photo; variety across the book. Write `sources.json` and a contact sheet; look at it.
2. **Photo pages.** Download each master, crop to the page (`pfit.py`, `pov.json`), sepia recipe from
   the series guide, `remaster_photo.py` (Real-ESRGAN only where the master gives under 300 ppi).
   Check real ppi and a 300 dpi crop at 100%.
3. **Captions and prompts** in `order.json`: title (2 to 4 words), "Place, State · Year" from the LOC
   record, three gentle conversation starters per photo (invite, never quiz; no "do you remember";
   at least one sensory line; one that lets the reader talk about their own life). Every line must
   be true of the photo itself. Large print: 16 pt or more everywhere a reader reads.
4. **Line art (after the credit approval).** One image per photo with the Bold & Easy prompt pattern
   and the LOC `r.jpg` as reference, 9:16. Keep real sign words only when large. Run
   `check_coloring.py`; redraw failures (do not patch). Then `bold_pages.py` (crop, potrace trace,
   fill small pockets, 3103 x 4046 px at 360 ppi). Warm-up page and closing page in the same style,
   on the volume's theme (Vol. 2: a barn-door "FARM" sign warm-up; a closing scene such as a porch at sunset).
5. **Interior.** `make_html.py`, `render.js`, `backmatter.py`, `join.py` exactly as Vol. 1's README.
   Same page map: front matter, then each scene as memory page / photo / coloring page / blank back;
   all coloring pages on right-hand pages; 8.625 x 11.25 in with bleed.
6. **Cover.** Copy `kdp/vol1/cover/cover.html` (v21). Change only: the big title word, the ground color
   (series guide section 0), the front photo, the back blank/colored pair (a page from this volume),
   the series line and seal number, and the back copy. Spine width = pages x 0.002252 in (white paper);
   recompute the wrap. Spine carries title and author only.
7. **Listing.** `amazon-listing.md`, `KDP-UPLOAD-SHEET.md` and `KDP-CHROME-PROMPT.txt` from Vol. 1's,
   with this volume's title, number, description, keywords and categories. Same subtitle, series name,
   author, imprint, price logic and AI disclosure wording (adjusted to what was actually made with AI).
8. **Checks.** Run the `postcards-editorial-board` skill, apply its fixes, then the `kdp-proof` skill.
   No open FAIL. Record the volume's status in the series guide section 0.
9. **Deliver** (owner touch 3) and commit everything in `kdp/volN/` with the attribution trailer.
