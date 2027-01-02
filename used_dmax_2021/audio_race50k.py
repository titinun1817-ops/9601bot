# v2 racing audio: 120 BPM bed (from audio.py) + engine/pass-by/pop/hit SFX on the v2 timeline -> music50k.wav, sfx50k.wav
import numpy as np, wave
SR=44100; DUR=29.7; B=0.5; N=int(SR*DUR); rng=np.random.default_rng(21)
def add(m,s,t,g=1.0):
    i=int(t*SR); j=min(N,i+len(s))
    if 0<=i<N: m[i:j]+=s[:j-i]*g
def lp(x,a):
    y=np.zeros_like(x); acc=0.0
    for i,v in enumerate(x): acc+=a*(v-acc); y[i]=acc
    return y
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-t/d)
def kick():
    n=int(.3*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(48+110*np.exp(-t*32))/SR)*np.exp(-t*10)
def hat(): n=int(.05*SR); return rng.standard_normal(n)*np.exp(-np.arange(n)/SR*90)*.16
def snare():
    n=int(.2*SR); t=np.arange(n)/SR; return (rng.standard_normal(n)*.5+np.sin(2*np.pi*190*t)*.5)*np.exp(-t*22)*.4
def saw(f,n): t=np.arange(n)/SR; return 2*((t*f)%1)-1
prog=[(55,[220,261.6,329.6]),(43.65,[174.6,220,261.6]),(65.4,[261.6,329.6,392]),(49,[196,246.9,293.7])]
mus=np.zeros(N)
for b in range(int(DUR/B)):
    t=b*B; root,ch=prog[(b//8)%4]
    if t>=28.5: break
    add(mus,kick(),t); add(mus,hat(),t+B/2); add(mus,hat(),t+B/4,.5); add(mus,hat(),t+3*B/4,.5)
    if b%2==1: add(mus,snare(),t)
    n=int(B*.45*SR); add(mus,lp(saw(root*2,n),.08)*env(n,.005,.15)*.5,t+B/2)
    if b%4==0:
        n=int(B*1.6*SR); pad=sum(lp(saw(f,n),.05)+lp(saw(f*1.007,n),.05) for f in ch)/6
        add(mus,pad*env(n,.03,.9)*.35,t)
mus/=np.max(np.abs(mus)); fade=np.ones(N); i0=int(27.9*SR); fade[i0:]=np.linspace(1,0,N-i0)**2; mus*=fade
sfx=np.zeros(N)
def engine(l,f0,f1,shape=1.6):
    n=int(l*SR); t=np.arange(n)/n; f=f0+(f1-f0)*t**shape; ph=2*np.pi*np.cumsum(f)/SR
    s=sum(np.sin(k*ph+0.3*k)/k**0.8 for k in range(1,9))+0.5*np.sign(np.sin(ph*0.5))*np.abs(np.sin(ph*4))
    s=np.tanh(1.8*s)+lp(rng.standard_normal(n),.2)*.25
    return lp(s,.35)*np.minimum(t/0.08,1)*np.minimum((1-t)/0.15,1)*.55
def passby(l=.45):
    n=int(l*SR); t=np.arange(n)/n; ph=2*np.pi*np.cumsum(220*(1.25-0.5*t))/SR
    s=np.tanh(2*sum(np.sin(k*ph)/k for k in range(1,6)))*.5+lp(rng.standard_normal(n),.15)*.8
    return s*np.exp(-((t-.45)/.22)**2)*.7
def whoosh(l=.3):
    n=int(l*SR); x=rng.standard_normal(n); t=np.arange(n)/n; a=.02+.5*t**2; y=np.zeros(n); acc=0
    for i in range(n): acc+=a[i]*(x[i]-acc); y[i]=acc
    return y*np.sin(np.pi*t)**1.5*1.4
def popsnd():
    n=int(.1*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(1100*np.exp(-t*30)+350)/SR)*np.exp(-t*35)*.5
def hit():
    n=int(.7*SR); t=np.arange(n)/SR
    return np.sin(2*np.pi*np.cumsum(55+90*np.exp(-t*18))/SR)*np.exp(-t*5)+lp(rng.standard_normal(n),.3)*np.exp(-t*20)*.5
def beep(f=1400,l=.06):
    n=int(l*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*f*t)*np.minimum(1,(l-t)/.01)*.35
add(sfx,engine(1.4,70,220),0.0,.9); add(sfx,hit(),0.02,.5); add(sfx,passby(.6),1.9,.6)   # hook: car rushes the lens
ZOOM=[2.61,5.20,9.45,16.25,21.55]; SLASH=[4.30,6.21,13.70,17.45,25.55]
for c in ZOOM: add(sfx,whoosh(),c-.18,.55)
for c in SLASH: add(sfx,passby(),c-.22,.55)
add(sfx,engine(1.5,60,200,1.2),7.1,.5)                 # rev with the shift-light count
for k in range(15): add(sfx,beep(900+60*k,.04),7.2+1.3*(1-2**(-10*k/15))/1, .25)
add(sfx,engine(0.85,90,260),10.1,.7); add(sfx,hit(),10.86,1.0)   # focal 7,069
for p in [1.40,3.12,4.50,5.40,8.62,9.48,14.82,16.62,17.46,17.5,18.3,19.66,20.3,20.8,23.64,26.42]: add(sfx,popsnd(),p,.45)
add(sfx,hit(),25.55,.6)
def w(name,x):
    x=np.clip(x,-1,1)
    with wave.open(name,'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x*32767).astype(np.int16).tobytes())
w('music50k.wav',mus*.9); w('sfx50k.wav',sfx/np.max(np.abs(sfx)))
