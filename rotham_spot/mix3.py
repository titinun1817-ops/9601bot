import numpy as np
SR=44100
song=np.fromfile('song/song.f32',np.float32).reshape(-1,2).astype(float)
voice=np.fromfile('voice3.f32',np.float32).astype(float)
beats=np.load('song/beats.npy')
# section boundaries (approx, from transcript): end of A, B, C, D
approx=[(10.28,10.32),(26.56,26.64),(45.387,45.413),(49.92,50.0)]
def quiet_point(a,b):
    lo=int((a-0.08)*SR); hi=int((b+0.08)*SR); w=int(0.01*SR)
    e=[np.sum(voice[i:i+w]**2) for i in range(lo,hi-w,w//2)]
    return (lo+np.argmin(e)*(w//2)+w//2)/SR
cuts=[0,10.8,10.8+16.28,10.8+35.10,10.8+39.65,len(voice)/SR]
print('cuts',np.round(cuts,2))
segs=[voice[int(cuts[i]*SR):int(cuts[i+1]*SR)] for i in range(len(cuts)-1)]
# trim leading/trailing near-silence of each segment
def trim(s,th=0.01):
    idx=np.where(np.abs(s)>th)[0]; a=max(idx[0]-int(0.02*SR),0); b=min(idx[-1]+int(0.06*SR),len(s)); return s[a:b]
segs=[trim(s) for s in segs]
def next_beat(t): return beats[np.searchsorted(beats,t)]
# timeline
starts=[]; t=beats[8]  # voice in after 2 bars of intro
breaks=[1,1,1,1]  # bars of music between sections
bar=4*np.median(np.diff(beats))
for i,s in enumerate(segs):
    starts.append(t); end=t+len(s)/SR
    if i<len(breaks): t=next_beat(end+bar*breaks[i]-0.35)
total_voice_end=starts[-1]+len(segs[-1])/SR
outro_end=next_beat(total_voice_end+bar*1.0)+2.5
N=int(outro_end*SR)
vtrack=np.zeros(N)
for st,s in zip(starts,segs): i=int(st*SR); vtrack[i:i+len(s)]+=s
# ducking envelope (dB)
duck_db=-13.0
g=np.zeros(N)  # 0 dB default
active=np.zeros(N,bool)
for st,s in zip(starts,segs): active[int((st-0.12)*SR):int((st+len(s)/SR+0.05)*SR)]=True
target=np.where(active,duck_db,0.0)
# smooth: fast down (0.12s), slower up (0.35s)
out=np.empty(N); cur=0.0
dn=1-np.exp(-1/(0.04*SR)); up=1-np.exp(-1/(0.12*SR))
for i in range(N):
    tg=target[i]; cur+= (tg-cur)*(dn if tg<cur else up); out[i]=cur
gain=10**(out/20)
m=song[:N]*gain[:,None]
# fades
fi=int(0.02*SR); m[:fi]*=np.linspace(0,1,fi)[:,None]
fo=int(2.5*SR); m[-fo:]*=np.linspace(1,0,fo)[:,None]
vgain=10**(6/20)/np.max(np.abs(vtrack))*0.5
mix=m*0.5+ (vtrack*vgain)[:,None]
mix/=np.max(np.abs(mix))*1.02
mix.astype(np.float32).tofile('mix3.f32')
print('starts',np.round(starts,2),'len',N/SR)
