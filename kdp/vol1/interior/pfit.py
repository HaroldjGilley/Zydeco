import json, glob, os
from PIL import Image, ImageDraw
R=8.625/11.25
OV=json.load(open('pov.json')) if os.path.exists('pov.json') else {}
fs=sorted(glob.glob('../kdp1/book/photos/*.jpg'))
def box(f):
    im=Image.open(f); w,h=im.size; k=os.path.basename(f)[:2]
    if w/h>R: cw=round(h*R); fx=OV.get(k,0.5); x=round((w-cw)*fx); return im,(x,0,x+cw,h)
    ch=round(w/R); y=round((h-ch)*OV.get(k+'y',0.4)); return im,(0,y,w,y+ch)
if __name__=='__main__':
    sh=Image.new('L',(10*160,3*230),128)
    for i,f in enumerate(fs):
        im,b=box(f); t=im.crop(b).resize((150,196))
        d=ImageDraw.Draw(t); pos=OV.get(os.path.basename(f)[:2]+'p','b')
        y0=196-int(196*3.4/11.25)-9 if pos=='b' else 9; d.rectangle((9,y0,141,y0+int(196*3.15/11.25)),fill=235)  # text box
        sh.paste(t,((i%10)*160,(i//10)*230)); ImageDraw.Draw(sh).text(((i%10)*160+2,(i//10)*230+200),f'{i+1} {OV.get(os.path.basename(f)[:2],0.5)}',fill=255)
    sh.save('pcrops.png')
