import numpy as np,scipy.io.wavfile as w,scipy.signal as sg,subprocess
S=48000;D=9.5;N=int(S*D);rng=np.random.default_rng(1);dry=np.zeros(N);wet=np.zeros(N);sfx=np.zeros(N)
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
b=.5;d0=4.6
# cold open on a chord, then groove; bars start at .6 and 2.6
for n in(36,48,60,64,67):add(wet,.1,saws(n,.5,.01,.2,2600),.12)
add(wet,.1,crash(),.2);add(dry,.1,kick(),.8)
for t0,ns in((.6,(48,60,64,67)),(2.6,(41,57,60,65)),(3.6,(43,59,62,67))):
    L=2 if t0<2 else 1
    for n in ns[1:]:add(wet,t0,saws(n,L+.05,.03,.12,1700),.08)
    for k in range(L*4):
        t=t0+k*.25
        for n in ns[1:]:add(wet,t,bell(n+12,.35),.04)
        add(dry,t,nz(.05,7000,14000)*np.exp(-T(.05)*80),.04)
        if k%2==0:add(dry,t,saws(ns[0]-12,.4,.01,.1,480),.32);add(dry,t,kick(),.45)
        if k%4==2:add(wet,t,clap(),.16)
for p,n in((0,79),(.75,76),(1.5,72),(2,74),(3,76),(4,77),(4.75,76),(5.5,72),(6,74),(7,79)):add(wet,.6+p*b,bell(n+12),.10)
for k in range(8):add(wet,3.6+k*.125,tom(43+k//2),.05+.03*k)
# drop: Auld Lang Syne (public domain), closing phrase
mel=[(67,-1,.8),(72,0,1.4),(72,1.5,.45),(72,2,.95),(76,3,.95),(74,4,1.4),(72,5.5,.45),(74,6,.95),(76,7,.95),(72,8,1.75)]
for m,p,L in mel:
    for o,g in((0,.26),(12,.13),(-12,.12)):add(wet,d0+p*b,saws(m+o,L*b,.015,.08 if p<8 else .6,5200),g)
    if p>=0:add(wet,d0+p*b,bell(m+12),.12)
for p,L,ns in((0,4,(48,60,64,67)),(4,4,(43,59,62,67)),(8,1.75,(48,60,64,67))):
    for n in ns[1:]:
        add(wet,d0+p*b,saws(n,L*b,.03,.15,3000),.10)
        if p<8:
            for q in range(L*2):add(dry,d0+(p+q/2)*b,saws(n+12,.13,.005,.06,4000),.035)
    for q in range(max(1,int(L))):add(dry,d0+(p+q)*b,saws(ns[0]-12,.42,.01,.08,420),.42)
for q in range(8):
    add(dry,d0+q*b,kick(),.75);add(dry,d0+(q+.5)*b,nz(.06,7000,14000)*np.exp(-T(.06)*60),.14)
    if q%2:add(wet,d0+q*b,clap(),.28)
add(dry,d0+4,kick(),.9);add(wet,d0,crash(),.25);add(wet,d0+4,crash(1),.22)
r=T(1.1);add(sfx,3.42,flt(rng.standard_normal(len(r)),1500,'high')*(r/1.1)**3,.2)
add(sfx,1.13,boom(),.6);add(sfx,1.13,spark(),.35);add(sfx,1.98,whoosh(.35),.5)
add(sfx,2.2,spark(.4,8),.3);add(sfx,2.3,whoosh(.3),.4);add(sfx,2.6,boom(),.35)
add(sfx,3.3,tom(45),.4);add(sfx,3.86,tom(48),.45)
for i in range(70):add(sfx,3.35+i*.034+rng.uniform(0,.02),bell(93+int(rng.integers(0,12)),.2),.10)
add(sfx,4.6,boom(),1.);add(sfx,4.6,spark(),.4);add(sfx,5.05,boom(),.5);add(sfx,5.42,tom(40),.5);add(sfx,6.3,whoosh(.4),.4)
for i in range(4):add(sfx,6.55+i*.09,bell(84+i*3,.6),.3)
for i,t in enumerate((5.68,5.85,6.35,6.8,7.05,7.45,7.85,8.2,8.5,8.8,9.0)):
    t-=1.05;add(sfx,t,fw(),.28 if t<6.3 else .42)
    if i>4:add(sfx,t-.4,whistle(),.07)
ir=rng.standard_normal((int(2.2*S),2))*np.exp(-np.arange(int(2.2*S))/S*3)[:,None];ir=flt(ir.T,6000).T;ir/=np.sqrt((ir**2).sum(0))
st=lambda x,m:np.c_[x,x]+m*np.stack([sg.fftconvolve(x,ir[:,k])[:N] for k in(0,1)],1)
mus=np.c_[dry,dry]+st(wet,.55);sf=st(sfx,.25)
v=np.zeros(N)
for k,(a,z,o) in enumerate(((1.6,3.8,0),(4.1,5.75,2.9),(6.0,7.75,4.55))):
    subprocess.run(f'ffmpeg -v error -y -i ../src3/clip.bin -map 0:a:0 -af highpass=f=120,afftdn=nr=10:nf=-50,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3:attack=6:release=120:makeup=2,atrim={a}:{z},asetpts=PTS-STARTPTS -ac 1 -ar 48000 v{k}.wav',shell=True,check=True)
    x=w.read(f'v{k}.wav')[1]/32768.;m=int(.025*S);x[:m]*=np.linspace(0,1,m);x[-m:]*=np.linspace(1,0,m);add(v,o,x)
v*=.15/np.sqrt(np.mean(v[abs(v)>.02]**2))
env=np.clip(sg.sosfiltfilt(sg.butter(1,5,fs=S,output='sos'),abs(v))/.08,0,1)
ms=.05/np.sqrt(np.mean(mus[:int(4.5*S)]**2));g=np.ones(N);i0=int(4.55*S);g[i0:]=.6;i1=int(6.3*S);kk=int(.35*S);g[i1:i1+kk]=np.linspace(.6,.9,kk);g[i1+kk:]=.9;g[int(4.44*S):int(4.56*S)]=.25
duck=(1-.6*env)*g;fo=np.minimum(1,np.arange(N)[::-1]/S/.35)
M=mus*ms*duck[:,None];X=sf*.11*(1-.6*env)[:,None]
for a,b_ in((0,2.15),(2.95,4.5),(4.6,6.2)):
    s=slice(int(a*S),int(b_*S));q=abs(v[s])>.03;print(a,'voice over bed dB',round(20*np.log10(np.sqrt(np.mean(v[s][q]**2))/np.sqrt(np.mean((M+X)[s][q]**2))),1))
o=np.tanh((v[:,None]+(M+X)*fo[:,None])*1.15);w.write('mix.wav',S,(o/max(1,abs(o).max())*.95*32767).astype(np.int16))
