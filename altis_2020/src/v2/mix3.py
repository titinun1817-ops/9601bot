import numpy as np,subprocess,sys
sys.argv=['x','0']
src=open('mix.py').read().rsplit('go(int',1)[0];exec(src)
from voice3 import V,END
B=.5;n=int(END*SR);rng=np.random.default_rng(5)
def saw(f,d):
    t=np.arange(int(d*SR))/SR;o=0
    for c in(-9,-4,4,9):
        g=f*2**(c/1200);p=rng.random()*6.28;o=o+sum(np.sin(2*np.pi*g*k*t+p*k)/k*np.exp(-k*.05) for k in range(1,int(min(26,6500/g))))
    return o/4
def rev(x,d=1.6,w=.3):
    h=rng.standard_normal(int(d*SR))*np.exp(-np.arange(int(d*SR))/SR*3.6);m=len(x)+len(h);k=1<<int(np.ceil(np.log2(m)));y=np.fft.irfft(np.fft.rfft(x,k)*np.fft.rfft(h,k),k)[:len(x)];return x+y/np.abs(y).max()*np.abs(x).max()*w
def lp(x,a):
    k=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(k/(1+(f/a)**4)**.5,len(x))
def boom():t=np.arange(int(2.2*SR))/SR;return np.sin(2*np.pi*np.cumsum(34+75*np.exp(-t*14))/SR)*np.exp(-t*2.1)+lp(rng.standard_normal(len(t)),900)*np.exp(-t*7)*.8
def riser(d):
    t=np.arange(int(d*SR))/SR;x=rng.standard_normal(len(t));x=np.diff(x,prepend=0)*.6;return (x*(t/d)**2.6+.35*np.sin(2*np.pi*np.cumsum(180*2**(t/d*2.6))/SR)*(t/d)**2)*np.minimum(1,(d-t)/.02)
dr,pd,bs,fxb=[np.zeros(n+3*SR) for _ in range(4)]
CH=[[57,60,64,69],[53,57,60,65],[48,55,60,64],[55,59,62,67]]
BREAK=[(14.0,15.0),(0,1.4)]         # drums drop out before the big hits
for b in range(int(24.5/B)+7):
    t=b*B;q=CH[int(t//2)%4];br=any(a<=t<z for a,z in BREAK)
    if t>=27.5:break
    if not br:
        add(dr,kick(),t,.95)
        if b%2:add(dr,nz(.24,17),t,1.05);add(dr,lp(nz(.2,14),2500),t,1.2)
        for k in range(4):add(dr,nz(.045,100),t+k*B/4,[.12,.2,.42,.2][k])
    for k in range(4):
        if k:add(bs,tone(hz(q[0]-24),.13,9,[(1,1),(2,.5),(3,.35),(4,.2)]),t+k*B/4,.62)
    for k in range(2):add(pd,tone(hz(q[(b*2+k)%4]+12),.45,8,PL),t+k*B/2,.32)
for t in np.arange(0,28,2):
    q=CH[int(t//2)%4];x=sum(saw(hz(m),2.0) for m in q)+.8*saw(hz(q[0]-12),2.0);u=np.arange(len(x))/SR
    g=1-.72*np.exp(-((u%.5))*9) if t>=2 and t!=14 else .7                 # sidechain pump
    x=x*g*np.minimum(1,u/.01)*np.minimum(1,(2-u)/.02);add(pd,lp(x,1300 if t<2 or t==14 else 4200),t,.20)
for i in range(16):add(dr,nz(.1,30),12+i*.125 if i<12 else 13.5+(i-12)*.0625,.12+.035*i)       # snare roll
for t,g in((0,.55),(1.36,.8),(3,.7),(4.5,1),(7.5,.6),(10.5,.8),(15.03,1.35),(21.95,.8),(24.5,1.2)):add(fxb,boom(),t,g)
for t,d,g in((0,1.36,.4),(3.2,1.3,.5),(12.6,2.35,.75),(23.1,1.4,.6)):add(fxb,riser(d),t,g)
mu=rev(dr*.9+pd,1.5,.12)+bs*.5
mu=mu[:n];mu[int(14.86*SR):int(15.03*SR)]*=.08   # breath right before the promo hit
q=[45,57,64,69,72];[add(mu,saw(hz(x),1.6)*np.exp(-np.arange(int(1.6*SR))/SR*2),27.5-.5,.12) for x in q]
mu/=np.abs(mu).max();fxb=fxb[:n]/np.abs(fxb).max()
v=rd('vo3.wav')[:n];v=np.pad(v,(0,n-len(v)));d=np.zeros(n)
for t,_,a,z in V:d[int(max(0,t-.05)*SR):int((t+z-a)*SR)]=1
k=int(.22*SR);cs=np.cumsum(np.concatenate([[0],np.pad(d,(k//2,k-k//2),mode='edge')]));d=(cs[k:]-cs[:-k])[:n]/k
s=np.zeros(n);X={k:rd(A+k+'.mp3') for k in('whoosh-short','whoosh-cinematic','impact-bass-1','impact-bass-2','pop','chime','sparkle','ping')}
for x in X.values():x/=np.abs(x).max()
for t in(3,7.5,14,17,19):add(s,X['whoosh-short'],t-.16,.3)
for t in(10.3,24.3):add(s,X['whoosh-cinematic'],t-.1,.3)
for t in(1.36,4.55,5.5,21.95):add(s,X['impact-bass-2'],t,.42)
for t in(3.87,10.75,15.03,24.5):add(s,X['impact-bass-1'],t,.6 if t==15.03 else .42)
for t in(7.85,8.0,8.35,8.75,9.0,9.2):add(s,X['ping'],t,.10)
for t in(.72,11.5,12.25,13.0,15.53,17.36,17.72,20.2,25.1):add(s,X['pop'],t,.24)
for t in(17.4,24.7):add(s,X['sparkle'],t,.2)
add(s,X['chime'],8.62,.22)
x=v*1.0+mu*(.40*(1-d)+.105*d)+fxb*(.62*(1-d)+.26*d)+s*(1-.35*d)
np.stack([x,x],1).astype('f4').tofile('m3.f32')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','m3.f32','-af','acompressor=threshold=-14dB:ratio=2.5:attack=8:release=120,loudnorm=I=-14:TP=-1.5:LRA=9','-ar',str(SR),'mix3.wav'],check=True)
