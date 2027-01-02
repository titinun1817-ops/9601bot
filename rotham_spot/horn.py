import numpy as np, wave
SR=44100
def blast(l):
    n=int(l*SR); t=np.arange(n)/SR
    s=sum(2*((t*f*(1+0.004*np.sin(2*np.pi*6*t)))%1)-1 for f in (311,392,466))/3
    e=np.minimum(t/0.02,1)*np.minimum((l-t)/0.04,1); return s*e
seq=[(0,0.18),(0.25,0.18),(0.5,0.7)]
out=np.zeros(int(1.3*SR))
for st,l in seq:
    b=blast(l); i=int(st*SR); out[i:i+len(b)]+=b
out=out/np.max(np.abs(out))*0.9
w=wave.open('horn.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype(np.int16).tobytes());w.close()
