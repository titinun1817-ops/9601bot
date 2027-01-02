"""python3 cam.py SHOT|grid : graded, zoomed 1080x1920 base clip -> $WORK/base/NN.mp4"""
import sys,os,subprocess as sp,numpy as np,cv2,json
from edl import S,D
cv2.setNumThreads(1);W=os.environ['WORK'];os.makedirs(W+'/base',exist_ok=True)
FAST=os.environ.get('FAST')
def ld(f):
    a=np.array(json.load(open(f'{W}/an/face{f}.json')),float)
    return a if f in('9380','9361') else a[(abs(a[:,1]-np.median(a[:,1]))<130)&(abs(a[:,2]-np.median(a[:,2]))<130)]
BOSS=D['var'] in('en','th');face={f:ld(f) for f in {s['src'] for s in S}|{'9361','9377','9380','9387'}|({'9420'} if BOSS else set())}
def fpos(f,t):
    a=face[f];k=np.exp(-((a[:,0]-t)/.7)**2);return (a[:,1]*k).sum()/k.sum(),(a[:,2]*k).sum()/k.sum()
def rd(f,a,n):
    p=sp.Popen(['ffmpeg','-v','error','-threads','2','-ss',str(a),'-i',f'{W}/raw/{f}.mov','-an','-vf','fps=30,scale=2160:3840','-frames:v',str(n),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=sp.PIPE)
    last=None
    for _ in range(n):
        b=p.stdout.read(2160*3840*3)
        if len(b)==2160*3840*3:last=np.frombuffer(b,np.uint8).reshape(3840,2160,3)
        yield last
    p.kill()
x=np.arange(256)/255.
def curve(g,c,o=0):
    y=np.clip(x,0,1)**g;y=y+c*(y-.5)*(1-abs(2*y-1))*.9+o;return np.clip(y*255,0,255).astype(np.uint8)
G={'9361':(.84,.22),'9377':(.80,.24),'9380':(.86,.2),'9387':(.90,.2)}
def grade(im,f):
    g,c=G.get(f,(.78,.2));l=curve(g,c);b=cv2.LUT(im,np.dstack([curve(g*1.035,c),l,curve(g*.97,c)]))
    h=cv2.cvtColor(b,cv2.COLOR_BGR2HSV);h[...,1]=cv2.LUT(h[...,1],np.clip(np.arange(256)*1.16,0,255).astype(np.uint8));return cv2.cvtColor(h,cv2.COLOR_HSV2BGR)
def crop(im,cx,cy,z,ty=930,dx=0,W0=1080,H0=1920):
    s=z/2;x0=np.clip(cx-W0/2/z,0,1080-W0/z);y0=np.clip(cy-ty/z,0,1920-H0/z)
    M=np.float32([[s,0,-x0*z+dx],[0,s,-y0*z]])
    if s<.75:
        k=.5;im=cv2.resize(im,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA) if z<=1.02 else im
        if z<=1.02:M[0,0]=M[1,1]=z
    return cv2.warpAffine(im,M,(W0,H0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def wr(name):
    return sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p',f'{W}/base/{name}.mp4'],stdin=sp.PIPE)
eo=lambda p:1-(1-np.clip(p,0,1))**3
plate=None
def blurplate(im,st):
    """track the parked car's plate from a hand-set start box and blur it"""
    g=cv2.cvtColor(cv2.resize(im,(1080,1920),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    if st.get('tpl') is None:
        X,Y,w,h=st['box'];st['tpl']=g[Y:Y+h,X:X+w].copy()
    X,Y,w,h=st['box'];m=26;x0=max(0,X-m);y0=max(0,Y-m)
    r=cv2.matchTemplate(g[y0:Y+h+m,x0:X+w+m],st['tpl'],cv2.TM_CCOEFF_NORMED);_,v,_,p=cv2.minMaxLoc(r)
    if v>.45:st['box']=(x0+p[0],y0+p[1],w,h);
    if v>.8:X,Y=st['box'][:2];st['tpl']=g[Y:Y+h,X:X+w].copy()
    X,Y,w,h=[2*q for q in st['box']];im=im.copy();r=im[Y:Y+h,X:X+w];im[Y:Y+h,X:X+w]=cv2.GaussianBlur(r,(0,0),22);return im
def shot(i):
    s=S[i];f=s['src'];o=wr(f'{i:02d}');n=s['n'];st={'box':s['plate']} if s.get('plate') else None
    dirn=1 if i%2 else -1
    wi=i>0 and not s.get('cut');wo=i+1<len(S) and not S[i+1].get('cut')
    for k,im in enumerate(rd(f,s['a'],n)):
        t=s['a']+k/30;p=k/max(1,n-1);z=s['z'][0]+(s['z'][1]-s['z'][0])*p
        if s.get('punch') and t>=s['punch']:z*=1+s.get('pk',.14)*eo((t-s['punch'])/.12)
        for q in s.get('snap',[]):
            if t>=q-.03:z*=1+.07*eo((t-q+.03)/.1)
        if k<9 and not s.get('cut'):z*=1+.10*(1-eo(k/9))
        if st:im=blurplate(im,st)
        if s['a']==8.62 and t<9.25:
            im=im.copy();x0=int(2*(368+150*(t-8.62)));r=im[2400:2560,x0:936];im[2400:2560,x0:936]=cv2.GaussianBlur(r,(0,0),22)
        cx,cy=fpos(f,t);dx=0;bl=0
        if wi and k<5:q=(1-(k+.5)/5)**2;dx=dirn*900*q;bl=int(170*q)
        if wo and k>=n-4:q=((k-(n-4)+.6)/4)**2;dx=dirn*820*q;bl=int(170*q)
        b=grade(crop(im,cx,cy,z,dx=dx),f)
        if bl>4:b=cv2.blur(b,(bl|1,1))
        o.stdin.write(b.tobytes())
    o.stdin.close();o.wait()
def grid():
    n=round((D['dur']-D['grid'])*30);o=wr('99')
    src=[('9361',5.55,1.4),('9377',11.3,.7),('9387',20.35,1.4),('9380',25.2,1.45)]
    CE=[(0,0,540,960),(540,0,540,960),(0,960,540,960),(540,960,540,960)]
    if BOSS:src=[src[0],('9420',2.1,1.25),*src[1:]];CE=[(0,0,360,960),(360,0,360,960),(720,0,360,960),*CE[2:]]
    F=[]
    for (f,a,d),(_,_,w,h) in zip(src,CE):
        m=int(d*30);fr=[]
        for k,im in enumerate(rd(f,a,m)):
            z={'9361':1.05,'9377':.72,'9387':.98,'9380':1.62,'9420':.8}[f]
            cx,cy=fpos(f,a+k/30);s=z/2
            x0=np.clip(cx-w/2/z,0,1080-w/z);y0=np.clip(cy-380/z,0,1920-h/z)
            sm=cv2.warpAffine(cv2.GaussianBlur(im,(0,0),.9),np.float32([[s,0,-x0*z],[0,s,-y0*z]]),(w,h),flags=cv2.INTER_LINEAR)
            fr.append(grade(sm,f))
        F.append(fr)
    c0=cv2.VideoCapture(f'{W}/base/{len(S)-1:02d}.mp4');bg=None
    while 1:
        ok,q=c0.read()
        if not ok:break
        bg=q
    for k in range(n):
        c=bg.copy()
        for j,fr in enumerate(F):
            m=len(fr)-1;q=k;q=q%(2*m);q=q if q<m else 2*m-q;i0=int(q);u=q-i0
            im=fr[i0]
            e=1-eo((k-j*1.5)/9);X,Y,w,h=CE[j]
            off=int(round((560*e)*(1 if X>=540 else -1)));yo=0
            if BOSS and j==1:off=0;Y-=int(960*e)
            M=np.float32([[1,0,X+off],[0,1,Y]])
            lay=cv2.warpAffine(im,M,(1080,1920));mk=cv2.warpAffine(np.full((h,w),255,np.uint8),M,(1080,1920))
            np.copyto(c,lay,where=mk[...,None]>127)
        o.stdin.write(c.tobytes())
    o.stdin.close();o.wait()
if __name__=='__main__':
    for a in sys.argv[1:]: grid() if a=='grid' else shot(int(a))
