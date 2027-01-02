"""graded picture track with whip pans, photo prints on a turning sunburst -> $WORK/base3/NN.mp4"""
import sys,cv2,numpy as np,subprocess as sp
from edl import *
cv2.setNumThreads(1);B=W+'/base3';os.makedirs(B,exist_ok=True)
eo=lambda p:1-(1-np.clip(p,0,1))**3
def back(p):p=np.clip(p,0,1);return 1+2.9*(p-1)**3+1.9*(p-1)**2
x=np.arange(256)/255.
def cv(g,c):y=x**g;return np.clip((y+c*(y-.5)*(1-abs(2*y-1))*.9)*255,0,255).astype(np.uint8)
LUT=np.dstack([cv(.93,.2),cv(.89,.2),cv(.87,.2)]).reshape(1,256,3);SAT=np.clip(np.arange(256)*1.14,0,255).astype(np.uint8)
def grade(im):
    h=cv2.cvtColor(cv2.LUT(im,LUT),cv2.COLOR_BGR2HSV);h[...,1]=cv2.LUT(h[...,1],SAT);return cv2.cvtColor(h,cv2.COLOR_HSV2BGR)
def rd(c,a,n,w=1188,h=2112):
    p=sp.Popen(['ffmpeg','-v','error','-threads','2','-ss',str(a),'-i',f'{W}/raw/{c}.mov','-an','-vf',f'fps=30,scale={w}:{h}:flags=area','-frames:v',str(n),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=sp.PIPE);last=None
    for _ in range(n):
        b=p.stdout.read(w*h*3)
        if len(b)==w*h*3:last=np.frombuffer(b,np.uint8).reshape(h,w,3)
        yield last
    p.kill();p.wait()
def wr(n):return sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p',f'{B}/{n}.mp4'],stdin=sp.PIPE)
yy,xx=np.mgrid[0:960,0:540].astype(np.float32);ang=np.arctan2(yy-520,xx-270);rad=np.hypot(yy-520,xx-270)/640
def rays(t):
    k=np.clip(np.sin(ang*12+t*.9)*6+.5,0,1)[...,None];a=np.float32([34,24,205]);b=np.float32([44,44,236])
    im=(a+(b-a)*k)*(1.10-.30*rad[...,None]);return cv2.resize(np.clip(im,0,255).astype(np.uint8),(1080,1920))
def crop(p):n,X,Y,w,h=p;return grade(cv2.imread(f'{P}/{n}.jpg')[Y:Y+h,X:X+w])
def printer(ps):
    L=[]
    two=len(ps)==2
    for j,p in enumerate(ps):
        c=crop(p);w=850 if two else 940;h=min(round(w*c.shape[0]/c.shape[1]),680 if two else 900);s=max(w/c.shape[1],h/c.shape[0]);c=cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_LANCZOS4 if s>1 else cv2.INTER_AREA)
        y0=(c.shape[0]-h)//2;x0=(c.shape[1]-w)//2;c=c[y0:y0+h,x0:x0+w]
        L.append((cv2.copyMakeBorder(c,24,24 if two else 60,24,24,cv2.BORDER_CONSTANT,value=(255,255,255)),(500,985) if two and j==0 else (580,1590) if two else (540,742+h//2),(-3.2,2.6)[j] if two else -2))
    def f(t):
        im=rays(t)
        for j,(c,(cx,cy),r) in enumerate(L):
            u=(t-.02-j*.16)/.3
            if u<=0:continue
            e=back(u);R=np.deg2rad(r+(1-eo(u))*(18 if j else -18)+.5*np.sin(t*1.6+j));z=(.55+.45*e)*(1+.012*t);h,w=c.shape[:2];co,si=z*np.cos(R),z*np.sin(R)
            M=np.float32([[co,-si,cx-co*w/2+si*h/2],[si,co,cy-si*w/2-co*h/2+(1-eo(u))*260]])
            m=cv2.warpAffine(np.full((h,w),255,np.uint8),M,(1080,1920),flags=cv2.INTER_LINEAR)
            sh=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(270,480)),(0,0),7),(1080,1920));sh=np.roll(sh,18,0)[...,None]
            im=(im*(1-sh/255.*.42)).astype(np.float32);l=cv2.warpAffine(c,M,(1080,1920),flags=cv2.INTER_LINEAR);a=m[...,None]/255.;im=(im*(1-a)+l*a).astype(np.uint8)
        return im
    return f
def z_(im,z,dx=0,cx=.5,cy=.5):
    H,Wd=im.shape[:2];s=max(1080/Wd,1920/H)*z;X=np.clip(cx*Wd*s-540,0,Wd*s-1080);Y=np.clip(cy*H*s-960,0,H*s-1920)
    return cv2.warpAffine(im,np.float32([[s,0,-X+dx],[0,s,-Y]]),(1080,1920),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def shot(i):
    a,s=SH[i][:2];n=round(nx(i)*30)-round(a*30);o=wr(f'{i:02d}');d=1 if i%2 else -1
    if s[0]=='v':g=(grade(f) for f in rd(s[1],s[2],n))
    if s[0]=='pr':F=printer(s[1:])
    if s[0]=='p':ph=grade(cv2.imread(f'{P}/{s[1]}.jpg'))
    ks=[w[1] for _,l in SH[i][3] for k,ws in l if k in('big','num','st1','st2') for w in ws][:1]
    for k in range(n):
        t=k/30;q=k/max(1,n-1);dx=0;bl=0
        if i and k<5:u=(1-(k+.5)/5)**2;dx=d*900*u;bl=int(170*u)
        if k>=n-4 and i+1<len(SH):u=((k-(n-4)+.6)/4)**2;dx=d*820*u;bl=int(170*u)
        z=1+.08*(1-eo(k/9))
        if s[0]=='pr':b=z_(F(t+.1),1,dx)
        else:
            z*=s[3][0]+(s[3][1]-s[3][0])*q if s[0]=='v' else 1+.06*q
            for w in ks:
                if a+t>=w-.04:z*=1+.045*eo((a+t-w+.04)/.1)
            b=z_(next(g),z,dx) if s[0]=='v' else z_(ph,z,dx,s[2]/1108,.6)
        if bl>4:b=cv2.blur(b,(bl|1,1))
        o.stdin.write(b.tobytes())
    o.stdin.close();assert o.wait()==0
def grid():
    n=round((DUR-GRID)*30);o=wr('99');T=[]
    for X,Y,w,h,s in END:
        if s[0]=='pr':
            c=crop(s[1]);z=max(w/c.shape[1],h/c.shape[0]);c=cv2.resize(c,None,fx=z,fy=z,interpolation=cv2.INTER_LANCZOS4);T.append([c[:h,(c.shape[1]-w)//2:][:,:w]]);continue
        H=960 if w==540 else 1120;Wd=round(H*9/16/2)*2;x0=round((Wd-w)*{9574:.6,9556:0,9557:0}[s[1]]);y0=round((H-h)*.65);T.append([grade(f[y0:y0+h,x0:x0+w]) for f in rd(s[1],s[2],45,Wd,H)])
    bg=None
    cp=cv2.VideoCapture(f'{B}/{len(SH)-1:02d}.mp4')
    while 1:
        ok,f=cp.read()
        if not ok:break
        bg=f
    for k in range(n):
        c=bg.copy()
        for j,(X,Y,w,h,_) in enumerate(END):
            m=len(T[j])-1;q=k%(2*m) if m else 0;q=q if q<=m else 2*m-q;e=1-eo((k-j*1.5)/9)
            M=np.float32([[1,0,X+(0 if j==0 else 560*e*(1 if X>=540 else -1))],[0,1,Y-(960*e if j==0 else 0)]]);l=cv2.warpAffine(T[j][q],M,(1080,1920));m2=cv2.warpAffine(np.full((h,w),255,np.uint8),M,(1080,1920));np.copyto(c,l,where=m2[...,None]>127)
        o.stdin.write(c.tobytes())
    o.stdin.close();assert o.wait()==0
if __name__=='__main__':
    for a in sys.argv[1:]:grid() if a=='grid' else shot(int(a))
