import numpy as np, onnxruntime as ort
_s=None
def x4(img, tile=384, pad=12):
    global _s
    if _s is None:
        o=ort.SessionOptions(); o.intra_op_num_threads=4
        _s=ort.InferenceSession(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'../../ai/sharpen.wasm'),o,providers=['CPUExecutionProvider'])
    h,w=img.shape[:2]; x=img.astype(np.float32)/255; out=np.zeros((h*4,w*4,3),np.float32)
    for y0 in range(0,h,tile):
        for x0 in range(0,w,tile):
            y1,x1=min(y0+tile,h),min(x0+tile,w); ya,xa=max(y0-pad,0),max(x0-pad,0); yb,xb=min(y1+pad,h),min(x1+pad,w)
            t=x[ya:yb,xa:xb].transpose(2,0,1)[None]
            r=_s.run(None,{'input':t})[0][0].transpose(1,2,0)
            out[y0*4:y1*4,x0*4:x1*4]=r[(y0-ya)*4:(y0-ya)*4+(y1-y0)*4,(x0-xa)*4:(x0-xa)*4+(x1-x0)*4]
    return (np.clip(out,0,1)*255+.5).astype(np.uint8)
