import sys,subprocess,os
from PIL import Image
W=os.environ['WORK'];k=sys.argv[1];ts=[float(x) for x in sys.argv[2].split(',')];w=int(sys.argv[3]) if len(sys.argv)>3 else 300;c=6
o=f'{W}/pv_{k}';os.makedirs(o,exist_ok=True)
subprocess.run(['node','ov.cjs',k,'@'+sys.argv[2]],env={**os.environ,'OUT':o},check=True)
h=w*16//9;r=-(-len(ts)//c);A=Image.new('RGB',(w*c,h*r))
for i,t in enumerate(ts):
    f=round(t*30);b=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',f'{f/30:.4f}','-i',f'{W}/foot_{k}.mp4','-frames:v','1','-f','image2pipe','-c:v','bmp','-'],capture_output=True).stdout
    import io;a=Image.open(io.BytesIO(b)).convert('RGBA');a.alpha_composite(Image.open(f'{o}/{f:04d}.png').convert('RGBA'));A.paste(a.convert('RGB').resize((w,h)),(i%c*w,i//c*h))
A.save(f'{W}/pv_{k}.jpg',quality=88)
