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
import json,os
S=int(os.environ.get('S','1'));V=json.loads(open(f'tl{S}.js').read().split('=',1)[1].split(',AM=')[0])
dr,mu,fx=[np.zeros(n) for _ in range(3)]
def saw(f,d,cut):
    t=np.arange(int(d*SR))/SR;o=0
    for c in(-8,0,8):
        g=f*2**(c/1200);o=o+sum(np.sin(2*np.pi*g*k*t+k*c)/k/(1+(g*k/cut)**2) for k in range(1,int(min(30,9000/g))))
    return o/3

def ep(f,d=.9):t=np.arange(int(d*SR))/SR;return (np.sin(2*np.pi*f*t+1.6*np.exp(-t*6)*np.sin(2*np.pi*f*2*t))+.3*np.sin(2*np.pi*f*3*t)*np.exp(-t*8))*np.exp(-t*3.2)*np.minimum(1,t/.004)
def snap():return lp(nz(.16,34),5200)*2.2
# cute ukulele + glockenspiel + claps
def uk(f,d=.32):
    t=np.arange(int(d*SR))/SR;return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(7+3.5*k))/k**1.1 for k in range(1,7))*np.minimum(1,t/.002)*.6
def gl(f,d=.7):t=np.arange(int(d*SR))/SR;return (np.sin(2*np.pi*f*t)*np.exp(-t*6)+.35*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*12))*np.minimum(1,t/.001)
def strum(q,t,g):
    for j,m0 in enumerate(q):add(mu,uk(hz(m0)),t+j*.011,g)
CH=[(36,[60,64,67,72]),(33,[57,60,64,69]),(29,[57,60,65,69]),(31,[59,62,67,71])]
ML=[76,79,84,79,76,None,79,None, 81,84,88,84,81,None,76,None, 77,81,84,81,77,None,81,None, 79,83,86,83,79,None,74,None]
def groove(a,z,B=.5,o=0):
    i=0
    while a+i*B/2<z-.04:
        b=i//2;t=a+i*B/2+(.03 if i%2 else 0);r,q=CH[((b//4)+o)%4]
        if i%2==0:
            if b%2==0:add(dr,kick(),t,.75)
            else:
                for e in(0,.012,.024):add(dr,lp(nz(.09,38),5200),t+e,.75)
            n0=r+12+(7 if b%4==2 else 0);add(mu,uk(hz(n0),.4),t,.55)
        else:strum(q[::1 if b%2 else -1],t,.17)
        if i%4==3:strum(q,t+B/4,.10)
        add(dr,nz(.03,150),t,.16 if i%2 else .1)
        m0=ML[(i+o*8)%32]
        if m0:add(mu,gl(hz(m0+12)),t,.11)
        i+=1
for i,m0 in enumerate([72,None,76,72,79,None,76,None]):   # tip-toe intro
    if m0 and i*.25<V['circ']+.6:add(mu,uk(hz(m0),.4),i*.25,.42)
def slide(f0,f1,d,g,t):
    u=np.arange(int(d*SR))/SR;f=f0*(f1/f0)**(u/d);add(fx,np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*u/d)**.6,t,g)
slide(420,980,.34,.16,V['circ']+.02)
groove(V['h2'],V['rh']-.42);groove(V['pr'],V['END']-1.0,o=0)
for j,m0 in enumerate((72,76,79,84,88,96)):add(mu,gl(hz(m0),1.1),V['END']-.98+j*.07,.2)
def boing(t,g=.2):
    u=np.arange(int(.32*SR))/SR;f=190+170*u/.32+38*np.sin(2*np.pi*19*u)*np.exp(-5*u);add(fx,np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-u*7),t,g)
def horn(t,d=.13,g=.16):
    u=np.arange(int(d*SR))/SR;w=lp(sum(np.sign(np.sin(2*np.pi*f*u)) for f in(415,523)),2600)*np.minimum(1,u/.006)*np.minimum(1,(d-u)/.02);add(fx,w,t,g)
horn(V['rh']-.12,.09);horn(V['END']-1.75,.1,.10);horn(V['END']-1.58,.16,.10)
def rustle(t,g=.5):   # paper sheet sliding in, with small crackles
    d=.36;u=np.arange(int(d*SR))/SR;x=nz(d,0)*np.sin(np.pi*u/d)**1.5;e=np.repeat(rng.random(len(u)//400+1)**3,400)[:len(u)];add(fx,(x-lp(x,1500))*(.35+1.6*e),t,g)
for k in('h2','me','reg','rh','pr','fi','fr','ct'):rustle(V[k]-.2)
for t in(V['yet'],V['red'],V['name'],V['p1'],V['pay'],V['f1'],V['f2'],V['f3'],V['f4'],V['sv'],V['sv2'],V['brand']):boing(t,.17)
u=np.arange(int(.3*SR))/SR
sw=nz(.3,0)*np.sin(np.linspace(0,np.pi,int(.3*SR)))**2;add(fx,lp(sw,3500),V['rh']-.42,1.4)
for t,g in((V['rh'],.7),(V['p1'],.4)):add(fx,boom(),t,g*.5)

X={k:rd(A+k+'.mp3') for k in('whoosh-short','impact-bass-2','pop','ping','chime','sparkle')}
for k in X:X[k]=X[k]/np.abs(X[k]).max()
def tick(t0,d,c):                                   # odometer clicks, slowing down
    for i in range(c):add(fx,nz(.02,260),t0+d*(1-(1-i/c)**.5),.55)
tick(V['pr']+.15,V['p1']-V['pr']-.2,12);tick(V['fi']+.15,V['pay']-V['fi']-.2,12)
for k in('h2','yet','mu','reg','fee','me','look','pr','fi','fr','sv','ct'):add(fx,X['whoosh-short'],V[k]-.13,.2)
for t in(V['ili'],V['red'],V['we'],V['dont'],V['look'],V['f1'],V['f2'],V['f3'],V['f4'],V['sv'],V['sv2'],V['brand']):add(fx,X['pop'],t,.12)
add(fx,X['pop'],V['circ'],.3)
add(fx,X['chime'],V['name']+.05,.22)
v=np.fromfile(f'voice{S}.f32','f4').astype(float)[:n];d=np.zeros(n);d[int(.03*SR):int(np.nonzero(np.abs(v)>1e-3)[0][-1])]=1
k=int(.2*SR);cs=np.cumsum(np.r_[0,np.pad(d,(k//2,k-k//2),mode='edge')]);d=((cs[k:]-cs[:-k])/k)[:n]
rm=lambda x:np.sqrt(np.mean(x[np.abs(x)>1e-4]**2))
v*=.16/rm(v);bed=dr*.8+mu;bed*=.16/rm(bed);fx/=np.abs(fx).max()
x=v+bed*(.72*(1-d)+.24*d)+fx*(.55*(1-d)+.3*d);x[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))
np.stack([x,x],1).astype('f4').tofile(f'm{S}.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i',f'm{S}.f32','-af','acompressor=threshold=-14dB:ratio=2.5:attack=8:release=120,loudnorm=I=-14:TP=-1.5:LRA=9','-ar',str(SR),f'mix{S}.wav'],check=True)
