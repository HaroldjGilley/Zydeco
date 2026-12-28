import numpy as np, json, sys
from PIL import Image
from scipy import ndimage
D=sys.argv[1]; P=90  # analysis ppi
rows=[]
for i in ['W']+list(range(1,31))+['G']:
    n=i if isinstance(i,str) else f'{i:02d}'; im=Image.open(f'{D}/{n}.png').convert('L')
    a=np.asarray(im.resize((round(im.width*P/360),round(im.height*P/360)),Image.BOX))
    ink=a<128; wh=~ink
    # stroke width: 2*median of distance transform at ink skeleton-ish (max over 3x3)
    dt=ndimage.distance_transform_edt(ink); loc=(dt==ndimage.maximum_filter(dt,3))&(dt>0)
    sw=2*np.median(dt[loc])/P*25.4
    lab,k=ndimage.label(wh); sz=np.bincount(lab.ravel())[1:]/P/P  # in^2
    tiny=(sz<0.06).sum(); small=((sz>=0.06)&(sz<0.25)).sum(); big=(sz>=1).sum()
    # gap: share of white area whose local space width < 1/4 in
    dw=ndimage.distance_transform_edt(wh); width=2*ndimage.maximum_filter(dw,int(P*0.12))
    tight=(wh&(width<P*0.25)).sum()/wh.sum()
    rows.append(dict(p=n,pdf=0,cov=round(ink.mean()*100,1),sw=round(sw,2),regions=int(k),tiny=int(tiny),small=int(small),tight=round(tight*100,1)))
for r in rows: print(r)
json.dump(rows,open('dens.json','w'))
