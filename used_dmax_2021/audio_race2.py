# racing v2 (car-first) SFX layer -> sfx_race2.wav (music.wav from audio.py is reused)
import numpy as np, wave
SR=44100; DUR=32.5; N=int(SR*DUR); rng=np.random.default_rng(3)
sfx=np.zeros(N)
def add(s,t,g=1.0):
    i=int(t*SR); j=min(N,i+len(s))
    if 0<=i<N: sfx[i:j]+=s[:j-i]*g
def lp(x,a):
    y=np.zeros_like(x); acc=0.0
    for i,v in enumerate(x): acc+=a*(v-acc); y[i]=acc
    return y
def engine(l,f0,f1,shape=1.6):
    n=int(l*SR); t=np.arange(n)/n
    f=f0+(f1-f0)*t**shape; ph=2*np.pi*np.cumsum(f)/SR
    s=sum(np.sin(k*ph+0.3*k)/k**0.8 for k in range(1,9))
    s+=0.5*np.sign(np.sin(ph*0.5))*np.abs(np.sin(ph*4))  # firing pulses
    s=np.tanh(1.8*s)+lp(rng.standard_normal(n),.2)*.25
    e=np.minimum(t/0.08,1)*np.minimum((1-t)/0.15,1)
    return lp(s,.35)*e*.55
def passby(l=.45):
    n=int(l*SR); t=np.arange(n)/n
    f=220*(1.25-0.5*t); ph=2*np.pi*np.cumsum(f)/SR
    s=np.tanh(2*sum(np.sin(k*ph)/k for k in range(1,6)))*.5+lp(rng.standard_normal(n),.15)*.8
    return s*np.exp(-((t-.45)/.22)**2)*.7
def popsnd():
    n=int(.1*SR); t=np.arange(n)/SR; f=1100*np.exp(-t*30)+350
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*35)*.5
def hit():
    n=int(.7*SR); t=np.arange(n)/SR
    return (np.sin(2*np.pi*np.cumsum(55+90*np.exp(-t*18))/SR)*np.exp(-t*5)+lp(rng.standard_normal(n),.3)*np.exp(-t*20)*.5)
add(engine(1.3,70,210),0.0,.9); add(hit(),0.02,.5)
for c in [0.33,0.66]: add(hit(),c,.35)
add(hit(),1.0,.7)
for c in [2.70,4.20,5.35,6.30,9.45,12.20,16.50,19.05,20.25,24.35,28.35]: add(passby(),c-.22,.55)
add(engine(1.6,60,190,1.2),7.1,.45)
add(engine(0.9,90,260),12.9,.7); add(hit(),13.62,1.0)
for p in [1.40,3.12,4.50,5.42,8.62,9.50,12.24,17.62,19.42,20.26,20.3,21.1,22.46,23.1,23.6,26.44,29.22]: add(popsnd(),p,.45)
add(hit(),28.35,.6)
x=sfx/np.max(np.abs(sfx))
with wave.open('sfx_race2.wav','wb') as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x*32767).astype(np.int16).tobytes())
