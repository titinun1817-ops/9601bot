import cv2,numpy as np,sys,subprocess,math
from ver import V
cv2.setNumThreads(1);W,H=1080,1920;VN=sys.argv[1];v=V[VN];N=round(v['D']*30);DROP=v['drop'];SEG=v['segs'];SH=v['shots'];CF=[(t,n,i+1) for i,(t,n) in enumerate(v['conf'])]
CL={c:(np.load(f'p/{c}.npy',mmap_mode='r'),np.load(f'p/{c}_t.npz')) for c in {q[1] for q in SEG}}
CUTS=[b[0] for a,b in zip(SEG,SEG[1:]) if a[1]!=b[1]] # whip pans only where the take changes
TI={'navy':((62,24,9),(20,14,7),(22,85,140)),'emer':((38,44,6),(10,22,4),(30,110,150)),'gold':((14,30,58),(8,18,38),(25,95,165)),'road':((24,20,20),(26,12,14),(40,60,190)),'dusk':((74,30,34),(38,74,190),(30,90,170))}[v['tint']]
ss=lambda a,b,t:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a))))
def srct(t): # -> clip id, source frame (float)
    q=[q for q in SEG if t>=q[0]-1e-6][-1];P,k=CL[q[1]];return q[1],min(len(P)-1.001,max(0,(q[2]+(t-q[0])*q[3]-float(k['off']))*30))
def cam(t): return 1.,W/2,H/2,0.,0. # full frame exactly as shot: no zoom, push-in or shake
def headmin(): # highest head position while the 3D year is up, so the year always fits above it
    m=9e9
    for t in np.arange(v['num'][1],v['D']-.05,.1):c,f=srct(t);m=min(m,CL[c][1]['hy'][int(f)]*H)
    return m
DS=min(1.,(headmin()-18-388)/294)
def whip(t):
    return 0,0 # straight cuts
    for j,c in enumerate(CUTS):
        u=(t-c)*30
        if -3<=u<4:x=(u+3.5)/3.5 if u<0 else 1-(u+.5)/4.5;d=1 if j%2 else -1;return d*W*.42*x**2*(1 if u<0 else -1),int(150*x)+1
    return 0,0
def mat(t):
    z,cx,cy,dx,dy=cam(t);hw,hh=W/2/z,H/2/z;cx=min(max(cx,hw),W-hw);cy=min(max(cy,hh),H-hh)
    m=(z-1)*W/2;dx=max(-m,min(m,dx));dy=max(-m,min(m,dy))
    return np.float32([[z,0,W/2-z*cx+dx],[0,z,H/2-z*cy+dy]])
def pt(M,x,y):return M[0,0]*x*W+M[0,2],M[1,1]*y*H+M[1,2]
cache={};caps={}
def raw(c,i):
    if (c,i) not in cache:
        if c not in caps:caps[c]=[cv2.VideoCapture(f'p/{c}.mp4'),-9]
        q=caps[c]
        if i!=q[1]+1:q[0].set(cv2.CAP_PROP_POS_FRAMES,i)
        ok,g=q[0].read();assert ok,(c,i);q[1]=i;cache[c,i]=g
        while len(cache)>4:del cache[next(iter(cache))]
    return cache[c,i]
def tween(c,a,f):
    A=raw(c,a)
    if f<.06:return A
    B=raw(c,a+1)
    ga,gb=[cv2.cvtColor(cv2.resize(x,(405,720),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for x in(A,B)]
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);h,w=A.shape[:2];Y,X=np.mgrid[0:h,0:w].astype(np.float32)
    u=cv2.resize(d.calc(ga,gb,None),(w,h))*4;v=cv2.resize(d.calc(gb,ga,None),(w,h))*4
    p=cv2.remap(A,X-f*u[...,0],Y-f*u[...,1],1,borderMode=1);q=cv2.remap(B,X-(1-f)*v[...,0],Y-(1-f)*v[...,1],1,borderMode=1)
    return cv2.addWeighted(p,1-f,q,f,0)
def lay(A,a,f,M):
    m=A[a].astype(np.float32)*(1-f)+A[min(len(A)-1,a+1)].astype(np.float32)*f
    return cv2.warpAffine(m/255,M@np.array([[1.5,0,0],[0,1.5,0],[0,0,1]]).astype(np.float64),(W,H),flags=1,borderMode=1)
R=lambda s:np.random.default_rng(s)
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
GOLD=(70,190,255);COL=[(80,200,255),(90,90,255),(255,235,215),(120,230,110),(60,170,255),(255,150,90)]
def ln(b,x0,y0,x1,y1,c,w):
    if -200<x1<W+200 and -200<y1<H+200:cv2.line(b,(int(x0*8),int(y0*8)),(int(x1*8),int(y1*8)),c,w,cv2.LINE_AA,3)
def star(b,x,y,r,c,a):
    c=[v*a for v in c];w=1 if r<14 else 2
    ln(b,x-r,y,x+r,y,c,w);ln(b,x,y-r,x,y+r,c,w);cv2.circle(b,(int(x*8),int(y*8)),int(r*8*.22),[min(255,v*1.3) for v in c],-1,cv2.LINE_AA,3)
FW=[]
for a,b in v.get('fw',[]):
    g=R(77);t=a+.03;i=0
    while t<b:
        x=(820,190,540,950,130,760,220,930,480,110,860)[i%11];y=(300,420,190,600,260,210,560,400,240,410,540)[i%11];FW.append((t,x,y,int(g.integers(0,6)),g.uniform(.95,1.3)));t+=(.17,.5,.42,.3,.4)[i%5];i+=1
def fireworks(b,t):
    fl=0;fc=np.zeros(3)
    for k,(t0,x,y,c,s) in enumerate(FW):
        u=t-t0;C=np.array(COL[c],float)
        if k>1 and -.4<u<0:
            p=1+u/.4;yy=1500+(y-1500)*(1-(1-p)**2);ln(b,x,yy+70*(1-p)+10,x,yy,[v*.8 for v in C],3)
        if not 0<=u<1.7:continue
        g=R(k);n=150;an=g.uniform(0,2*np.pi,n);el=np.sqrt(1-g.uniform(-1,1,n)**2);v=(900+g.normal(0,60,n))*s*el
        pos=lambda q:(x+np.cos(an)*v*(1-np.exp(-3*q))/3,y+np.sin(an)*v*(1-np.exp(-3*q))/3+75*q*q)
        X1,Y1=pos(u);X0,Y0=pos(max(0,u-.13));br=max(0,1-u/1.65)**1.1;tw=.6+.4*np.sin(u*45+g.uniform(0,6,n))
        for i in range(n):
            a=br*(tw[i] if u>.6 else 1);c2=C*(1-.3*(i%3==0))+np.array([60,60,60])*(u<.25);ln(b,X0[i],Y0[i],X1[i],Y1[i],list(c2*a*.75),3);cv2.circle(b,(int(X1[i]),int(Y1[i])),3,list(np.minimum(255,c2*a*1.3)),-1,cv2.LINE_AA)
        q=math.exp(-u*9);fl+=q;fc+=C*q;
        if u<.12:cv2.circle(b,(x,y),int(60*s*(1-u/.12)+10),(255,255,255),-1,cv2.LINE_AA)
    return fl,fc
def fountains(b,t):
    if 'fount' not in v:return
    fa,fb=v['fount'];t=t-fa+5.62
    for sx,d in((-20,1),(W+20,-1)):
        for i in range(330):
            g=(i*.6180339)%1;h=(i*.7548776)%1;q=(i*.5698402)%1
            life=.95+.5*h;st=5.62+g*life;u0=t-st
            if u0<0:continue
            cyc=int(u0//life);u=u0%life
            if st+cyc*life>fb-fa+5.62:continue
            vx=d*(90+430*h);vy=-(1150+650*q);pos=lambda u:(sx+vx*u,H+20+vy*u+900*u*u);x1,y1=pos(u);x0,y0=pos(max(0,u-.03));a=(1-u/life)**.8
            ln(b,x0,y0,x1,y1,[60*a,(150+70*q)*a,255*a],3)
def confetti(im,t,t0,n,seed,part=0,x0=None,y0=None):
    u=t-t0
    if u<0 or u>4.6:return
    g=R(seed);cs=[(42,32,227),(15,199,244),(255,255,255),(60,190,255),(71,150,50)]
    for i in range(n):
        s=-1 if i%2 else 1;an=g.uniform(.95,1.5);v=g.uniform(1100,3000);ph=g.uniform(0,6);r=g.uniform(4,9);w=g.uniform(9,20);sz=g.uniform(7,15);k=2.1
        X=(-30 if s>0 else W+30) if x0 is None else x0;Y=1450 if y0 is None else y0
        if x0 is not None:an=g.uniform(-.4,3.5);v*=.6
        x=X+s*math.cos(an)*v*(1-math.exp(-k*u))/k+25*math.sin(u*3+ph);y=Y-math.sin(an)*v*(1-math.exp(-k*u))/k+(330*u*u if u<.8 else 211+528*(u-.8))
        if y>H+30 or y<-30 or (i%4==0)!=(part==1):continue
        if part:sz*=1.5
        a=ph+r*u*.6;c,s2=math.cos(a),math.sin(a);f=math.cos(w*u*.5+ph);P4=np.array([[-sz,-sz*.55*f],[sz,-sz*.55*f],[sz,sz*.55*f],[-sz,sz*.55*f]])@np.array([[c,s2],[-s2,c]])+[x,y]
        co=np.array(cs[i%5])*(.65+.35*abs(f));cv2.fillPoly(im,[np.int32(P4*8)],co.tolist(),cv2.LINE_AA,3)
RB=[a for a,b in [v['ribbon']]][0]-1 if 'ribbon' in v else 99
def ribbon(bk,fr,t,M):
    # gold comet orbiting the presenter: z<0 goes behind her
    t-=RB
    if not 1.0<t<3.5:return
    def pos(q):
        k=(q-1.0)/2.0;c_,f_=srct(q+RB);T=CL[c_][1];i=int(f_);a=-2.2+k*2*np.pi*2.35;R0=.21-.03*k;return T['cx'][i]+R0*math.cos(a),T['hy'][i]+.40-.40*k-.012*math.sin(a),math.sin(a)
    hd=min(t,2.98);pr=None;n=60;fade=1 if t<2.98 else max(0,1-(t-2.98)/.4)
    pts=[]
    for j in range(n+1):
        q=hd-.62*(1-j/n)
        if q>=1.02:x,y,z=pos(q);pts.append((j/n,*pt(M,x,y),z))
    for off,wm,am in((0,34,.38),(34,5,.6),(-30,4,.55),(58,2,.4),(0,12,1)):
        for (j0,X0,Y0,_),(k,X,Y,z) in zip(pts,pts[1:]):
            a=k**1.6*fade*am*(1.25 if z>0 else .9);ln(bk if z<0 else fr,X0,Y0+off*(1-j0),X,Y+off*(1-k),[c*a for c in(90,195,255)],max(1,int(wm*k)))
    if pts:pr=pts[-1][1:3]
    if pr and t<2.98:star(fr if pos(hd)[2]>0 else bk,*pr,46,(190,235,255),1)
    g=R(5)
    for i in range(170):
        q=1.05+1.93*i/170;u=t-q;rx,ry,rs,l=g.uniform(-40,40),g.uniform(-30,90),g.uniform(4,12),g.uniform(.4,.95)
        if 0<u<l:
            x,y,z=pos(q);X,Y=pt(M,x,y);star(bk if z<0 else fr,X+rx*u*2,Y+ry*u*1.6,rs,GOLD,(1-u/l)*(.6+.4*math.sin(u*40+i)))
def hearts(b,t):
    if 'heart' not in v:return
    ha,hb=v['heart']
    if not ha<t<hb+.4:return
    th=np.linspace(0,2*np.pi,40);hx=16*np.sin(th)**3;hy=-(13*np.cos(th)-5*np.cos(2*th)-2*np.cos(3*th)-np.cos(4*th))
    for i in range(46):
        g=R(900+i);st,x0,vv,ph,sz=g.uniform(ha,hb-.6),g.uniform(30,W-30),g.uniform(330,560),g.uniform(0,6),g.uniform(.9,2.7);u=t-st;y=1500-vv*u
        if u<0 or y<-60:continue
        a=min(1,u/.3)*min(1,max(0,(y-150)/450))*min(1,max(0,(hb+.3-t)/.4));x=x0+35*math.sin(u*2+ph);ro=.25*math.sin(u*2.4+ph);X=x+sz*(hx*math.cos(ro)-hy*math.sin(ro));Y=y+sz*(hx*math.sin(ro)+hy*math.cos(ro))
        c=[(70,60,255),(90,190,255)][i%2];cv2.fillPoly(b,[np.int32(np.c_[X,Y]*8)],[q*a*.85 for q in c],cv2.LINE_AA,3)
def bloom(b,g=1.):
    s=cv2.resize(b,(W//4,H//4),interpolation=cv2.INTER_AREA);return b+g*cv2.resize(cv2.GaussianBlur(s,(0,0),5)*1.0+cv2.GaussianBlur(s,(0,0),18)*1.1,(W,H))
KY=np.clip(YY/1500,0,1)[...,None];SKY=np.float32(TI[0])*(1-KY)+np.float32(TI[1])*KY;STARS=R(9).uniform(0,1,(90,3))
def win(k,t,r=.3):
    if k not in v:return 0
    a,b=v[k];return ss(a,a+r,t)*(1-ss(b-r,b,t)) if a>0 else 1-ss(b-r,b,t)
def road(b,t,hx,hy,k): # light trails rushing out of a vanishing point behind him: head lamps right, tail lamps left
    t+=max(0,t-DROP)*.35*(t<DROP+2.9 and VN=='v4')
    for i in range(330):
        g=R(3000+i);an=g.uniform(-.55,3.7);sp=g.uniform(.75,1.5);ph=g.uniform(0,1);x=(t*sp+ph)%1;r0=60*math.exp(3.6*x);r1=60*math.exp(3.6*max(0,x-.085*sp));c,s_=math.cos(an),math.sin(an);a=k*min(1,x*5)
        co=[(235,245,255),(150,220,255)][i%2] if c>0 else [(40,40,255),(40,110,255)][i%2]
        ln(b,hx+c*r1,hy+s_*r1,hx+c*r0,hy+s_*r0,[q*a*1.35 for q in co],max(2,int(15*x*x)+2))
def lantern(im,b,t,k):
    for i in range(44):
        g=R(500+i);z=(i/44)**1.6;sz=16+72*z;x=g.uniform(-30,W+30)+26*math.sin(t*.9+i);sp=60+190*z;y=H*1.02-((t+20)*sp+g.uniform(0,H*1.2))%(H*1.2);fl=.82+.18*math.sin(t*9+i*2);ro=.06*math.sin(t*1.3+i)
        P=np.array([[-.55,-.9],[.55,-.9],[.72,-.2],[.56,.75],[-.56,.75],[-.72,-.2]])*sz@np.array([[math.cos(ro),math.sin(ro)],[-math.sin(ro),math.cos(ro)]])+[x,y]
        lay_=im[max(0,int(y-sz*1.3)):max(0,int(y+sz*1.3)),max(0,int(x-sz*1.2)):max(0,int(x+sz*1.2))]
        if lay_.size==0:continue
        o=lay_.copy();off=[max(0,int(x-sz*1.2)),max(0,int(y-sz*1.3))];cv2.fillPoly(lay_,[np.int32((P-off)*8)],[c*fl for c in(38,125,240)],cv2.LINE_AA,3)
        cv2.ellipse(lay_,(int((x-off[0])*8),int((y+.42*sz-off[1])*8)),(int(sz*.36*8),int(sz*.42*8)),0,0,360,[c*fl for c in(120,215,255)],-1,cv2.LINE_AA,3)
        lay_[:]=cv2.GaussianBlur(lay_,(0,0),max(.8,sz*.05))*k+o*(1-k);cv2.circle(b,(int(x),int(y+.3*sz)),int(sz*.5),[c*.33*k*fl for c in(40,130,255)],-1,cv2.LINE_AA)
def bokeh(b,t,k):
    for i in range(46):
        g=R(200+i);x=(g.uniform(0,W)+t*g.uniform(-16,16))%W;y=g.uniform(0,1250)+14*math.sin(t*.7+i);r=g.uniform(14,58);a=k*g.uniform(.10,.36)*(.65+.35*math.sin(t*g.uniform(1,3)+i));c=[(70,180,255),(120,220,255),(60,130,255),(150,230,255)][i%4];q=[z*a for z in c]
        cv2.circle(b,(int(x*8),int(y*8)),int(r*8),q,-1,cv2.LINE_AA,3);cv2.circle(b,(int(x*8),int(y*8)),int(r*8),[z*1.5 for z in q],2,cv2.LINE_AA,3)
def boxglow(b,fr,t,M): # light and sparks pouring out of the lucky box
    if 'box' not in v or t>v['box'][1]:return
    k=.45+.55*ss(1.2,2.75,t);bx,by=pt(M,.365,.655);w=.15*W*M[0,0]
    for i in range(16):
        x=(i/15-.5)*2;sw=.12*math.sin(t*1.3+i*2);L=1500;a=k*(.10+.07*math.sin(t*4+i*1.9));q=np.array([[bx+x*w*.95-10,by],[bx+x*w*.95+10,by],[bx+x*w*3.4+(sw*L)+70,by-L],[bx+x*w*3.4+(sw*L)-70,by-L]]);o=np.zeros((H//4,W//4,3),np.float32);cv2.fillPoly(o,[np.int32(q/4*8)],[c*a for c in(70,180,255)],cv2.LINE_AA,3);b+=cv2.resize(cv2.GaussianBlur(o,(0,0),3),(W,H))*np.clip(1-(by-YY)/1250,0,1)[...,None]
    for i in range(150):
        g=R(4000+i);l=g.uniform(.6,1.3);u=(t+g.uniform(0,l))%l;x=bx+g.uniform(-1,1)*w*(1+u*1.4);y=by-u*g.uniform(300,1100)*k-5;star(b if i%4 else fr,x,y,g.uniform(4,15),GOLD,k*(1-u/l)*(.6+.4*math.sin(u*40+i)))
NM=cv2.imread(f'cap/{VN}/nm.png',-1);NM=cv2.resize(NM,None,fx=.76,fy=.76,interpolation=cv2.INTER_AREA).astype(np.float32);NT=v['night']
def frame(n):
    t=n/30;c,s=srct(t);a=int(s+1e-6);f=s-a;P,TT=CL[c];CXi,HYi=TT['cx'][a],TT['hy'][a];M=mat(t);wx,wb=whip(t)
    B=np.zeros((H,W,3),np.float32);F=B.copy();M=M.copy();M[0,2]+=wx
    im=tween(c,a,f);A2=np.float64([[M[0,0]/1.5,0,M[0,2]],[0,M[1,1]/1.5,M[1,2]]]);im=cv2.warpAffine(im,A2,(W,H),flags=cv2.INTER_AREA if M[0,0]<1.5 else 1,borderMode=2).astype(np.float32)
    p=lay(P,a,f,M)[...,None]
    if wb:im=cv2.blur(im,(wb,1));p=cv2.blur(p,(wb,1))[...,None]
    x=im/255;x=np.clip(x*1.05,0,1);x=x+.13*(x-x*x)*(2*x-1)*2;lu=x.mean(2,keepdims=True);im=np.clip(lu+(x-lu)*1.1,0,1)*255*np.float32([.96,1,1.03])
    nt=float(np.interp(t,*zip(*NT)));fl,fc=fireworks(B,t);hx,hy=pt(M,CXi,HYi+.075)
    top=1-(.3 if v.get('play') else .42)*np.clip(1-(YY-300)/650,0,1)[...,None]
    so=cv2.resize(cv2.GaussianBlur(cv2.resize(im,(W//4,H//4)),(0,0),3.2),(W,H));dk=np.clip((YY-pt(M,0,HYi+.17)[1])/160,0,1)[...,None] # desk stays sharp
    base=so*(1-dk)+im*dk;day=np.clip(im*(1.1 if v.get('play') else 1),0,255)*top
    lit=.17+.24*dk*(1 if 'box' in v and t<3.55 else .55);night=base*np.float32([.9,.8,.85])*lit+SKY*np.clip(1.2-YY/1700,.25,1)[...,None]*(1-.75*dk)+(fc*.13)[None,None]
    an=np.arctan2(YY-hy,XX-hx);rd=np.hypot(YY-hy,XX-hx);ray=(np.clip(np.sin(an*11+t*.75),0,1)**2*.6+np.clip(np.sin(an*7-t*.5),0,1)**3*.5)*np.exp(-rd/900)*ss(DROP-.05,DROP+.3,t)
    rw,lw=win('road',t),win('lan',t);night+=ray[...,None]*np.float32(TI[2])*(1+1.2*math.exp(-max(0,t-DROP)*3)*(t>=DROP))*(1-.6*rw)
    if lw:night=np.ascontiguousarray(night,np.float32);nb=night.copy();lantern(night,B,t,lw);night=night*(1-dk)+nb*dk;B*=1-.85*dk
    out=day*(1-nt)+night*nt
    for q in STARS:cv2.circle(B,(int(q[0]*W),int(q[1]*900)),1 if q[2]<.8 else 2,[nt*150*(.6+.4*math.sin(t*5+q[0]*50))]*3,-1,cv2.LINE_AA)
    if rw:road(B,t,hx,hy+60,rw)
    if v.get('bokeh'):bokeh(B,t,.9 if t<DROP else .5)
    boxglow(B,F,t,M);hearts(B,t);RF=np.zeros_like(B);ribbon(B,RF,t,M)
    if 0<=t-DROP<.7:u=(t-DROP)/.7;cv2.circle(B,(int(hx),int(hy)),int(1500*(1-(1-u)**2.5))+5,[q*(1-u)*1.2 for q in(120,210,255)],int(60*(1-u))+2,cv2.LINE_AA)
    for h in v['rings']:
        if 0<=t-h<.6:u=(t-h)/.6;cv2.circle(B,(int(hx),int(hy)),int(1100*(1-(1-u)**2.5))+5,[q*(1-u)*.8 for q in(90,195,255)],int(40*(1-u))+2,cv2.LINE_AA)
    fountains(F,t);out=np.minimum(255,out+bloom(B))
    def over(q,y0,x0=0,al_=1):
        nonlocal out
        h,w=q.shape[:2];al=q[...,3:].astype(np.float32)/255*al_;sh=cv2.GaussianBlur(al,(0,0),12)[...,None]*.45;r=out[y0:y0+h,x0:x0+w];r=r*(1-sh*(1-al));out[y0:y0+h,x0:x0+w]=r*(1-al)+q[...,:3].astype(np.float32)*al
    ns,nt0=v['num'];k=n-round(nt0*30)
    if k>=0:
        q=cv2.imread(f'n{ns}/{min(k,135):04d}.png',-1);q=cv2.warpAffine(q,np.float32([[DS,0,540*(1-DS)],[0,DS,126-172*DS]]),(1080,640),flags=cv2.INTER_AREA);over(q,262);gl=np.zeros((H,W,3),np.float32);gl[262:902]=np.clip(q[...,:3].astype(np.float32)-185,0,255)*(q[...,3:]/255.);out+=(bloom(gl)-gl)*.55;G=R(3)
        for i in range(9):
            sx,sy,ph=540+DS*G.uniform(-450,450),G.uniform(395,388+290*DS),G.uniform(0,6);z=max(0,math.sin(t*3.2+ph))**6*ss(.6,.9,k/30)
            if z>.05 and p[int(sy),int(sx),0]<.3:star(F,sx,sy,55*z,(200,240,255),z)
    for z in CF:confetti(out,t,*z)
    q=cv2.imread(f'cap/{VN}/{n:04d}.png',-1);over(q,0)
    per=im.copy();bl=cv2.resize(cv2.GaussianBlur(cv2.resize(p[...,0],(W//2,H//2)),(0,0),9),(W,H))[...,None];rim=np.clip(1-bl,0,1)**1.3*p*nt
    rc=np.float32([60,150,235]);per=per*(1-.06*nt)+rim*(rc*.8+fc*.5)
    if rw:side=np.clip((XX-hx)/260,-1,1)[...,None];per+=rim*rw*(np.clip(-side,0,1)*np.float32([30,30,230])+np.clip(side,0,1)*np.float32([190,215,235]))*.8
    out=out*(1-p)+per*p;out+=bloom(F)*(1-.6*p)
    ff=out+bloom(RF)
    for z in CF:confetti(ff,t,*z,1)
    fx,fy=pt(M,CXi,HYi+.055);k=np.clip((np.hypot((XX-fx)/(190*M[0,0]),(YY-fy)/(215*M[0,0]))-.85)/.3,0,1)[...,None];out=out*(1-k)+ff*k
    _,a0,b0=v['name']
    if a0<t<b0:
        e=ss(a0,a0+.3,t)*(1-ss(b0-.2,b0,t));bnd=.45*e*np.clip(1-abs(YY-1057)/150,0,1)[...,None]*np.clip(1.4-XX/420,0,1)[...,None]*(1-p);out*=1-bnd;over(NM,1000,int(60*(1-e)),e)
    g=R(11);G2=np.zeros((H//2,W//2,3),np.float32)
    for i in range(70):
        x0,y0,vv,z,ph=g.uniform(0,1),g.uniform(0,1),g.uniform(60,190),g.uniform(.3,1),g.uniform(0,6);x=(x0*W+40*math.sin(t*1.3+ph))/2;y=((y0*H+vv*t)%H)/2
        cv2.circle(G2,(int(x*8),int(y*8)),int(8*(1+4*z*(i%6==0)+1.2*z)),[q*z*(.35 if i%6==0 else .75)*(.55+.45*math.sin(t*5+ph)) for q in(150,215,255)],-1,cv2.LINE_AA,3)
    out+=cv2.resize(cv2.GaussianBlur(G2,(0,0),1.1),(W,H))
    if t>=DROP:out+=(255-np.minimum(out,255))*.6*math.exp(-(t-DROP)*19)
    out*=(1-.22*np.clip(np.hypot((XX-540)/900,(YY-900)/1400)-.55,0,1))[...,None]
    return np.clip(out,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[2]=='s':
        for z in sys.argv[3:]:cv2.imwrite(f'st2/{VN}_{float(z):05.2f}.jpg',cv2.resize(frame(int(float(z)*30)),(405,720),interpolation=cv2.INTER_AREA))
        sys.exit()
    a,b=int(sys.argv[2]),min(N,int(sys.argv[3]))
    pr=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -qp 8 -preset ultrafast -pix_fmt yuv420p seg/{VN}_{a:04d}.mkv'.split(),stdin=subprocess.PIPE)
    for i in range(a,b):pr.stdin.write(frame(i).tobytes())
    pr.stdin.close();assert pr.wait()==0
