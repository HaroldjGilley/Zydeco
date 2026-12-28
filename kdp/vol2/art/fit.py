"""Make a fitted source: rows y0..y1 of src/sNN.jpg, padded with white at the sides (and `pad` extra
on every side) so the whole subject fits the page shape 8.625 x 11.25 with top 0.
Usage: python3 fit.py NN y0 y1 [pad_frac]   ->  src/sNN-fitted.jpg"""
import sys, numpy as np
from PIL import Image
R=8.625/11.25
n,y0,y1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); pad=float(sys.argv[4]) if len(sys.argv)>4 else 0
a=Image.open(f'src/s{n}.jpg').convert('L'); W=a.width; c=a.crop((0,y0,W,y1)); H=c.height
p=int(H*pad); H2=H+2*p; W2=max(W+2*p,round(H2*R)); H2=max(H2,round(W2/R))
o=Image.new('L',(W2,H2),255); o.paste(c,((W2-W)//2,p)); o.save(f'src/s{n}-fitted.jpg',quality=95); print(n,o.size)
