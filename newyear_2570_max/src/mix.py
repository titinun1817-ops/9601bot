import sys,math
from ver import V
import numpy as np,scipy.io.wavfile as w,scipy.signal as sg,subprocess
S=48000;VN=sys.argv[1];v_=V[VN];D=v_['D'];N=int(S*D);rng=np.random.default_rng(1);dry=np.zeros(N);wet=np.zeros(N);sfx=np.zeros(N)
T=lambda d:np.arange(int(d*S))/S
f=lambda m:440*2**((m-69)/12)
def add(b,t,x,g=1.):
    i=int(t*S)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];b[i:i+len(x)]+=x*g
flt=lambda x,c,k='low',o=2:sg.sosfilt(sg.butter(o,c,k,fs=S,output='sos'),x)
nz=lambda d,lo,hi:flt(rng.standard_normal(int(d*S)),[lo,hi],'band')
def adsr(d,a,r):t=T(d);return np.minimum(1,t/a)*np.minimum(1,np.maximum(0,(d-t)/r))
def saws(m,d,a=.02,r=.12,c=3500):t=T(d);return flt(sum(sg.sawtooth(2*np.pi*f(m)*(1+q)*t+p) for q,p in((-.005,0),(0,1),(.0045,2),(.009,4)))/4,c)*adsr(d,a,r)
def bell(m,d=1.3):t=T(d);return sum(a*np.sin(2*np.pi*f(m)*r*t)*np.exp(-t*k) for r,a,k in[(1,1,3.5),(2,.5,6),(3.01,.28,9),(5.4,.12,16)])
def kick():t=T(.4);return np.sin(2*np.pi*(48*t+5*(1-np.exp(-t*32))))*np.exp(-t*8)
def tom(m=43):t=T(.5);return np.sin(2*np.pi*(f(m)*t+1.5*(1-np.exp(-t*25))))*np.exp(-t*8)+.3*nz(.5,200,2500)*np.exp(-t*30)
def clap():return nz(.25,900,6000)*np.exp(-T(.25)*18)
def crash(d=2.6):return nz(d,3500,15000)*np.exp(-T(d)*2)
def boom():t=T(1.6);return np.sin(2*np.pi*(38*t+3*(1-np.exp(-t*12))))*np.exp(-t*2.6)+.35*nz(1.6,120,3000)*np.exp(-t*9)
def whoosh(d=.45):t=T(d);return nz(d,500,4000)*np.sin(np.pi*t/d)**2
def spark(d=1.,n=14):
    y=np.zeros(int((d+.5)*S))
    for i in range(n):z=bell(86+int(rng.choice([0,2,4,7,9,12,14])),.45);k=int(i*d/n*S);y[k:k+len(z)]+=z*.25
    return y
def fw():
    y=np.zeros(int(1.6*S));b=nz(.5,60,900)*np.exp(-T(.5)*12)*2;y[:len(b)]+=b
    for i in range(45):k=int((.12+rng.uniform(0,1.1))*S);c=nz(.02,2500,9000)*np.exp(-T(.02)*200)*rng.uniform(.2,.6);y[k:k+len(c)]+=c
    return y
def whistle(d=.4):t=T(d);return np.sin(2*np.pi*(1300*t+1900*t*t))*np.sin(np.pi*t/d)*.4
b=.5;d0=v_['drop']
# lead: saw / bell gains, key shift, drum and hat weight, arpeggio weight
A={'v1':(1,1,0,1,1,1),'v2':(.75,1.2,-2,.8,1.2,1.5),'v3':(.45,2,2,.5,.6,1.8),'v4':(1.15,.6,0,1.35,1.5,.8),'v5':(.5,1.7,-3,.45,.5,1.2)}[VN];sw,be,ky,dr,ht,ar=A
CH=[(60,64,67),(57,60,64),(65,69,72),(67,71,74)];nb=math.ceil(d0/2)
for n in(36,48,60,64,67):add(wet,.05,saws(n+ky,.6,.01,.25,2600),.10)
add(wet,.05,crash(),.16);add(dry,.05,kick(),.7*dr)
hook=(79,76,72,74,76,79,81,79)
for q in range(nb):
    t0=d0-2*(nb-q);ch=[n+ky for n in CH[(q-nb)%4]]
    for n in ch:
        if t0+2>0:add(wet,max(0,t0),saws(n,min(2,t0+2)+.05,.03,.15,1700),.075)
    for k in range(16):
        t=t0+k*.125
        if t<0:continue
        if k%2==0 or VN in('v3','v4'):add(wet,t,bell(ch[(0,1,2,1)[k%4]]+12,.35),.035*ar)
        if k%2==0:add(dry,t,nz(.05,7000,14000)*np.exp(-T(.05)*80),.035*ht);add(dry,t,saws(ch[0]-24,.22,.01,.08,480),.30)
        if k%4==0:add(dry,t,kick(),.42*dr)
        if k%8==4:add(wet,t,clap(),.15*dr)
    for k in(0,3,6):
        if t0+k*.25>=0:add(wet,t0+k*.25,bell(hook[(q*3+k//3)%8]+ky,.9),.075*be)
for k in range(8):add(wet,d0-1+k*.125,tom(43+k//2),(.05+.03*k)*dr)
# drop: Auld Lang Syne (public domain), closing phrase
mel=[(67,-1,.8),(72,0,1.4),(72,1.5,.45),(72,2,.95),(76,3,.95),(74,4,1.4),(72,5.5,.45),(74,6,.95),(76,7,.95),(72,8,1.75)]
B2=(D-d0)/b;L_=[(0,4,(48,60,64,67)),(4,4,(43,59,62,67)),(8,1.75,(48,60,64,67))]
if B2>11.5:mel[-1]=(72,8,1.4);mel+=[(72,9.5,.45),(76,10,.95),(79,11,.95),(84 if VN!='v4' else 81,12,B2-12.1)];L_[-1]=(8,4,(48,60,64,67));L_+=[(12,B2-12,(41,57,60,65))]
end=mel[-1][1]
for m,p,L in mel:
    for o_,g in((0,.26),(12,.13),(-12,.12)):add(wet,d0+p*b,saws(m+ky+o_,L*b,.015,.08 if p<end else .6,5200),g*sw)
    if p>=0:add(wet,d0+p*b,bell(m+ky+12),.12*be)
for p,L,ns in L_:
    for n in ns[1:]:
        add(wet,d0+p*b,saws(n+ky,L*b,.03,.15,3000),.10)
        if p<end:
            for q in range(int(L*2)):add(dry,d0+(p+q/2)*b,saws(n+ky+12,.13,.005,.06,4000),.035*ar)
    for q in range(max(1,int(L))):add(dry,d0+(p+q)*b,saws(ns[0]+ky-12,.42,.01,.08,420),.42)
for q in range(int(end)):
    add(dry,d0+q*b,kick(),.75*dr);add(dry,d0+(q+.5)*b,nz(.06,7000,14000)*np.exp(-T(.06)*60),.14*ht)
    if q%2:add(wet,d0+q*b,clap(),.28*dr)
add(dry,d0+end*b,kick(),.8);add(wet,d0,crash(),.25);add(wet,d0+end*b,crash(1.4),.2)
r=T(1.2);add(sfx,d0-1.2,flt(rng.standard_normal(len(r)),1500,'high')*(r/1.2)**3,.2);add(sfx,d0,boom(),1.);add(sfx,d0,spark(),.4)
for t,a in v_['hits']:
    if t!=d0:add(sfx,t,boom() if a>=13 else tom(43),.5 if a>=13 else .3)
for t in v_['rings']:add(sfx,t,spark(),.3)
sg_=v_['segs']
for a_,b_ in zip(sg_,sg_[1:]):
    if a_[1]!=b_[1]:add(sfx,b_[0]-.16,whoosh(.35),.45)
if 'box' in v_:
    for k in range(4):add(sfx,.2+k*.5,nz(.22,1500,7000)*np.sin(np.pi*T(.22)/.22),.16)
    for k in range(12):add(sfx,1.5+k*.1,bell(72+k*2,.3),.04+.012*k)
if 'road' in v_:
    a_,b_=v_['road'];a_=max(a_,.0)
    for k in np.arange(a_+.4,b_-.4,.95):add(sfx,k,whoosh(.8),.28)
for a_,b_ in v_.get('fw',[]):
    t=a_+.03;i=0
    while t<b_:add(sfx,t,fw(),.36);add(sfx,t-.4,whistle(),.05*(i>1));t+=(.17,.5,.42,.3,.4)[i%5];i+=1
ir=rng.standard_normal((int(2.2*S),2))*np.exp(-np.arange(int(2.2*S))/S*3)[:,None];ir=flt(ir.T,6000).T;ir/=np.sqrt((ir**2).sum(0))
st=lambda x,m:np.c_[x,x]+m*np.stack([sg.fftconvolve(x,ir[:,k])[:N] for k in(0,1)],1)
mus=np.c_[dry,dry]+st(wet,.55);sf=st(sfx,.25)
v=np.zeros(N)
VO=[(q[1],q[2],(sg_[i+1][0] if i+1<len(sg_) else D)-q[0],q[0]) for i,q in enumerate(sg_) if q[3]==1 and q[1]!='9409']
spk=[]
for k,(c,a,L,o) in enumerate(VO):
    a0,o0=a,o
    if k and VO[k-1][0]==c:pre=0.
    else:pre=min(.06,o)
    subprocess.run(f'ffmpeg -v error -y -i src/{c}.mov -map 0:a:0 -af highpass=f=100,afftdn=nr=10:nf=-50,equalizer=f=3000:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3:attack=6:release=120:makeup=2,atrim={a-pre}:{a+L+.06},asetpts=PTS-STARTPTS -ac 1 -ar 48000 v_{VN}_{k}.wav',shell=True,check=True)
    x=w.read(f'v_{VN}_{k}.wav')[1]/32768.;x=x/np.sqrt(np.mean(x[abs(x)>.02]**2))*.15;m=int(.03*S);x[:m]*=np.linspace(0,1,m);x[-m:]*=np.linspace(1,0,m);add(v,o-pre,x);spk.append((o,o+L))
v*=.15/np.sqrt(np.mean(v[abs(v)>.02]**2))
env=np.clip(sg.sosfiltfilt(sg.butter(1,5,fs=S,output='sos'),abs(v))/.08,0,1)
ms=.028/np.sqrt(np.mean(mus[int(.5*S):int((d0-.1)*S)]**2));g=np.ones(N);i0=int((d0-.05)*S);g[i0:]=.6;i1=int((spk[-1][1])*S);kk=int(.35*S);g[i1:i1+kk]=np.linspace(.6,.9,kk);g[i1+kk:]=.9;g[int((d0-.16)*S):int((d0-.04)*S)]=.25
duck=(1-.6*env)*g;fo=np.minimum(1,np.arange(N)[::-1]/S/.35)
M=mus*ms*duck[:,None];X=sf*.06*(1-.6*env)[:,None]
for a,b_ in spk:
    s=slice(int(a*S),int(b_*S));q=abs(v[s])>.03;print(VN,a,'voice over bed dB',round(20*np.log10(np.sqrt(np.mean(v[s][q]**2))/np.sqrt(np.mean((M+X)[s][q]**2))),1))
o=np.tanh((v[:,None]+(M+X)*fo[:,None])*1.15);w.write(f'mix_{VN}.wav',S,(o/max(1,abs(o).max())*.95*32767).astype(np.int16))
