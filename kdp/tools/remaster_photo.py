# Usage: python3 remaster_photo.py <old page jpg> <LOC master tif> <out jpg>   (needs opencv-python-headless, onnxruntime; esr.py beside it)
# Rebuild one photo page from a LOC master: register the old page to the master,
# resample the master into the same 2588x3375 frame, match the old page's tones.
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
old_p, tif_p, out_p = sys.argv[1:4]
old=np.asarray(Image.open(old_p).convert('RGB')); oh,ow=old.shape[:2]
m=Image.open(tif_p); m=m.convert('RGB') if m.mode not in('L','RGB') else m
M=np.asarray(m.convert('RGB')); mh,mw=M.shape[:2]
g=lambda a: cv2.cvtColor(a,cv2.COLOR_RGB2GRAY)
so=1200/max(oh,ow); sm=2000/max(mh,mw)
a=cv2.resize(g(old),None,fx=so,fy=so,interpolation=cv2.INTER_AREA)
b=cv2.resize(g(M),None,fx=sm,fy=sm,interpolation=cv2.INTER_AREA)
cl=cv2.createCLAHE(2.0,(8,8)); a2,b2=cl.apply(a),cl.apply(b)
sift=cv2.SIFT_create(6000); ka,da=sift.detectAndCompute(a2,None); kb,db=sift.detectAndCompute(b2,None)
mt=cv2.BFMatcher().knnMatch(da,db,k=2); good=[x for x,y in mt if x.distance<0.75*y.distance]
pa=np.float32([ka[x.queryIdx].pt for x in good])/so; pb=np.float32([kb[x.trainIdx].pt for x in good])/sm
A,inl=cv2.estimateAffinePartial2D(pa,pb,method=cv2.RANSAC,ransacReprojThreshold=4/sm,maxIters=20000)
scale=float(np.hypot(A[0,0],A[1,0]))  # master px per output px
if scale>=1:
    W=cv2.warpAffine(M,A,(ow,oh),flags=cv2.WARP_INVERSE_MAP|cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
else:  # master is short of 300 ppi at this crop: take it at native size, Real-ESRGAN x4, back down to the page
    nw,nh=round(ow*scale),round(oh*scale); S_=np.diag([1/scale,1/scale,1]); A2=A@S_
    N=cv2.warpAffine(M,A2,(nw,nh),flags=cv2.WARP_INVERSE_MAP|cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    import esr; U=esr.x4(N)
    P=cv2.resize(N,(nw*4,nh*4),interpolation=cv2.INTER_CUBIC)
    U=cv2.addWeighted(U,0.75,P,0.25,0)  # the app's mix: a quarter of the plain enlargement keeps texture
    W=cv2.resize(U,(ow,oh),interpolation=cv2.INTER_AREA)
# outside-the-master check
corners=np.array([[0,0,1],[ow,0,1],[0,oh,1],[ow,oh,1]]).T; c=A@corners
inside=bool((c[0]>=-2).all() and (c[0]<=mw+2).all() and (c[1]>=-2).all() and (c[1]<=mh+2).all())
# tone match per channel (CDF mapping) to the old page
out=np.empty_like(W)
for ch in range(3):
    s=W[...,ch].ravel(); t=old[...,ch].ravel()
    sv,si,sc=np.unique(s,return_inverse=True,return_counts=True); tv,tc=np.unique(t,return_counts=True)
    out[...,ch]=np.interp(np.cumsum(sc)/s.size,np.cumsum(tc)/t.size,tv)[si].reshape(oh,ow)
# alignment check: correlation at low res
x=cv2.resize(g(out),(400,520)).astype(float); y=cv2.resize(g(old),(400,520)).astype(float)
r=np.corrcoef(x.ravel(),y.ravel())[0,1]
Image.fromarray(out).save(out_p,quality=95,dpi=(300,300))
print(f"{out_p.split('/')[-1]} master {mw}x{mh} inliers {int(inl.sum())}/{len(good)} real_ppi {300*scale:.0f} inside {inside} corr {r:.3f}")
