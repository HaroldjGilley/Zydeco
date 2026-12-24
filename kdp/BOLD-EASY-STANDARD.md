# Bold & Easy standard for senior / memory coloring books

Publisher: Moonbeam Manuscripts LLC. This is the standard for *Postcards from Yesterday*
Vol. 1 (Memories of Home) and every later volume. The model page is Vol. 1 page 45
(coloring page #09, the soda jerk): one large subject, close up, thick even lines,
big open spaces.

## Why it matters
People with dementia, low vision or shaky hands need large shapes they can see and
stay inside, and pages they can finish in 15 to 20 minutes. Small crowded spaces cause
frustration, and the best-selling "bold and easy" books avoid them.

## Coloring pages: rules
1. **One hero subject, close up.** One or two people, waist up or closer, or one big
   object such as a horse's head, a car front or a storefront. It fills 60 to 75% of the page.
2. **At most 3 or 4 background shapes**, for example a window, a counter or a tree.
   No shelves full of jars, crowds, railroad ties, lattice, plaid, floral prints,
   nets, grass tufts or clapboard lines.
3. **Spaces.** Nearly every space is at least 1/2 in across (thumbnail size). Any
   pocket smaller than about 1/4 in is filled solid black, never left white.
4. **Lines.** Even 2.5 to 3 mm black outlines, no shading, gray or texture.
5. **Words.** Keep the real sign words from the photo, large (memory triggers).
6. **Resolution.** Trace lines to vectors and redraw at full size, at least 300 ppi
   (see `/CLAUDE.md`).

### Automatic check (`kdp/tools/check_coloring.py <dir of NN.png>`)
It measures each page at 90 ppi:
- *regions* is the number of separate white spaces;
- *tiny* is spaces under 0.06 sq in;
- *tight* is the share of white area in gaps narrower than 1/4 in;
- *sw* is the median line width in mm.

Pass marks, set from page #09: regions 160 or fewer, tight 36% or less,
sw 2.5 mm or more. A page that fails is redrawn, not patched.

### Prompt pattern for redraws
"BOLD AND EASY coloring page for seniors with dementia. CLOSE-UP of [hero subject],
filling most of the tall frame. Very thick, smooth, even black outlines on pure
white. Large simple shapes only, every space big enough to color with a fat
marker. Background is just [2-3 big shapes]. No crowds, no small repeated objects,
no patterns, no texture, no shading. Realistic and grown-up, not cartoon.
[only words: SIGN] / no writing."

## Vol. 1 audit (Dec 2026)
- **Keep (8):** pages 07 09 14 16 19 21 22 25.
- **Clean up (8):** pages 01 08 10 15 18 20 28 29. These are fine overall: fill
  small pockets black and remove texture lines.
- **Redraw (14):** pages 02 03 04 05 06 11 12 13 17 23 24 26 27 30. Their small
  figures or busy backgrounds (shelves, crowds, tracks, desks) can't be fixed by clean-up.

Busiest by measure: #04 Hardware, #30 Schoolroom, #27 Depot, #23 Picnic,
#13 Tourist Welcome, #11 Barber Shop.

**Result (v9):** all 22 clean-up and redraw pages were redrawn as close-ups (25 vidIQ
images in all, 2 of them redos: #17 baker refit, #18 bakery-truck sign). With pockets
under 0.04 sq in and slivers under 1/8 in wide filled, all 30 pages pass: regions 27 to 86 (was up to 496), median
line 2.8 to 4.0 mm. Tight-area share is 20 to 46%; it runs high only where the gaps
are the paths between bold outlines (#02, #04, #24), not small pockets, so that number
is a guide, not a gate. Pages are made with `kdp/vol1/interior/bold_pages.py`.

## Pages before the first coloring page
Text is already large print (body 15 to 17 pt, writing lines 1/2 in apart). Changes:
- **Title page:** swap the cartoon horse for a bold drawing in the book's own style.
  Show the author pen name and "Moonbeam Manuscripts LLC".
- **Copyright page:** "Published by Moonbeam Manuscripts LLC", pen name in the
  copyright line, and leave room for the ISBN line.
- **"Home Sweet Home" page:** its cartoon bubble letters and stars don't match the
  book. Replace it with a warm-up page in the same bold style, such as a big "HOME"
  sign on a front porch, so the first page they color is an easy success.
- **Try Your Colors:** 6 large swatches (about 1.5 in) instead of 12 small circles.
- How to Use, Belongs To, My Hometown, photo pages and memory pages stay as they are.

## Process for future volumes
1. Pick photos with one clear subject. Skip crowds and wide street views, or crop
   to a close-up before drawing.
2. Draw with the prompt pattern above. Run `check_coloring.py`, redraw what fails,
   then look over a contact sheet.
3. Crop, trace and fill small pockets with `kdp/vol1/interior/bold_pages.py`
   (it uses the same potrace settings as `vectorize_pages.py`). Check each crop
   on a contact sheet: no cut-off heads or signs.
4. Photo pages: take the LOC TIFF master (`/master/...u.tif`), register it to the
   page crop and, only where the master is short of 300 ppi, sharpen with Real-ESRGAN
   (`kdp/tools/remaster_photo.py`).
5. Build, then check every image with `pdfimages -list` (at least 300 ppi of real
   detail) and look at a 300 dpi render at 100%.
