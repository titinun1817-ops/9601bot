# fill ornament holes in tree mask, track tree ornaments (lights), torso centre per source frame
import cv2,numpy as np,json
P=np.load('P.npy');T=np.load('TR.npy');n=len(P);O=[]
for m in T:
    b=(m>127).astype(np.uint8);b=np.pad(b,((0,1),(0,1)),constant_values=1);b[:120,-1]=0
    c,_=cv2.findContours(b,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);z=np.zeros_like(b);cv2.drawContours(z,c,-1,1,-1);O.append(cv2.GaussianBlur(z[:-1,:-1]*255,(0,0),2.5))
np.save('T2.npy',np.array(O))
c=cv2.VideoCapture('../px.mp4');G=[]
while 1:
    k,f=c.read()
    if not k:break
    G.append(cv2.cvtColor(cv2.resize(f,(720,1280),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY))
s=170;p0=cv2.goodFeaturesToTrack(G[s],60,.02,45,mask=((O[s]>200)*255).astype(np.uint8));L=np.zeros((n,len(p0),2),np.float32);L[s]=p0[:,0]
for r in(range(s+1,n),range(s-1,-1,-1)):
    p=p0
    q=s
    for i in r:p,_,_=cv2.calcOpticalFlowPyrLK(G[q],G[i],p,None,winSize=(31,31),maxLevel=4);L[i]=p[:,0];q=i
np.save('L.npy',L/[720,1280]);xs=np.arange(720)
cx=np.array([(m[480:640]/255.*xs).sum()/(m[480:640].sum()/255.) for m in P])/720
k=np.ones(21)/21;np.save('cx.npy',np.convolve(np.pad(cx,10,mode='edge'),k,'valid'));print(len(p0),cx[::40])
