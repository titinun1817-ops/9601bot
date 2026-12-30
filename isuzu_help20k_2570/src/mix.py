# voice + synth 120 BPM beat + SFX -> $WORK/w/mix.wav ; the drop lands on "20,000" at 9.86 s
import numpy as np,subprocess,os,wave
from scipy.signal import butter,sosfilt
W=os.environ['WORK']+'/w/';V3=os.environ.get('V')=='3';V4=os.environ.get('V')=='4';SOFT=os.environ.get('V') in('2','3','4');R=48000;N=20*R;rng=np.random.default_rng(7)
vo=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','vo.mp3','-af','highpass=80,loudnorm=I=-15:TP=-2','-f','s16le','-ac','1','-ar',str(R),'-'],capture_output=True,check=True).stdout,np.int16)/32768
v=np.zeros(N);v[:min(N,len(vo))]=vo[:N]
m=np.zeros(N);fx=np.zeros(N)
def add(b,t,x,g=1):
    i=int(t*R)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];b[i:i+len(x)]+=g*x
T=lambda d:np.arange(int(d*R))/R
def filt(x,f,k):return sosfilt(butter(2,f,k,fs=R,output='sos'),x)
t=T(.3);kick=np.sin(2*np.pi*(48*t+110/28*(1-np.exp(-28*t))))*np.exp(-t*13)
t=T(.2);clap=filt(rng.normal(size=len(t)),[900,5000],'band')*np.exp(-t*24)
t=T(.06);hat=filt(rng.normal(size=len(t)),7000,'high')*np.exp(-t*75)
B=.5;D=9.86;t0=D-20*B
def saw(f,d):
    t=T(d);return sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,9))
roots=[55,43.65,65.41,49]
k=0
while t0+k*B<19.4:
    b=t0+k*B;hook=b<D-.01;brk=D-1.01<b<D-.01
    if not brk:
        add(m,b,kick,.85 if not hook else .6)
        if k%2:add(m,b,clap,.35)
        add(m,b+B/2,hat,.22);add(m,b+B/4,hat,.1);add(m,b+3*B/4,hat,.1)
    else:
        for j in range(4):add(m,b+j*B/4,clap,.12+.1*(j/4+(b>D-.6)))
    f=roots[(k//4)%4]
    for j in range(2):
        d=.22;x=filt(saw(f*(1 if j==0 else 2),d),420,'low')*np.exp(-T(d)*7);add(m,b+j*B/2+.02,x,.32)
    if k%4==0:
        d=2.0;t=T(d);x=sum(saw(f*r*(1+e),d) for r in(4,6,9.514 if f in(55,) else 10.08) for e in(-.003,.003));x=filt(x,1700,'low')*np.minimum(1,t/.05)*np.exp(-t*.7);add(m,b,x,.035)
    k+=1
def whoosh(d=.4):
    x=filt(rng.normal(size=int(d*R)),[500,3800],'band');return x*np.sin(np.pi*np.linspace(0,1,len(x)))**2
def boom():
    t=T(.8);return np.sin(2*np.pi*(38*t+5*(1-np.exp(-18*t))))*np.exp(-t*5)+.25*filt(rng.normal(size=len(t)),1500,'low')*np.exp(-t*11)
def pop():
    t=T(.09);return np.sin(2*np.pi*(500*t+2600*t*t))*np.exp(-t*30)
for c in(3.1,4.35,6.05,8.55,10.85,13,15.9):add(fx,c-.14,whoosh(),.16 if SOFT else .4)
for c,g in((1,.6),(3.64,.55),(4.56,.6),(9.86,1),(13.06,.55),(14.88,.7),(15.92,.6)):add(fx,c,boom(),g*(.3 if SOFT else 1))
for c in(() if V3 or V4 else (1.42,5.1,6.95,7.2,10.3,12.05,14.26,16.85)):add(fx,c,pop(),.3)
for c in ([] if V3 or V4 else np.arange(8.95,9.8,.055)):add(fx,c,pop()[:1500],.13)
t=T(.95);add(fx,8.9,filt(rng.normal(size=len(t)),1800,'high')*(t/.95)**2,.16)
if V3: # one sound per motion, same times as ov3.html
    def tick(f=1900,k=90):
        t=T(.05);return np.sin(2*np.pi*f*t)*np.exp(-t*k)
    def slide(a,b,d):
        t=T(d);return np.sin(2*np.pi*(a*t+(b-a)*t*t/2/d))*np.sin(np.pi*t/d)
    for n in range(1,7):add(fx,.2+.8*(1-(1-n/7)**.5),tick(),.3)              # odometer
    for i in range(4):add(fx,1.42+i*.1,tick(620*1.19**i,28),.3)               # climb
    add(fx,3.72,tick(300,30),.4);add(fx,4.18,slide(620,170,.28),.2)           # hangs, falls
    add(fx,4.5,slide(220,660,.3),.22)                                        # lifted
    for i in range(7):add(fx,5.08+i*.055,tick(520+70*i,30),.2)                # stand up
    for c in(7.1,7.84):add(fx,c,whoosh(.22),.45)                              # flip
    add(fx,9.24,whoosh(.2),.5)                                                # instant
    for c in np.arange(8.95,9.42,.05):add(fx,c,tick(1500),.14)
    for i,c in enumerate((9.42,9.54,9.65,9.76)):add(fx,c,tick(700+120*i,35),.45) # lock
    for f in(1318,1661,1976):add(fx,9.86,tick(f,7),.16)
    for c in(12.12,12.34):add(fx,c,tick(420,30),.35)                          # nod
    for i,f in enumerate((1318,1976)):add(fx,12.5+i*.08,tick(f,14),.2)        # check
    add(fx,14.7,whoosh(.36),.5)                                               # handed over
    for i in range(9):add(fx,16+i*.085,tick(2300,140),.3)                     # typing
    for h in(17.4,18.4,19.4):add(fx,h,tick(1568,18),.13);add(fx,h+.09,tick(2093,16),.13)
if V4: # heavy plates: air as they turn, a soft metal clunk as they land, a shimmer when light crosses the gold (times = ov4.html)
    def clunk(f=210):
        t=T(.45);return (np.sin(2*np.pi*f*t)*np.exp(-t*16)+.35*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*20)+.18*np.sin(2*np.pi*f*5.4*t)*np.exp(-t*26))
    def shim():
        t=T(.7);return sum(np.sin(2*np.pi*f*t+k)*np.exp(-t*(5+k)) for k,f in enumerate((2093,2637,3136,4186)))*np.minimum(1,t/.05)/4
    for c,d in((.36,.7),(3.4,.25),(4.38,.3),(5.04,.3),(6.04,.25),(6.9,.35),(7.76,.3),(8.58,.25),(8.9,.55),(11.94,.35),(13.1,.3),(14.72,.35),(15.86,.3)):add(fx,c,whoosh(d),.4)
    for c,g,f in((1.08,.6,210),(3.64,.5,120),(4.3,.55,95),(4.6,.45,190),(5.26,.5,210),(6.26,.35,150),(7.28,.45,190),(7.98,.55,210),(12.18,.5,210),(13.34,.45,210),(14.4,.35,190),(15.02,.6,230),(16.08,.55,190),(17.45,.3,240),(19.45,.3,240)):add(fx,c,clunk(f),g)
    for i,c in enumerate((9.42,9.53,9.64,9.75)):add(fx,c,clunk(260+30*i),.4)
    add(fx,9.86,clunk(170),.9)
    for c in(1.12,5.42,8.1,9.9,12.4,13.5,15.2,16.5):add(fx,c,shim(),.3 if c==9.9 else .16)
env=np.convolve(np.abs(v),np.ones(4800)/4800,'same');duck=1-.62*np.clip(env/.05,0,1)
if SOFT:m=filt(m,5200,'low')*.85
x=1.05*v+.5*m*duck+.42*fx*(.55+.45*duck)
x[-int(.6*R):]*=np.linspace(1,0,int(.6*R));x=np.tanh(x*.9)
w=wave.open(W+(f"mix{os.environ['V']}.wav" if SOFT else 'mix.wav'),'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((x/abs(x).max()*.9*32767).astype(np.int16).tobytes())
