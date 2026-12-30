# python3 mix.py <car> <vo.mp3> <out.wav>   VO sped 1.1x at +0.1 s, 120 BPM bed, SFX on the cues in cars.js
import sys,json,subprocess,wave,numpy as np
car,vo,out=sys.argv[1:4];sr=48000
C=json.loads(subprocess.check_output(['node','-e',f"console.log(JSON.stringify(require('./cars.js').CARS['{car}']))"]))
T=lambda r:r/1.1+.1
D=C['end'];N=int(D*sr);rg=np.random.default_rng(int(car));t_=lambda d:np.arange(int(d*sr))/sr
def put(b,x,t,g=1):
  i=max(0,int(t*sr))
  if i<N:x=x[:N-i];b[i:i+len(x)]+=x*g
f=lambda m:440*2**((m-69)/12)
def kick():t=t_(.3);return np.sin(2*np.pi*np.cumsum(48+110*np.exp(-t*32))/sr)*np.exp(-t*10)
def clap():t=t_(.18);return np.diff(rg.standard_normal(len(t)),prepend=0)*np.exp(-t*26)*.35
def hat():t=t_(.05);return np.diff(rg.standard_normal(len(t)),prepend=0)*np.exp(-t*90)*.2
def saw(F,t,k=8,p=1.4):return sum(np.sin(2*np.pi*F*h*t)/h**p for h in range(1,k))
def bass(m):t=t_(.24);return saw(f(m),t,5)*np.exp(-t*7)*np.minimum(1,t/.004)
def stab(ch,d):t=t_(d);return sum(saw(f(m)*x,t) for m in ch for x in(1,1.006))*np.exp(-t*(5/d/2))*np.minimum(1,t/.006)/6
# progression, bass pattern (8ths), stab positions (beats) differ per car
P={'493':([(45,(69,72,76)),(41,(65,69,72)),(48,(67,72,76)),(43,(67,71,74))],[0,1,0,1,0,1,0,1],[0,1.5,3]),
 '9950':([(48,(67,72,76)),(43,(67,71,74)),(45,(69,72,76)),(41,(65,69,72))],[1,0,1,1,0,1,1,0],[.5,1.5,2.5,3.5]),
 '1701':([(40,(64,67,71)),(48,(64,67,72)),(43,(62,67,71)),(38,(62,66,69))],[1,0,0,1,0,0,1,0],[0,.75,1.5,2.5])}[car]
bed=np.zeros(N)
for bar in range(int(D/2)+1):
  r,ch=P[0][bar%4];t0=bar*2
  for q in range(4):
    put(bed,kick(),t0+q*.5,.8)
    if q%2:put(bed,clap(),t0+q*.5,.6)
    put(bed,hat(),t0+q*.5+.25,.7)
  for i,on in enumerate(P[1]):
    if on:put(bed,bass(r),t0+i*.25,.3)
  for b in P[2]:put(bed,stab(ch,.4),t0+b*.5,.14)
fx=np.zeros(N)
def whoosh(d=.34):
  t=t_(d);x=rg.standard_normal(len(t));y=np.zeros_like(x);z=0
  for i in range(len(x)):z+=(.04+.3*(i/len(x))**2)*(x[i]-z);y[i]=z
  return y*np.sin(np.pi*t/d)**1.5
def pop(F=560):t=t_(.12);return np.sin(2*np.pi*(F*t+F*6.6*t**3))*np.exp(-t*30)
def hit():t=t_(.5);return np.sin(2*np.pi*np.cumsum(58+80*np.exp(-t*20))/sr)*np.exp(-t*7)+.25*rg.standard_normal(len(t))*np.exp(-t*35)
def ding(m):t=t_(.8);return sum(a*np.sin(2*np.pi*f(m)*k*t)*np.exp(-t*q) for k,a,q in((1,1,6),(2.01,.4,9),(3.9,.15,14)))
w=whoosh()
for s in C['shots'][1:]:put(fx,w,T(s[0])-.2,.8)
for c in C['hook']+C['caps']+C.get('extra',[]):
  for x,a in((c[2],c[3]),(c[4],c[5]),(c[6],c[7])):
    if x:put(fx,pop(),T(a),.3)
def tick(a,d,n=8):
  for k in range(n):put(fx,pop(900),a+d*(k/n)**1.6,.07)
tick(T(C['price'][3])-.25,.6);put(fx,hit(),T(C['price'][3])+.3,.45)
tick(T(C['down'][6]),.45);put(fx,hit(),T(C['down'][6])+.4,.9)        # focal
for i,a in enumerate(C['free'][3]):put(fx,ding(84+2*i),T(a)+.05,.14);put(fx,pop(),T(a),.2)
for a in C['war'][3:8]:put(fx,pop(640),T(a),.25)
put(fx,hit(),T(C['cta']),.5);put(fx,pop(700),T(C['cta'])+.38,.35);put(fx,ding(91),T(C['cta'])+.5,.12)
v=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',vo,'-af','highpass=f=70,atempo=1.1','-ar',str(sr),'-ac','1','-f','f32le','-']),np.float32).astype(float)
V=np.zeros(N);put(V,v,.1);e=np.sqrt(np.convolve(V**2,np.ones(4800)/4800,'same'));duck=1-.5*np.clip(e/.05,0,1);duck=np.convolve(duck,np.ones(7200)/7200,'same')
V*=.115/np.sqrt((v**2).mean());bed*=.075/np.sqrt((bed**2).mean())
m=V+bed*duck+fx*.38;n=int(.4*sr);m[-n:]*=np.linspace(1,0,n);m=np.tanh(m*1.5)/1.5;m*=.89/abs(m).max()
a=slice(sr*5,sr*12);r=lambda x:20*np.log10(np.sqrt((x[a]**2).mean()));print(car,'vo ends %.2f of %.2f'%(.1+len(v)/sr,D),'vo-bed %.1f dB'%(r(V)-r(bed*duck)))
o=wave.open(out,'w');o.setnchannels(2);o.setsampwidth(2);o.setframerate(sr);o.writeframes((np.stack([m,m],1)*32767).astype('<i2').tobytes())
