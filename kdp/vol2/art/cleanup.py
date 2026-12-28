"""Hand clean-ups applied after retrace.py (run it again after any retrace):
erase the leftover black edge bars on 18 and 20, and the stray mark at the bottom left of 28."""
import numpy as np
from PIL import Image
from scipy import ndimage
for n in ['18','20','22']:
    a=np.array(Image.open(f'lineart/{n}.png').convert('L')); w=a.shape[1]
    for cols in (range(0,60),range(w-60,w)):
        d=[c for c in cols if (a[:,c]<128).mean()>0.9]
        if d: a[:,min(d):max(d)+1]=255
    Image.fromarray(a).save(f'lineart/{n}.png',dpi=(360,360))
a=np.array(Image.open('lineart/28.png').convert('L')); lab,k=ndimage.label(a<200)
for i in np.unique(lab[3970:4046,560:730]):
    if i:
        ys,xs=np.nonzero(lab==i)
        if xs.max()<760 and ys.min()>3900: a[lab==i]=255
Image.fromarray(a).save('lineart/28.png',dpi=(360,360))
