from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject
w=PdfWriter(); w.append('body.pdf'); w.append('back.pdf')
for p in w.pages:
    b=RectangleObject([0,0,621,810]); p.mediabox=b; p.cropbox=b
w.write('memories-of-home-interior-v3-kdp.pdf')
r=PdfReader('memories-of-home-interior-v3-kdp.pdf'); print(len(r.pages), {tuple(map(float,p.mediabox)) for p in r.pages})
