"""opening that names all three (vo3.mp3) + earlier take (vo_v3.wav 7.85-30.24 s) + new closing wish (vo4.mp3) + 'ขอบคุณค่ะ!' (vo_v3.wav from 34.10 s) -> vo.wav"""
import numpy as np,subprocess as sp,os
W=os.environ['WORK'];S=48000
rd=lambda p:np.frombuffer(sp.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','48000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
v=rd(W+'/vo_v3.wav');lv=lambda x:np.sqrt(np.mean(x[np.abs(x)>.03]**2));o=np.zeros(int(39.2*S));k=int(.015*S)
def put(at,x):
    x=x.copy();x[:k]*=np.linspace(0,1,k);x[-k:]*=np.linspace(1,0,k);i=int(at*S);x=x[:len(o)-i];o[i:i+len(x)]+=x
put(0,rd(W+'/vo3.mp3')*lv(v)/lv(rd(W+'/vo3.mp3')));put(9.85,v[int(7.85*S):int(30.24*S)])
put(32.24,rd(W+'/vo4.mp3')*lv(v)/lv(rd(W+'/vo4.mp3')));put(37.95,v[int(34.1*S):])
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','1','-i','-',W+'/vo.wav'],input=o.astype(np.float32).tobytes(),check=True)
