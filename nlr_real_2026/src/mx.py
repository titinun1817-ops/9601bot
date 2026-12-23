import re,numpy as np
s=open('../mix2.py').read();s=s[:s.index("b=.5\n")].replace('D=28.0','D=961/30');exec(s)
src=open('../mix2.py').read();exec(src[src.index("def whoosh"):src.index("def boing")])
def riser(d):t=T(d);return sg.sosfilt(sg.butter(2,1200,'high',fs=S,output='sos'),rng.standard_normal(len(t)))*(t/d)**3
def rain(d):t=T(d);return sg.sosfilt(sg.butter(2,[1500,8000],'band',fs=S,output='sos'),rng.standard_normal(len(t)))*np.minimum(1,t/.2)*np.minimum(1,(d-t)/.25)
b=60/104;ch=[(45,[57,60,64]),(41,[57,60,65]),(48,[55,60,64]),(43,[55,59,62])]
for i in range(int(D/b/4)+1):
    r,tr=ch[i%4];t0=i*4*b
    for q in range(8):add(mus,t0+q*b/2,pluck(r-12 if q%4==0 else r,.4),.42)
    for q in(0,1.5,3):
        for n in tr:add(mus,t0+q*b,pluck(n+12,.6),.11)
    for q in range(4):
        add(mus,t0+q*b,kick(),.5);
        if q%2:add(mus,t0+q*b,clap(),.2)
        add(mus,t0+(q+.5)*b,noise(.05,6000,13000)*np.exp(-T(.05)*70),.12)
for c in(3.7,8.2,11.6,16.22,22.7,25.77):add(sfx,c-.18,whoosh(.36),.3)
for c in(3.84,8.4,11.76):add(sfx,c,popf(420),.35)
for c in(5.6,24.1,28.35):add(sfx,c,boom(),.35)
add(sfx,11.5,rain(4.9),.3)
def rd(p):
    v=w.read(p)[1].astype(float)/32768;v=v.mean(1) if v.ndim>1 else v;return v
def lv(v):return v*10**(-18/20)/np.sqrt(np.mean(v[abs(v)>.02]**2))
def fd(v):k=int(.012*S);v=v.copy();v[:k]*=np.linspace(0,1,k);v[-k:]*=np.linspace(1,0,k);return v
A=lv(rd('vo.wav'));P=lv(rd('../real/vox.wav'));vo=np.zeros(N)
add(vo,0,A);add(vo,16.0,fd(P[:int(14.95*S)]));
add(sfx,23.5,riser(.6),.25)
env=sg.sosfiltfilt(sg.butter(1,4,fs=S,output='sos'),np.abs(vo));duck=1-.55*np.clip(env/.06,0,1)
mus*=.034/np.sqrt(np.mean(mus**2));fo=np.minimum(1,np.arange(N)[::-1]/S/1.)
out=vo+mus*duck*fo+sfx*.35*fo;out=np.tanh(out*1.1)/1.1;out/=max(1,abs(out).max()/.95)
print('vo/mus dB',20*np.log10(np.sqrt(np.mean(vo[vo!=0]**2))/np.sqrt(np.mean((mus*duck)**2))))
w.write('mix.wav',S,(np.stack([out,out],1)*32767).astype(np.int16))
