"""joins the opening that names all three (vo3.mp3) to the earlier take from 'ที่เลี้ยงทั้ง' on (vo_v3.wav at 7.85 s) -> vo.wav"""
import numpy as np,subprocess as sp,os
W=os.environ['WORK'];S=48000
rd=lambda p:np.frombuffer(sp.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
a,b=rd(W+'/vo3.mp3'),rd(W+'/vo_v3.wav')[int(7.85*S):]
lv=lambda x:np.sqrt(np.mean(x[np.abs(x)>.03]**2))
print('new take',len(a)/S,'level x',round(lv(b)/lv(a),2));a=a*lv(b)/lv(a)
o=np.zeros(int(9.85*S));n=min(len(a),len(o));k=int(.02*S);a=a[:n].copy();a[-k:]*=np.linspace(1,0,k);b=b.copy();b[:k]*=np.linspace(0,1,k);o[:n]=a
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','1','-i','-',W+'/vo.wav'],input=np.r_[o,b].astype(np.float32).tobytes(),check=True)
