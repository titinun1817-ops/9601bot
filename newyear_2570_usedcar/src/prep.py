import cv2,numpy as np
P=np.load('P.npy',mmap_mode='r');n=len(P);xs=np.arange(720);cx=[];hy=[]
for m in P:
    r=m.astype(np.float32).sum(1)/255;w=np.where(r>14)[0];t=w[0] if len(w) else 500;hy.append(t/1280)
    b=m[t:t+330].astype(np.float32);cx.append((b.sum(0)*xs).sum()/max(1,b.sum())/720)
def sm(a,k=31):
    a=np.array([np.median(a[max(0,i-7):i+8]) for i in range(n)]);return np.convolve(np.pad(a,k//2,mode='edge'),np.hanning(k+2)[1:-1]/np.hanning(k+2).sum(),'valid')
h=sm(hy);k=int(23.9*30);b=np.clip((np.arange(n)-k)/12,0,1);h=h*(1-b)+.418*b;np.save('cx.npy',sm(cx));np.save('hy.npy',h)
# headlights: LK track back/forward from src frame 770
c=cv2.VideoCapture('big.mp4');c.set(cv2.CAP_PROP_POS_FRAMES,610);G=[]
for i in range(610,802):f=c.read()[1];G.append(cv2.cvtColor(cv2.resize(f,(1080,1920),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY));last=f
s=160;p0=np.float32([[[.632*1080,.636*1920]]]);L=np.zeros((802,1,2));L[610+s]=p0[0]
for r in(range(s+1,192),range(s-1,-1,-1)):
    p=p0;q=s
    for i in r:p,_,_=cv2.calcOpticalFlowPyrLK(G[q],G[i],p,None,winSize=(61,61),maxLevel=3);L[610+i]=p[0];q=i
np.save('L.npy',L/[1080,1920])
c.set(cv2.CAP_PROP_POS_FRAMES,770);f=cv2.resize(c.read()[1],(540,960));cv2.circle(f,(int(.632*540),int(.636*960)),5,(0,255,255),2);cv2.imwrite('hl.jpg',f)
