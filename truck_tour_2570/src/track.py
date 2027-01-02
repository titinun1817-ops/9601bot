# neutral colour conversion + blur a plate / serial label that is followed by template matching. usage: WORK=dir python3 track.py file t cx cy w h
import cv2,numpy as np,os,subprocess as sp,sys
W=os.environ['WORK'];f=sys.argv[1];t,cx,cy,w,h=map(float,sys.argv[2:7])
Z='fps=30,scale=1080:1920:flags=lanczos,zscale=tin=bt709:min=bt2020nc:pin=bt2020:rin=tv:t=linear,format=gbrpf32le,zscale=p=bt709,zscale=t=bt709:m=bt709:r=tv,format=yuv444p,scale=in_color_matrix=bt709:in_range=tv,format=bgr24'
b=sp.run(['ffmpeg','-v','error','-nostdin','-i',f'{W}/../nlr/{f}.mov','-vf',Z,'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=sp.PIPE,check=True).stdout
F=np.frombuffer(b,np.uint8).reshape(-1,1920,1080,3);n=len(F);k=min(n-1,round(t*30));P=np.zeros((n,3));S=np.zeros(n);P[k]=cx,cy,1;S[k]=1
def cut(i,x,y,s,m=1.5):return cv2.getRectSubPix(cv2.cvtColor(F[i],cv2.COLOR_BGR2GRAY),(int(w*m*s),int(h*m*s)),(x,y))
T0=cut(k,cx,cy,1)
for rng in(range(k+1,n),range(k-1,-1,-1)):
    x,y,s=P[k]
    for i in rng:
        R=cv2.cvtColor(F[i],cv2.COLOR_BGR2GRAY);best=(-1,)
        for q in(.985,1,1.015):
            T=cv2.resize(T0,None,fx=s*q,fy=s*q);th,tw=T.shape;r=34;x0=int(max(0,x-tw/2-r));y0=int(max(0,y-th/2-r));A=R[y0:int(y+th/2+r),x0:int(x+tw/2+r)]
            if A.shape[0]<th or A.shape[1]<tw:continue
            m=cv2.matchTemplate(A,T,cv2.TM_CCOEFF_NORMED);_,v,_,l=cv2.minMaxLoc(m)
            if v>best[0]:best=(v,x0+l[0]+tw/2,y0+l[1]+th/2,s*q)
        if best[0]>0:S[i],x,y,s=best
        P[i]=x,y,s
print(f,'frames',n,'worst match',round(S.min(),2),'at',S.argmin()/30,'scale',P[:,2].min().round(2),P[:,2].max().round(2))
o=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','12','-pix_fmt','yuv420p',f'{W}/{f}_plate.mp4'],stdin=sp.PIPE)
for i in range(n):
    g=F[i].copy();x,y,s=P[i];hw,hh=w*s*.66,h*s*.7;x0,x1,y0,y1=int(max(0,x-hw)),int(min(1080,x+hw)),int(max(0,y-hh)),int(min(1920,y+hh))
    if f=='9078':
        bx=cv2.boxPoints(((x,y),(172*s,74*s),6)).astype(np.float32);m=np.zeros(g.shape[:2],np.float32);cv2.fillPoly(m,[np.round(bx).astype(np.int32)],1.);m=cv2.GaussianBlur(m,(0,0),1.6)[...,None];g=np.clip(np.array([196,204,206])*m+g*(1-m),0,255).astype(np.uint8)
    elif x1-x0>8 and y1-y0>8:
        c=g[y0:y1,x0:x1].astype(np.float32);B=cv2.GaussianBlur(cv2.resize(cv2.resize(c,(5,2),interpolation=cv2.INTER_AREA),(x1-x0,y1-y0),interpolation=cv2.INTER_CUBIC),(0,0),5);m=np.zeros(c.shape[:2],np.float32);e=3;m[e:-e,e:-e]=1;m=cv2.GaussianBlur(m,(0,0),2)[...,None];g[y0:y1,x0:x1]=np.clip(B*m+c*(1-m),0,255).astype(np.uint8)
    o.stdin.write(g.tobytes())
o.stdin.close();o.wait()
