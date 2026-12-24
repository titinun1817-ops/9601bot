# cut + tighten VO, write per-frame mouth openness
import subprocess,wave,json,numpy as np
subprocess.run(['ffmpeg','-v','error','-y','-i','vo_raw.mp3','-filter_complex',"[0]atrim=1.70:3.32,asetpts=PTS-STARTPTS,afade=t=out:st=1.55:d=0.07[a];[0]atrim=5.24:39.1,asetpts=PTS-STARTPTS,afade=t=in:d=0.02[b];anullsrc=r=44100:cl=mono,atrim=0:0.06[s];[a][s][b]concat=n=3:v=0:a=1,atempo=1.12,aresample=48000[o]",'-map','[o]','-ac','1','vo_cut.wav'],check=True)
w=wave.open('vo_cut.wav');a=np.frombuffer(w.readframes(10**9),np.int16)/32768
sr=48000;off=.15;e=[]
for f in range(int(33.6*30)):
  i=int((f/30-off)*sr);s=a[max(0,i-400):max(0,i+1200)];e.append(float(np.sqrt((s**2).mean())) if len(s) else 0)
e=np.array(e);e=np.clip(e/np.percentile(e,92),0,1)
open('mouth.js','w').write('window.MOUTH='+json.dumps([round(float(x),2) for x in e]));print(len(a)/sr)
