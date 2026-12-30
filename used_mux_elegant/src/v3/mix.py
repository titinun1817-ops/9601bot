import numpy as np,subprocess
SR=48000;A='/workspace/9601bot/video/hyperframes/node_modules/hyperframes/dist/skills/media-use/audio/assets/sfx/'
def rd(p):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).astype(float)
END=29.8;n=int(END*SR);rng=np.random.default_rng(22);hz=lambda m:440*2**((m-69)/12)
def add(b,s,t,g=1):
    i=int(t*SR);j=min(len(b),i+len(s))
    if 0<=i<j:b[i:j]+=s[:j-i]*g
def nz(d,dec):x=np.diff(rng.standard_normal(int(d*SR)),prepend=0);return x*np.exp(-np.arange(len(x))/SR*dec)*.35
def lp(x,a):k=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(k/(1+(f/a)**4)**.5,len(x))
def kick():t=np.arange(int(.3*SR))/SR;return np.sin(2*np.pi*np.cumsum(47+120*np.exp(-t*34))/SR)*np.exp(-t*10)
def pl(f,d,dec,br=.5):t=np.arange(int(d*SR))/SR;return sum(br**k*np.sin(2*np.pi*f*(k+1)*t)*np.exp(-t*dec*(1+.4*k)) for k in range(6))*np.minimum(1,t/.003)
def boom():t=np.arange(int(1.8*SR))/SR;return np.sin(2*np.pi*np.cumsum(36+80*np.exp(-t*15))/SR)*np.exp(-t*2.4)+lp(rng.standard_normal(len(t)),900)*np.exp(-t*8)*.7
def riser(d):t=np.arange(int(d*SR))/SR;return np.diff(rng.standard_normal(len(t)),prepend=0)*.5*(t/d)**2.6*np.minimum(1,(d-t)/.02)
from tl import SEG,SP,T,EV as V
dr,mu,fx=[np.zeros(n) for _ in range(3)]
def saw(f,d,cut):
    t=np.arange(int(d*SR))/SR;o=0
    for c in(-8,0,8):
        g=f*2**(c/1200);o=o+sum(np.sin(2*np.pi*g*k*t+k*c)/k/(1+(g*k/cut)**2) for k in range(1,int(min(30,9000/g))))
    return o/3

def ep(f,d=.9):t=np.arange(int(d*SR))/SR;return (np.sin(2*np.pi*f*t+1.6*np.exp(-t*6)*np.sin(2*np.pi*f*2*t))+.3*np.sin(2*np.pi*f*3*t)*np.exp(-t*8))*np.exp(-t*3.2)*np.minimum(1,t/.004)
def snap():return lp(nz(.16,34),5200)*2.2
# hook: curious plucks + ticking clock, no drums
for i,q in enumerate(np.arange(0,V['mu']-.1,.25)):
    add(mu,ep(hz([57,60,64,60,56,60,64,68][i%8]),.5),q,.22)
    if i%2==0:add(dr,nz(.02,200),q,.6)
    if i%4==2:add(dr,snap(),q,.8)
for q,m0 in((0,33),(2,32),(V['yet'],33)):add(mu,saw(hz(m0),1.2,260)*np.exp(-np.arange(int(1.2*SR))/SR*1.6),q,.6)
CH=[(33,[57,60,64,67]),(29,[53,57,60,64]),(36,[55,60,64,67]),(31,[55,59,62,65])]     # Am7 F C G, laid-back groove
def groove(a,z,B=.5):
    b=0
    while a+b*B<z-.05:
        t=a+b*B;r,q=CH[(b//4)%4];add(dr,kick(),t,.95 if b%4 in(0,2) else .0)
        if b%4 in(0,):add(dr,kick(),t+B*1.5,.6)
        if b%2:add(dr,snap(),t,1.3);add(dr,lp(nz(.2,18),4500),t,.9)
        for k in range(4):add(dr,nz(.035,120),t+k*B/4+(.018 if k%2 else 0),[.30,.12,.36,.14][k])
        bs=saw(hz(r),.30,330)*np.exp(-np.arange(int(.30*SR))/SR*5)
        for o,g in((0,1),(.75,.7)) if b%2==0 else ((.5,.8),):add(mu,bs,t+o*B,g*.8)
        if b%4 in(0,3):
            for m0 in q:add(mu,ep(hz(m0),.9),t+(B/2 if b%4==3 else 0),.15)
        add(mu,ep(hz(q[(b*3)%4]+12),.4),t+B/2,.12);b+=1
groove(V['mu'],V['rh']-.26);groove(V['pr'],V['END']-1.2)
for m0 in(33,57,60,64,69):add(mu,ep(hz(m0),1.2),V['END']-1.15,.25)
for t,g in((0,.7),(V['circ'],.7),(V['yet'],.7),(V['name'],1.1),(V['rh'],1.2),(V['pay'],.9),(V['ct'],.8)):add(fx,boom(),t,g*.5)
add(fx,riser(.9),V['pr']-.95,.45)
sw=nz(.3,0)*np.sin(np.linspace(0,np.pi,int(.3*SR)))**2;add(fx,lp(sw,3500),V['rh']-.27,1.6)          # finger swipe
u=np.arange(int(.28*SR))/SR;add(fx,np.sin(2*np.pi*np.cumsum(700*np.exp(-u*9)+60)/SR)*np.exp(-u*5),V['rh']-.05,.5)   # tape stop
X={k:rd(A+k+'.mp3') for k in('whoosh-short','impact-bass-2','pop','ping','chime','sparkle')}
for k in X:X[k]=X[k]/np.abs(X[k]).max()
def tick(t0,d,c):                                   # odometer clicks, slowing down
    for i in range(c):add(fx,nz(.02,260),t0+d*(1-(1-i/c)**.5),.55)
tick(7.3,2.4,34);tick(11.15,.9,16);tick(14.35,.75,14);tick(17.15,.75,14)
for k in('h2','yet','mu','reg','fee','int','int2','pr','fi','fr','sv','ct'):add(fx,X['whoosh-short'],V[k]-.13,.2)
for k in('circ','name','p1','p2','p3','pay'):add(fx,X['impact-bass-2'],V[k],.33)
for t in(V['ili'],V['red'],V['we'],V['dont'],V['look'],V['mo']+.05,V['mo']+.6,V['f1'],V['f2'],V['f2']+.42,V['f3'],V['f4'],V['sv'],V['sv2'],V['brand']):add(fx,X['pop'],t,.2)
sc=lp(nz(.4,0),4000)*(.5+.5*np.sin(np.arange(int(.4*SR))/SR*2*np.pi*9));add(fx,sc,V['circ']+.12,.7);add(fx,sc,V['h2']+.1,.6)       # marker scribble
add(fx,X['chime'],V['name']+.05,.22)
v=np.zeros(n);d=np.zeros(n)
def cut(f,a,z):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f+'.mp3','-af',f'atrim={a}:{z},asetpts=PTS-STARTPTS,atempo={SP}','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).astype(float)
for nm,f,a,z in SEG:
    x=cut(f,a,z);x=x*(.1/np.sqrt(np.mean(x[np.abs(x)>1e-3]**2)));k=int(.01*SR);r=np.linspace(0,1,k);x[:k]*=r;x[-k:]*=r[::-1];add(v,x,T[nm]);d[int(max(0,T[nm]-.05)*SR):int((T[nm]+len(x)/SR)*SR)]=1
k=int(.2*SR);cs=np.cumsum(np.r_[0,np.pad(d,(k//2,k-k//2),mode='edge')]);d=((cs[k:]-cs[:-k])/k)[:n]
rm=lambda x:np.sqrt(np.mean(x[np.abs(x)>1e-4]**2))
v*=.16/rm(v);bed=dr*.8+mu;bed*=.16/rm(bed);fx/=np.abs(fx).max()
x=v+bed*(.72*(1-d)+.24*d)+fx*(.55*(1-d)+.3*d);x[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))
np.stack([x,x],1).astype('f4').tofile('m.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','m.f32','-af','acompressor=threshold=-14dB:ratio=2.5:attack=8:release=120,loudnorm=I=-14:TP=-1.5:LRA=9','-ar',str(SR),'mix.wav'],check=True)
