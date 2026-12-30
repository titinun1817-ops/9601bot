import numpy as np,subprocess
SR=48000;A='/workspace/9601bot/video/hyperframes/node_modules/hyperframes/dist/skills/media-use/audio/assets/sfx/'
def rd(p):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).astype(float)
END=33.5;n=int(END*SR);rng=np.random.default_rng(22);hz=lambda m:440*2**((m-69)/12)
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
def saw(f,d,cut):
    t=np.arange(int(d*SR))/SR;o=0
    for c in(-8,0,8):
        g=f*2**(c/1200);o=o+sum(np.sin(2*np.pi*g*k*t+k*c)/k/(1+(g*k/cut)**2) for k in range(1,int(min(30,9000/g))))
    return o/3
def clank():
    t=np.arange(int(.5*SR))/SR;return sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*q) for f,a,q in((820,1,16),(1370,.7,20),(2210,.5,26),(3340,.35,34)))+nz(.5,60)*2
CH=[[40,52,55,59],[36,52,55,60],[43,50,55,59],[38,54,57,62]]   # Em C G D, night-drive synthwave
AR=[0,1,2,3,2,1,3,2]
for b in range(63):
    t=b*.5;q=CH[int(t//2)%4]
    if t>=31.5:break
    brk=8.68<=t<9.5 or 21<=t<21.5
    if not brk:
        add(dr,kick(),t,1.0)
        if b%2:add(dr,lp(nz(.38,9),4200),t,1.7)
        for k in(1,3):add(dr,nz(.04,110),t+k*.125,.22)
        add(dr,nz(.12,34),t+.25,.32)
    e=saw(hz(q[0]),.12,420)
    for k in range(4):add(mu,e*np.linspace(1,.2,len(e))*np.minimum(1,np.arange(len(e))/200),t+k*.125,(.25 if k==0 else .6)*(.4 if brk else 1))
    for k in range(4):add(mu,pl(hz(q[AR[(b*4+k)%8]]+24),.3,11,.45),t+k*.125,.15);add(mu,pl(hz(q[AR[(b*4+k)%8]]+24),.3,11,.3),t+k*.125+.1875,.05)
for t in np.arange(0,31.5,2):
    x=sum(saw(hz(m+12),2,1500) for m in CH[int(t//2)%4][1:]);u=np.arange(len(x))/SR;add(mu,x*(1-.7*np.exp(-(u%.5)*9))*np.minimum(1,u/.02)*np.minimum(1,(2-u)/.03),t,.10)
for m in(28,40,52,55,59,64):add(mu,pl(hz(m+12),2,1.8,.5),31.5,.28)
add(dr,kick(),31.5)
for t,g in((0,.9),(9.4,.9),(19.05,.9),(21.5,1.2),(29.65,1)):add(fx,boom(),t,g*.5)
for t,d,g in((8.7,.8,.35),(20.6,.9,.5),(28.7,.8,.4)):add(fx,riser(d),t,g)
ck=clank();ck/=np.abs(ck).max()
for t,g in((0,.35),(4.6,.4),(5.24,.3),(6.85,.35),(7.38,.4),(7.9,.45),(8.68,.5),(10.22,.3),(11.17,.6),(14.12,.6),(16.92,.7),(19.25,.35),(19.41,.35),(19.57,.35),(29.65,.5))+tuple((a+.05,.32) for a in(22.3,23,23.9,24.85,25.75,26.35,27.35)):add(fx,ck,t,g)
X={k:rd(A+k+'.mp3') for k in('whoosh-short','impact-bass-2','pop','ping','chime','sparkle')}
for k in X:X[k]=X[k]/np.abs(X[k]).max()
def tick(t0,d,c):                                   # odometer clicks, slowing down
    for i in range(c):add(fx,nz(.02,260),t0+d*(1-(1-i/c)**.5),.55)
tick(7.3,2.4,34);tick(11.15,.9,16);tick(14.35,.75,14);tick(17.15,.75,14)
for t in(3,5.1,6,6.5,10,19,21.4,29.5):add(fx,X['whoosh-short'],t-.16,.32)
for t in(13,16):add(fx,X['whoosh-short'],t-.05,.2)
for t in(11.17,14.12,16.92):add(fx,X['impact-bass-2'],t,.35)
for t in(22.45,23.1,24,24.95,25.85,26.45,27.45):add(fx,X['pop'],t,.2)
add(fx,X['chime'],1.3,.15);add(fx,X['sparkle'],21.55,.2)
v0=rd('vo.mp3');v=np.zeros(n);d=np.zeros(n)
for a,z,T in((0,2.8,.05),(2.88,6.45,3.05),(6.46,9.70,6.55),(9.71,12.55,10.05),(12.56,15.40,13.05),(15.41,18.35,15.90),(18.36,20.52,19.05),(20.53,28.60,21.45),(28.62,31.3,29.7)):
    x=v0[int(a*SR):int(z*SR)].copy();k=int(.008*SR);r=np.linspace(0,1,k);x[:k]*=r;x[-k:]*=r[::-1];add(v,x,T);d[int(max(0,T-.05)*SR):int((T+len(x)/SR)*SR)]=1
k=int(.2*SR);cs=np.cumsum(np.r_[0,np.pad(d,(k//2,k-k//2),mode='edge')]);d=((cs[k:]-cs[:-k])/k)[:n]
rm=lambda x:np.sqrt(np.mean(x[np.abs(x)>1e-4]**2))
v*=.16/rm(v);bed=dr*.8+mu;bed*=.16/rm(bed);fx/=np.abs(fx).max()
x=v+bed*(.72*(1-d)+.24*d)+fx*(.55*(1-d)+.3*d);x[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))
np.stack([x,x],1).astype('f4').tofile('m.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','m.f32','-af','acompressor=threshold=-14dB:ratio=2.5:attack=8:release=120,loudnorm=I=-14:TP=-1.5:LRA=9','-ar',str(SR),'mix.wav'],check=True)
