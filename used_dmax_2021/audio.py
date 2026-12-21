# 120 BPM bed + whoosh on cuts + pop on key reveals -> music.wav, sfx.wav
import numpy as np, wave
SR=44100; DUR=32.5; B=0.5; N=int(SR*DUR); rng=np.random.default_rng(7)
def buf(): return np.zeros(N)
def add(m,s,t,g=1.0):
    i=int(t*SR); j=min(N,i+len(s))
    if 0<=i<N: m[i:j]+=s[:j-i]*g
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-t/d)
def kick():
    n=int(.3*SR); t=np.arange(n)/SR; f=48+110*np.exp(-t*32)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*10)
def hat(): n=int(.05*SR); return rng.standard_normal(n)*np.exp(-np.arange(n)/SR*90)*.16
def snare():
    n=int(.2*SR); t=np.arange(n)/SR
    return (rng.standard_normal(n)*.5+np.sin(2*np.pi*190*t)*.5)*np.exp(-t*22)*.4
def saw(f,n): t=np.arange(n)/SR; return 2*((t*f)%1)-1
def lp(x,a=.15):
    y=np.zeros_like(x); acc=0
    for i,v in enumerate(x): acc+=a*(v-acc); y[i]=acc
    return y
prog=[(55,[220,261.6,329.6]),(43.65,[174.6,220,261.6]),(65.4,[261.6,329.6,392]),(49,[196,246.9,293.7])]
mus=buf(); nb=int(DUR/B)
for b in range(nb):
    t=b*B; root,ch=prog[(b//8)%4]
    if t>=31.5: break
    add(mus,kick(),t)
    add(mus,hat(),t+B/2); add(mus,hat(),t+B/4,.5); add(mus,hat(),t+3*B/4,.5)
    if b%2==1: add(mus,snare(),t)
    n=int(B*.45*SR); add(mus,lp(saw(root*2,n),.08)*env(n,.005,.15)*.5,t+B/2)
    if b%4==0:
        n=int(B*1.6*SR); pad=sum(lp(saw(f,n),.05)+lp(saw(f*1.007,n),.05) for f in ch)/6
        add(mus,pad*env(n,.03,.9)*.35,t)
mus/=np.max(np.abs(mus))
fade=np.ones(N); i0=int(30.8*SR); fade[i0:]=np.linspace(1,0,N-i0)**2; mus*=fade
sfx=buf()
def whoosh(l=.32):
    n=int(l*SR); x=rng.standard_normal(n); t=np.arange(n)/n
    a=.02+.5*t**2; y=np.zeros(n); acc=0
    for i in range(n): acc+=a[i]*(x[i]-acc); y[i]=acc
    return y*np.sin(np.pi*t)**1.5*1.4
def popsnd():
    n=int(.12*SR); t=np.arange(n)/SR; f=900*np.exp(-t*25)+300
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*30)*.6
def hit():
    n=int(.6*SR); t=np.arange(n)/SR
    return (np.sin(2*np.pi*np.cumsum(60+80*np.exp(-t*20))/SR)*np.exp(-t*6)+rng.standard_normal(n)*np.exp(-t*30)*.3)*.9
for c in [2.70,4.20,5.35,6.30,9.45,16.50,19.05,20.25,24.35,28.35]: add(sfx,whoosh(),c-.2,.5)
for p in [1.40,3.12,4.50,5.40,8.62,17.62,19.42,20.26,20.3,21.1,22.46,23.1,23.6,26.44,29.22]: add(sfx,popsnd(),p,.45)
add(sfx,hit(),13.66,.9)   # focal 7,069
add(sfx,hit(),0.0,.6)
def w(name,x):
    x=np.clip(x,-1,1); d=(x*32767).astype(np.int16)
    with wave.open(name,'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes(d.tobytes())
w('music.wav',mus*.9); w('sfx.wav',sfx/max(1,np.max(np.abs(sfx))))
