# track the car in each shot (1080p proxies) -> drv/q.json (windscreen corners) + drv/a1..4.json (anchor x,y,scale per source frame)
import cv2,numpy as np,json,os,sys
W=os.environ.get('WORK','.');os.makedirs(W+'/drv',exist_ok=True)
KQ={8:[(371.7,994),(587.5,990),(624,1059),(362.5,1060)],40:[(375,954),(601,950),(648,1028.7),(363.8,1030)],70:[(351,903),(599,897.5),(654,979.6),(337.5,986.7)],112:[(321,822),(611,819),(686,919),(301,920)],150:[(314,783),(677,777),(755,889),(296,898)],190:[(289,724),(727.5,716),(854,862),(273,872)],200:[(287,711),(750,697),(886,851),(273.5,861)],210:[(284,692),(769,677),(914,841),(273,855)],228:[(278,658),(803,644),(990,824),(272,846)]}
# shot: (first,last frame, reference frame, anchor there, feature box there)
HND=[(591.7,1038),(420.5,1032)];SILL=(625,1012)
A={1:(1,170,140,(590,926),(80,926,1010,1400)),2:(1,165,57,(492.7,1183.6),(290,970,800,1380)),3:(1,230,100,(560,938),(150,915,980,1330))}
def load(k,a,b):return {i:cv2.createCLAHE(3,(12,12)).apply(cv2.imread(f'{W}/trk/{k}/{i:03d}.jpg',0)) for i in range(a,b+1)}
def lk(F,a,b,mask,n=500):
    p=cv2.goodFeaturesToTrack(F[a],n,.005,6,mask=mask);kw=dict(winSize=(25,25),maxLevel=4)
    q,s,_=cv2.calcOpticalFlowPyrLK(F[a],F[b],p,None,**kw);r,s2,_=cv2.calcOpticalFlowPyrLK(F[b],F[a],q,None,**kw)
    ok=(s[:,0]&s2[:,0]).astype(bool)&(np.linalg.norm((r-p)[:,0],axis=1)<.6);return p[ok],q[ok]
def glass():
    F=load(0,8,228)
    def step(a,b,q):
        m=np.zeros_like(F[a]);c=q.mean(0);w=q[2,0]-q[3,0];m[int(q[0,1]-.05*w):int(q[2,1]+.75*w),int(q[3,0]-.12*w):int(q[2,0]+.12*w)]=255;cv2.fillConvexPoly(m,((q-c)*.96+c).astype(np.int32),0)
        P,R=lk(F,a,b,m);H,_=cv2.estimateAffinePartial2D(P,R,ransacReprojThreshold=1.5);return q@H[:,:2].T+H[:,2]
    Q={};ks=sorted(KQ)
    for a,b in zip(ks,ks[1:]):
        f={a:np.array(KQ[a],float)};g={b:np.array(KQ[b],float)}
        for i in range(a,b):f[i+1]=step(i,i+1,f[i])
        for i in range(b,a,-1):g[i-1]=step(i,i-1,g[i])
        print('glass',a,b,'drift',np.round(f[b]-g[b],1).tolist())
        for i in range(a,b+1):w=(i-a)/(b-a);Q[i]=f[i]*(1-w)+g[i]*w
    B=np.array([Q[i] for i in range(8,229)])
    from scipy.signal import savgol_filter as sg
    S=sg(B,15,3,axis=0);print('glass jitter',np.abs(S-B).max().round(2));json.dump(S.tolist(),open(W+'/drv/q.json','w'))
def door():  # shot 4 (7542): gloss paint mirrors the street, so lock to the two door handles instead (template match), anchor = driver window sill
    from scipy.signal import savgol_filter as sg
    a,b,r=1,178,90;G={i:cv2.imread(f'{W}/trk/4/{i:03d}.jpg',0) for i in range(a,b+1)};R=[]
    for hx,hy in HND:
        p={r:(hx,hy)};bw,bh=46,22
        for d in(1,-1):
            x,y=hx,hy;i=r;T=None
            while a<=i+d<=b:
                T=G[i][int(round(y))-bh:int(round(y))+bh,int(round(x))-bw:int(round(x))+bw];ox,oy=x-round(x),y-round(y);i+=d
                X,Y=int(round(x)),int(round(y));Z=G[i][Y-bh-14:Y+bh+14,X-bw-18:X+bw+18];c=cv2.matchTemplate(Z,T,cv2.TM_CCOEFF_NORMED);_,v,_,(u,w)=cv2.minMaxLoc(c)
                def sub(f0,f1,f2):q=f0-2*f1+f2;return 0 if abs(q)<1e-9 else .5*(f0-f2)/q
                if 0<u<c.shape[1]-1 and 0<w<c.shape[0]-1:fx,fy=sub(c[w,u-1],c[w,u],c[w,u+1]),sub(c[w-1,u],c[w,u],c[w+1,u])
                else:fx=fy=0
                x,y=X-18+u+fx+ox,Y-14+w+fy+oy;p[i]=(x,y)
        R.append(np.array([p[i] for i in range(a,b+1)]))
    R=[sg(v,13,2,axis=0) for v in R];f,e=R;o=[];d0=f[r-a]-e[r-a]
    P=np.array(SILL,float)-f[r-a]
    for i in range(b-a+1):
        d=f[i]-e[i];s=np.linalg.norm(d)/np.linalg.norm(d0);t=np.arctan2(d[1],d[0])-np.arctan2(d0[1],d0[0]);q=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])@P*s+f[i];o.append([*q.tolist(),float(s)])
    return a,o
def anchor(k):
    if k==4:
        a,o=door();b=a+len(o)-1;json.dump({'first':a,'a':o},open(W+'/drv/a4.json','w'));L=[];print(4,np.round(o[0],2),np.round(o[-1],2))
        for i in np.linspace(a,b,6).astype(int):
            im=cv2.imread(f'{W}/trk/4/{i:03d}.jpg');x,y,s=o[i-a];cv2.circle(im,(int(x),int(y)),9,(0,0,255),-1);cv2.line(im,(int(x-150*s),int(y)),(int(x+150*s),int(y)),(0,255,0),2);L.append(cv2.resize(im[600:1250],(320,193)))
        cv2.imwrite(W+'/drv/v4.jpg',np.hstack(L));return
    a,b,r,P,box=A[k]
    F=load(k,a,b);M={r:np.eye(3)}
    def go(i,j):
        T=M[i];x0,y0,x1,y1=box;c=cv2.perspectiveTransform(np.float32([[[x0,y0],[x1,y0],[x1,y1],[x0,y1]]]),T)[0]
        m=np.zeros_like(F[i]);cv2.fillConvexPoly(m,c.astype(np.int32),255);p,q=lk(F,i,j,m)
        if k==3:H,_=cv2.findHomography(p,q,cv2.RANSAC,1.2)
        else:H=np.vstack([cv2.estimateAffinePartial2D(p,q,ransacReprojThreshold=1.5)[0],[0,0,1]])
        M[j]=H@T
    for i in range(r,b):go(i,i+1)
    for i in range(r,a,-1):go(i,i-1)
    o=[]
    for i in range(a,b+1):
        z=cv2.perspectiveTransform(np.float32([[P,(P[0]-60,P[1]),(P[0]+60,P[1])]]),M[i])[0];o.append([*z[0].tolist(),float(np.linalg.norm(z[2]-z[1])/120)])
    if k==2:  # lock to the ISUZU badge (hand-read positions kill the drift), then sit on the bonnet edge right above it
        K=np.array([(20,523.6,1186),(57,492.7,1183.6),(95,422.7,1190.9),(125,367.3,1197.3),(150,345.5,1208),(165,319,1223.6)]);r_=np.array([[o[int(f)-a][d]for d in(0,1)]for f in K[:,0]]);print('badge drift',(K[:,1:]-r_).round(1).tolist())
        from scipy.interpolate import PchipInterpolator as PC
        c=PC(K[:,0],K[:,1:]-r_)(np.maximum(np.arange(a,b+1),20));o=[[x+c[i][0],y+c[i][1]-50*s,s]for i,(x,y,s)in enumerate(o)]
    json.dump({'first':a,'a':o},open(f'{W}/drv/a{k}.json','w'));print(k,'ok',np.round(o[0],2),np.round(o[-1],2))
    L=[]
    for i in np.linspace(a,b,6).astype(int):
        im=cv2.imread(f'{W}/trk/{k}/{i:03d}.jpg');x,y,s=o[i-a];cv2.circle(im,(int(x),int(y)),9,(0,0,255),-1);cv2.line(im,(int(x-150*s),int(y)),(int(x+150*s),int(y)),(0,255,0),2);L.append(cv2.resize(im[500:1450],(320,281)))
    cv2.imwrite(f'{W}/drv/v{k}.jpg',np.hstack(L))
j=sys.argv[1];glass() if j=='0' else anchor(int(j))
if j=='0':
    Q=json.load(open(W+'/drv/q.json'));L=[]
    for i in(0,15,45,80,115,152):
        im=cv2.imread(f'{W}/trk/0/{i+8:03d}.jpg');cv2.polylines(im,[np.int32(np.array(Q[i])*16)],True,(0,255,0),1,16,4);c=np.mean(Q[i],0).astype(int);w=int((Q[i][2][0]-Q[i][3][0])*.62);x=max(0,c[0]-w);L.append(cv2.resize(im[c[1]-w//2:c[1]+w//2,x:x+2*w],(640,320)))
    cv2.imwrite(W+'/drv/v0.jpg',np.vstack([np.hstack(L[:3]),np.hstack(L[3:])]))
