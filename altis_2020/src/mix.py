import numpy as np,wave,subprocess,sys
import voice;from voice import S1,S2
SR=48000;A='/workspace/9601bot/video/hyperframes/node_modules/hyperframes/dist/skills/media-use/audio/assets/sfx/'
def rd(p):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).astype(float)
rng=np.random.default_rng(3);hz=lambda m:440*2**((m-69)/12)
def add(b,s,t,g):
    i=int(t*SR);j=min(len(b),i+len(s))
    if 0<=i<j:b[i:j]+=s[:j-i]*g
def tone(f,d,dec,h):
    t=np.arange(int(d*SR))/SR;return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*dec*(1+.35*(r-1))) for r,a in h)*np.minimum(1,t/.004)
PL=[(1,1),(2,.45),(3,.2),(4,.08)];BL=[(1,1),(2.76,.4),(5.4,.15)];BS=[(1,1),(2,.25)]
def kick():t=np.arange(int(.28*SR))/SR;return np.sin(2*np.pi*np.cumsum(48+100*np.exp(-t*32))/SR)*np.exp(-t*11)
def nz(d,dec):
    x=rng.standard_normal(int(d*SR));x=np.diff(x,prepend=0);return x*np.exp(-np.arange(len(x))/SR*dec)*.35
def music(c,end):
    bpm=120 if c==1 else 104;B=60/bpm;m=np.zeros(int((end+1)*SR));n=int((end-1.2)/B)
    ch=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]] if c==1 else [[60,64,67],[57,60,64],[53,57,60],[55,59,62]]
    for b in range(n):
        t=b*B;q=ch[(b//4)%4]
        if c==1:
            add(m,kick(),t,.75);add(m,nz(.05,90),t+B/2,.5);add(m,nz(.04,120),t+B/4,.2)
            if b%2:add(m,nz(.18,24),t,.75)
            for k,o in enumerate((0,.5,.75)):add(m,tone(hz(q[(b+k)%3]+12),.5,7,PL),t+o*B,.16)
            add(m,tone(hz(q[0]-24),.35,5,BS),t+B/2,.5)
        else:
            if b%2==0:add(m,kick(),t,.4)
            add(m,nz(.07,55),t,.28);add(m,nz(.07,55),t+B/2,.16) # sleigh shaker
            for k in range(2):add(m,tone(hz(q[(b*2+k)%3]+12),.9,4,PL),t+k*B/2,.17)
            if b%2==0:add(m,tone(hz(q[(b//2)%3]+24),1.6,3,BL),t,.10)
            if b%4==0:add(m,tone(hz(q[0]-12),1.8,1.4,BS),t,.34);[add(m,tone(hz(x),2.2,1.3,PL),t,.07) for x in q]
    t=end-1.1;q=[57,60,64,69] if c==1 else [60,64,67,72]
    for k,x in enumerate(q):add(m,tone(hz(x),1.6,2.2,PL),t+k*.03,.25)
    m=m[:int(end*SR)];m[-int(.35*SR):]*=np.linspace(1,0,int(.35*SR));return m/np.abs(m).max()
def go(c):
    S=[S1,S2][c-1];end=S['end'];v=rd(f'vo{c}.wav')[:int(end*SR)];v=np.pad(v,(0,int(end*SR)-len(v)))
    # duck by where speech segments sit, smooth 0.2 s
    V=[voice.V1,voice.V2][c-1];d=np.zeros(len(v))
    for t,_,a,b in V:d[int(max(0,t-.05)*SR):int((t+b-a)*SR)]=1
    k=int(.2*SR);cs=np.cumsum(np.concatenate([[0],np.pad(d,(k//2,k-k//2),mode='edge')]));d=(cs[k:]-cs[:-k])[:len(v)]/k
    m=music(c,end)*(.34*(1-d)+(.085 if c==1 else .075)*d)
    s=np.zeros(len(v));w=rd(A+'whoosh-short.mp3');p=rd(A+'pop.mp3');h=rd(A+'impact-bass-1.mp3');ch=rd(A+'chime.mp3')
    for x in(w,p,h,ch):x/=np.abs(x).max()
    hard={'b3','b18','a3','a12'}
    for n,t in S.items():
        if t>0 and n not in hard and n!='end':add(s,w,t-.14,.16)
    P={1:[1.36,3.95,6.7,9.25,10.3,10.65,11.0,15.6,20.05],2:[.5,5.95,8.6,10.15,12.6,13.9,15.6,19.5,26.9,32.4,34.3,37.3,44.15]}[c]
    for t in P:add(s,p,t,.16)
    if c==1:add(s,h,13.72,.5)
    add(s,ch,S['a13' if c==1 else 'b19']+.05,.2)
    x=v+m+s;(np.stack([x,x],1)).astype('f4').tofile(f'm{c}.f32')
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i',f'm{c}.f32','-af','loudnorm=I=-14:TP=-1.5:LRA=8','-ar',str(SR),f'mix{c}.wav'],check=True)
go(int(sys.argv[1]))
