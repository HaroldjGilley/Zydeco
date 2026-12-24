---
name: kdp-proof
description: Word-by-word accuracy proof of a KDP or Lulu book (interior and cover) before any delivery. Use every time a book PDF or cover is built or rebuilt, and whenever the user asks to proof, check, review or verify a book.
---

# Book proof (run before every delivery)

A book is not delivered until this proof has no open FAIL and every WARN is explained.

## 1. Machine check
```
python3 kdp/tools/proof_book.py kdp/<vol> <interior.pdf> <cover.pdf> --out <scratch>/proof.md
```
Needs `hunspell` + `hunspell-en-us` (apt) and `pymupdf`. It checks:
- template leaks (`&#x27;`, braces, "None", placeholders such as the ISBN);
- spelling;
- banned names (`order.json` → `proof.banned`) and required names: author and publisher on the title page, copyright page and cover;
- every caption against its photo page, memory page, credits line and LOC record;
- "page N" references;
- year-range and count claims;
- date-range wording;
- doubled words;
- 300 ppi images.

Add the book's own proper nouns to `proof.words`, not to a global list.

## 2. Word-by-word read (the tool cannot do this)
1. Read `<scratch>/proof.pages.txt` in full, every page, interior and cover. For each sentence ask whether it is:
   - spelled right;
   - grammatical;
   - consistent with the rest of the book: same title, subtitle, series, volume, era wording, author, publisher and counts;
   - true.
2. Check each photo page's words against the photo itself, not only the LOC title. Look at a contact sheet of the photos. Change any line that describes something the photo doesn't show ("two boys in overalls" when one wears trousers), and any line that claims more than the record supports (the exact fruit, "before dawn").
3. Look at every coloring page for lettering. Compare sign words with the photo, letter by letter. Look for stray symbols the drawing model added (a "music note" mailbox flag, fake text). OCR (`tesseract`) misses hollow letters, so look with your own eyes.
4. Render the cover at 150 dpi and look at every text element. Look for:
   - text running past its shape (ribbons, badges);
   - overlaps (postmarks on titles, waves over words);
   - elements outside the safe area (`safe.js`);
   - spine text that is centered and matches the title page.
5. Front and back matter:
   - the ISBN line is filled from `order.json`;
   - the copyright holder is the pen name;
   - the publisher is right;
   - no promotional or order page unless `order.json` sets `"promo": true`;
   - the photo credits list each picture once, with the right LOC number.
6. Typography: numbers match the weight of the words around them; quotes are curly; ranges use an en dash.

## 3. Report
Give the user a short table with each page or element, the problem, and the fix made or the decision needed. Then rebuild and run step 1 again until it has no FAIL. The ISBN FAIL stays open until the user supplies the number, or sets "isbn": "omit" in order.json to leave the line out (KDP allows that). Say so rather than hiding it.
