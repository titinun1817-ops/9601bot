"""voice + synthesised ukulele 'Auld Lang Syne' (public domain) + soft whoosh/pop + faint room laughter"""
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
b=DUR/BEATS;C_,D_,E_,G_,A_,H_=72,74,76,79,81,84
mel=[(G_,1.5),(E_,.5),(E_,1),(C_,1),(D_,1.5),(C_,.5),(D_,1),(A_,1),(G_,1.5),(E_,.5),(E_,1),(G_,1),(A_,3),(H_,1),(G_,1.5),(E_,.5),(E_,1),(C_,1),(D_,1.5),(C_,.5),(D_,1),(E_,1),(C_,1.5),(69,.5),(69,1),(67,1),(C_,3),(E_,1)]
mel=mel+mel
q=0
for m,d in mel:
    if q<BEATS-5:add(mus,q*b,uke(m),.5);add(mus,q*b,bell(m+12),.10)
    q+=d
CH=dict(C=[60,64,67,72],G=[55,62,67,71],F=[53,60,65,69])
for i,c in enumerate('CGCFCGFCCGCFCGFCC'):
    for u in(0,1,1.5,2.5,3,3.5):
        for k,n in enumerate(CH[c]):add(mus,(i*4+u)*b+k*.011,uke(n,.45),.2)
    add(mus,i*4*b,uke(CH[c][0]-12,1),.5)
    for u in(1,3):add(mus,(i*4+u)*b,nz(.15,900,4500)*np.exp(-T(.15)*30),.10)
for k,n in enumerate([48,60,64,67,72,76,84]):add(mus,(BEATS-4)*b+k*.03,uke(n,2),.5)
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
r=vo[vo!=0].std();m=(vo+mus/mus.std()*r*.32*duck+amb*r*.10+fx*.30)[:N]*fade
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','1','-i','-','-af','loudnorm=I=-15:TP=-1.5:LRA=9','-ar','48000','-ac','2',W+'/mix3.wav'],input=(m*.7).astype(np.float32).tobytes(),check=True)
