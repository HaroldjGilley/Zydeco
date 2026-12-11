# Memories of Home: ready-made KDP books

Retail reminiscence coloring books built from public-domain Library of Congress photos (FSA/OWI collection),
using the same builder as custom orders.

## Rebuild a volume (example: vol1)
1. `python3 kdp/tools/harvest.py` lists candidate photos. Each volume keeps its picks in `vol1/sources.json`.
2. Download each pick's master scan (`.../master/pnp/fsa/...a.tif`, about 300 MB; fall back to `u.tif`),
   shrink it to 3200 px grayscale JPEG, crop the film border, and save it as `<folder>/photos/NN-III.jpg`,
   matching the names in `order.json` captions.
3. Copy `vol1/order.json` into the folder and run `node orders/build-book.js <folder>`. Turn `sharpen` off, because
   the scans are already large. It builds a 128-page interior with 4 blank pages at the end, and the cover.
4. `python3 kdp/tools/backmatter.py order.json sources.json 612 792 back.pdf` makes the credits, custom-book ad
   (QR to the Stripe link) and memories page. Merge it onto the last 4 pages with pypdf `merge_page`.
5. `python3 kdp/tools/stripfonts.py in.pdf out.pdf` on the interior and the cover: KDP rejects unembedded fonts.

Listing text, keywords and the AI disclosure are in `vol1/amazon-listing.md`.
