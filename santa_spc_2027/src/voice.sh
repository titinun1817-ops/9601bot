# the one approved take -> vocut.wav (1.06x, starts at 0.1 s), mouth envelope -> env.js
A=$WORK/aud
ffmpeg -v error -y -i $A/raw.wav -af "atempo=1.06,adelay=100:all=1,apad,atrim=0:25.5" -ar 48000 -ac 1 $A/vocut.wav
python3 - <<'P'
import os,json,numpy as np,scipy.io.wavfile as w
S,V=w.read(os.environ['WORK']+'/aud/vocut.wav');V=V/32768;n=S//30;e=np.array([np.sqrt(np.mean(V[i*n:(i+1)*n]**2)) for i in range(765)]);p=np.percentile(e[e>.01],80);print('p80',p.round(3));m=np.clip((e/p-.12)/.88,0,1)
open('env.js','w').write('const ENV='+json.dumps(m.round(3).tolist())+';')
P
