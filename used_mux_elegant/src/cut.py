import cv2,numpy as np,onnxruntime as o,sys
so=o.SessionOptions();so.intra_op_num_threads=4
S=o.InferenceSession('mdl/lite.onnx',so,providers=['CPUExecutionProvider']);i=S.get_inputs()[0];T=np.float16 if '16' in i.type else np.float32
for n in sys.argv[1:]:
    f=cv2.imread(f'dl/p/{n}.jpg');g=cv2.cvtColor(cv2.resize(f,(1024,1024),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB)/255.
    x=((g-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(T)
    a=S.run(None,{i.name:x})[0][0,0].astype(np.float32)
    if a.max()>1.01 or a.min()<0:a=1/(1+np.exp(-a))
    a=cv2.resize(a,f.shape[1::-1],interpolation=cv2.INTER_CUBIC).clip(0,1)
    cv2.imwrite(f'cut/{n}.png',np.dstack([f,(a*255).astype(np.uint8)]));print(n,flush=True)
