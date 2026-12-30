"""voice + synthesised original cute tune (ukulele, xylophone, whistle, claps) + soft whoosh/pop + faint room laughter"""
import numpy as np,subprocess as sp,scipy.signal as sg
from edl import *
S=48000;N=int(DUR*S);rng=np.random.default_rng(3);mus=np.zeros(N+S*4);fx=np.zeros(N+S*4)
def rd(p,ss=0,t=60):return np.frombuffer(sp.run(['ffmpeg','-v','error','-ss',str(ss),'-t',str(t),'-i',p,'-vn','-ac','1','-ar','48000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
def add(b,t,x,g):i=max(0,int(t*S));x=x[:max(0,len(b)-i)];b[i:i+len(x)]+=x*g
def uke(m,d=.8):
    p=int(S/(440*2**((m-69)/12)));x=sg.lfilter([.5,.5],1,rng.uniform(-1,1,p));n=int(d*S);y=np.zeros(n);y[:p]=x;a=np.zeros(p+2);a[0]=1;a[p]=a[p+1]=-.4975
    return sg.lfilter([1],a,y)*np.minimum(1,np.arange(n)[::-1]/(.05*S))
def T(d):return np.arange(int(d*S))/S
def bell(m):t=T(.9);h=440*2**((m-69)/12);return sum(a*np.sin(2*np.pi*h*r*t)*np.exp(-t*k) for r,a,k in[(1,1,5),(2,.35,7),(3.98,.2,14)])
def nz(d,lo,hi):return sg.sosfilt(sg.butter(2,[lo,hi],'band',fs=S,output='sos'),rng.standard_normal(int(d*S)))
b=DUR/BEATS                            # 80 beats = 20 bars, ~121 bpm, original happy tune
def xyl(m,d=.5):t=T(d);h=440*2**((m-69)/12);return (np.sin(2*np.pi*h*t)*np.exp(-t*9)+.45*np.sin(2*np.pi*h*3.93*t)*np.exp(-t*26)+.12*np.sin(2*np.pi*h*9.2*t)*np.exp(-t*60))
def whi(m,d):
    t=T(d);h=440*2**((m-69)/12);ph=2*np.pi*np.cumsum(h*(1-.05*np.exp(-t*30)+.006*np.sin(2*np.pi*5.6*t)*np.clip(t*4,0,1)))/S
    return (np.sin(ph)+.08*np.sin(2*ph)+.05*nz(d,1800,5000))*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.07)
def pz(m):t=T(.35);h=440*2**((m-69)/12);return sum(np.sin(2*np.pi*h*k*t)/k**1.3*np.exp(-t*(9+4*k)) for k in range(1,6))
def clap():y=nz(.16,900,5200)*np.exp(-T(.16)*32);y[int(.011*S):]+=.7*y[:-int(.011*S)];return y
kick=np.sin(2*np.pi*(52*T(.22)+3*(1-np.exp(-T(.22)*32))))*np.exp(-T(.22)*16)
CH=dict(C=[60,64,67,72],G=[59,62,67,71],a=[60,64,69,72],F=[60,65,69,72])
A='CGaFCGFC';PR=A+'FGCaFGCG'+'CGFC'
sw=lambda u:u+(.1 if u%1==.5 else 0)     # light swing on the off-beats
R=None
TA=[[79,R,76,79,84,R,79,R],[83,R,79,74,79,R,R,R],[81,R,76,81,84,R,83,81],[81,79,77,R,81,R,R,R],[79,R,76,79,84,R,88,R],[86,R,83,79,83,R,R,R],[84,81,77,81,84,R,83,R],[84,R,R,79,84,R,R,R]]
TB=[[(81,1),(84,1),(81,.5),(79,.5),(77,1)],[(79,1),(83,1),(79,2)],[(79,1),(76,1),(79,.5),(81,.5),(79,1)],[(76,1.5),(72,.5),(76,2)],[(81,1),(84,1),(86,.5),(84,.5),(81,1)],[(83,1),(79,1),(86,2)],[(84,1),(79,1),(76,1),(79,1)],[(74,1),(79,1),(83,2)]]
for i,c in enumerate(PR):
    ch=CH[c];last=i==len(PR)-1
    if last:break
    for u,n in((0,ch[0]-12),(2,ch[0]-12+(7 if c in'Ca' and c=='C' else 0))):add(mus,(i*4+u)*b,pz(n),.55)
    for u in(1,1.5,2.5,3,3.5):
        for k,n in enumerate(ch if u%1==0 else ch[::-1]):add(mus,(i*4+sw(u))*b+k*.009,uke(n+(0),.32),.20 if u%1==0 else .13)
    for u in(0,2):add(mus,(i*4+u)*b,kick,.42)
    if i>=2:
        for u in(1,3):add(mus,(i*4+u)*b,clap(),.17)
    for u in np.arange(0,4,.5):add(mus,(i*4+sw(u))*b,nz(.05,6000,14000)*np.exp(-T(.05)*70),.05 if u%1 else .03)
    if i<8 or i>=16:
        for k,n in enumerate(TA[i%8 if i<8 else (i-16)+4]):
            if n:add(mus,(i*4+sw(k/2))*b,xyl(n),.34);add(mus,(i*4+sw(k/2))*b,xyl(n+12),.08)
    else:
        q=0
        for n,d in TB[i-8]:add(mus,(i*4+q)*b,whi(n,d*b*.92),.17);q+=d
        for k in(1,3):add(mus,(i*4+k)*b+.25*b,xyl(ch[k]+12),.13)
e=(len(PR)-1)*4*b
for k,n in enumerate([48,60,64,67,72,76,84]):add(mus,e+k*.03,uke(n,1.8),.45)
for k,n in enumerate([72,76,79,84,88,91,96]):add(mus,e+.05+k*.07,xyl(n,.8),.26)
add(mus,e,kick,.5)
amb=np.zeros(N+S*4)
for i,(a,s,*_) in enumerate(SH):
    if i:t=T(.3);add(fx,a-.15,nz(.3,500,4200)*np.sin(np.pi*t/.3)**2,.25)
    if s[0]=='v':
        d=(SH[i+1][0] if i+1<len(SH) else GRID)-a;x=rd(f'{W}/raw/{s[1]}.mov',s[2],d);k=int(.08*S);x[:k]*=np.linspace(0,1,k);x[-k:]*=np.linspace(1,0,k);add(amb,a,x/(x.std()+1e-6),1)
def popper():
    y=nz(.5,300,6000)*np.exp(-T(.5)*26)
    for i in range(16):k=int((.05+rng.random()*.4)*S);z=nz(.02,3000,12000)[:len(y)-k];y[k:k+len(z)]+=z*.3
    return y
def boom():t=T(1.1);return np.sin(2*np.pi*(46*t+2.5*(1-np.exp(-t*25))))*np.exp(-t*6)*.9+nz(1.1,200,2500)*np.exp(-t*9)*.5+nz(1.1,4000,12000)*np.exp(-t*4)*(rng.random(len(t))>.985)*2
def fwk(a,g):
    for q in(0,.22,.5,.8,1.0,1.45,1.7):add(fx,a+q,boom(),g*(1 if q in(0,.5) else .6))
for s in SH:
    for _,l in s[3]:
        for k,ws in l:
            for _,u in ws:t=T(.1);add(fx,u-.06,np.sin(2*np.pi*(420*t+1680*t*t))*np.exp(-t*32),.45 if k in('big','num','st1','st2') else .18)
    for k,a in s[2]:
        if k=='confetti':add(fx,a,popper(),.8)
        if k in('hearts','stars'):
            for q in range(4):add(fx,a+q*.09,bell(88+[0,4,7,12][q]),.10)
        if k=='coins':
            for q in range(6):add(fx,a+.1+q*.2,np.r_[bell(95+q%3*2)[:int(.07*S)],bell(100+q%3*2)],.09)
        if k=='fw':fwk(a,.7)
add(fx,GRID+.35,popper(),.9);fwk(GRID+.2,.55)
vo=np.zeros(N+S*4);v=rd(W+'/vo.wav');add(vo,OFF,v/np.abs(v).max(),.8)
env=sg.sosfiltfilt(sg.butter(1,4,fs=S,output='sos'),np.abs(vo));duck=1-.5*np.clip(env/.06,0,1)
fade=np.ones(N);k=int(.5*S);fade[-k:]=np.linspace(1,0,k)
r=vo[vo!=0].std();m=(vo+mus/mus.std()*r*.40*duck+amb*r*.10+fx*.30)[:N]*fade
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','1','-i','-','-af','loudnorm=I=-15:TP=-1.5:LRA=9','-ar','48000','-ac','2',W+'/mix3.wav'],input=(m*.7).astype(np.float32).tobytes(),check=True)
