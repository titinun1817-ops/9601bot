# Race Day (ads) audio: 140 BPM driving bed that drops in when the start lights go out + racing SFX
# -> music_race3.wav, sfx_race3.wav
import numpy as np, wave
from scipy.signal import lfilter
SR=44100; DUR=32.5; N=int(SR*DUR); B=60/140; rng=np.random.default_rng(21)
def add(m,s,t,g=1.0):
    i=int(t*SR); j=min(N,i+len(s))
    if 0<=i<N: m[i:j]+=s[:j-i]*g
def lp(x,a): return lfilter([a],[1,a-1],x)
def tt(n): return np.arange(n)/SR
def kick():
    n=int(.32*SR); t=tt(n); return np.tanh(2.2*np.sin(2*np.pi*np.cumsum(45+150*np.exp(-t*35))/SR)*np.exp(-t*9))
def hat(o=False): n=int((.12 if o else .04)*SR); x=rng.standard_normal(n); x=x-lp(x,.3); return x*np.exp(-tt(n)*(25 if o else 110))*.22
def clap():
    n=int(.22*SR); t=tt(n); x=rng.standard_normal(n); x=x-lp(x,.08)
    e=sum(np.exp(-np.maximum(t-d,0)*60)*(t>=d) for d in (0,.012,.024))*.5+np.exp(-t*14)*.6
    return x*e*.45
def saw(f,n): return 2*((tt(n)*f)%1)-1
prog=[55.0,43.65,49.0,41.2]           # A  F  G  E  (minor, driving)
mus=np.zeros(N); t0=1.0; k=0
while True:
    t=t0+k*B
    if t>31.6: break
    gap = 13.05<t<13.6 or 27.9<t<28.33   # drop-outs before the big hits
    bar=k//4; root=prog[(bar//2)%4]
    if not gap:
        add(mus,kick(),t)
        if k%2==1: add(mus,clap(),t)
        for q in range(4): add(mus,hat(q==2),t+q*B/4,.6 if q%2 else 1)
        for q in (1,2,3):                      # rolling offbeat bass
            n=int(B/4*.9*SR); s=lp(saw(root*2,n)+.5*saw(root*4.01,n),.12)
            add(mus,np.tanh(2*s)*np.minimum(tt(n)/.004,1)*np.exp(-tt(n)*9)*.42,t+q*B/4)
        if k%8==0:                             # stab chord
            n=int(B*1.5*SR); ch=[root*4,root*4*1.189,root*4*1.498]
            s=sum(lp(saw(f,n),.09)+lp(saw(f*1.008,n),.09) for f in ch)/6
            add(mus,s*np.exp(-tt(n)*2.2)*.5,t)
    k+=1
mus/=np.max(np.abs(mus)); fade=np.ones(N); i0=int(31.0*SR); fade[i0:]=np.linspace(1,0,N-i0)**2; mus*=fade
# ---- SFX
sfx=np.zeros(N)
def beep(f,l): n=int(l*SR); return np.sign(np.sin(2*np.pi*f*tt(n)))*np.minimum(tt(n)/.003,1)*np.minimum((l-tt(n))/.01,1)*.25
def engine(l,f0,f1,sh=1.6):
    n=int(l*SR); u=np.arange(n)/n; f=f0+(f1-f0)*u**sh; ph=2*np.pi*np.cumsum(f)/SR
    s=sum(np.sin(h*ph+.3*h)/h**.8 for h in range(1,9))+.5*np.sign(np.sin(ph*.5))*np.abs(np.sin(ph*4))
    s=np.tanh(1.8*s)+lp(rng.standard_normal(n),.2)*.25
    return lp(s,.35)*np.minimum(u/.08,1)*np.minimum((1-u)/.15,1)*.55
def passby(l=.45):
    n=int(l*SR); u=np.arange(n)/n; ph=2*np.pi*np.cumsum(220*(1.25-.5*u))/SR
    s=np.tanh(2*sum(np.sin(h*ph)/h for h in range(1,6)))*.5+lp(rng.standard_normal(n),.15)*.8
    return s*np.exp(-((u-.45)/.22)**2)*.7
def riser(l):
    n=int(l*SR); u=np.arange(n)/n; x=rng.standard_normal(n); x=x-lp(x,.05)
    return (lp(x,.35)+np.sin(2*np.pi*np.cumsum(200+1400*u**2)/SR)*.25)*u**2*.8
def popsnd(): n=int(.1*SR); t=tt(n); return np.sin(2*np.pi*np.cumsum(1100*np.exp(-t*30)+350)/SR)*np.exp(-t*35)*.5
def tick(): n=int(.03*SR); return np.sin(2*np.pi*2400*tt(n))*np.exp(-tt(n)*120)*.35
def hit():
    n=int(.9*SR); t=tt(n)
    return np.sin(2*np.pi*np.cumsum(50+100*np.exp(-t*16))/SR)*np.exp(-t*4.5)+lp(rng.standard_normal(n),.3)*np.exp(-t*12)*.6
for i in range(5): add(sfx,beep(440,.16),0.04+i*0.19,1)
add(sfx,beep(880,.35),1.0,.8); add(sfx,engine(1.05,60,240,2.2),0.0,.7)
add(sfx,hit(),1.0,1.0); add(sfx,passby(.7),1.0,.8)
for c in [0.33,0.66]: add(sfx,hit(),c,.3)
for c in [2.70,4.20,5.35,6.30,9.45,12.20,16.50,19.05,20.25,24.35]: add(sfx,passby(),c-.22,.55)
for i in range(15): add(sfx,tick(),7.2+i*0.09,1)   # shift-light ticks
add(sfx,riser(.55),13.07,.7); add(sfx,engine(.7,90,280),12.9,.6); add(sfx,hit(),13.62,1.2)
add(sfx,riser(.45),27.9,.6); add(sfx,hit(),28.35,.9)
for p in [1.40,3.14,4.50,5.40,8.62,10.56,12.24,17.62,19.42,20.26,20.3,21.1,22.46,23.1,23.6,26.44,29.22]: add(sfx,popsnd(),p,.45)
def w(name,x):
    x=x/max(1e-9,np.max(np.abs(x)))*.9
    with wave.open(name,'wb') as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x*32767).astype(np.int16).tobytes())
w('music_race3.wav',mus); w('sfx_race3.wav',sfx)
