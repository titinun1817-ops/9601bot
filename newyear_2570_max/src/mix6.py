import sys,math
from ver import V
import numpy as np,scipy.io.wavfile as w,scipy.signal as sg,subprocess
S=48000;VN=sys.argv[1];v_=V[VN];D=v_['D'];N=int(S*D);rng=np.random.default_rng(1);dry=np.zeros(N);wet=np.zeros(N);sfx=np.zeros(N)
T=lambda d:np.arange(int(d*S))/S
f=lambda m:440*2**((m-69)/12)
def add(b,t,x,g=1.):
    i=int(t*S)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];b[i:i+len(x)]+=x*g
flt=lambda x,c,k='low',o=2:sg.sosfilt(sg.butter(o,c,k,fs=S,output='sos'),x)
nz=lambda d,lo,hi:flt(rng.standard_normal(int(d*S)),[lo,hi],'band')
def adsr(d,a,r):t=T(d);return np.minimum(1,t/a)*np.minimum(1,np.maximum(0,(d-t)/r))
def saws(m,d,a=.02,r=.12,c=3500):t=T(d);return flt(sum(sg.sawtooth(2*np.pi*f(m)*(1+q)*t+p) for q,p in((-.005,0),(0,1),(.0045,2),(.009,4)))/4,c)*adsr(d,a,r)
def bell(m,d=1.3):t=T(d);return sum(a*np.sin(2*np.pi*f(m)*r*t)*np.exp(-t*k) for r,a,k in[(1,1,3.5),(2,.5,6),(3.01,.28,9),(5.4,.12,16)])
def kick():t=T(.4);return np.sin(2*np.pi*(48*t+5*(1-np.exp(-t*32))))*np.exp(-t*8)
def tom(m=43):t=T(.5);return np.sin(2*np.pi*(f(m)*t+1.5*(1-np.exp(-t*25))))*np.exp(-t*8)+.3*nz(.5,200,2500)*np.exp(-t*30)
def clap():return nz(.25,900,6000)*np.exp(-T(.25)*18)
def crash(d=2.6):return nz(d,3500,15000)*np.exp(-T(d)*2)
def boom():t=T(1.6);return np.sin(2*np.pi*(38*t+3*(1-np.exp(-t*12))))*np.exp(-t*2.6)+.35*nz(1.6,120,3000)*np.exp(-t*9)
def whoosh(d=.45):t=T(d);return nz(d,500,4000)*np.sin(np.pi*t/d)**2
def spark(d=1.,n=14):
    y=np.zeros(int((d+.5)*S))
    for i in range(n):z=bell(86+int(rng.choice([0,2,4,7,9,12,14])),.45);k=int(i*d/n*S);y[k:k+len(z)]+=z*.25
    return y
def fw():
    y=np.zeros(int(1.6*S));b=nz(.5,60,900)*np.exp(-T(.5)*12)*2;y[:len(b)]+=b
    for i in range(45):k=int((.12+rng.uniform(0,1.1))*S);c=nz(.02,2500,9000)*np.exp(-T(.02)*200)*rng.uniform(.2,.6);y[k:k+len(c)]+=c
    return y
def whistle(d=.4):t=T(d);return np.sin(2*np.pi*(1300*t+1900*t*t))*np.sin(np.pi*t/d)*.4
b=.5;d0=v_['drop']
def ks(m,d=.9,br=.5): # plucked nylon string
    P=S/f(m);n=int(d*S);x=np.zeros(n);k=int(P);x[:k]=flt(rng.uniform(-1,1,k),5200);y=sg.lfilter([1],np.r_[1,np.zeros(k-1),-.994*(1-br),-.994*br],x);return y/max(1e-6,abs(y).max())*np.exp(-T(d)[:n]*2.2)
def whis(m,d): # whistled note: near-sine, small scoop and vibrato, a little breath
    t=T(d);fr=f(m)*(1-.035*np.exp(-t*28))*(1+.007*np.sin(2*np.pi*5.6*t)*np.minimum(1,t/.25));return (np.sin(2*np.pi*np.cumsum(fr)/S)+.05*flt(rng.standard_normal(len(t)),[f(m)*.9,f(m)*1.1],'band'))*adsr(d,.035,.07)
def snap():return nz(.12,1500,5500)*np.exp(-T(.12)*45)+.6*nz(.12,2300,2700)*np.exp(-T(.12)*30)
def pop(m=74):t=T(.12);return np.sin(2*np.pi*np.cumsum(f(m)*(1+1.4*t/.12))/S)*np.exp(-t*26)*np.minimum(1,t/.003)
def boing():t=T(.5);return np.sin(2*np.pi*np.cumsum(190+150*np.sin(2*np.pi*11*t)*np.exp(-t*5)+240*t)/S)*np.exp(-t*6)
def beep():return sum(np.sign(np.sin(2*np.pi*q*T(.11))) for q in(415,523))*adsr(.11,.005,.02)*.3
def slide(d=.5):t=T(d);return np.sin(2*np.pi*np.cumsum(500+1300*(t/d)**1.5)/S)*adsr(d,.03,.1)
UK={'C':(67,60,64,72),'G':(67,62,67,71),'F':(69,60,65,69),'Am':(69,60,64,69)};BS={'C':(36,43),'G':(43,38),'F':(41,36),'Am':(45,40)}
def strum(t,c,g,up=0):
    for k,n in enumerate(UK[c][::-1] if up else UK[c]):add(wet,t+k*.011,ks(n,.75),g*(.75 if up else 1))
def bar(t0,c,g=1.):
    for p,u in((0,0),(1,0),(1.56,1),(2.56,1),(3,0),(3.56,1)):
        if t0+p*b>=0:strum(t0+p*b,c,.11*g,u) # swung island strum
    for p,k in((0,0),(1.56,0),(2,1),(3,0)):
        if t0+p*b>=0:add(dry,t0+p*b,ks(BS[c][k],.45,.5),.5*g)
    for p in range(8):
        if t0+p*b/2>=0:add(dry,t0+(p//2+(.56 if p%2 else 0))*b,nz(.05,6000,13000)*np.exp(-T(.05)*70),.03+.02*(p%2))
    for p in(1,3):
        if t0+p*b>=0:add(wet,t0+p*b,snap(),.17*g)
    for p in(0,2):
        if t0+p*b>=0:add(dry,t0+p*b,kick(),.3*g)
v0=d0-16 # one full Auld Lang Syne verse (public domain) lands exactly on the finale
for t0,c in((v0-4,'F'),(v0-2,'G')):bar(t0,c)
add(wet,.05,crash(1.2),.05)
for k,c in enumerate(('C','G','C','F','C','G','F','C')):bar(v0+2*k,c)
VS=[(67,-1,.9),(72,0,1.5),(72,1.5,.45),(72,2,.95),(76,3,.95),(74,4,1.5),(72,5.5,.45),(74,6,.95),(76,7,.95),(72,8,1.95),(76,10,.95),(79,11,.95),(81,12,2.7),(81,15,.95),(79,16,1.5),(76,17.5,.45),(76,18,.95),(72,19,.95),(74,20,1.5),(72,21.5,.45),(74,22,.95),(76,23,.95),(72,24,1.5),(69,25.5,.45),(69,26,.95),(67,27,.95),(72,28,2.6)]
for m,p,L in VS:add(wet,v0+p*b,whis(m+12,L*b),.10);add(wet,v0+p*b,bell(m+12,.5),.02)
for k in range(8):add(wet,d0-1+k*.125,clap(),.05+.02*k)
for m,p,L in((81,-1,.9),(79,0,1.5),(76,1.5,.45),(76,2,.95),(72,3,.95),(74,4,.95),(76,5,.45),(74,5.5,.45),(72,6,2.)):
    if p>=0:add(wet,d0+p*b,whis(m+12,L*b),.17);add(wet,d0+p*b,bell(m+12),.10);add(wet,d0+p*b,saws(m,L*b,.02,.1,3000),.10)
bar(d0,'C',1.35)
for p,c in((4,'G'),(5,'G'),(5.5,'G'),(6,'C')):strum(d0+p*b,c,.17);add(dry,d0+p*b,ks(BS[c][0],.6),.6);add(wet,d0+p*b,clap(),.2)
add(wet,d0,crash(),.14);add(wet,d0+6*b,crash(1.4),.14);add(dry,d0+6*b,kick(),.6)
for n in(60,64,67,72):add(wet,d0+6*b,ks(n,1.6),.15)
add(sfx,d0,boom(),.6);add(sfx,d0,spark(),.35)
for k,(q,x,y,z,a_,b_) in enumerate(v_['dood']):
    if q=='truck':add(sfx,a_+.35,beep(),.4);add(sfx,a_+.52,beep(),.4)
    elif q=='rocket':add(sfx,a_,pop(70),.4);add(sfx,a_+1.15,slide(.55),.22)
    elif q.startswith('burst'):add(sfx,a_,pop(79),.4)
    else:add(sfx,a_,pop((72,76,79,74)[k%4]),.45)
for t in(8.75,12.13):add(sfx,t,boing(),.25)
for t,a in []:
    if t!=d0:add(sfx,t,boom() if a>=13 else tom(43),.5 if a>=13 else .3)
for t in v_['rings']:add(sfx,t,spark(),.3)
sg_=v_['segs']
for a_,b_ in zip(sg_,sg_[1:]):
    if a_[1]!=b_[1]:add(sfx,b_[0]-.16,whoosh(.35),.45)
if 'box' in v_:
    for k in range(4):add(sfx,.2+k*.5,nz(.22,1500,7000)*np.sin(np.pi*T(.22)/.22),.16)
    for k in range(12):add(sfx,1.5+k*.1,bell(72+k*2,.3),.04+.012*k)
if 'road' in v_:
    a_,b_=v_['road'];a_=max(a_,.0)
    for k in np.arange(a_+.4,b_-.4,.95):add(sfx,k,whoosh(.8),.28)
for a_,b_ in v_.get('fw',[]):
    t=a_+.03;i=0
    while t<b_:add(sfx,t,fw(),.36);add(sfx,t-.4,whistle(),.05*(i>1));t+=(.17,.5,.42,.3,.4)[i%5];i+=1
ir=rng.standard_normal((int(2.2*S),2))*np.exp(-np.arange(int(2.2*S))/S*3)[:,None];ir=flt(ir.T,6000).T;ir/=np.sqrt((ir**2).sum(0))
st=lambda x,m:np.c_[x,x]+m*np.stack([sg.fftconvolve(x,ir[:,k])[:N] for k in(0,1)],1)
mus=np.c_[dry,dry]+st(wet,.55);sf=st(sfx,.25)
v=np.zeros(N)
VO=[(q[1],q[2],(sg_[i+1][0] if i+1<len(sg_) else D)-q[0],q[0]) for i,q in enumerate(sg_) if q[3]==1 and q[1]!='9409']
spk=[]
for k,(c,a,L,o) in enumerate(VO):
    a0,o0=a,o
    if k and VO[k-1][0]==c:pre=0.
    else:pre=min(.06,o)
    subprocess.run(f'ffmpeg -v error -y -i src/{c}.mov -map 0:a:0 -af highpass=f=100,afftdn=nr=10:nf=-50,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3:attack=6:release=120:makeup=2,atrim={a-pre}:{a+L+.06},asetpts=PTS-STARTPTS -ac 1 -ar 48000 v_{VN}_{k}.wav',shell=True,check=True)
    x=w.read(f'v_{VN}_{k}.wav')[1]/32768.;x=x/np.sqrt(np.mean(x[abs(x)>.02]**2))*.15;m=int(.03*S);x[:m]*=np.linspace(0,1,m);x[-m:]*=np.linspace(1,0,m);add(v,o-pre,x);spk.append((o,o+L))
v*=.15/np.sqrt(np.mean(v[abs(v)>.02]**2))
env=np.clip(sg.sosfiltfilt(sg.butter(1,5,fs=S,output='sos'),abs(v))/.08,0,1)
ms=.028/np.sqrt(np.mean(mus[int(.5*S):int((d0-.1)*S)]**2));g=np.ones(N);i0=int((d0-.05)*S);g[i0:]=.6;i1=int((spk[-1][1])*S);kk=int(.35*S);g[i1:i1+kk]=np.linspace(.6,.9,kk);g[i1+kk:]=.9;g[int((d0-.16)*S):int((d0-.04)*S)]=.25
duck=(1-.6*env)*g;fo=np.minimum(1,np.arange(N)[::-1]/S/.35)
M=mus*ms*duck[:,None];X=sf*.06*(1-.6*env)[:,None]
for a,b_ in spk:
    s=slice(int(a*S),int(b_*S));q=abs(v[s])>.03;print(VN,a,'voice over bed dB',round(20*np.log10(np.sqrt(np.mean(v[s][q]**2))/np.sqrt(np.mean((M+X)[s][q]**2))),1))
o=np.tanh((v[:,None]+(M+X)*fo[:,None])*1.15);w.write(f'mix_{VN}.wav',S,(o/max(1,abs(o).max())*.95*32767).astype(np.int16))
