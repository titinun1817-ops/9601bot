import numpy as np,scipy.io.wavfile as w,scipy.signal as sg
S=48000;D=28.0;N=int(S*D);rng=np.random.default_rng(1)
mus=np.zeros(N);sfx=np.zeros(N)
def add(b,t,x,g=1.):
    i=int(t*S)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];b[i:i+len(x)]+=x*g
T=lambda d:np.arange(int(d*S))/S
f=lambda m:440*2**((m-69)/12)
def bell(m,d=1.1):
    t=T(d);h=f(m);return sum(a*np.sin(2*np.pi*h*r*t)*np.exp(-t*k) for r,a,k in[(1,1,4),(2,.5,6),(3.01,.28,9),(5.4,.12,16)])*np.minimum(1,t/.002)
def noise(d,lo,hi):
    x=rng.standard_normal(int(d*S));return sg.sosfilt(sg.butter(3,[lo,hi],'band',fs=S,output='sos'),x)
def jing(d=.13):t=T(d);return (noise(d,5500,13000)+.4*sum(np.sin(2*np.pi*q*t) for q in(6100,7350,8900)))*np.exp(-t*32)
def kick():t=T(.3);return np.sin(2*np.pi*(48*t+16*(1-np.exp(-t*30))/3))*np.exp(-t*11)
def clap():t=T(.16);return noise(.16,900,5000)*np.exp(-t*28)
def pluck(m,d=.32):t=T(d);return sg.sosfilt(sg.butter(2,1600,fs=S,output='sos'),sg.sawtooth(2*np.pi*f(m)*t))*np.exp(-t*9)
b=.5
E,G,C,Dn,F=76,79,72,74,77
mel=[(E,1),(E,1),(E,2),(E,1),(E,1),(E,2),(E,1),(G,1),(C,1.5),(Dn,.5),(E,4),(F,1),(F,1),(F,1.5),(F,.5),(F,1),(E,1),(E,1),(E,.5),(E,.5),(E,1),(Dn,1),(Dn,1),(E,1),(Dn,2),(G,2),
(F,1),(F,1),(F,1.5),(F,.5),(F,1),(E,1),(E,1),(E,.5),(E,.5),(G,1),(G,1),(F,1),(Dn,1),(C,4),(E,1),(E,1),(E,2),(E,1),(G,1),(C,1.5),(Dn,.5),(E,3)]
p=0
for m,d in mel:
    add(mus,p*b,bell(m),.34);add(mus,p*b,bell(m+12),.10);p+=d
ch=['C','C','C','C','F','C','D','G','F','C','G','C','C','F','C'];R={'C':(48,[60,64,67]),'F':(41,[60,65,69]),'D':(50,[62,66,69]),'G':(43,[59,62,67])}
for i,c in enumerate(ch):
    r,tr=R[c]
    for q in range(4):
        t=(i*4+q)*b
        add(mus,t,pluck(r if q%2==0 else r+7),.34)
        for n in tr:add(mus,t+.25,pluck(n,.2),.10)
        for e in range(2):add(mus,t+e*.25,jing(),.10 if e==0 else .06)
        if t>=1.25: add(mus,t,kick(),.55 if t>=15 else .4)
        if q%2 and t>=4.5:add(mus,t,clap(),.22)
def whoosh(d=.42):
    t=T(d);x=rng.standard_normal(len(t));e=np.sin(np.pi*t/d)**2;y=sg.sosfilt(sg.butter(2,[500,3500],'band',fs=S,output='sos'),x);return y*e
def popf(a=420):t=T(.11);return np.sin(2*np.pi*(a*t+a*4*t*t))*np.exp(-t*30)
def boom():t=T(.9);return np.sin(2*np.pi*(42*t+8*(1-np.exp(-t*18))))*np.exp(-t*4.5)+.35*noise(.9,200,4000)*np.exp(-t*20)
def spark(d=.9):
    y=np.zeros(int(1.4*S))
    for i in range(12):
        z=bell(88+int(rng.integers(0,14)),.4);k=int(i*d/12*S);y[k:k+len(z)]+=z*.25
    return y
def boing():t=T(.45);return np.sin(2*np.pi*(190*t+18*np.sin(2*np.pi*9*t)/9*np.exp(-t*4)*3))*np.exp(-t*7)
def riser(d=1.4):t=T(d);return sg.sosfilt(sg.butter(2,1200,'high',fs=S,output='sos'),rng.standard_normal(len(t)))*(t/d)**3
def thud():t=T(.35);return np.sin(2*np.pi*(70*t+10*(1-np.exp(-t*25))))*np.exp(-t*13)+.25*noise(.35,300,2500)*np.exp(-t*45)
def horn():t=T(.5);return sum(np.sign(np.sin(2*np.pi*h*t))*.3 for h in(370,466))*np.minimum(1,t/.02)*np.minimum(1,(.5-t)/.05)
def frost():t=T(1.6);return sg.sosfilt(sg.butter(2,3500,'high',fs=S,output='sos'),rng.standard_normal(len(t)))*np.minimum(1,t/.1)*np.exp(-t*2.2)
def engine(d):
    t=T(d);n=sg.sosfilt(sg.butter(2,[60,260],'band',fs=S,output='sos'),rng.standard_normal(len(t)));return (n*1.2+.25*np.sin(2*np.pi*58*t+2*np.sin(2*np.pi*3*t)))*np.minimum(1,t/.2)*np.minimum(1,(d-t)/.3)
def rain(d):
    t=T(d);return sg.sosfilt(sg.butter(2,[1800,9000],'band',fs=S,output='sos'),rng.standard_normal(len(t)))*np.minimum(1,t/.25)*np.minimum(1,(d-t)/.25)
for c in(6.65,11.2,16.7,20.95):add(sfx,c-.2,whoosh(),.55)
add(sfx,0,engine(11.1),.10);h=sg.sosfilt(sg.butter(2,1800,fs=S,output='sos'),horn());add(sfx,6.02,h[:int(.14*S)],.28);add(sfx,6.24,h[:int(.24*S)],.28)
add(sfx,1.9,boing(),.4);add(sfx,2.3,popf(520),.4);add(sfx,4.72,boom(),.4);add(sfx,5.85,popf(450),.4)
add(sfx,6.95,thud(),.45);add(sfx,7.05,boom(),.3);add(sfx,8.2,popf(420),.5);add(sfx,9.7,boing(),.3);add(sfx,10.5,popf(560),.35)
add(sfx,11.4,popf(420),.4)
for i,t in enumerate((11.45,12.05,12.65,13.25)):add(sfx,t,whoosh(.4),.28);add(sfx,t+.5,thud(),.55);add(sfx,t+.5,popf(400+70*i),.25)
add(sfx,13.0,boom(),.25);add(sfx,13.95,boing(),.45);add(sfx,14.25,boom(),.9);add(sfx,14.25,spark(),.45);add(sfx,14.9,popf(520),.35)
add(sfx,16.95,boom(),.35);add(sfx,17.94,popf(500),.45);add(sfx,17.98,bell(88,.7),.2);add(sfx,18.66,popf(420),.45);add(sfx,18.8,rain(2.1),.22);add(sfx,19.95,spark(),.4);add(sfx,20.2,popf(560),.4)
add(sfx,21.0,popf(420),.35);add(sfx,21.05,boing(),.3);add(sfx,21.7,popf(480),.35);add(sfx,22.62,popf(520),.5);add(sfx,22.66,boom(),.35);add(sfx,23.75,boom(),.5);add(sfx,23.8,spark(),.4)
for i in range(4):add(sfx,25.4+i*.5,bell(84+3*i,.6),.14)
_,v=w.read('/tmp/claude-0/s/116196149655/scratchpad/nlr/vo2.wav');v=v/32768.;v=np.r_[v,np.zeros(max(0,N-len(v)))][:N]
v/=np.sqrt(np.mean(v[np.abs(v)>.02]**2))
env=sg.sosfiltfilt(sg.butter(1,5,fs=S,output='sos'),np.abs(v));duck=1-.55*np.clip(env/.6,0,1)
mus/=np.sqrt(np.mean(mus**2));sfx/=np.abs(sfx).max()
fade=np.ones(N);k=int(.6*S);fade[-k:]=np.linspace(1,0,k)
m=v*.16+(mus*.062*duck+sfx*.30*(1-.35*np.clip(env/.6,0,1)))*fade
print('voice/music dB',20*np.log10(.16/(.062*np.mean(duck[np.abs(v)>.3]))));m=np.tanh(m*1.1)
w.write('/tmp/claude-0/s/116196149655/scratchpad/nlr/mix2.wav',S,(np.c_[m,m]*.9*32767).astype(np.int16))
