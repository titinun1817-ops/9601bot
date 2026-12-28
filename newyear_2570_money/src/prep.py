import cv2,numpy as np
P=np.load('P.npy',mmap_mode='r');T=np.load('TR.npy',mmap_mode='r');n=len(P);O=[];xs=np.arange(720);cx=[];hy=[]
for m,p in zip(T,P):
    b=(np.maximum(m,0)>127).astype(np.uint8);b=np.pad(b,((0,1),(1,0)),constant_values=1);b[:60,0]=0
    c,_=cv2.findContours(b,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);z=np.zeros_like(b);cv2.drawContours(z,c,-1,1,-1);O.append(cv2.GaussianBlur(z[:-1,1:]*255,(0,0),2.5))
    r=p.astype(np.float32).sum(1)/255;w=np.where(r>14)[0];t=w[0] if len(w) else 480;hy.append(t/1280);q=p[t:t+330].astype(np.float32);cx.append((q.sum(0)*xs).sum()/max(1,q.sum())/720)
np.save('T2.npy',np.array(O))
def sm(a,k=31):a=np.array([np.median(a[max(0,i-7):i+8]) for i in range(n)]);w=np.hanning(k+2)[1:-1];return np.convolve(np.pad(a,k//2,mode='edge'),w/w.sum(),'valid')
np.save('cx.npy',sm(cx));np.save('hy.npy',sm(hy));print(n,sm(cx)[::40].round(3),sm(hy)[::40].round(3))
c=cv2.VideoCapture('big.mp4');G=[]
while 1:
    k,f=c.read()
    if not k:break
    G.append(cv2.cvtColor(cv2.resize(f,(720,1280),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY))
def track(p0,s):
    L=np.zeros((n,len(p0),2),np.float32);L[s]=p0[:,0]
    for r in(range(s+1,n),range(s-1,-1,-1)):
        p=p0;q=s
        for i in r:p,_,_=cv2.calcOpticalFlowPyrLK(G[q],G[i],p,None,winSize=(31,31),maxLevel=4);L[i]=p[:,0];q=i
    return L/[720,1280]
s=150;mk=((O[s]>200)&(P[s]<20)).astype(np.uint8)*255;np.save('L.npy',track(cv2.goodFeaturesToTrack(G[s],60,.02,48,mask=mk),s))
K=track(np.float32([[[.515*720,.571*1280]]]),209);np.save('K.npy',K);print('card',K[::40,0].round(3).tolist())
# tree = colour mask limited to a cone below the tracked star, plus the star itself
ST=track(np.float32([[[.205*720,.128*1280]]]),108)[:,0];np.save('S.npy',ST);print('star',ST[::60].round(3).tolist())
Y,X=np.mgrid[0:1280,0:720]
for i in range(n):
    sx,sy=ST[i]*[720,1280];sp=np.zeros((1280,720),np.uint8);an=np.arange(10)*np.pi/5-np.pi/2-.05;R=np.where(np.arange(10)%2,27,58);cv2.fillPoly(sp,[np.int32(np.c_[sx+R*np.cos(an),sy+R*np.sin(an)])],1);d=(Y-sy)/1280;lim=720*(.03+1.3*np.clip(d,0,.2)+.9*np.clip(d-.2,0,1));m=((abs(X-sx)<lim)&(d>0)&(O[i]>127))|(sp>0)
    O[i]=cv2.GaussianBlur(m.astype(np.uint8)*255,(0,0),4)
np.save('T2.npy',np.array(O))
