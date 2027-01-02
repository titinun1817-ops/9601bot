"""voice (from raw clips) + upbeat ukulele 'Auld Lang Syne' (public domain) + SFX -> $WORK/mix.wav"""
import os,subprocess as sp,numpy as np,scipy.signal as sg,scipy.io.wavfile as wf
from edl import S as SH,D
W=os.environ['WORK'];S=48000;N=int(D['dur']*S);G=D['grid'];rng=np.random.default_rng(3)
mus=np.zeros((N,2));sfx=np.zeros((N,2));vo=np.zeros(N)
def add(b,t,x,g=1.,pan=0.):
    i=int(t*S)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];b[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2)*1.4;b[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)*1.4
T=lambda d:np.arange(int(d*S))/S
hz=lambda m:440*2**((m-69)/12)
# ---- voice: per clip gain to -16 LUFS, light denoise
def lufs(p):
    e=sp.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr;return float(e.split('Summary')[1].split('I:')[1].split('LUFS')[0])
for f in sorted({s['src'] for s in SH}):
    o=f'{W}/an/v{f}.wav';nr='afftdn=nr=8:nf=-45,' if f=='9380' else 'afftdn=nr=6:nf=-55,'
    sp.run(['ffmpeg','-v','error','-y','-i',f'{W}/raw/{f}.mov','-vn','-ac','1','-ar','48000','-af','highpass=f=85,'+nr+'equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-24dB:ratio=2.6:attack=8:release=140:makeup=1',o],check=True)
    g=10**((-16-lufs(o))/20);v=wf.read(o)[1]/32768.*g
    for i,s in enumerate(SH):
        if s['src']!=f:continue
        a=v[int(s['a']*S):int(s['a']*S)+int(s['n']/30*S)].copy();k=int(.018*S);q=int(s.get('mute',0)*S);a[:q]=0;a[q:q+k]*=np.linspace(0,1,k);a[-k:]*=np.linspace(1,0,k)
        if s is SH[-1]: # wave goodbye tail
            pass
        j=int(s['T']*S);vo[j:j+len(a)]+=a[:N-j]
# ---- music
def ks(m,d=.7,br=.5):
    p=int(S/hz(m));x=rng.uniform(-1,1,p);x=sg.lfilter([br,1-br],1,x);n=int(d*S);y=np.zeros(n);y[:p]=x
    a=np.zeros(p+2);a[0]=1;a[p]=-.4975;a[p+1]=-.4975
    y=sg.lfilter([1],a,y);return y*np.minimum(1,np.arange(n)[::-1]/(.05*S))
KC={}
def uke(m,d=.6):
    if (m,d) not in KC:KC[m,d]=ks(m,d)
    return KC[m,d]
def bell(m,d=.9):
    t=T(d);h=hz(m);return sum(a*np.sin(2*np.pi*h*r*t)*np.exp(-t*k) for r,a,k in[(1,1,5),(2,.35,7),(3.98,.25,14)])*np.minimum(1,t/.002)
def whis(m,d):
    t=T(d);h=hz(m);v=1+.006*np.sin(2*np.pi*5.6*t)*np.minimum(1,t/.2);return (np.sin(2*np.pi*h*np.cumsum(v)/S)+.05*sg.lfilter([1],[1,-.6],rng.standard_normal(len(t))))*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.05)
def noise(d,lo,hi):return sg.sosfilt(sg.butter(2,[lo,hi],'band',fs=S,output='sos'),rng.standard_normal(int(d*S)))
def clap():t=T(.18);return noise(.18,900,4500)*(np.exp(-t*30)+.6*np.exp(-((t-.012)/.004)**2))
def shk():t=T(.07);return noise(.07,6000,14000)*np.exp(-t*60)
def kick():t=T(.28);return np.sin(2*np.pi*(52*t+3*(1-np.exp(-t*28))))*np.exp(-t*12)
def bass(m,d):t=T(d);h=hz(m);return (np.sin(2*np.pi*h*t)+.3*np.sin(4*np.pi*h*t))*np.minimum(1,t/.006)*np.exp(-t*3)
V=os.environ.get('VAR','');short=V in('short','en','th');BARS=20 if V[4:]=='s' else 16 if V[2:4]=='35' else 12 if short else 24;b=G/(BARS*4);print('bpm',60/b)
C,DD,E,Gg,A,C2=72,74,76,79,81,84   # do re mi sol la do'
v1=[(C,1.5),(C,.5),(C,1),(E,1),(DD,1.5),(C,.5),(DD,1),(E,1),(C,1.5),(C,.5),(E,1),(Gg,1),(A,3),(A,1),
(Gg,1.5),(E,.5),(E,1),(C,1),(DD,1.5),(C,.5),(DD,1),(E,1),(C,1.5),(A-12,.5),(A-12,1),(Gg-12,1),(C,3),(A,1)]
ch=[(Gg,1.5),(E,.5),(E,1),(C,1),(DD,1.5),(C,.5),(DD,1),(A,1),(Gg,1.5),(E,.5),(E,1),(Gg,1),(A,3),(C2,1),
(Gg,1.5),(E,.5),(E,1),(C,1),(DD,1.5),(C,.5),(DD,1),(E,1),(C,1.5),(A-12,.5),(A-12,1),(Gg-12,1),(C,3),(Gg-12,1)]
H8=['C','G','C','F','C','G','F','C'];CH=dict(C=(48,[67,72,76]),G=(43,[67,71,74]),F=(41,[69,72,77]))
def half(m,o=[0]):
    r=[];u=0
    for n,d in m:
        if u>=16:r.append((n,d))
        u+=d
    return r
p=0
for q,(sec,vo_) in enumerate([(ch,'w'),(half(ch),'bw')] if short else [(ch,'w'),(ch,'bw'),(half(ch),'bw')] if BARS==20 else [(ch,'w'),(ch,'bw')] if BARS==16 else [(v1,'b'),(ch,'w'),(ch,'bw')]):
    for m,d in sec:
        t=p*b
        if 'b' in vo_:add(mus,t,bell(m+12),.20,.25)
        if 'w' in vo_:add(mus,t,whis(m+12,d*b*.93),.085,-.2)
        add(mus,t,uke(m,.7),.30,.1);p+=d
for i in range(BARS):
    r,tr=CH[H8[i-4 if short and i>7 else i%8+4 if BARS==20 and i>15 else i%8]]
    add(mus,i*4*b,bass(r,b*1.6),.34);add(mus,(i*4+2)*b,bass(r+7 if r<45 else r-5,b*1.6),.28)
    for q in range(8): # island strum d-d-u-ud-u
        t=(i*4+q/2)*b
        if q in(0,2,3,5,6,7):
            for k,n in enumerate([60 if r!=43 else 62]+tr if q%2==0 else tr[::-1]):add(mus,t+k*.011,uke(n,.42),(.20 if q in(0,2,6) else .13),-.3)
        add(mus,t,shk(),.10 if q%2 else .06,.4)
    for q in range(4):
        if i>=1:add(mus,(i*4+q)*b,kick(),.42 if q%2==0 else .2)
        if i>=2 and q%2:add(mus,(i*4+q)*b,clap(),.17,.15)
for k,n in enumerate([48,60,64,67,72,76,84]):add(mus,G+.2+k*.02,uke(n,2.6) if n>48 else bass(48,1.6),.5)
for k,n in enumerate([84,88,91,96]):add(mus,G+.2+k*.09,bell(n,1.8),.25)
# ---- sfx
def whoosh(d=.3):
    t=T(d);y=noise(d,500,4200);return y*np.sin(np.pi*t/d)**2
def pop(a=420):t=T(.1);return np.sin(2*np.pi*(a*t+a*4*t*t))*np.exp(-t*32)
def ding(m=88):return bell(m,.8)
def popper():
    t=T(.5);y=noise(.5,300,6000)*np.exp(-t*26)
    for i in range(16):k=int((.05+rng.random()*.4)*S);z=noise(.02,3000,12000)[:len(y)-k];y[k:k+len(z)]+=z*.3
    return y
def beep():
    t=T(.12);return (np.sin(2*np.pi*430*t)+np.sin(2*np.pi*540*t))*.5*np.minimum(1,t/.005)*np.minimum(1,(.12-t)/.01)
def coin(k):return np.r_[bell(95+k%3*2,.07)*.7,bell(100+k%3*2,.45)]
for i,s in enumerate(SH):
    if i and not s.get('cut'):add(sfx,s['T']-.16,whoosh(),.55)
    for c in s['cues']:
        for k,ws in c['l']:
            for tx,t in ws:
                u=s['T']+t-s['a']-.05
                if k in('big','num','wave','logo'):add(sfx,u,pop(380),.34)
                elif k.startswith('st'):add(sfx,u,pop(330+110*int(k[2])),.5);add(sfx,u+.03,ding(84+3*int(k[2])),.14)
                elif k=='box':add(sfx,u,pop(560),.2)
    for k,a in s.get('fx',[]):
        u=s['T']+a-s['a']
        if k=='confetti':add(sfx,u,popper(),.55)
        if k=='hearts' or k=='stars':
            for q in range(4):add(sfx,u+q*.09,ding(88+[0,4,7,12][q]),.10)
        if k=='coins':
            for q in range(5):add(sfx,u+.1+q*.21,coin(q),.09,(-.5,.5)[q%2])
        if k=='car':add(sfx,u+.25,beep(),.16);add(sfx,u+.43,beep(),.16)
add(sfx,G-.16,whoosh(.4),.6);add(sfx,G+.2,kick(),.7);add(sfx,G+.35,popper(),.8);add(sfx,G+.42,ding(96),.2)
env=sg.sosfiltfilt(sg.butter(1,4,fs=S,output='sos'),np.abs(vo));duck=1-.55*np.clip(env/.05,0,1)
mus/=np.sqrt((mus**2).mean());sfx/=np.abs(sfx).max()
fade=np.ones(N);k=int(.5*S);fade[-k:]=np.linspace(1,0,k)
m=vo[:,None]*1.0+(mus*.075*duck[:,None]+sfx*.30*(1-.35*np.clip(env/.05,0,1))[:,None])*fade[:,None]
wf.write(W+'/mix_raw.wav',S,(np.clip(m*.6,-1,1)*32767).astype(np.int16))
wf.write(W+'/vo16.wav',S,(np.clip(vo*.6,-1,1)*32767).astype(np.int16))
import json,re
e=sp.run(['ffmpeg','-hide_banner','-i',W+'/mix_raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
j=json.loads(re.search(r'\{[^{}]*\}',e)[0])
sp.run(['ffmpeg','-v','error','-y','-i',W+'/mix_raw.wav','-af',f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']},alimiter=limit=.84:level=false",'-ar','48000',W+'/mix.wav'],check=True);print(j['input_i'])
