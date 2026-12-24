# Standing requirements

- **Print resolution (KDP and Lulu):** every image in an interior or cover must be
  at least 300 ppi at its printed size, and that detail must be real. Never meet the
  number by enlarging a small image: line art is traced to vectors and redrawn at
  full size (`kdp/vol1/interior/vectorize_pages.py`); photos are sharpened with
  Real-ESRGAN (see README). Check every PDF with `pdfimages -list` before delivery,
  and look at a 300 dpi render of a coloring page at 100% for jagged edges.
