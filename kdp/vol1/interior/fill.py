# Full-page coloring art: crop to the page, then fill empty sky and ground with simple colorable
# shapes (clouds, sun, grass), and letter the photo's sign words onto blank signs.
import sys, json, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
R = 8.625/11.25; T = 11  # outline thickness at line-art scale
SIGNS = {str(int(k)): v for k, v in json.load(open('signs.json')).items()}
INDOOR = {3, 5, 6, 8, 9, 11, 16, 17, 20, 26, 28, 30}  # no sky or garden indoors
CW = round(1536*R); OFF = (1408-CW)//2
def crop(i):
    L = Image.open(f'../cover4/line/{i:02d}.png').convert('L')
    return np.asarray(L.crop((OFF, 0, OFF+CW, 1536))).astype(np.uint8)
def disk(r): y, x = np.ogrid[-r:r+1, -r:r+1]; return x*x+y*y <= r*r
def cloud_shape(w):
    h = int(w*.5); size = (w+2*T+4, h+2*T+4); o = T+2; base = o+h
    out = Image.new('L', size, 0); inn = Image.new('L', size, 0); do, di = ImageDraw.Draw(out), ImageDraw.Draw(inn)
    for fx, fy, fr in [(.22, .62, .2), (.45, .4, .27), (.72, .55, .22), (.88, .74, .13)]:
        cx, cy, r = o+fx*w, o+fy*h, fr*w
        do.ellipse([cx-r-T, cy-r-T, cx+r+T, cy+r+T], 255); di.ellipse([cx-r, cy-r, cx+r, cy+r], 255)
    do.rounded_rectangle([o-T, o+.55*h-T, o+w+T, base+T], radius=int(.22*h)+T, fill=255)
    di.rounded_rectangle([o, o+.55*h, o+w, base], radius=int(.22*h), fill=255)
    return np.asarray(out) > 0, np.asarray(inn) > 0
def sun(r):
    n = int(r*2.2); s = Image.new('L', (2*n, 2*n), 0); i = Image.new('L', (2*n, 2*n), 0)
    ds, di = ImageDraw.Draw(s), ImageDraw.Draw(i); c = n
    ds.ellipse([c-r-T, c-r-T, c+r+T, c+r+T], 255); di.ellipse([c-r, c-r, c+r, c+r], 255)
    for k in range(10):
        a = k*np.pi/5; r1, r2 = r+26, r+26+int(r*.55)
        ds.line([c+np.cos(a)*r1, c+np.sin(a)*r1, c+np.cos(a)*r2, c+np.sin(a)*r2], 255, width=T+3)
    return np.asarray(s) > 0, np.asarray(i) > 0
def tuft(s):
    im = Image.new('L', (s+50, s+24), 0); d = ImageDraw.Draw(im); b = s+12
    for x0, x1, h in [(14, 4, .9), (25, 25, 1.0), (36, 48, .85)]:
        d.line([x0+6, b, x1+6, b-h*s], 255, width=T)
    m = np.asarray(im) > 0; return ndimage.binary_dilation(m, disk(2)), np.zeros_like(m)
def flower(r):
    n = int(r*3.2); size = (2*n, int(2*n+r*3)); c = n
    out = Image.new('L', size, 0); inn = Image.new('L', size, 0); do, di = ImageDraw.Draw(out), ImageDraw.Draw(inn)
    do.line([c, c, c, size[1]-4], 255, width=T)
    do.ellipse([c+4, c+r*2.2, c+r*2.6, c+r*3.3], 255); di.ellipse([c+4+T, c+r*2.2+T, c+r*2.6-T, c+r*3.3-T], 255)
    for k in range(5):
        a = k*2*np.pi/5-np.pi/2; px, py = c+np.cos(a)*r*1.25, c+np.sin(a)*r*1.25
        do.ellipse([px-r-T, py-r-T, px+r+T, py+r+T], 255)
    for k in range(5):
        a = k*2*np.pi/5-np.pi/2; px, py = c+np.cos(a)*r*1.25, c+np.sin(a)*r*1.25
        di.ellipse([px-r, py-r, px+r, py+r], 255)
    rc = r*.75; do.ellipse([c-rc-T, c-rc-T, c+rc+T, c+rc+T], 255)
    o = np.asarray(out) > 0; i = np.asarray(inn) > 0
    cm = Image.new('L', size, 0); ImageDraw.Draw(cm).ellipse([c-rc, c-rc, c+rc, c+rc], 255)
    ring = Image.new('L', size, 0); ImageDraw.Draw(ring).ellipse([c-rc-T, c-rc-T, c+rc+T, c+rc+T], 255)
    i = (i & ~(np.asarray(ring) > 0)) | (np.asarray(cm) > 0)
    return o, i
def place(img, allowed, shapes, tries, rng, ybias=None, minfrac=.6):
    H, W = img.shape; placed = 0
    for outer, inner in shapes:
        h, w = outer.shape
        for _ in range(tries):
            y = int(rng.integers(-h//2, int(H*ybias)) if ybias else rng.integers(-h//3, H-h//2)); x = int(rng.integers(-w//2, W-w//2))
            ys, xs = slice(max(y, 0), min(y+h, H)), slice(max(x, 0), min(x+w, W))
            o = outer[ys.start-y:ys.stop-y, xs.start-x:xs.stop-x]
            if o.size == 0 or o.sum() < minfrac*outer.sum() or (o & ~allowed[ys, xs]).any(): continue
            n = inner[ys.start-y:ys.stop-y, xs.start-x:xs.stop-x]
            sub = img[ys, xs]; sub[o] = 0; sub[n] = 255
            allowed[ys, xs] &= ~ndimage.binary_dilation(o, disk(10)); placed += 1; break
    return placed
def letter(img, seed, lines):
    lab, _ = ndimage.label(img > 170); reg = lab == lab[seed[1], seed[0]]
    inside = ndimage.binary_erosion(reg, disk(16))
    ys, xs = np.nonzero(inside); cy, cx = ys.mean(), xs.mean()
    for size in range(220, 20, -4):
        f = ImageFont.truetype('alfa.ttf', size); gap = int(size*.18)
        bbs = [f.getbbox(t) for t in lines]; hs = [b[3]-b[1] for b in bbs]
        th = sum(hs)+gap*(len(lines)-1)
        m = Image.new('L', img.shape[::-1], 0); d = ImageDraw.Draw(m); y = cy-th/2
        for t, b, h in zip(lines, bbs, hs):
            d.text((cx-(b[2]-b[0])/2-b[0], y-b[1]), t, font=f, fill=255); y += h+gap
        M = np.asarray(m) > 0
        if not (M & ~inside).any(): break
    hollow = size >= 110
    if hollow: inner = ndimage.binary_erosion(M, disk(T//2+1)); img[M] = 0; img[inner] = 255
    else: img[M] = 0
    return size, hollow
def build(i, rng):
    img = crop(i).copy(); H, W = img.shape
    for s in SIGNS.get(str(i), []): print(i, 'sign', s['lines'], letter(img, (s['seed'][0]-OFF, s['seed'][1]), s['lines']))
    if i in INDOOR: return img
    lab, n = ndimage.label(img > 170)
    top = [l for l in set(np.unique(lab[0])) - {0} if (lab == l).sum() > .03*H*W]
    sky = np.isin(lab, top)
    if sky.sum() > .04*H*W:
        al = ndimage.binary_erosion(sky, disk(14))
        k = place(img, al, [sun(80)], 1500, rng, ybias=.12, minfrac=.4)
        k += place(img, al, [cloud_shape(w) for w in (420, 360, 300, 260, 220, 190, 160)], 1500, rng, ybias=.35, minfrac=.45)
        print(i, 'sky shapes', k)
    lab, n = ndimage.label(img > 170)
    bot = [l for l in set(np.unique(lab[-1])) - {0} if (lab == l).sum() > .02*H*W and not sky[lab == l].any()]
    ground = np.isin(lab, bot)
    if ground.sum() > .02*H*W:
        al = ndimage.binary_erosion(ground, disk(14))
        k = place(img, al, [flower(int(rng.integers(22, 30))) for _ in range(9)], 1500, rng, minfrac=.7)
        print(i, 'ground shapes', k)
    return img


def hires(i):  # print resolution, same as the other pages: 3103 x 4046 px (8.625 x 11.25 in at 360 ppi)
    a = np.asarray(Image.open(f'f{i:02d}.png').resize((3103, 4046), Image.LANCZOS)).astype(float)
    Image.fromarray((np.clip((a-90)/110, 0, 1)*255).astype(np.uint8)).save(f'../int2/d2/{i:02d}.png')

if __name__ == '__main__':
    rng = np.random.default_rng(7)
    for a in sys.argv[1:]:
        Image.fromarray(build(int(a), rng)).save(f'f{int(a):02d}.png'); hires(int(a))
