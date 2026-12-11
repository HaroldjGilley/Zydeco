# Usage: python3 stripfonts.py in.pdf out.pdf  -- drop font resources a page never uses (KDP flags unembedded fonts)
import sys, re
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, DictionaryObject
w = PdfWriter(clone_from=PdfReader(sys.argv[1]))
for p in w.pages:
    if '/Resources' not in p: continue
    res = DictionaryObject(p['/Resources'].get_object())  # a private copy: pages share one resource dict
    fonts = res.get('/Font')
    cs = p.get_contents(); data = cs.get_data() if cs is not None else b''
    used = {m.decode() for m in re.findall(rb'/([^\s/\[\]()<>{}%]+)\s+[\d.]+\s+Tf', data)}
    if fonts is not None:
        res[NameObject('/Font')] = DictionaryObject({NameObject(k): v for k, v in fonts.get_object().items() if k[1:] in used})
    p[NameObject('/Resources')] = res
w.write(sys.argv[2])
