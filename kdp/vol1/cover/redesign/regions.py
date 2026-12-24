import sys, numpy as np, json
from PIL import Image, ImageDraw
from scipy import ndimage
n=sys.argv[1]; a=np.asarray(Image.open(f'../int2/d3/{n}.png').convert('L'))
wh=a>=128; lab,k=ndimage.label(wh); np.save(f'lab{n}.npy',lab.astype(np.int32))
sz=np.bincount(lab.ravel()); ids=[i for i in np.argsort(-sz) if i>0 and sz[i]>3000][:90]
com=ndimage.center_of_mass(wh,lab,ids)
s=0.25; im=Image.fromarray(a).convert('RGB').resize((int(a.shape[1]*s),int(a.shape[0]*s))); d=ImageDraw.Draw(im)
rng=np.random.default_rng(1); vis=np.array(im)
for i in ids: vis[(lab[::4,::4][:vis.shape[0],:vis.shape[1]]==i)]=rng.integers(150,255,3)
im=Image.fromarray(vis); d=ImageDraw.Draw(im)
for i,(y,x) in zip(ids,com):
    # put label on a pixel inside the region
    ys,xs=np.nonzero(lab[::8,::8]==i); j=len(ys)//2; y,x=ys[j]*8,xs[j]*8
    d.rectangle((x*s-2,y*s-1,x*s+22,y*s+11),fill='white'); d.text((x*s,y*s),str(i),fill='black')
im.save(f'reg{n}.png'); print(k,len(ids))
