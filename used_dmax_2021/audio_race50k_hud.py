# extra racing layer for the HUD cut: start-light beeps, launch rev + tyre squeal, upshift blips, finish squeal -> sfx50k_hud.wav
import numpy as np, wave
SR=44100; DUR=29.7; N=int(SR*DUR); rng=np.random.default_rng(5)
x=np.zeros(N)
def add(s,t,g=1.0):
    i=int(t*SR); j=min(N,i+len(s))
    if 0<=i<N: x[i:j]+=s[:j-i]*g
def lp(v,a):
    y=np.zeros_like(v); acc=0.0
    for i,u in enumerate(v): acc+=a*(u-acc); y[i]=acc
    return y
def beep(f,l):
    t=np.arange(int(l*SR))/SR; return np.sign(np.sin(2*np.pi*f*t))*0.25*np.minimum(1,(l-t)/.02)*np.minimum(1,t/.005)
def squeal(l):
    n=int(l*SR); t=np.arange(n)/n
    f=2600+500*np.sin(2*np.pi*7*t*l)+rng.standard_normal(n)*40
    s=np.sin(2*np.pi*np.cumsum(f)/SR)*.5+ (rng.standard_normal(n)-lp(rng.standard_normal(n),.05))*.35
    return s*np.minimum(t/.05,1)*np.minimum((1-t)/.3,1)*.6
def rev(l,f0,f1):
    n=int(l*SR); t=np.arange(n)/n; ph=2*np.pi*np.cumsum(f0+(f1-f0)*t**1.4)/SR
    s=np.tanh(2.2*sum(np.sin(k*ph+.2*k)/k**.7 for k in range(1,10)))+lp(rng.standard_normal(n),.25)*.3
    return lp(s,.4)*np.minimum(t/.05,1)*np.minimum((1-t)/.2,1)*.6
for t0 in [0.10,0.28,0.46,0.64,0.82]: add(beep(440,.13),t0,.8)
add(beep(880,.4),1.05,.9)
add(rev(0.9,80,300),0.15,.5); add(squeal(0.9),1.05,.55); add(rev(1.0,120,330),1.05,.7)
CUTS=[2.61,4.30,5.20,6.21,9.45,13.70,16.25,17.45,21.55]
for c in CUTS: add(rev(0.35,260,140),c-.05,.35)          # upshift drop
add(squeal(1.1),25.45,.5)
x/=np.max(np.abs(x))
with wave.open('sfx50k_hud.wav','wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x*32767).astype(np.int16).tobytes())
