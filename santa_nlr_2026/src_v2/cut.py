import sys,numpy as np,cv2,onnxruntime as ort
S=sys.argv[1]
so=ort.SessionOptions(); so.enable_cpu_mem_arena=False; so.intra_op_num_threads=4
s=ort.InferenceSession(S+'/mdl/is.onnx',so,providers=['CPUExecutionProvider']); n=s.get_inputs()[0].name
sh=[]
for f in ['9066','9085','9073','9093','9069']:
    im=cv2.imread(f'{S}/ph/{f}.jpg'); h,w=im.shape[:2]
    x=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)[:,:,::-1]/255.-.5
    y=s.run(None,{n:x.transpose(2,0,1)[None].astype(np.float32)})[0][0,0]; y=(y-y.min())/(y.max()-y.min())
    W=1600;H=round(h*W/w); sm=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA); a=cv2.resize(y,(W,H))
    cv2.imwrite(f'{S}/ph/{f}_isa.png',(a*255).astype(np.uint8))
    bg=np.array([200,60,200.]); o=sm*a[...,None]+bg*(1-a[...,None]); sh.append(cv2.resize(o.astype(np.uint8),(1000,750)))
cv2.imwrite(S+'/ph/m.jpg',np.vstack([np.hstack(sh[:2]),np.hstack(sh[2:4]),np.hstack([sh[4],sh[4]])]))
