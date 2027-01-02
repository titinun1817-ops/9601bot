# voice (with pauses) + synth music + sfx. usage: WORK=dir python3 mix.py clip
import functools,json,os,subprocess as sp,sys,numpy as np,scipy.signal as sg,scipy.io.wavfile as wf
W=os.environ['WORK'];k=sys.argv[1];T=json.load(open(W+'/times.json'))[k];R=48000;D=T['D'];N=int(D*R);rng=np.random.default_rng(len(k)*7+ord(k[0]))
raw=sp.run(['ffmpeg','-nostdin','-v','error','-i',f'vo/{k}.mp3','-f','f32le','-ac','1','-ar',str(R),'-'],capture_output=True,check=True).stdout;v=np.frombuffer(raw,np.float32).astype(float)
tm=lambda d:np.arange(int(d*R))/R
def add(b,t,s,g=1.):
    i=int(t*R)
    if i<0:s=s[-i:];i=0
    n=min(len(s),N-i)
    if n>0:b[i:i+n]+=s[:n]*g
def bp(x,a,b):return sg.sosfilt(sg.butter(2,[a,b],'band',fs=R,output='sos'),x)
def ns(d):return rng.standard_normal(int(d*R))
# voice: split at the quietest point near each cut
def quiet(c):
    a=int((c-.06)*R);w=v[a:int((c+.06)*R)]**2;e=np.convolve(w,np.ones(480)/480,'same');return (a+int(np.argmin(e)))/R
cut=[0]+[quiet(c) for c in T['cut'][1:]]+[len(v)/R];vo=np.zeros(N)
for i in range(len(cut)-1):
    s=v[int(cut[i]*R):int(cut[i+1]*R)].copy();f=int(.006*R)
    if i:s[:f]*=np.linspace(0,1,f)
    s[-f:]*=np.linspace(1,0,f);add(vo,cut[i]+T['off'][i],s)
vo*=.13/np.sqrt(np.mean(vo[abs(vo)>.02]**2))
S=json.loads(sp.check_output(['node','-e',"console.log(JSON.stringify(require('./spec.cjs')))"]))[k]['sc']
drop=next((T['at'][i][1]+.75 for i,s in enumerate(S) if s['k']=='price'),None) or T['at'][2][1]+.08
b=.5;t0=drop%(4*b)-4*b                                     # 120 BPM, bar line lands on the focal hit
hz=lambda m:440*2**((m-69)/12)
@functools.cache
def pluck(m,d=.5,br=.5):                                  # ukulele-like string
    n=int(R/hz(m));b0=rng.standard_normal(n);a=np.zeros(n+2);a[0]=1;a[n]=-.993*(1-br*.5);a[n+1]=-.993*br*.5
    x=np.zeros(int(d*R));x[:n]=b0;x=sg.lfilter([1],a,x);x/=abs(x).max()+1e-9;return x*np.exp(-tm(d)[:len(x)]*2.5)
@functools.cache
def bell(m,d=.7):t=tm(d);f=hz(m);return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*3.98*f*t)*np.exp(-t*14))*np.exp(-t*6)*np.minimum(1,t/.002)
def bass(m,d=.3):t=tm(d);f=hz(m);return (np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.exp(-t*7)*np.minimum(1,t/.005)
def whis(m,d):t=tm(d);f=hz(m)*(1+.006*np.sin(2*np.pi*5.5*t));return np.sin(2*np.pi*np.cumsum(f)/R)*np.minimum(1,t/.03)*np.minimum(1,(d-t)/.06)
def kick():t=tm(.2);return np.sin(2*np.pi*(62*t+4*(1-np.exp(-t*30))))*np.exp(-t*16)
def clap():t=tm(.12);return bp(ns(.12),1200,6000)*np.exp(-t*34)
def shk():t=tm(.07);return bp(ns(.07),5000,12000)*np.sin(np.pi*t/.07)
# major chords, own progression, strum pattern and tune for each clip
PR={'mux':([60,67,69,65],[0,1,1.5,2.5,3,3.5],[7,4,7,12,9,7,4,2]),'spc':([62,59,67,69],[0,.5,1.5,2,2.5,3.5],[12,7,9,7,4,7,2,4]),
    'cab4':([65,70,60,65],[0,.75,1.5,2,3,3.5],[4,4,7,9,12,9,7,4]),'nlr':([67,64,60,62],[0,1,2,2.5,3,3.5],[0,4,7,4,9,7,12,7])}[k]
minor={'mux':[2],'spc':[1],'cab4':[],'nlr':[1]}[k];mus=np.zeros(N)
for bar in range(int(D/(4*b))+3):
    q=t0+bar*4*b;c=bar%4;r=PR[0][c];r2=r-12 if r>66 else r;third=3 if c in minor else 4;full=q>=drop-.01
    for n,s in enumerate(PR[1]):
        for z,m in enumerate((r2,r2+third,r2+7,r2+12)):add(mus,q+s*b+z*.011*(1 if n%2==0 else -1)+.02,pluck(m+12 if m<62 else m,.45),.16 if full else .12)
    for n in(0,2,3):add(mus,q+n*b,bass(r2-24+(7 if n==2 else 0)),.42 if full else .3)
    for n in range(8):
        add(mus,q+n*b/2,shk(),.10 if n%2 else .06)
        if full or bar%2:
            m=r2+24+PR[2][(n+bar*3)%8]
            if third==3 and (m-r2)%12==4:m-=1
            if n in(0,1,3,4,6):add(mus,q+n*b/2,bell(m),.15)
    if full:[add(mus,q+n*b,clap(),.20) for n in(1,3)];[add(mus,q+n*b,kick(),.42) for n in(0,2)];add(mus,q+(0 if bar%2 else 2)*b,whis(r2+24+(7 if bar%2 else 12),b*1.6),.05)
sfx=np.zeros(N)
def whoosh(d=.36):t=tm(d);return bp(ns(d),1500,7000)*np.sin(np.pi*t/d)**2
def pop(f=520):t=tm(.12);return np.sin(2*np.pi*(f*t+3*(1-np.exp(-t*40))))*np.exp(-t*30)
def boing():t=tm(.45);f=260+190*t/.45+70*np.exp(-t*4)*np.sin(2*np.pi*13*t);return np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-t*7)
def squeak():t=tm(.16);f=900+900*np.sin(np.pi*t/.16);return np.sin(2*np.pi*np.cumsum(f)/R)*np.sin(np.pi*t/.16)**2
def spark(m=84):o=np.zeros(int(1.2*R));[o.__setitem__(slice(int(i*.05*R),int(i*.05*R)+int(.6*R)),o[int(i*.05*R):int(i*.05*R)+int(.6*R)]+bell(m+z,.6)*.6) for i,z in enumerate((0,4,7,12,16,19))];return o
for c in T['start'][1:]:add(sfx,c-.16,whoosh(),.22);add(sfx,c-.02,pop(700),.2)
for i,s in enumerate(S):
    a=T['at'][i]
    if s['k']=='price':
        h=a[1]+.75;[add(sfx,a[1]+n*.075,pop(600+n*70),.18) for n in range(9)];add(sfx,h,spark(),.40);add(sfx,h,boing(),.45);add(sfx,h+.25,squeak(),.22)
    elif s['k']=='stamp':add(sfx,a[1]+.02,boing() if s['n']<4 else spark(),.5);add(sfx,a[1]+.1,bell(76+[0,2,4,7][s['n']-1]),.35)
    elif s['k']=='list':[add(sfx,x-.02,pop(520+90*n),.42) for n,x in enumerate(a[:-1])];add(sfx,a[-1],spark(79),.35)
    elif s['k']=='cta':add(sfx,a[-2],boing(),.45);add(sfx,a[-1],spark(79),.3);add(sfx,a[-1]+.3,squeak(),.22)
    else:[add(sfx,x-.02,pop(480+110*n),.35) for n,x in enumerate(a[1:])];add(sfx,a[1],boing(),.35);s['k']!='name' and add(sfx,a[1]+.35,squeak(),.18)
env=sg.sosfiltfilt(sg.butter(1,5,fs=R,output='sos'),abs(vo));duck=1-.58*np.clip(env/.05,0,1)
mus*=.075/np.sqrt(np.mean(mus[int(drop*R):]**2));fo=np.clip((D-np.arange(N)/R)/.7,0,1)
bed=mus*duck;out=np.tanh((vo+bed*fo+sfx*.20*fo)*1.15)
act=abs(vo)>.01;print(k,'D',round(D,2),'voice over music dB',round(20*np.log10(np.sqrt(np.mean(vo[act]**2))/np.sqrt(np.mean(bed[act]**2))),1))
wf.write(f'{W}/raw_{k}.wav',R,(out/abs(out).max()*.95*32767).astype(np.int16))
def ff(f,*o):return sp.run(['ffmpeg','-nostdin','-hide_banner','-y','-i',f'{W}/raw_{k}.wav','-af',f,*o],capture_output=True,text=True).stderr
m=json.loads('{'+ff('loudnorm=I=-14:TP=-1.3:LRA=11:print_format=json','-f','null','-').rsplit('{',1)[1].split('}')[0]+'}')
ff(f"loudnorm=I=-14:TP=-1.3:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}",'-ar','48000','-ac','2',f'{W}/mix_{k}.wav')
