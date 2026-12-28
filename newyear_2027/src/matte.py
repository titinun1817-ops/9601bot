import cv2,numpy as np,onnxruntime as o,time
so=o.SessionOptions();so.intra_op_num_threads=4
S=o.InferenceSession('../mdl/rvm.onnx',so,providers=['CPUExecutionProvider'])
c=cv2.VideoCapture('../px.mp4');r=[np.zeros((1,1,1,1),np.float32)]*4;P=[];TR=[];t0=time.time()
while 1:
    k,f=c.read()
    if not k:break
    g=cv2.resize(f,(720,1280),interpolation=cv2.INTER_AREA);x=cv2.cvtColor(g,cv2.COLOR_BGR2RGB).transpose(2,0,1)[None].astype(np.float32)/255
    n=3 if not P else 1
    for _ in range(n):fg,a,*r=S.run(None,{'src':x,**{f'r{i+1}i':r[i] for i in range(4)},'downsample_ratio':np.array([.4],np.float32)})
    P.append((a[0,0]*255).astype(np.uint8))
    s=cv2.cvtColor(g,cv2.COLOR_BGR2HSV);h,sa,v=cv2.split(s)
    m=((sa>70)&(((h>30)&(h<95))|(((h<9)|(h>165))&(sa>110)&(v<200)))).astype(np.uint8);m[P[-1]>90]=0
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3)));m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(41,41)))
    _,L,st,_=cv2.connectedComponentsWithStats(m);i=1+np.argmax(st[1:,4]);TR.append(cv2.GaussianBlur((L==i).astype(np.uint8)*255,(0,0),2.5))
np.save('P.npy',np.array(P));np.save('TR.npy',np.array(TR));print(len(P),time.time()-t0)
out=[]
for i in(30,110,200,280):
    p=P[i][...,None]/255.;q=TR[i][...,None]/255.;out.append(np.uint8(np.hstack([np.repeat(p*255,3,2),np.repeat(q*255,3,2)]))[::3,::3])
cv2.imwrite('mt.jpg',np.hstack(out))
