import numpy as np,scipy.io.wavfile as w,scipy.signal as sg,subprocess
S=48000;D=22.3;N=int(S*D);rng=np.random.default_rng(1);dry=np.zeros(N);wet=np.zeros(N);sfx=np.zeros(N)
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
b=.5;d0=18.5
# groove: C G Am F, 2 s a bar, light band under the voice
CH=[((48,60,64,67),),((43,59,62,67),),((45,57,60,64),),((41,57,60,65),)]
hook=[(0,79),(.75,76),(1.5,72),(2,74),(3,76)],[(0,74),(.75,71),(1.5,67),(2,71),(3,74)],[(0,76),(.75,72),(1.5,69),(2,72),(3,76)],[(0,77),(.75,76),(1.5,72),(2,69),(3,72)]
for bar in range(9):
    t0=.5+bar*2;ns=CH[bar%4][0];L=min(2,18.32-t0)
    if L<=0:break
    for n in ns[1:]:add(wet,t0,saws(n,L+.05,.06,.15,1500),.07)
    for q in range(8):
        t=t0+q*.25
        if t<18.3:
            for n in ns[1:]:add(wet,t,bell(n+12,.35),.030 if q%2 else .045)
            add(dry,t,nz(.05,7000,14000)*np.exp(-T(.05)*80),.05 if q%2 else .03)
    for q in range(4):
        t=t0+q*b
        if t<17.9:
            add(dry,t,saws(ns[0]-12 if q%2==0 else ns[0],.4,.01,.1,480),.32);add(dry,t,kick(),.42)
            if q%2:add(wet,t,clap(),.14)
    for p,m in hook[bar%4]:
        if t0+p*b<18.2:add(wet,t0+p*b,bell(m+12),.10)
add(wet,0,crash(),.12)
for n in(48,55,60,64):add(wet,0,saws(n,.5,.02,.1,1800),.09)
for i in range(14):add(wet,16.5+i*.125,tom(43+i//4),.05+.018*i)
# drop: Auld Lang Syne (public domain), closing phrase
mel=[(67,-1,.8),(72,0,1.4),(72,1.5,.45),(72,2,.95),(76,3,.95),(74,4,.7),(72,4.75,.25),(74,5,.45),(76,5.5,.5),(72,6,1.6)]
for m,p,L in mel:
    for o,g in((0,.26),(12,.13),(-12,.12)):add(wet,d0+p*b,saws(m+o,L*b,.015,.08 if p<6 else .5,5200),g)
    if p>=0:add(wet,d0+p*b,bell(m+12),.12)
for p,L,ns in((0,4,(48,60,64,67)),(4,2,(43,59,62,67)),(6,1.6,(48,60,64,67))):
    for n in ns[1:]:
        add(wet,d0+p*b,saws(n,L*b,.03,.15,3000),.10)
        if p<6:
            for q in range(L*2):add(dry,d0+(p+q/2)*b,saws(n+12,.13,.005,.06,4000),.035)
    for q in range(max(1,int(L))):add(dry,d0+(p+q)*b,saws(ns[0]-12,.42,.01,.08,420),.42)
for q in range(6):
    add(dry,d0+q*b,kick(),.75);add(dry,d0+(q+.5)*b,nz(.06,7000,14000)*np.exp(-T(.06)*60),.14)
    if q%2:add(wet,d0+q*b,clap(),.28)
add(dry,d0+3,kick(),.9);add(wet,d0,crash(),.25);add(wet,d0+3,crash(1),.22)
r=T(1.7);add(sfx,16.75,flt(rng.standard_normal(len(r)),1500,'high')*(r/1.7)**3,.2)
add(sfx,0,whoosh(.4),.4)
for c in(5.1,10.1,14.85):add(sfx,c-.2,whoosh(.42),.6)
for t in(.15,1.07,3.4,4.2,7.2,7.85,11.1,13.6,15.0,17.75):add(sfx,t-.03,tom(48),.28)
for t in(2.25,9.35,10.5,12.5,16.95):add(sfx,t,boom(),.35)
for t in(2.27,10.5,12.5):add(sfx,t,spark(),.28)
for i,t in enumerate((5.73,6.25,6.65)):add(sfx,t,boom(),.38);add(sfx,t,bell(84+4*i,.7),.3)
for i in range(26):add(sfx,6.4+i*.085,bell(95+int(rng.integers(0,9)),.22),.10)
add(sfx,7.4,spark(1.9,22),.15)
add(sfx,18.5,boom(),1.);add(sfx,18.5,spark(),.4);add(sfx,18.85,whoosh(.4),.4)
for i in range(4):add(sfx,19.1+i*.09,bell(84+i*3,.6),.3)
for i,t in enumerate((5.68,5.85,6.35,6.8,7.05,7.45,7.85,8.2,8.5,8.8,9.0)):
    t+=12.85;add(sfx,t,fw(),.3 if t<20 else .42)
    if i>4:add(sfx,t-.4,whistle(),.07)
ir=rng.standard_normal((int(2.2*S),2))*np.exp(-np.arange(int(2.2*S))/S*3)[:,None];ir=flt(ir.T,6000).T;ir/=np.sqrt((ir**2).sum(0))
st=lambda x,m:np.c_[x,x]+m*np.stack([sg.fftconvolve(x,ir[:,k])[:N] for k in(0,1)],1)
mus=np.c_[dry,dry]+st(wet,.55);sf=st(sfx,.25)
v=np.zeros(N)
for k,(a,z,o) in enumerate(((1.55,6.65,0),(6.85,11.85,5.1),(15.5,20.25,10.1),(20.5,25.75,14.85))):
    subprocess.run(f'ffmpeg -v error -y -i ../src2/clip.bin -map 0:a:0 -af highpass=f=120,afftdn=nr=16:nf=-38,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3:attack=6:release=120:makeup=2,atrim={a}:{z},asetpts=PTS-STARTPTS -ac 1 -ar 48000 v{k}.wav',shell=True,check=True)
    x=w.read(f'v{k}.wav')[1]/32768.;m=int(.025*S);x[:m]*=np.linspace(0,1,m);x[-m:]*=np.linspace(1,0,m);add(v,o,x)
v*=.15/np.sqrt(np.mean(v[abs(v)>.02]**2))
env=np.clip(sg.sosfiltfilt(sg.butter(1,5,fs=S,output='sos'),abs(v))/.08,0,1)
ms=.05/np.sqrt(np.mean(mus[:int(16*S)]**2));g=np.ones(N);i0=int(18.45*S);g[i0:]=.6;i1=int(20.1*S);kk=int(.35*S);g[i1:i1+kk]=np.linspace(.6,.9,kk);g[i1+kk:]=.9;g[int(18.33*S):int(18.48*S)]=.25
duck=(1-.6*env)*g;fo=np.minimum(1,np.arange(N)[::-1]/S/.35)
M=mus*ms*duck[:,None];X=sf*.11*(1-.6*env)[:,None]
for a,b_ in((0,5),(5.1,10),(10.1,14.8),(14.9,18.4),(18.5,20)):
    s=slice(int(a*S),int(b_*S));q=abs(v[s])>.03;print(a,'voice over bed dB',round(20*np.log10(np.sqrt(np.mean(v[s][q]**2))/np.sqrt(np.mean((M+X)[s][q]**2))),1))
o=np.tanh((v[:,None]+(M+X)*fo[:,None])*1.15);w.write('mix.wav',S,(o/max(1,abs(o).max())*.95*32767).astype(np.int16))
