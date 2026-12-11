import numpy as np, json, sys
from PIL import Image, ImageDraw
R=8.625/11.25
OVR=json.load(open('ovr.json')) if __import__('os').path.exists('ovr.json') else {}
def plan(i):
    a=np.asarray(Image.open(f'../cover4/line/{i:02d}.png').convert('L'))<128
    tc=not a[:6].any(); bc=not a[-6:].any()
    pt=150 if tc else 0; pb=150 if bc else 0
    H=1536+pt+pb; cw=min(1408,round(H*R))
    if cw==1408:
        H=round(1408/R); extra=H-1536; pt,pb=(extra//2,extra-extra//2) if (tc and bc) else ((extra,0) if tc else (0,extra))
    off=OVR.get(str(i),(1408-cw)//2)
    return pt,pb,cw,max(0,min(off,1408-cw))
def make(i,scale=1.0):
    pt,pb,cw,off=plan(i)
    L=Image.open(f'../cover4/line/{i:02d}.png').convert('L')
    c=Image.new('L',(cw,1536+pt+pb),255); c.paste(L.crop((off,0,off+cw,1536)),(0,pt)); return c
if __name__=='__main__':
    sh=Image.new('L',(10*160,3*230),128)
    for i in range(1,31):
        p=plan(i); im=make(i).resize((150,196))
        sh.paste(im,(((i-1)%10)*160,((i-1)//10)*230)); ImageDraw.Draw(sh).text((((i-1)%10)*160+2,((i-1)//10)*230+198),f'{i} off{p[3]} cw{p[2]}',fill=255)
    sh.save('crops.png')
