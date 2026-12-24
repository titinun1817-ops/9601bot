# approved take (s1 cut after "ป้ายแดง", s2 and s4) + the re-voiced s3 line -> vocut.wav, mouth envelope -> env.js
python3 - <<'P'
import os,json,subprocess as sp,numpy as np,scipy.io.wavfile as w
A=os.environ['WORK']+'/aud/';S=48000;V=np.zeros(int(25.5*S))
def cut(f,a,b,at,g=1,v=1.06):
    d=(b-a)/v;x=np.frombuffer(sp.run(f'ffmpeg -v error -ss {a} -to {b} -i {A}{f} -af "atempo={v},afade=t=in:d=0.015,afade=t=out:st={d-.03}:d=0.03" -ar {S} -ac 1 -f f32le -',shell=True,stdout=sp.PIPE,check=True).stdout,np.float32)*g;i=int(at*S);x=x[:len(V)-i];V[i:i+len(x)]+=x
at=lambda s:.1+s/1.06
cut('raw.wav',0,9.43,.1);cut('raw.wav',11.5,15,at(11.5)-1.6);cut('s3b.wav',.08,6.95,12.75,1.008,1.03);cut('raw.wav',21,25.68,at(21))
w.write(A+'vocut.wav',S,(np.clip(V,-1,1)*32767).astype(np.int16))
n=S//30;e=np.array([np.sqrt(np.mean(V[i*n:(i+1)*n]**2)) for i in range(765)]);p=np.percentile(e[e>.01],80);m=np.clip((e/p-.12)/.88,0,1)
open('env.js','w').write('const ENV='+json.dumps(m.round(3).tolist())+';')
P
