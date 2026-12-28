"""Bold & Easy pages: crop each 9:16 drawing to the page, trace lines to vectors
at 3103x4046 (360 ppi), fill pockets under 0.04 sq in and slivers under 1/8 in wide solid black.
Usage: python3 bold_pages.py <src dir with sNN.jpg> <out dir> '{"NN": top or null, ...}'"""
import sys, json, subprocess, os, tempfile, numpy as np
from PIL import Image
from scipy import ndimage
R=8.625/11.25; TW,TH=3103,4046; POCKET=float(os.environ.get("POCKET","0.04"))*360*360; SLIVER=0.125*360; PMIN=int(os.environ.get('PMIN','40')); PMAX=int(os.environ.get('PMAX','2500'))
def autotop(m,H):
    rows=m.sum(1); cs=np.concatenate([[0],np.cumsum(rows)]); h=m.shape[0]
    return min(range(0,h-H+1,2),key=lambda t: cs[t]+(cs[h]-cs[t+H]))
def page(src,out,top=None,tmp='.'):
    a=np.asarray(Image.open(src).convert('L'),dtype=np.float32); m=a<150
    W=a.shape[1]; H=round(W/R)
    if top is None: top=autotop(m,H)
    m=m[top:top+H]
    lab,k=ndimage.label(m); sz=ndimage.sum(m,lab,range(1,k+1))
    keep=ndimage.binary_dilation(np.isin(lab,np.nonzero(sz>=25)[0]+1),iterations=int(os.environ.get('DIL','2')))
    # protect small enclosed white spaces (eye whites, catchlights) that thickening would close
    wl,wk=ndimage.label(~m); wsz=np.bincount(wl.ravel())
    pid=np.nonzero((wsz>=PMIN)&(wsz<=PMAX))[0]; pid=pid[pid>0]
    prot=np.isin(wl,pid)&ndimage.binary_dilation(keep&~m,iterations=1)
    prot=np.isin(wl,np.unique(wl[prot]))&np.isin(wl,pid)
    keep&=~prot
    pbm=os.path.join(tmp,'m.pbm'); pgm=os.path.join(tmp,'v.pgm')
    Image.fromarray(np.where(keep,0,255).astype(np.uint8)).convert('1').save(pbm)
    sc=max(TW/W,TH/H)*1.0005
    subprocess.run(['potrace','-b','pgm','-x',f'{sc:.6f}','-a','1.2','-O','0.6','-t','10','-o',pgm,pbm],check=True)
    im=Image.open(pgm).convert('L'); w,h=im.size; l=(w-TW)//2; t=(h-TH)//2
    b=np.array(im.crop((l,t,l+TW,t+TH)))
    P=np.array(Image.fromarray(prot.astype(np.uint8)*255).resize((w,h),Image.NEAREST).crop((l,t,l+TW,t+TH)))>0
    wh=b>=128; lab,k=ndimage.label(wh); sz=np.bincount(lab.ravel())
    small=np.nonzero(sz<POCKET)[0]; small=small[small>0]
    small=np.setdiff1d(small,np.unique(lab[P&(b>=128)]))
    b[np.isin(lab,small)]=0
    # slivers: white spaces under 1/8 in at their widest (grille slats, rope coils) are too narrow to color
    wh=b>=128; lab,k=ndimage.label(wh); dt=ndimage.distance_transform_edt(wh)
    mx=ndimage.maximum(dt,lab,range(1,k+1)); ar=ndimage.sum(wh,lab,range(1,k+1))
    sl=np.nonzero((2*mx<SLIVER)&(ar<360*360))[0]+1
    sl=np.setdiff1d(sl,np.unique(lab[P&(b>=128)]))
    b[np.isin(lab,sl)]=0
    Image.fromarray(b).save(out,dpi=(360,360)); return top
if __name__=='__main__':
    src,outd,tops=sys.argv[1],sys.argv[2],json.loads(sys.argv[3]); os.makedirs(outd,exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        for n,t in tops.items(): print(n,page(f'{src}/s{n}.jpg',f'{outd}/{n}.png',t,td),flush=True)
