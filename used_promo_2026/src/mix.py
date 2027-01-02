# python3 mix.py <car> <vo.mp3> <out.wav> [cute]   VO sped 1.1x at +0.1 s, 120 BPM bed, SFX on the cues in cars.js
import sys,json,subprocess,wave,numpy as np
car,vo,out=sys.argv[1:4];cute=sys.argv[4:]==['cute'];sr=48000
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
def uke(m,d=.55):   # plucked string (Karplus-Strong, one period per step)
  p=int(sr/f(m));x=np.convolve(rg.uniform(-1,1,p),np.ones(5)/5,'same');o=[]
  for _ in range(int(d*sr/p)):o.append(x);x=.4975*(x+np.roll(x,1))
  y=np.concatenate(o);return y*np.minimum(1,np.arange(len(y))[::-1]/600)
def glock(m,d=.9):t=t_(d);return sum(a*np.sin(2*np.pi*f(m)*k*t)*np.exp(-t*q) for k,a,q in((1,1,5),(2.76,.3,12),(5.4,.12,22)))*np.minimum(1,t/.002)
def shaker():t=t_(.07);return np.diff(rg.standard_normal(len(t)),prepend=0)*np.sin(np.pi*t/.07)*.12
def tok():t=t_(.09);return np.sin(2*np.pi*880*t)*np.exp(-t*60)
if cute:
  # major-key chords (uke voicing) + own little tune per car: (beat, midi)
  G,F_,Cc,Am,Dd,Em=(55,(67,71,74,79)),(53,(65,69,72,77)),(48,(67,72,76,79)),(45,(64,69,72,76)),(50,(66,69,74,78)),(52,(67,71,76,79))
  prog,strum,tune={'493':([Cc,Am,F_,G],[0,1,1.5,2.5,3],[[(0,84),(.5,88),(1,91),(2,88),(3,86)],[(0,84),(1,81),(1.5,84),(2,88)],[(0,89),(.5,88),(1,86),(2,84),(3,81)],[(0,83),(1,86),(2,91)]]),
   '9950':([G,Em,Cc,Dd],[0,.5,1.5,2,3,3.5],[[(0,86),(1,86),(1.5,88),(2,86),(3,83)],[(.5,83),(1,86),(2,79)],[(0,88),(1,88),(1.5,91),(2,88),(3,84)],[(0,86),(1,81),(2,86),(2.5,88),(3,90)]]),
   '1701':([F_,Cc,G,Am],[0,1,2,2.5,3.5],[[(0,93),(.75,89),(1.5,84),(3,86)],[(0,88),(.75,84),(1.5,79)],[(0,86),(.5,88),(1,91),(2.5,88)],[(0,84),(1,88),(2,93)]])}[car]
for bar in range(int(D/2)+1 if cute else 0):
  t0=bar*2;r,ch=prog[bar%4]
  for q in(0,2):put(bed,kick(),t0+q*.5,.35);put(bed,bass(r-12 if r>50 else r),t0+q*.5,.3)
  for q in(1,3):put(bed,clap(),t0+q*.5,.35);put(bed,tok(),t0+q*.5+.25,.08)
  for i in range(8):put(bed,shaker(),t0+i*.25,.8 if i%2 else .45)
  for b in strum:
    for i,m in enumerate(ch if b%1==0 else ch[::-1]):put(bed,uke(m),t0+b*.5+i*.011,.22)
  for b,m in tune[bar%4]:put(bed,glock(m),t0+b*.5,.13)
for bar in range(0 if cute else int(D/2)+1):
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
def boing():t=t_(.3);return np.sin(2*np.pi*np.cumsum(330+260*t/.3+60*np.sin(2*np.pi*16*t)*np.exp(-t*8))/sr)*np.exp(-t*9)*np.minimum(1,t/.004)
w=whoosh()
if cute:
  pop=lambda F=0:boing()*.8;hit=lambda:.6*kick()[:int(.3*sr)]+sum(np.pad(glock(m,.5),(int(i*.05*sr),0))[:int(.3*sr)] for i,m in enumerate((84,88,91,96)))*.35
  big={C['caps'][0][0],C['price'][0],C['free'][0],C['war'][0],C['cta']}
  for s in C['shots'][1:]:put(fx,w,T(s[0])-.22,.7) if s[0] in big else put(fx,boing(),T(s[0])-.02,.16)
else:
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
