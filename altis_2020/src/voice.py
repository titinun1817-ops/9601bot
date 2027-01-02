import subprocess
from edl import *
# (clip start, src, in, out)
def starts(L):
    t=0;o={}
    for s in L:o[s[0]]=round(t,3);t+=s[3]
    o['end']=round(t,3);return o
S1,S2=starts(C1),starts(C2)
V1=[(0,9142,2.54,5.42),(S1['a2'],9144,4.98,7.04),(S1['a3'],9144,8.53,10.0),(S1['a9'],9148,1.25,3.7),(S1['a10'],9144,10.12,12.12),(S1['a11'],9149,1.66,7.05)]
V2=[(0,9194,36.15,38.6),(S2['b2'],9194,.75,2.72),(S2['b3'],9194,4.64,10.24),(S2['b9'],9194,13.38,17.46),(S2['b10'],9194,27.0,33.3),(S2['b11'],9194,41.68,46.28),(S2['b12'],9194,46.65,50.3),(S2['b17'],9195,33.35,37.65),(S2['b18'],9195,39.0,40.0)]
def mk(V,end,out):
    i=[];f=[]
    for k,(t,s,a,b) in enumerate(V):
        i+=['-ss',str(a),'-t',str(b-a),'-i',f'../dl/IMG_{s}.MOV'];d=b-a
        nr=16 if s==9195 else 9
        f.append(f'[{k}:a]aresample=48000,pan=mono|c0=0.5*c0+0.5*c1,highpass=f=95,afftdn=nr={nr}:nf=-32,equalizer=f=3000:t=q:w=1:g=3,dynaudnorm=f=250:g=9:m=8:p=0.7,acompressor=threshold=-20dB:ratio=3,afade=t=in:d=0.03,afade=t=out:st={d-.05:.3f}:d=0.05,adelay={int(t*1000)}:all=1,apad=whole_dur={end}[v{k}]')
    f.append(''.join(f'[v{k}]' for k in range(len(V)))+f'amix=inputs={len(V)}:normalize=0,atrim=0:{end},loudnorm=I=-16:TP=-2:LRA=7[o]')
    subprocess.run(['ffmpeg','-v','error','-y']+i+['-filter_complex',';'.join(f),'-map','[o]','-ar','48000',out],check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',out,'-ar','16000','-ac','1','../au/'+out],check=True)
if __name__=='__main__':
    print(S1,S2);mk(V1,S1['end'],'vo1.wav');mk(V2,S2['end'],'vo2.wav')
