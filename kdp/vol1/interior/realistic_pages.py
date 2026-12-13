import sys, json, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
R=8.625/11.25
def ink(n): 
    a=np.asarray(Image.open(f's{n}.jpg').convert('L'),dtype=np.float32); return a, a<150
def autotop(m,H):
    rows=m.sum(1); cs=np.concatenate([[0],np.cumsum(rows)]); h=m.shape[0]
    best=min(range(0,h-H+1,2),key=lambda t: cs[t]+ (cs[h]-cs[t+H]) )
    return best
def proc(n,top=None):
    a,m=ink(n); W=a.shape[1]; H=round(W/R)
    if top is None: top=autotop(m,H)
    m=m[top:top+H]
    lab,k=ndimage.label(m); sz=ndimage.sum(m,lab,range(1,k+1))
    keep=np.isin(lab,np.nonzero(sz>=25)[0]+1)
    keep=ndimage.binary_dilation(keep,iterations=2)
    img=Image.fromarray(np.where(keep,0,255).astype(np.uint8)).resize((3103,4046),Image.LANCZOS)
    b=np.asarray(img,dtype=np.float32); b=np.clip((b-90)/110,0,1)*255
    Image.fromarray(b.astype(np.uint8)).save(f'simple{n}.png'); return top
if __name__=='__main__':
    over=json.loads(sys.argv[1]) if len(sys.argv)>1 else {}
    pages=[f'{i:02d}' for i in range(1,31) if i not in (1,15,21)]
    tops={}
    for n in pages: tops[n]=proc(n,over.get(n))
    print(tops)
    # contact sheet: full raw with crop box
    th=[]
    for n in pages:
        im=Image.open(f's{n}.jpg').convert('RGB'); d=ImageDraw.Draw(im); H=round(im.width/R)
        d.rectangle([0,tops[n],im.width-1,tops[n]+H],outline=(255,0,0),width=12); d.text((20,20),n,fill=(255,0,0))
        th.append(im.resize((230,409)))
    cols=9; sheet=Image.new('RGB',(cols*235,3*414),'white')
    for i,t in enumerate(th): sheet.paste(t,((i%cols)*235,(i//cols)*414))
    sheet.save('crops.png')
