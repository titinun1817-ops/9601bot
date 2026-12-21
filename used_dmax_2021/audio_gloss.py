# glossy SFX layer -> sfx_gloss.wav : impacts on hook cuts, shimmer on light sweeps, soft whoosh on cuts
import numpy as np, wave
SR=44100; DUR=32.5; N=int(SR*DUR); rng=np.random.default_rng(5); sfx=np.zeros(N)
def add(s,t,g=1.0):
    i=int(t*SR); j=min(N,i+len(s))
    if 0<=i<N: sfx[i:j]+=s[:j-i]*g
def lp(x,a):
    y=np.zeros_like(x); acc=0.0; a=np.broadcast_to(a,x.shape)
    for i,v in enumerate(x): acc+=a[i]*(v-acc); y[i]=acc
    return y
def impact(l=.6):
    n=int(l*SR); t=np.arange(n)/SR
    return np.sin(2*np.pi*np.cumsum(45+120*np.exp(-t*22))/SR)*np.exp(-t*6)+lp(rng.standard_normal(n),.35)*np.exp(-t*28)*.6
def shimmer(l=.7):
    n=int(l*SR); t=np.arange(n)/SR
    s=sum(np.sin(2*np.pi*f*t+k)*np.exp(-t*(5+k)) for k,f in enumerate([2093,2637,3136,4186]))
    return s*np.minimum(t/0.01,1)*.25
def whoosh(l=.3):
    n=int(l*SR); x=rng.standard_normal(n); u=np.arange(n)/n
    return lp(x,.06+.3*u)*np.sin(np.pi*u)**1.5*1.2
def popsnd():
    n=int(.1*SR); t=np.arange(n)/SR
    return np.sin(2*np.pi*np.cumsum(1000*np.exp(-t*30)+320)/SR)*np.exp(-t*35)*.45
for c,g in [(0,1),(0.33,.8),(0.66,.8),(1.0,1.1)]: add(impact(),c,g)
for c in [2.70,4.20,5.35,6.30,9.45,12.20,16.50,19.05,20.25,24.35,28.35]: add(whoosh(),c-.18,.45)
add(impact(),13.62,1.1)
for g in [0.02,1.0,5.40,8.55,13.66,19.4,26.44,28.5]: add(shimmer(),g+.05,.6)
for p in [1.40,3.12,4.50,5.42,8.62,10.58,17.62,19.42,20.3,21.1,22.46,23.1,23.6,26.44,29.22]: add(popsnd(),p,.4)
x=sfx/np.max(np.abs(sfx))
with wave.open('sfx_gloss.wav','wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x*32767).astype(np.int16).tobytes())
