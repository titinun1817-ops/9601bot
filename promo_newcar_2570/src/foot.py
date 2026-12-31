# picture track: real shots, colour, slow push, impact shake, transitions. usage: WORK=dir python3 foot.py mux|spc|cab4|nlr
import json,os,subprocess,sys
W=os.environ['WORK'];H=os.path.dirname(os.path.abspath(__file__));k=sys.argv[1]
S=json.loads(subprocess.check_output(['node','-e',"console.log(JSON.stringify(require('./spec.cjs')))"],cwd=H))[k];T=json.load(open(W+'/times.json'))[k]
trs={'mux':['slideleft','slideright'],'spc':['slideup','slidedown'],'cab4':['circleopen'],'nlr':['vertopen']}[k];d={'mux':.2,'spc':.2,'cab4':.4,'nlr':.34}[k]
st=T['start']+[T['D']];inp=[];fc=[];n=len(S['sc'])
for i,s in enumerate(S['sc']):
    f,a,sp=s['shot'];L=st[i+1]-st[i]+(d if i<n-1 else 0);p=f"{W}/{'nlr' if k=='nlr' else 'foot'}/{f}.mov"
    if s['k']=='point' and i==3:p=f'{W}/9089_plate.mp4'
    inp+=['-ss',f'{a:.3f}','-t',f'{L*sp+.3:.3f}','-i',p]
    hit=T['at'][i][1]-st[i] if s['k'] in('price','stamp') else -9
    if s['k']=='price':hit+=.75
    sh=f"*sin(14*(t-{hit:.3f}))*exp(-5*(t-{hit:.3f}))*gte(t,{hit:.3f})" if hit>0 else '*0'
    z=f"(1.025+.045*t/{L:.3f}+.05*exp(-9*t)+.035*1{sh})"
    lut='' if f=='3955' or p.endswith('plate.mp4') else f"lut3d={W}/hlg.cube,"
    grade={'mux':'curves=all=\'0/.03 .5/.55 1/1\',eq=saturation=1.14','nlr':"curves=all='0/.03 .5/.49 1/.97',eq=saturation=1.05"}.get(k,"curves=all='0/.03 .5/.51 1/.98',eq=saturation=1.14")
    fc.append(f"[{i}:v]setpts=(PTS-STARTPTS)/{sp},fps=30,scale=1080:1920:flags=lanczos,{lut}format=yuv420p,{grade},tpad=stop_mode=clone:stop_duration=2,trim=duration={L:.4f},setpts=PTS-STARTPTS,"
      f"scale=w='2*trunc(540*{z})':h='2*trunc(960*{z})':eval=frame:flags=bicubic,crop=1080:1920:x='(iw-1080)/2':y='(ih-1920)/2',setsar=1,settb=1/30,fps=30[v{i}]")
last='v0'
for i in range(1,n):fc.append(f"[{last}][v{i}]xfade=transition={trs[(i-1)%len(trs)]}:duration={d}:offset={st[i]:.4f}[x{i}]");last=f'x{i}'
subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*inp,'-filter_complex',';'.join(fc),'-map',f'[{last}]','-t',str(T['D']),'-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p',f'{W}/foot_{k}.mp4'],check=True)
