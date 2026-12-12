# Hand-tinted postcard look for a black-and-white photo: warm tone curve + blue sky.
import sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
def tint(src, out, sky=True, w=None):
    im = Image.open(src).convert('L')
    if w: im = im.resize((w, int(im.height*w/im.width)), Image.LANCZOS)
    g = np.asarray(im).astype(float)/255
    lo, hi = np.percentile(g, 1), np.percentile(g, 99.5); g = np.clip((g-lo)/(hi-lo), 0, 1)
    stops = np.array([0, .35, .7, 1.0]); cols = np.array([[34,28,36],[120,86,62],[214,176,132],[252,243,222]], float)
    rgb = np.stack([np.interp(g, stops, cols[:,c]) for c in range(3)], -1)
    if sky:
        H, W = g.shape
        sd = np.sqrt(np.maximum(ndimage.uniform_filter(g**2, 15) - ndimage.uniform_filter(g, 15)**2, 0))
        m = (g > .72) & (sd < .035)
        yy = np.arange(H)[:, None] / H
        m &= (yy < .6)
        lab, n = ndimage.label(m)
        m = ndimage.binary_opening(m, iterations=4)
        lab, n = ndimage.label(m)
        if n:  # keep big sky regions touching the top edge
            top = [l for l in set(np.unique(lab[:3])) - {0} if (lab == l).sum() > .02*H*W]
            m = ndimage.binary_fill_holes(np.isin(lab, top))
        mk = ndimage.gaussian_filter(m.astype(float), 6)[..., None]
        skyc = np.stack([np.interp(yy[:, 0], [0, .6], [96, 176]), np.interp(yy[:, 0], [0, .6], [158, 212]), np.interp(yy[:, 0], [0, .6], [210, 232])], -1)[:, None, :]
        skyc = skyc * (0.85 + 0.15*g[..., None])
        rgb = rgb*(1-mk) + skyc*mk
    # gentle overall warmth/saturation like printed tinted cards
    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).save(out, quality=94)
if __name__ == '__main__':
    for a in sys.argv[1:]:
        n, sk = a.rstrip('s'), a.endswith('s')
        tint(f'../int2/p2/{n}.jpg', f't{n}.jpg', sky=sk, w=1300)
