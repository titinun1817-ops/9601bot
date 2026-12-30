import numpy as np,subprocess
SR=48000;A='/workspace/9601bot/video/hyperframes/node_modules/hyperframes/dist/skills/media-use/audio/assets/sfx/'
def rd(p):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).astype(float)
END=36;n=END*SR;rng=np.random.default_rng(22);hz=lambda m:440*2**((m-69)/12)
def add(b,s,t,g=1):
    i=int(t*SR);j=min(len(b),i+len(s))
    if 0<=i<j:b[i:j]+=s[:j-i]*g
def nz(d,dec):x=np.diff(rng.standard_normal(int(d*SR)),prepend=0);return x*np.exp(-np.arange(len(x))/SR*dec)*.35
def lp(x,a):k=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(k/(1+(f/a)**4)**.5,len(x))
def kick():t=np.arange(int(.3*SR))/SR;return np.sin(2*np.pi*np.cumsum(47+120*np.exp(-t*34))/SR)*np.exp(-t*10)
def pl(f,d,dec,br=.5):t=np.arange(int(d*SR))/SR;return sum(br**k*np.sin(2*np.pi*f*(k+1)*t)*np.exp(-t*dec*(1+.4*k)) for k in range(6))*np.minimum(1,t/.003)
def boom():t=np.arange(int(1.8*SR))/SR;return np.sin(2*np.pi*np.cumsum(36+80*np.exp(-t*15))/SR)*np.exp(-t*2.4)+lp(rng.standard_normal(len(t)),900)*np.exp(-t*8)*.7
def riser(d):t=np.arange(int(d*SR))/SR;return np.diff(rng.standard_normal(len(t)),prepend=0)*.5*(t/d)**2.6*np.minimum(1,(d-t)/.02)
dr,mu,fx=[np.zeros(n) for _ in range(3)]
CH=[[45,57,60,64],[41,53,57,60],[48,55,60,64],[43,55,59,62]]   # Am F C G
BR=[(9.0,9.75),(21.5,22.95)]
for b in range(70):
    t=b*.5;q=CH[int(t//2)%4]
    if t>=34:break
    if any(a<=t<z for a,z in BR):continue
    add(dr,kick(),t,.95)
    if b%2:add(dr,lp(nz(.22,16),6000),t,1.3)
    for k in range(4):add(dr,nz(.045,100),t+k*.125,[.1,.18,.4,.18][k])
    for k in(1,2,3):add(mu,pl(hz(q[0]-12),.14,9,.55),t+k*.125,.5)
    if b%4 in(0,3) or b%8==6:
        for m in q[1:]:add(mu,pl(hz(m+12),.32,9,.6),t+(.25 if b%4==3 else 0),.17)
    add(mu,pl(hz(q[1+b%3]+24),.4,8,.35),t+.25,.12)
for m in(33,57,60,64,69):add(mu,pl(hz(m),2,2,.5),34,.3)
add(dr,kick(),34)
for i in range(12):add(dr,nz(.09,30),22.2+i*.0625,.1+.04*i)
for t,g in((0,.9),(9.75,1.2),(20.05,.9),(22.95,1.25),(31.1,1)):add(fx,boom(),t,g*.5)
for t,d,g in((7.3,2.45,.5),(21.6,1.35,.6),(30.2,.85,.35)):add(fx,riser(d),t,g)
X={k:rd(A+k+'.mp3') for k in('whoosh-short','impact-bass-2','pop','ping','chime','sparkle')}
for k in X:X[k]=X[k]/np.abs(X[k]).max()
def tick(t0,d,c):                                   # odometer clicks, slowing down
    for i in range(c):add(fx,nz(.02,260),t0+d*(1-(1-i/c)**.5),.55)
tick(7.3,2.4,34);tick(11.15,.9,16);tick(14.35,.75,14);tick(17.15,.75,14)
for t in(3,5.1,6.1,7,11,20,22.5,31):add(fx,X['whoosh-short'],t-.14,.3)
for t in(12.1,15.1,17.9):add(fx,X['ping'],t,.22);add(fx,X['impact-bass-2'],t,.3)
for t in(2.0,3.5,3.75,4.0,4.5,9.95,23.5,24.15,25.05,26,26.9,27.5,28.5,32.05):add(fx,X['pop'],t,.24)
add(fx,X['chime'],1.35,.2);add(fx,X['sparkle'],22.95,.22);add(fx,X['sparkle'],32.05,.18)
v0=rd('vo.mp3');v=np.zeros(n);d=np.zeros(n)
for a,z,T in((0,2.8,.1),(2.88,6.45,3.08),(6.46,9.70,7.08),(9.71,12.55,11.07),(12.56,18.35,14.06),(18.36,20.52,20.05),(20.53,28.62,22.57),(28.62,31.3,31.1)):
    x=v0[int(a*SR):int(z*SR)].copy();k=int(.008*SR);r=np.linspace(0,1,k);x[:k]*=r;x[-k:]*=r[::-1];add(v,x,T);d[int(max(0,T-.05)*SR):int((T+len(x)/SR)*SR)]=1
k=int(.2*SR);cs=np.cumsum(np.r_[0,np.pad(d,(k//2,k-k//2),mode='edge')]);d=((cs[k:]-cs[:-k])/k)[:n]
rm=lambda x:np.sqrt(np.mean(x[np.abs(x)>1e-4]**2))
v*=.16/rm(v);bed=dr*.8+mu;bed*=.16/rm(bed);fx/=np.abs(fx).max()
x=v+bed*(.72*(1-d)+.24*d)+fx*(.55*(1-d)+.3*d);x[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))
np.stack([x,x],1).astype('f4').tofile('m.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','m.f32','-af','acompressor=threshold=-14dB:ratio=2.5:attack=8:release=120,loudnorm=I=-14:TP=-1.5:LRA=9','-ar',str(SR),'mix.wav'],check=True)
