# Standing requirements

- **Coloring pages:** follow `kdp/BOLD-EASY-STANDARD.md` (big, bold, close-up; run `kdp/tools/check_coloring.py`).
- **Print resolution (KDP and Lulu):** every image in an interior or cover must be
  at least 300 ppi at its printed size, and that detail must be real. Never meet the
  number by enlarging a small image: line art is traced to vectors and redrawn at
  full size (`kdp/vol1/interior/vectorize_pages.py`); photos are sharpened with
  Real-ESRGAN (see README). Check every PDF with `pdfimages -list` before delivery,
  and look at a 300 dpi render of a coloring page at 100% for jagged edges.
- **Proof every book before delivery:** run the `kdp-proof` skill (`.claude/skills/kdp-proof`,
  `kdp/tools/proof_book.py`) on the interior and cover after every build. No FAIL may be open,
  and the word-by-word read covers every page, every caption against its photo, and every
  word drawn in a coloring page.
