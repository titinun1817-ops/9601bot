import numpy as np, wave, sys
SR=44100; BPM=136; beat=60/BPM
dur=float(sys.argv[1]); out=sys.argv[2]
N=int(SR*dur); mix=np.zeros(N)
def add(sig,t):
    i=int(t*SR); j=min(N,i+len(sig))
    if i<N: mix[i:j]+=sig[:j-i]
def env(n,a=0.003,d=0.2):
    t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-t/d)
def kick():
    n=int(0.35*SR); t=np.arange(n)/SR
    f=50+120*np.exp(-t*30); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t*9)*1.0
def hat():
    n=int(0.06*SR); return np.random.randn(n)*np.exp(-np.arange(n)/SR*70)*0.18
def clap():
    n=int(0.18*SR); s=np.random.randn(n)*np.exp(-np.arange(n)/SR*25)*0.35
    return s
def saw(f,n):
    t=np.arange(n)/SR; return 2*((t*f)%1)-1
def stab(freqs,l=0.22):
    n=int(l*SR); s=sum(saw(f,n)+saw(f*1.006,n) for f in freqs)/len(freqs)/2
    return s*env(n,0.005,0.12)*0.32
def bass(f,l):
    n=int(l*SR); t=np.arange(n)/SR
    return (np.sin(2*np.pi*f*t)+0.4*np.sign(np.sin(2*np.pi*f*t)))*env(n,0.004,0.18)*0.45
# chord prog Am F C G (root Hz)
prog=[(110,[220,261.6,329.6]),(87.3,[174.6,220,261.6]),(130.8,[261.6,329.6,392]),(98,[196,246.9,293.7])]
nb=int(dur/beat)+1
for b in range(nb):
    t=b*beat; bar=b//4; root,ch=prog[bar%4]
    add(kick(),t); add(hat(),t+beat/2)
    if b%2==1: add(clap(),t)
    add(bass(root,beat*0.45),t+beat/2)
    if b%4 in (0,) or (b%4==2): add(stab(ch),t+beat*0.75)
    add(stab(ch,0.12)*0.6,t+beat*0.25) if b%2==0 else None
# simple lead hook (luk thung-ish pentatonic) every 8 bars
mel=[659,587,523,440,523,587,659,784]
for bar0 in range(0,nb//4,8):
    for k,f in enumerate(mel):
        n=int(beat*0.45*SR); t=np.arange(n)/SR
        s=(np.sin(2*np.pi*f*t+3*np.sin(2*np.pi*5*t)*0.02))*env(n,0.01,0.25)*0.18
        add(s,(bar0*4+k*0.5)*beat)
mix/=np.max(np.abs(mix))*1.05
fade=int(1.5*SR); mix[-fade:]*=np.linspace(1,0,fade)
d=(mix*32767).astype(np.int16)
w=wave.open(out,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes()); w.close()
