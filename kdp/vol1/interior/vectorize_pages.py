import sys, json, subprocess, numpy as np
from PIL import Image
from scipy import ndimage
R=8.625/11.25; SRC=sys.argv[1]; OUT=sys.argv[2]; tops=json.loads(sys.argv[3])
TW,TH=3103,4046
for n,top in tops.items():
    a=np.asarray(Image.open(f'{SRC}/s{n}.jpg').convert('L'),dtype=np.float32); m=a<150
    W=a.shape[1]; H=round(W/R); m=m[top:top+H]
    lab,k=ndimage.label(m); sz=ndimage.sum(m,lab,range(1,k+1))
    keep=np.isin(lab,np.nonzero(sz>=25)[0]+1)
    keep=ndimage.binary_dilation(keep,iterations=2)
    Image.fromarray(np.where(keep,0,255).astype(np.uint8)).convert('1').save(f'm{n}.pbm')
    sc=max(TW/W,TH/H)*1.0005
    subprocess.run(['potrace','-b','pgm','-x',f'{sc:.6f}','-a','1.2','-O','0.6','-t','10','-o',f'v{n}.pgm',f'm{n}.pbm'],check=True)
    im=Image.open(f'v{n}.pgm').convert('L'); w,h=im.size
    l=(w-TW)//2; t=(h-TH)//2; im=im.crop((l,t,l+TW,t+TH))
    im.save(f'{OUT}/{n}.png',dpi=(360,360)); print(n,(w,h),'->',im.size,flush=True)
