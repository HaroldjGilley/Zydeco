import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
S=2.4  # upscale factor
def load(n, col):
    L=np.asarray(Image.open(f'line/{n}.png').convert('L')).astype(float)
    C=np.asarray(Image.open(col).convert('RGB')).astype(float)
    return L,C
def fill(L,C,seeds):
    lab,_=ndimage.label(L>170)
    for (x,y),rgb in seeds:
        C[lab==lab[y,x]]=rgb
    return C
def build(L,C,box,split,out,tilt=0.18,wave=0.0):
    x0,y0,x1,y1=box
    L=L[y0:y1,x0:x1]; C=C[y0:y1,x0:x1]
    h,w=L.shape; W,H=int(w*S),int(h*S)
    Lb=np.asarray(Image.fromarray(L.astype(np.uint8)).resize((W,H),Image.LANCZOS)).astype(float)
    Lb=np.clip((Lb-90)/(200-90),0,1)  # crisp line edges
    Cb=np.asarray(Image.fromarray(C.astype(np.uint8)).resize((W,H),Image.BILINEAR)).astype(float)/255
    yy,xx=np.mgrid[0:H,0:W]
    edge=split*W + (yy-H/2)*tilt + np.sin(yy/H*9)*W*wave
    m=np.clip((edge-xx)/(0.004*W)+.5,0,1)[...,None]   # 1 = colored
    base=m*Cb+(1-m)*1.0
    out_img=(base*Lb[...,None]*255).astype(np.uint8)
    Image.fromarray(out_img).save(out, quality=95)
    print(out, out_img.shape)
L13,C13=load('13','../cover3/col/col-13-171.png')
C13=fill(L13,C13,[((330,1440),(122,94,70)),((300,1470),(122,94,70)),((370,1470),(122,94,70))])
L27,C27=load('27','../cover3/col/col-27-520.png')
import sys
def build2(L,C,box,split,out,tilt=0.3):
    x0,y0,x1,y1=box
    L=L[y0:y1,x0:x1]; C=C[y0:y1,x0:x1].copy()
    h,w=L.shape
    lab,n=ndimage.label(L>170)
    cy,cx=np.array(ndimage.center_of_mass(np.ones_like(lab),lab,range(1,n+1))).T
    keep=np.zeros(n+1,bool); keep[1:]= cx < split*w + (cy-h/2)*tilt
    keep[0]=True
    Cm=np.where(keep[lab][...,None], C, 255.)
    W,H=int(w*S),int(h*S)
    Lb=np.asarray(Image.fromarray(L.astype(np.uint8)).resize((W,H),Image.LANCZOS)).astype(float)
    Lb=np.clip((Lb-90)/(200-90),0,1)
    Cb=np.asarray(Image.fromarray(Cm.astype(np.uint8)).resize((W,H),Image.BILINEAR)).astype(float)
    Image.fromarray((Cb*Lb[...,None]).astype(np.uint8)).save(out,quality=95); print(out,W,H)
