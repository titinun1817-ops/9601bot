# Jingle Bells (public domain) bed at 120 BPM + SFX + VO -> mix.wav
import numpy as np,wave
sr=48000;D=33.6;N=int(D*sr);rg=np.random.default_rng(3)
def T(d):return np.arange(int(d*sr))/sr
def put(b,x,t,g=1):
  i=int(t*sr);
  if i>=N:return
  x=x[:N-i];b[i:i+len(x)]+=x*g
f=lambda m:440*2**((m-69)/12)
def bell(m,d=1.1):
  t=T(d);F=f(m);return sum(a*np.sin(2*np.pi*F*k*t)*np.exp(-t*q) for k,a,q in((1,1,4),(2,.45,6),(3.01,.25,9),(5.4,.12,16)))*np.minimum(1,t/.002)
def pluck(m,d=.35):
  t=T(d);F=f(m);return sum(np.sin(2*np.pi*F*k*t)/k**1.6 for k in(1,2,3,4))*np.exp(-t*9)*np.minimum(1,t/.003)
def bass(m,d=.42):
  t=T(d);F=f(m);return (np.sin(2*np.pi*F*t)+.35*np.sin(4*np.pi*F*t))*np.exp(-t*4.5)*np.minimum(1,t/.004)
def hp(x):return np.diff(np.diff(x,prepend=0),prepend=0)
def jing(d=.16):t=T(d);return hp(rg.standard_normal(len(t)))*np.exp(-t*26)*.25+sum(np.sin(2*np.pi*F*t) for F in(5200,6350,7480,8900))*np.exp(-t*24)*.12
def kick():t=T(.28);return np.sin(2*np.pi*(48*t+ (150-48)/28*(1-np.exp(-28*t))))*np.exp(-t*11)
def snare():t=T(.18);return (rg.standard_normal(len(t))*.6+np.sin(2*np.pi*190*t)*.6)*np.exp(-t*24)
G,A,B,C,Dd,E_,Fs=79,81,83,84,86,76,78
# chorus, (note, beats)
mel=[(B,1),(B,1),(B,2),(B,1),(B,1),(B,2),(B,1),(Dd,1),(G,1.5),(A,.5),(B,4),(C,1),(C,1),(C,1.5),(C,.5),(C,1),(B,1),(B,1),(B,.5),(B,.5),(B,1),(A,1),(A,1),(B,1),(A,2),(Dd,2)]
mel2=mel[:19+0]
end2=[(Dd,1),(Dd,1),(C,1),(A,1),(G,4)]
tail=mel[:11]+mel[11:19]+[(B,.5)]
ch=['G','G','G','G','C','G','A','D', 'G','G','G','G','C','G','D','G']
CH={'G':(43,(67,71,74)),'C':(48,(67,72,76)),'A':(45,(69,73,76)),'D':(50,(69,74,78))}
bed=np.zeros(N);b=.5
def seq(m,t0):
  t=t0
  for n,l in m:put(bed,bell(n),t,.17);put(bed,bell(n+12,.6),t,.035);t+=l*b
  return t
t=seq(mel,0);
t2=seq(mel[:11]+[(C,1),(C,1),(C,1.5),(C,.5),(C,1),(B,1),(B,1),(B,.5),(B,.5)]+end2,t)
for bar in range(16):
  r,tri=CH[ch[bar]];t0=bar*2
  for q in range(4):
    tt=t0+q*.5;put(bed,bass(r if q%2==0 else r+7-12*(r>47)),tt,.30)
    for m in tri:put(bed,pluck(m),tt+.25,.05)
    put(bed,jing(),tt,.30);put(bed,jing(),tt+.25,.16)
    if bar>=1:put(bed,kick() if q%2==0 else snare(),tt,.42 if q%2==0 else .10)
for m in(43,55,67,71,74,79,91):put(bed,bell(m,1.6),32,.10)
put(bed,kick(),32,.5)
fx=np.zeros(N)
def whoosh(d=.42):
  t=T(d);x=rg.standard_normal(len(t));y=np.zeros_like(x);z=0
  for i in range(len(x)):
    z+=(.04+.22*np.sin(np.pi*i/len(x))**2)*(x[i]-z);y[i]=z
  return y*np.sin(np.pi*t/d)**2
def pop(F=520):t=T(.12);return np.sin(2*np.pi*(F*t+F*2.2*t*t*3))*np.exp(-t*30)
def ding(m=96):return bell(m,1.2)
def thud():t=T(.35);return np.sin(2*np.pi*(60*t+5*(1-np.exp(-30*t))))*np.exp(-t*12)+.2*rg.standard_normal(len(t))*np.exp(-t*50)
w=whoosh()
for x in(3.62,5.95,12.25,17.3,23.1,28.25):put(fx,w,x-.22,.9)
for x in(.05,.52,.95,1.72,2.75):put(fx,pop(),x,.28)
for x in(4.98,5.08,5.18):put(fx,pop(700),x,.35)
put(fx,thud(),4.98,.6)
for x in(8.2,14.0,18.68,20.65,21.65,28.32,28.45,28.58,28.75,29.66):put(fx,pop(640),x,.3)
for x in(10.15,14.94,19.44):
  put(fx,thud(),x+.4,.5);put(fx,ding(96),x+.42,.13);put(fx,ding(103),x+.5,.09)
  for k in range(8):put(fx,pop(900),x+k*.05,.07)
for i,x in enumerate((24.25,25.05,25.98,26.9,27.35)):put(fx,ding([91,93,95,98,103][i]),x,.13);put(fx,pop(),x,.25)
put(fx,ding(98),30.2,.14);put(fx,thud(),29.66,.5)
for k in range(6):put(fx,pop(900),8.2+k*.06,.06);put(fx,pop(900),14.0+k*.06,.06)
for k in range(14):put(fx,jing(.1),4.0+k*.07,.1+.03*k)
wv=wave.open('vo_cut.wav');v=np.frombuffer(wv.readframes(10**9),np.int16)/32768
vo=np.zeros(N);put(vo,v,.15);env=np.sqrt(np.convolve(vo**2,np.ones(4800)/4800,'same'));duck=1-.55*np.clip(env/.05,0,1)
duck=np.convolve(duck,np.ones(7200)/7200,'same')
vo*=.115/np.sqrt((v**2).mean());bed*=.085/np.sqrt((bed**2).mean())
m=vo+bed*duck+fx*.42;m[-int(.35*sr):]*=np.linspace(1,0,int(.35*sr))
m=np.tanh(m*1.5)/1.5
st=np.stack([m,m],1);wo=wave.open('mix.wav','w');wo.setnchannels(2);wo.setsampwidth(2);wo.setframerate(sr);wo.writeframes((np.clip(st/abs(st).max()*.89,-1,1)*32767).astype('<i2').tobytes())
r=lambda x:20*np.log10(np.sqrt((x**2).mean()));print('vo',r(vo[sr*6:sr*12]),'bed ducked',r((bed*duck)[sr*6:sr*12]))
