# picture track in camera colour (no grade). usage: WORK=dir python3 foot.py
import json,os,subprocess
W=os.environ['WORK'];H=os.path.dirname(os.path.abspath(__file__))
S=json.loads(subprocess.check_output(['node','-e',"console.log(JSON.stringify(require('./spec.cjs')))"],cwd=H))['trk']['sc'];T=json.load(open(W+'/times.json'))['trk']
L=[]
for i,s in enumerate(S):
    for j,q in enumerate(s['shots']):L.append((q[0],q[1],q[2],round((q[3]+T['off'][i])*30)/30 if j else T['start'][i],('vertopen',.34) if not j else (('slideleft','slideright')[j%2],.17)))
inp=[];fc=[];n=len(L)
for i,(f,a,sp,st,_) in enumerate(L):
    D=(L[i+1][3]+L[i+1][4][1] if i<n-1 else T['D'])-st;pl=f.endswith('_plate');p=f'{W}/{f}.mp4' if pl else f'{W}/../nlr/{f}.mov'
    inp+=['-ss',f'{a:.3f}','-t',f'{D*sp+.3:.3f}','-i',p]
    z=f"(1.02+.04*t/{D:.3f}+.05*exp(-9*t))"
    col='scale=1080:1920:flags=lanczos'+('' if pl else ',zscale=tin=bt709:min=bt2020nc:pin=bt2020:rin=tv:t=linear,format=gbrpf32le,zscale=p=bt709,zscale=t=bt709:m=bt709:r=tv')
    print(f,'from',a,'to',round(a+D*sp,2))
    fc.append(f"[{i}:v]setpts=(PTS-STARTPTS)/{sp},fps=30,{col},format=yuv420p,tpad=stop_mode=clone:stop_duration=1,trim=duration={D:.4f},setpts=PTS-STARTPTS,scale=w='2*trunc(540*{z})':h='2*trunc(960*{z})':eval=frame:flags=bicubic,crop=1080:1920:x='(iw-1080)/2':y='(ih-1920)/2',setsar=1,settb=1/30,fps=30[v{i}]")
last='v0'
for i in range(1,n):fc.append(f"[{last}][v{i}]xfade=transition={L[i][4][0]}:duration={L[i][4][1]}:offset={L[i][3]:.4f}[x{i}]");last=f'x{i}'
subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*inp,'-filter_complex',';'.join(fc),'-map',f'[{last}]','-t',str(T['D']),'-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',f'{W}/foot_trk.mp4'],check=True)
