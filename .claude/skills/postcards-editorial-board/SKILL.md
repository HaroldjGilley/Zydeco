---
name: postcards-editorial-board
description: Run the Postcards from Yesterday editorial board (nine desks plus an editor-in-chief) on a volume of the large-print senior coloring series before it goes to KDP, then apply and verify the fixes. Use whenever a volume's interior or cover is built or rebuilt, and when the owner says run the board, check the book, final check, or is it ready for KDP.
---

# Postcards from Yesterday editorial board

The board is a publishing-house review of one volume: interior PDF, cover PDF, `order.json`,
`sources.json`, the listing and the source images. It runs before every delivery, with the
`kdp-proof` skill after it. The owner should only see the result and any true decisions.

## Ground rules (every desk)
- The reader is an older adult, often living with dementia, low vision or shaky hands; the buyer is
  usually an adult child, a caregiver or an activity director. Dignity first: nothing childish,
  sad, quizzing or demeaning.
- Series parity with earlier volumes (`kdp/SERIES-STYLE-GUIDE.md`): same subtitle, layout, seal,
  fonts, page map and voice. A change to a shared element is applied to every volume or not at all.
- Print: every image at least 300 ppi of real detail at printed size (`/CLAUDE.md`); line art traced,
  never enlarged; photos sharpened only with Real-ESRGAN where the master falls short.
- No em dashes in reader text. Curly quotes. Numbers in Fraunces. Reader text 16 pt or larger.
- Every finding gives the page, the exact current text or element, why it matters, and the exact fix.
  Rank CRITICAL (blocks KDP or harms a reader), IMPORTANT (a professional would fix it), NICE.

## Procedure
1. **Brief.** In a scratch `board/` folder: `BRIEF.md` (volume, reader, buyer, page map, series rules,
   report format), the page text (`pdftotext -layout`), a 150 dpi render of every page, a contact
   sheet of the coloring pages, one of the photo pages, the cover at 150 dpi, and the front at 145 px
   beside every earlier volume's front.
2. **Desks** run in parallel as background agents (subagents cannot write report files; take each
   report from its hand-back). Each reads the brief and its materials:
   1. **Line Art desk.** Every coloring page against `BOLD-EASY-STANDARD.md`: one hero subject close up,
      3 or 4 background shapes, spaces at least 1/2 in, pockets under 1/4 in filled, even 2.5 to 3 mm
      lines, no gray or texture; `check_coloring.py` numbers; cut-off heads, hands or signs at the crop;
      extra fingers, warped faces, melted objects and other AI artifacts; every drawn word letter by letter
      against the photo; stray symbols. Verdict per page: keep / clean up / redraw.
   2. **Photo and Rights desk.** Each photo page against its LOC record: right item, place, date and
      photographer; rights wording; no repeats of earlier volumes; master used; crop keeps the subject;
      sepia consistent; real ppi from `pdfimages -list` plus a 300 dpi crop at 100%; no dust or scratches
      left on faces.
   3. **Caption and Prompt desk.** Every title, place line and conversation starter: true of the photo
      itself, not only the record; gentle invitations, never tests ("Do you remember" is banned); one
      sensory prompt and one personal prompt per page; no repeats across the book; reading grade 6 or
      under; spelling, grammar, curly quotes, no em dashes.
   4. **Reader Experience desk.** Five personas: a woman with mid-stage dementia in memory care; a man
      with macular degeneration and a tremor; a widower who grew up on a farm that was lost; a reader who
      grew up in a city; a Black grandmother from the rural South. Flag anything that could upset, confuse
      or exclude, and pages too hard to finish in 20 minutes.
   5. **Production desk.** Page count, page map and parity (coloring pages right-hand with blank backs),
      trim and bleed (8.625 x 11.25 in), safe margins, text sizes, fonts embedded (`pdffonts`), every image
      at least 300 ppi (`pdfimages -list`), PDF metadata title, no blank or overflowing pages, front and
      back matter complete, photo credits list every picture once with the right LOC number.
   6. **Cover and Brand desk.** Full-wrap math for the page count, spine width and text clearance
      (1/16 in from folds), 0.125 in safe zone, barcode box (2 x 1.2 in, lower right of back) empty,
      fonts embedded, every word spelled right, back claims match the interior, seal number and series
      line right, series parity against earlier fronts (layout, fonts, deckle edge, seal), the volume's
      ground color, and a thumbnail gate at 145 px in color and grayscale.
   7. **Market and KDP desk.** Title, subtitle, series, author and imprint identical on cover, title page
      and listing; description (claims all true); 7 keywords (no brand names, no repeats of title words);
      3 categories; price from KDP print cost for the page count; competitor check from retailers other
      than Amazon; trademark or title-confusion risk.
   8. **Compliance and Launch desk.** Verify current KDP rules on the web first. AI disclosure answers
      match how the book was made (text and images); public-domain content note; rights log for every font,
      photo and drawing source; low-content box unticked; large-print box only if every reader text is
      16 pt or more; ISBN choice; copyright-registration note (human authorship only, attorney advised);
      printed-proof checklist (line darkness, bleed edges, marker bleed-through test on the blank backs,
      spine centering, cover color); post-launch checks (Look Inside, series page, A+ content).
      Output a tick-box pre-upload checklist.
   9. **Series Continuity desk.** Diff against the previous volume: same front matter, guide, tips and
      back matter apart from intended changes; same caption format; no reused photos or drawings; a
      recurring element that changed by accident; anything this volume improved that should go back into
      earlier volumes.
3. **Editor-in-chief.** Merge the reports, drop duplicates, resolve conflicts (prefer the reader-safe and
   print-safe option), and apply every CRITICAL and IMPORTANT fix: redraw pages that fail (within the
   approved credits; ask only if more are needed), edit `order.json` and the scripts, rebuild.
4. **Verify.** Re-run `check_coloring.py`, `pdfimages -list`, `pdffonts`, the cover checks and the
   `kdp-proof` skill. Look at the contact sheets and the front again. No open CRITICAL or FAIL.
5. **Report** to the owner, short: a table of what was fixed, what was not and why, any decision that is
   truly theirs, the ready-to-paste listing, the pre-upload checklist, and a reminder to order a printed proof.
