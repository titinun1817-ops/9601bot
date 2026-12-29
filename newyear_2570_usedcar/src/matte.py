import cv2,numpy as np,onnxruntime as o,time
so=o.SessionOptions();so.intra_op_num_threads=4
S=o.InferenceSession('../mdl/rvm.onnx',so,providers=['CPUExecutionProvider'])
c=cv2.VideoCapture('big.mp4');r=[np.zeros((1,1,1,1),np.float32)]*4;P=[];TR=[];t0=time.time()
while 1:
    k,f=c.read()
    if not k:break
    g=cv2.resize(f,(720,1280),interpolation=cv2.INTER_AREA);x=cv2.cvtColor(g,cv2.COLOR_BGR2RGB).transpose(2,0,1)[None].astype(np.float32)/255
    n=3 if not P else 1
    for _ in range(n):fg,a,*r=S.run(None,{'src':x,**{f'r{i+1}i':r[i] for i in range(4)},'downsample_ratio':np.array([.4],np.float32)})
    P.append((a[0,0]*255).astype(np.uint8))
np.save('P.npy',np.array(P));print(len(P),time.time()-t0)
out=[]
for i in(60,200,300,480,640,780):
    out.append(P[i][::3,::3])
cv2.imwrite('mt.jpg',np.hstack(out))
