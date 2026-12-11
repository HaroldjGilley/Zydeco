import sys, numpy as np
sys.path.insert(0,'../int2'); sys.path.insert(0,'../cover4')
from PIL import Image
from scipy import ndimage
import colorsys
S=2.4
def sat(C, s=1.4, v=1.04):
    a=C/255.; mx=a.max(2); mn=a.min(2)
    # boost saturation around the gray axis, keep whites white
    g=a.mean(2,keepdims=True); out=g+(a-g)*s; out=np.clip(out*v,0,1)
    white=(mn>0.93)[...,None]; return np.where(white,a,out)*255
def load(n,col):
    L=np.asarray(Image.open(f'../cover4/line/{n}.png').convert('L')).astype(float)
    C=np.asarray(Image.open(col).convert('RGB')).astype(float); return L,C
def compose(L,C,split=None,tilt=0.0,scale=S):
    h,w=L.shape; lab,n=ndimage.label(L>170)
    if split is not None:
        cy,cx=np.array(ndimage.center_of_mass(np.ones_like(lab),lab,range(1,n+1))).T
        keep=np.zeros(n+1,bool); keep[1:]=cx<split*w+(cy-h/2)*tilt; keep[0]=True
        C=np.where(keep[lab][...,None],C,255.)
    W,H=int(w*scale),int(h*scale)
    Lb=np.clip((np.asarray(Image.fromarray(L.astype(np.uint8)).resize((W,H),Image.LANCZOS)).astype(float)-90)/110,0,1)
    Cb=np.asarray(Image.fromarray(C.astype(np.uint8)).resize((W,H),Image.BILINEAR)).astype(float)
    return Image.fromarray((Cb*Lb[...,None]).astype(np.uint8))
def pad_crop(A,pt,pb,cw,off,fillv):
    A=A[:,off:off+cw]; sh=(pt+A.shape[0]+pb,cw)+A.shape[2:]
    out=np.full(sh,fillv,float); out[pt:pt+A.shape[0]]=A; return out
