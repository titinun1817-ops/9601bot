import cv2,numpy as np,sys,subprocess,math
cv2.setNumThreads(1);W,H=1080,1920;OFF=.85;N=306
P=np.load('P.npy',mmap_mode='r');TR=np.load('T2.npy',mmap_mode='r');L=np.load('L.npy');CX=np.load('cx.npy')
ss=lambda a,b,t:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a))))
def srct(t):return OFF+t if t<7.25 else OFF+7.25+(t-7.25)*.5
def cam(t):
    fx,fy=.65,.36
    if t<.5:
        e=ss(.12,.48,t);z=1.65+(1.03-1.65)*e;c=(.65+(.5-.65)*e,.37+(.5-.37)*e)
    elif t<2.95:z=1.03+.07*ss(.5,2.95,t);c=(.46,.46)
    elif t<3.62:z=1.42-.12*math.exp(-(t-2.95)*14)+.05*(t-2.95);c=(.42,.44)
    elif t<5.65:z=1.05+.18*math.exp(-(t-3.62)*11)+.05*(t-3.62)+.16*ss(5.3,5.65,t)**2;c=(.44,.46)
    else:z=1.03+.2*math.exp(-(t-5.65)*9)+.045*ss(6,10.2,t);c=(.48,.47)
    sh=sum(a*math.exp(-(t-h)*9)*(t>=h) for h,a in((2.98,9),(4.13,9),(5.65,22),(6.0,8),(6.25,8),(6.75,10)))
    return z,c[0]*W,c[1]*H,sh*math.sin(t*97),sh*math.cos(t*83)
def mat(t):
    z,cx,cy,dx,dy=cam(t);hw,hh=W/2/z,H/2/z;cx=min(max(cx,hw),W-hw);cy=min(max(cy,hh),H-hh)
    m=(z-1)*W/2;dx=max(-m,min(m,dx));dy=max(-m,min(m,dy))
    return np.float32([[z,0,W/2-z*cx+dx],[0,z,H/2-z*cy+dy]])
def pt(M,x,y):return M[0,0]*x*W+M[0,2],M[1,1]*y*H+M[1,2]
cap=cv2.VideoCapture('big.mp4');cache={}
def raw(i):
    i=max(0,min(287,i))
    if i not in cache:
        if not cache or i!=max(cache)+1:cap.set(cv2.CAP_PROP_POS_FRAMES,i)
        cache[i]=cap.read()[1]
        for k in[k for k in cache if k<i-3]:del cache[k]
    return cache[i]
def tween(a,b,f):
    A,B=raw(a),raw(b)
    if f<.05:return A
    ga,gb=[cv2.cvtColor(cv2.resize(x,(405,720),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for x in(A,B)]
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);h,w=A.shape[:2];Y,X=np.mgrid[0:h,0:w].astype(np.float32)
    u=cv2.resize(d.calc(ga,gb,None),(w,h))*4;v=cv2.resize(d.calc(gb,ga,None),(w,h))*4
    p=cv2.remap(A,X-f*u[...,0],Y-f*u[...,1],1,borderMode=1);q=cv2.remap(B,X-(1-f)*v[...,0],Y-(1-f)*v[...,1],1,borderMode=1)
    return cv2.addWeighted(p,1-f,q,f,0)
def lay(A,a,f,M):
    m=A[a].astype(np.float32)*(1-f)+A[min(287,a+1)].astype(np.float32)*f
    return cv2.warpAffine(m/255,M@np.array([[1.5,0,0],[0,1.5,0],[0,0,1]]).astype(np.float64),(W,H),flags=1,borderMode=1)
R=lambda s:np.random.default_rng(s)
YY,XX=np.mgrid[0:H,0:W].astype(np.float32)
GOLD=(70,190,255);COL=[(80,200,255),(90,90,255),(255,235,215),(120,230,110),(60,170,255),(255,150,90)]
def ln(b,x0,y0,x1,y1,c,w):
    if -200<x1<W+200 and -200<y1<H+200:cv2.line(b,(int(x0*8),int(y0*8)),(int(x1*8),int(y1*8)),c,w,cv2.LINE_AA,3)
def star(b,x,y,r,c,a):
    c=[v*a for v in c];w=1 if r<14 else 2
    ln(b,x-r,y,x+r,y,c,w);ln(b,x,y-r,x,y+r,c,w);cv2.circle(b,(int(x*8),int(y*8)),int(r*8*.22),[min(255,v*1.3) for v in c],-1,cv2.LINE_AA,3)
CF=[(2.98,110,1),(5.65,260,2),(7.45,200,4)]
FW=[(5.68,800,430,0,1.25),(5.85,190,560,1,1.0),(6.35,560,200,2,1.05),(6.8,930,700,4,1.0),(7.05,130,300,3,1.0),(7.45,760,220,0,1.3),(7.85,250,620,5,1.05),(8.2,960,430,1,1.1),(8.5,480,240,0,1.35),(8.95,110,430,2,1.05),(9.2,830,600,3,1.0),(9.45,420,330,4,1.3)]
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
    for sx,d in((-20,1),(W+20,-1)):
        for i in range(330):
            g=(i*.6180339)%1;h=(i*.7548776)%1;q=(i*.5698402)%1
            life=.95+.5*h;st=5.62+g*life;u0=t-st
            if u0<0:continue
            cyc=int(u0//life);u=u0%life
            if st+cyc*life>9.1:continue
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
def ribbon(bk,fr,t,M):
    # gold comet orbiting the presenter: z<0 goes behind her
    if not 1.0<t<3.5:return
    def pos(q):
        k=(q-1.0)/2.0;i=min(287,int(srct(q)*30));a=-2.2+k*2*np.pi*2.35;R0=.31-.05*k;return CX[i]+R0*math.cos(a),.93-.62*k-.012*math.sin(a),math.sin(a)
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
def bloom(b,g=1.):
    s=cv2.resize(b,(W//4,H//4),interpolation=cv2.INTER_AREA);return b+g*cv2.resize(cv2.GaussianBlur(s,(0,0),5)*1.0+cv2.GaussianBlur(s,(0,0),18)*1.1,(W,H))
SKY=np.dstack([62-34*YY/H,24-10*YY/H,9-2*YY/H]);STARS=[(R(9).uniform(0,1,(90,3)))][0]
def frame(n):
    t=n/30;s=srct(t)*30;a=int(s+1e-6);f=s-a;M=mat(t);B=np.zeros((H,W,3),np.float32);F=B.copy()
    im=tween(a,a+1,f);A2=np.float64([[M[0,0]/1.5,0,M[0,2]],[0,M[1,1]/1.5,M[1,2]]]);im=cv2.warpAffine(im,A2,(W,H),flags=cv2.INTER_AREA if M[0,0]<1.5 else 1,borderMode=1).astype(np.float32)
    p=lay(P,a,f,M)[...,None];tr=lay(TR,a,f,M)[...,None]*(1-p)
    x=im/255;x=np.clip(x*1.04,0,1);x=x+.13*(x-x*x)*(2*x-1)*2;lu=x.mean(2,keepdims=True);im=np.clip(lu+(x-lu)*1.1,0,1)*255*np.float32([.97,1,1.025])
    nt=ss(5.25,5.65,t);fl,fc=fireworks(B,t)
    hx,hy=pt(M,CX[a],.45)
    # background: dim a little under the captions, then real night on the drop
    top=1-.42*np.clip(1-(YY-300)/650,0,1)[...,None]*(1-nt)*ss(.25,.6,t)
    bgk=im*top
    if nt>0:
        so=cv2.resize(cv2.GaussianBlur(cv2.resize(im,(W//4,H//4)),(0,0),2.5),(W,H))
        night=so*np.float32([.17,.115,.085])+SKY*np.clip(1.15-YY/1500,.25,1)[...,None]
        night+=(fc*.13)[None,None]
        an=np.arctan2(YY-hy,XX-hx);rd=np.hypot(YY-hy,XX-hx);ray=(np.clip(np.sin(an*11+t*.75),0,1)**2*.6+np.clip(np.sin(an*7-t*.5),0,1)**3*.5)*np.exp(-rd/900)*ss(5.6,5.9,t)
        night+=ray[...,None]*np.float32([22,85,140])*(1+1.2*math.exp(-max(0,t-5.65)*3))
        bgk=bgk*(1-nt)+night*nt
        tk=im*(1-nt)+(im*np.float32([.66,.66,.72])+fc*.10*im/255)*nt
        for q in STARS:cv2.circle(B,(int(q[0]*W),int(q[1]*900)),1 if q[2]<.8 else 2,[nt*170*(.6+.4*math.sin(t*5+q[0]*50))]*3,-1,cv2.LINE_AA)
    else:tk=im*(1-(1-top)*.45)
    ribbon(B,F,t,M)
    if 0<=t-5.65<.7:
        u=(t-5.65)/.7;cv2.circle(B,(int(hx),int(hy)),int(1500*(1-(1-u)**2.5))+5,[c*(1-u)*1.2 for c in(120,210,255)],int(60*(1-u))+2,cv2.LINE_AA)
    if 0<=t-2.98<.6:
        u=(t-2.98)/.6;cv2.circle(B,(int(hx),int(hy)),int(1100*(1-(1-u)**2.5))+5,[c*(1-u)*.8 for c in(90,195,255)],int(40*(1-u))+2,cv2.LINE_AA)
    if t>5.62:fountains(F,t)
    BB=bloom(B);out=np.minimum(255,bgk+BB)*(1-tr)+(tk+BB*.12)*tr
    # tree lights
    TL=np.zeros_like(B);l=L[a]*(1-f)+L[min(287,a+1)]*f;ti=lay(TR,a,f,M)
    for i,(u,v) in enumerate(l):
        X,Y=pt(M,u,v)
        if 0<X<W and 0<Y<H and ti[int(Y),int(X)]>.5:
            k=(.5+.5*math.sin(t*(4+i%4)+i*1.7))**2*(.45+.55*nt);c=[(90,190,255),(80,80,255),(150,255,120),(255,220,190)][i%4]
            star(TL,X,Y,10+16*k,c,k);cv2.circle(TL,(int(X),int(Y)),5,[v*k*1.2 for v in c],-1,cv2.LINE_AA)
    out+=bloom(TL,1.4)*(1-p)
    def over(q,y0,sc=1):
        nonlocal out
        h=q.shape[0];al=q[...,3:].astype(np.float32)/255;sh=cv2.GaussianBlur(al,(0,0),12)[...,None]*.45;r=out[y0:y0+h];r=r*(1-sh*(1-al));out[y0:y0+h]=r*(1-al)+q[...,:3].astype(np.float32)*al
    if n>=192:
        q=cv2.imread(f'n27/{n:04d}.png',-1);over(q,262)
        gl=np.zeros((H,W,3),np.float32);gl[262:902]=np.clip(q[...,:3].astype(np.float32)-185,0,255)*(q[...,3:]/255.);out+=(bloom(gl)-gl)*.55
        G=R(3)
        for i in range(9):
            sx,sy,ph=G.uniform(90,990),G.uniform(420,760),G.uniform(0,6);k=max(0,math.sin(t*3.2+ph))**6*ss(6.7,7,t);star(F,sx,sy,55*k,(200,240,255),k) if k>.05 and p[int(sy),int(sx),0]<.3 else 0
    q=cv2.imread(f'tx/{n:04d}.png',-1);over(q,0)
    for z in CF:confetti(out,t,*z)
    # presenter, with a gold/firework rim at night
    per=im.copy()
    if nt>0:
        bl=cv2.resize(cv2.GaussianBlur(cv2.resize(p[...,0],(W//2,H//2)),(0,0),9),(W,H))[...,None]
        rim=np.clip(1-bl,0,1)**1.3*p*nt;per=per*(1-.07*nt)+rim*(np.float32([60,150,235])*.8+fc*.5)
    out=out*(1-p)+per*p
    out+=bloom(F)
    # front confetti never crosses her face
    ff=out.copy()
    for z in CF:confetti(ff,t,*z,1)
    fx,fy=pt(M,CX[a],.415);k=np.clip((np.hypot((XX-fx)/(190*M[0,0]),(YY-fy)/(210*M[0,0]))-.85)/.3,0,1)[...,None];out=out*(1-k)+ff*k
    # drifting glitter
    g=R(11);G2=np.zeros((H//2,W//2,3),np.float32)
    for i in range(70):
        x0,y0,v,z,ph=g.uniform(0,1),g.uniform(0,1),g.uniform(60,190),g.uniform(.3,1),g.uniform(0,6);x=(x0*W+40*math.sin(t*1.3+ph))/2;y=((y0*H+v*t)%H)/2
        cv2.circle(G2,(int(x*8),int(y*8)),int(8*(1+4*z*(i%6==0)+1.2*z)),[c*z*(.35 if i%6==0 else .75)*(.55+.45*math.sin(t*5+ph)) for c in(150,215,255)],-1,cv2.LINE_AA,3)
    out+=cv2.resize(cv2.GaussianBlur(G2,(0,0),1.1),(W,H))
    if t>=5.65:out+=(255-np.minimum(out,255))*.8*math.exp(-(t-5.65)*19)
    if t<.5: # whip blur off the ornament
        d=int(abs(cam(t+1/30)[0]-cam(t)[0])*330)|1
        if d>3:out=cv2.blur(out,(d,max(1,d//4)))
    out*=(1-.22*np.clip(np.hypot((XX-540)/900,(YY-900)/1400)-.55,0,1))[...,None]
    return np.clip(out,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='s':
        fr=[int(float(t)*30) for t in sys.argv[2:]];r=[cv2.resize(frame(i),(405,720),interpolation=cv2.INTER_AREA) for i in fr];c=6;cv2.imwrite('st.jpg',np.vstack([np.hstack(r[i:i+c]+[np.zeros_like(r[0])]*(c-len(r[i:i+c]))) for i in range(0,len(r),c)]));sys.exit()
    k=int(sys.argv[1]);a,b=k*N//4,(k+1)*N//4
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -c:v libx264 -qp 8 -preset ultrafast -pix_fmt yuv420p seg{k}.mkv'.split(),stdin=subprocess.PIPE)
    for i in range(a,b):p.stdin.write(frame(i).tobytes())
    p.stdin.close();p.wait()
