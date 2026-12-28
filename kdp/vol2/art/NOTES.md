# Vol 2 line art notes
- Trace: `bold3.py` (bold_pages.py + eye-white protection), POCKET=0.012. Pages without close faces (01,04,05,07,08,13,15,28,W,G) use the plain trace (no eye protection).
- Crops: tops in `tops_final.json`. Pages 02 and 06 are traced from `s02-fitted.jpg` / `s06-fitted.jpg` (white side margins so the head and the handle/sign both fit), top 0; page 02 with DIL=3.
- Score: `chk.py` (check_coloring.py covering W, 1-30, G). All 32 pass: lines 2.8-4.0 mm, regions 11-104.

## Final pass (board fixes)
- 02: redrawn a third time (12 credits) so his face stays open: simple eyelids, no shading. Fit rows 0..1840 so the basin shows. sw 2.82, 107 regions.
- 05: re-fit rows 60..2030 so the horses' ears are not cut off.
- cleanup.py: run after retrace.py. It erases the edge bars on 18 and 20 and the stray mark on 28.
- 07, 16, 21, 29, 30: after the re-fit and pocket 0.04 retrace they read fine, so no redraw.
