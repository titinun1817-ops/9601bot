import numpy as np,scipy.io.wavfile as w,scipy.signal as sg,subprocess
S=48000;D=10.2;N=int(S*D);rng=np.random.default_rng(1);dry=np.zeros(N);wet=np.zeros(N);sfx=np.zeros(N)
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
b=.5;d0=5.65
# build: pads + bells + rising toms
for t0,L,ns in((0,1.65,(57,60,64)),(1.65,1,(53,57,60)),(2.65,1,(60,64,67)),(3.65,1,(53,57,60,65)),(4.65,.82,(55,59,62,67))):
    for n in ns:add(wet,t0,saws(n,L+.1,.15,.2,1100+260*t0),.10)
    add(dry,t0,saws(ns[0]-12,L,.03,.1,500),.28)
for i,m in enumerate((76,79,84,83,79,76, 77,81,84,81, 79,84,88,84)):add(wet,.15+i*.25,bell(m),.13)
for i in range(8):add(wet,1.65+i*.25,tom(43),.12+.02*i)
for i in range(16):add(wet,3.65+i*.125 if i<14 else 9999,tom(43+i//4),.06+.02*i) if i<14 else 0
# drop: Auld Lang Syne (public domain) in brass
mel=[(67,-1,.8),(72,0,1.4),(72,1.5,.45),(72,2,.95),(76,3,.95),(74,4,1.4),(72,5.5,.45),(74,6,.95),(76,7,.95),(72,8,1.6)]
for m,p,L in mel:
    for o,g in((0,.26),(12,.13),(-12,.12)):add(wet,d0+p*b,saws(m+o,L*b if p<8 else 1.05,.015,.08 if p<8 else .7,5200),g)
    if p>=0:add(wet,d0+p*b,bell(m+12),.12)
for p,L,ns in((0,4,(48,60,64,67)),(4,4,(43,59,62,67)),(8,2.1,(48,60,64,67))):
    for n in ns[1:]:
        add(wet,d0+p*b,saws(n,L*b,.03,.15,3000),.10)
        if p<8:
            for q in range(L*2):add(dry,d0+(p+q/2)*b,saws(n+12,.13,.005,.06,4000),.035)
    for q in range(int(L)):add(dry,d0+(p+q)*b,saws(ns[0]-12,.42,.01,.08,420),.42)
for q in range(8):
    add(dry,d0+q*b,kick(),.75);add(dry,d0+(q+.5)*b,nz(.06,7000,14000)*np.exp(-T(.06)*60),.14)
    if q%2:add(wet,d0+q*b,clap(),.28)
for q in(7,7.25,7.5,7.75):add(wet,d0+q*b,tom(45),.35)
add(dry,d0+4,kick(),.9);add(wet,d0,crash(),.25);add(wet,d0+4,crash(1),.22)
r=T(1.9);add(sfx,3.68,flt(rng.standard_normal(len(r)),1500,'high')*(r/1.9)**3,.22)
add(sfx,.08,whoosh(.5),.6);add(sfx,2.75,whoosh(.4),.5);add(sfx,3.45,whoosh(.35),.4)
for t in(.45,1.1,1.95):add(sfx,t-.03,tom(48),.3)
add(sfx,1.0,spark(1.9,22),.16)
add(sfx,2.98,boom(),.45);add(sfx,3.0,spark(),.4);add(sfx,4.13,boom(),.25);add(sfx,5.65,boom(),1.);add(sfx,5.65,spark(),.4);add(sfx,6.0,tom(40),.5);add(sfx,6.25,tom(40),.5);add(sfx,6.4,whoosh(.4),.4)
for i in range(4):add(sfx,6.55+i*.09,bell(84+i*3,.6),.3)
for i,t in enumerate((5.68,5.85,6.35,6.8,7.05,7.45,7.85,8.2,8.5,8.95,9.2,9.45)):
    add(sfx,t,fw(),.32 if t<7.2 else .42)
    if i>4:add(sfx,t-.4,whistle(),.07)
ir=rng.standard_normal((int(2.2*S),2))*np.exp(-np.arange(int(2.2*S))/S*3)[:,None];ir=flt(ir.T,6000).T;ir/=np.sqrt((ir**2).sum(0))
st=lambda x,m:np.c_[x,x]+m*np.stack([sg.fftconvolve(x,ir[:,k])[:N] for k in(0,1)],1)
mus=np.c_[dry,dry]+st(wet,.55);sf=st(sfx,.25)
subprocess.run('ffmpeg -v error -y -ss 0.85 -i ../src/clip.bin -map 0:a:0 -t 7.45 -af highpass=f=110,afftdn=nr=14:nf=-48,equalizer=f=3200:t=q:w=1.2:g=3,acompressor=threshold=-28dB:ratio=3.5:attack=6:release=120:makeup=4 -ac 1 -ar 48000 v.wav',shell=True,check=True)
v=w.read('v.wav')[1]/32768.;v=np.r_[v,np.zeros(N)][:N];v[int(7.25*S):int(7.45*S)]*=np.linspace(1,0,int(7.45*S)-int(7.25*S));v[int(7.45*S):]=0;v[:int(.35*S)]*=.2;v*=.15/np.sqrt(np.mean(v[abs(v)>.02]**2))
env=np.clip(sg.sosfiltfilt(sg.butter(1,5,fs=S,output='sos'),abs(v))/.08,0,1)
ms=.06/np.sqrt(np.mean(mus[:int(5*S)]**2));g=np.ones(N);i0=int(5.6*S);g[i0:]=.55;kk=int(.4*S);i1=int(7.3*S);g[i1:i1+kk]=np.linspace(.55,.85,kk);g[i1+kk:]=.85
gap=np.ones(N);a0,a1=int(5.5*S),int(5.63*S);gap[a0:a1]=.25
duck=(1-.68*env)*g*gap;fo=np.minimum(1,np.arange(N)[::-1]/S/.35)
M=mus*ms*duck[:,None];X=sf*.11*(1-.6*env)[:,None]
for a,b_ in((.4,5.2),(5.65,7.2)):
    s=slice(int(a*S),int(b_*S));q=abs(v[s])>.03;print(a,'voice over bed dB',round(20*np.log10(np.sqrt(np.mean(v[s][q]**2))/np.sqrt(np.mean((M+X)[s][q]**2))),1))
o=np.tanh((v[:,None]+(M+X)*fo[:,None])*1.15);w.write('mix.wav',S,(o/max(1,abs(o).max())*.95*32767).astype(np.int16))
