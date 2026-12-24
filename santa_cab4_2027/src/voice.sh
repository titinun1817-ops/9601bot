# hook take (last "ho ho ho" on) + the approved first take from scene 2 on -> vocut.wav, mouth envelope -> env.js
A=$WORK/aud
python3 - <<'P'
import os,json,subprocess as sp,numpy as np,scipy.io.wavfile as w
A=os.environ['WORK']+'/aud/';S=48000;V=np.zeros(int(25.5*S))
def cut(f,ss,to,tempo,at,g=1):
    b=sp.run(f'ffmpeg -v error -ss {ss} -to {to} -i {A}{f} -af "atempo={tempo},afade=t=in:d=0.02" -ar {S} -ac 1 -f f32le -',shell=True,stdout=sp.PIPE,check=True).stdout;x=np.frombuffer(b,np.float32)*g;i=int(at*S);x=x[:len(V)-i];V[i:i+len(x)]+=x
r=lambda f,a,b:(lambda v:np.sqrt(np.mean(v[np.abs(v)>.02]**2)))(w.read(A+f)[1][int(a*S):int(b*S)]/32768)
g=r('raw.wav',2.8,8)/r('hook.wav',5.15,9.6);print('hook gain',g.round(2))
cut('hook.wav',5.15,9.7,1,.1,g);cut('raw.wav',8.1,28.186,1.06,5.03)
w.write(A+'vocut.wav',S,(np.clip(V,-1,1)*32767).astype(np.int16))
n=S//30;e=np.array([np.sqrt(np.mean(V[i*n:(i+1)*n]**2)) for i in range(765)]);m=np.clip((e/0.13582-.12)/.88,0,1)
open('env.js','w').write('const ENV='+json.dumps(m.round(3).tolist())+';')
P
