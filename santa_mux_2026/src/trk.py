import cv2,numpy as np,json
K={1:[(281,848),(497,852),(563.6,927),(292,922)],31:[(272,823),(542,829.4),(615,924),(272,916.4)],61:[(278,802.6),(610.5,815),(671,925.6),(251,913)],91:[(301,771),(682,790),(730,919),(242,896.5)]}
F={i:cv2.createCLAHE(4,(16,16)).apply(cv2.cvtColor(cv2.imread(f's/{i:03d}.png'),6)) for i in range(1,151)}
def step(a,b,q):
    m=np.zeros_like(F[a]);c=q.mean(0);cv2.fillConvexPoly(m,((q-c)*[1.06,1.35]+c).astype(np.int32),255)
    p=cv2.goodFeaturesToTrack(F[a],250,.006,5,mask=m);kw=dict(winSize=(25,25),maxLevel=4)
    n,s,_=cv2.calcOpticalFlowPyrLK(F[a],F[b],p,None,**kw);r,s2,_=cv2.calcOpticalFlowPyrLK(F[b],F[a],n,None,**kw)
    ok=(s[:,0]&s2[:,0]).astype(bool)&(np.linalg.norm((r-p)[:,0],axis=1)<.6)
    H,i=cv2.findHomography(p[ok],n[ok],cv2.RANSAC,1.2);return cv2.perspectiveTransform(q[None].astype(np.float32),H)[0].astype(float),ok.sum()
Q={};ks=sorted(K);low=999
for a,b in zip(ks,ks[1:]):
    f={a:np.array(K[a],float)};g={b:np.array(K[b],float)}
    for i in range(a,b):f[i+1],n=step(i,i+1,f[i]);low=min(low,n)
    for i in range(b,a,-1):g[i-1],n=step(i,i-1,g[i])
    print(a,b,'drift',np.round(f[b]-g[b],1).tolist())
    for i in range(a,b+1):w=(i-a)/(b-a);Q[i]=f[i]*(1-w)+g[i]*w
for i in range(91,150):Q[i+1],n=step(i,i+1,Q[i]);low=min(low,n)
print('min pts',low,'141:',np.round(Q[141],1).tolist())
A=np.array([Q[i] for i in range(1,151)])
# jitter vs smoothed
from numpy import convolve
json.dump(A.tolist(),open('q.json','w'))
o=[]
for i in(1,16,31,46,61,76,91,116,141):
    im=cv2.imread(f's/{i:03d}.png');cv2.polylines(im,[np.round(Q[i]*16).astype(np.int32)],True,(0,255,0),1,cv2.LINE_AA,4);c=Q[i].mean(0).astype(int);x=max(0,min(1080-560,c[0]-280));o.append(im[c[1]-110:c[1]+110,x:x+560])
cv2.imwrite('trk.jpg',np.vstack([np.hstack(o[j:j+3]) for j in(0,3,6)]))
