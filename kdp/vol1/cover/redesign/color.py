# Flat-color a coloring page: region id -> color; unassigned regions take the nearest assigned color.
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage
n, mp, out = sys.argv[1], json.loads(open(sys.argv[2]).read()), sys.argv[3]
a=np.asarray(Image.open(f'../int2/d3/{n}.png').convert('L')); lab=np.load(f'lab{n}.npy')
H=lambda h: [int(h[i:i+2],16) for i in (1,3,5)]
lut=np.zeros((lab.max()+1,3),np.uint8); have=np.zeros(lab.max()+1,bool)
for k,v in mp.items(): lut[int(k)]=H(v); have[int(k)]=True
asg=have[lab]&(lab>0)
idx=ndimage.distance_transform_edt(~asg,return_distances=False,return_indices=True)
src=lab[idx[0],idx[1]]
rgb=lut[np.where(asg,lab,src)]
rgb[a<128]=[22,22,26]
# soften the line edge: blend by gray value
g=(a.astype(np.float32)/255)[...,None]; ink=np.array([22,22,26],np.float32)
rgb=(rgb.astype(np.float32)*g+ink*(1-g)).astype(np.uint8)
Image.fromarray(rgb).save(out); print('ok')
