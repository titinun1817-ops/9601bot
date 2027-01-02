# track the truck in each shot (1080p proxies in $WORK/trk) -> drv/q.json (windscreen corners) + drv/a1..4.json (anchor x,y,scale,slope per source frame)
import cv2,numpy as np,json,os,sys
from scipy.signal import savgol_filter as sg
from scipy.interpolate import PchipInterpolator as PC
W=os.environ['WORK'];os.makedirs(W+'/drv',exist_ok=True)
# windscreen corners read by hand: TL TR BR BL
KQ={60:[(270,862),(502,853),(512,935),(194,946)],80:[(262,837),(527,830),(559,917),(192,930)],100:[(267,822),(570,819),(627,915),(215,925)],120:[(260,802),(600,800),(685,910),(232,917)],142:[(270,801),(650,805),(769,931),(262,940)]}
# shot: (first,last frame, reference frame, anchor there, feature box there)
A={1:(2,162,80,(522,724),(80,930,600,1150)),2:(0,148,60,(790,1128),(620,1130,990,1330)),3:(0,152,75,(522,913),(150,945,900,1250))}
# shot 4: driver window sill (rear end, front end) read by hand; between them the door handle + SPACECAB badge are followed
SILL={20:[(387.7,884),(497,892)],40:[(425.4,882),(568,892)],60:[(486.5,885.4),(662,895)],80:[(551,885.4),(751,899)],100:[(624.6,898),(826,911.5)]}
HND=[(493,919),(632,940)]
def load(k,a,b):return {i:cv2.createCLAHE(3,(12,12)).apply(cv2.imread(f'{W}/trk/{k}/{i:03d}.jpg',0)) for i in range(a,b+1)}
def lk(F,a,b,mask,n=500):
    p=cv2.goodFeaturesToTrack(F[a],n,.005,6,mask=mask);kw=dict(winSize=(25,25),maxLevel=4)
    q,s,_=cv2.calcOpticalFlowPyrLK(F[a],F[b],p,None,**kw);r,s2,_=cv2.calcOpticalFlowPyrLK(F[b],F[a],q,None,**kw)
    ok=(s[:,0]&s2[:,0]).astype(bool)&(np.linalg.norm((r-p)[:,0],axis=1)<.6);return p[ok],q[ok]
def sheet(o,L):cv2.imwrite(f'{W}/drv/{o}.jpg',np.vstack([np.hstack(L[i:i+3]) for i in range(0,len(L),3)]))
def glass():
    ks=sorted(KQ);F=load(0,ks[0],ks[-1])
    def step(a,b,q):
        m=np.zeros_like(F[a]);c=q.mean(0);w=q[2,0]-q[3,0];m[int(q[0,1]-.05*w):int(q[2,1]+.6*w),max(0,int(q[3,0]-.12*w)):int(q[2,0]+.12*w)]=255;cv2.fillConvexPoly(m,((q-c)*.96+c).astype(np.int32),0)
        P,R=lk(F,a,b,m);H,_=cv2.estimateAffinePartial2D(P,R,ransacReprojThreshold=1.5);return q@H[:,:2].T+H[:,2]
    Q={}
    for a,b in zip(ks,ks[1:]):
        f={a:np.array(KQ[a],float)};g={b:np.array(KQ[b],float)}
        for i in range(a,b):f[i+1]=step(i,i+1,f[i])
        for i in range(b,a,-1):g[i-1]=step(i,i-1,g[i])
        print('glass',a,b,'drift',np.round(f[b]-g[b],1).tolist())
        for i in range(a,b+1):w=(i-a)/(b-a);Q[i]=f[i]*(1-w)+g[i]*w
    B=np.array([Q[i] for i in range(ks[0],ks[-1]+1)]);S=sg(B,13,3,axis=0);print('jitter',np.abs(S-B).max().round(2))
    json.dump({'first':ks[0],'a':S.tolist()},open(W+'/drv/q.json','w'));L=[]
    for i in(60,72,90,108,126,142):
        im=cv2.imread(f'{W}/trk/0/{i:03d}.jpg');q=S[i-ks[0]];cv2.polylines(im,[np.int32(q*16)],True,(0,255,0),1,16,4);c=q.mean(0).astype(int);w=int((q[2][0]-q[3][0])*.62);x=max(0,c[0]-w);L.append(cv2.resize(im[c[1]-w//2:c[1]+w//2,x:x+2*w],(640,320)))
    sheet('v0',L)
def anchor(k):
    a,b,r,P,box=A[k];F=load(k,a,b);M={r:np.eye(3)}
    def go(i,j):
        T=M[i];x0,y0,x1,y1=box;c=cv2.perspectiveTransform(np.float32([[[x0,y0],[x1,y0],[x1,y1],[x0,y1]]]),T)[0]
        m=np.zeros_like(F[i]);cv2.fillConvexPoly(m,c.astype(np.int32),255);p,q=lk(F,i,j,m);M[j]=np.vstack([cv2.estimateAffinePartial2D(p,q,ransacReprojThreshold=1.2)[0],[0,0,1]])@T
    for i in range(r,b):go(i,i+1)
    for i in range(r,a,-1):go(i,i-1)
    o=[]
    for i in range(a,b+1):
        z=cv2.perspectiveTransform(np.float32([[P,(P[0]-60,P[1]),(P[0]+60,P[1])]]),M[i])[0];d=z[2]-z[1];o.append([*z[0].tolist(),float(np.linalg.norm(d)/120),float(d[1]/d[0])])
    save(k,a,b,o)
def save(k,a,b,o):
    json.dump({'first':a,'a':o},open(f'{W}/drv/a{k}.json','w'));print(k,'ok',np.round(o[0],2),np.round(o[-1],2));L=[]
    for i in np.linspace(a,b,6).astype(int):
        im=cv2.imread(f'{W}/trk/{k}/{i:03d}.jpg');x,y,s,m=o[i-a];cv2.circle(im,(int(x),int(y)),7,(0,0,255),-1);cv2.line(im,(int(x-150*s),int(y-150*s*m)),(int(x+150*s),int(y+150*s*m)),(0,255,0),2);Y=max(0,int(y)-240);L.append(cv2.resize(im[Y:Y+480],(720,320)))
    sheet(f'v{k}',L)
def door():
    a,b,r=20,100,60;G={i:cv2.imread(f'{W}/trk/4/{i:03d}.jpg',0) for i in range(a,b+1)};R=[]
    for hx,hy in HND:
        p={r:(hx,hy)};bw,bh=30,16
        for d in(1,-1):
            x,y=hx,hy;i=r
            while a<=i+d<=b:
                X,Y=int(round(x)),int(round(y));T=G[i][Y-bh:Y+bh,X-bw:X+bw];ox,oy=x-X,y-Y;i+=d;Z=G[i][Y-bh-12:Y+bh+12,X-bw-16:X+bw+16];c=cv2.matchTemplate(Z,T,cv2.TM_CCOEFF_NORMED);_,v,_,(u,w)=cv2.minMaxLoc(c)
                def sub(f0,f1,f2):q=f0-2*f1+f2;return 0 if abs(q)<1e-9 else .5*(f0-f2)/q
                fx,fy=(sub(c[w,u-1],c[w,u],c[w,u+1]),sub(c[w-1,u],c[w,u],c[w+1,u])) if 0<u<c.shape[1]-1 and 0<w<c.shape[0]-1 else (0,0)
                x,y=X-16+u+fx+ox,Y-12+w+fy+oy;p[i]=(x,y)
        R.append(np.array([p[i] for i in range(a,b+1)]))
    h=(sg(R[0],9,2,axis=0)+sg(R[1],9,2,axis=0))/2;ks=sorted(SILL);t=np.arange(a,b+1)  # door centre carries the shake, hand keys carry the turn
    E=[h+PC(ks,np.array([np.array(SILL[k][e])-h[k-a] for k in ks]))(t) for e in(0,1)]
    c=E[0]+(E[1]-E[0])*.36;d=E[1]-E[0];save(4,a,b,[[*c[i].tolist(),1.,float(d[i,1]/d[i,0])] for i in range(len(t))])
j=int(sys.argv[1]);glass() if j==0 else door() if j==4 else anchor(j)
