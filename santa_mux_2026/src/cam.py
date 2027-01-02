# virtual camera on the 4K source, locked to the windscreen; writes clips/s1.mp4 + gfx/glass.js
import cv2,numpy as np,json,subprocess as sp
S='/tmp/claude-0/s/116196149655/scratchpad/';Q=np.array(json.load(open(S+'drv/q.json')));N=143
sm=lambda x:x*x*(3-2*x)
i=np.arange(150);t=i/30
from numpy.polynomial import polynomial as P
c=Q.mean(1);fx=np.polyval(np.polyfit(t,c[:,0],6),t);fy=np.polyval(np.polyfit(t,c[:,1],6),t)
print('cam residual px',abs(fx-c[:,0]).max().round(1),abs(fy-c[:,1]).max().round(1))
w=np.linalg.norm(Q[:,2]-Q[:,3],axis=1);w=np.polyval(np.polyfit(t,w,5),t)
W=600+170*sm(np.clip(t/3.2,0,1));z=np.minimum(W/w,2.12)
u=np.clip((t-3.28)/.22,0,1);z*=1+.05*(1-(1-u)**3)
cy=1010
M=[];O=[]
for k in range(N):
    a=z[k];tx=540-a*fx[k];ty=cy-a*fy[k];tx=min(0,max(1080-1080*a,tx));ty=min(0,max(1920-1920*a,ty))
    M.append((a,tx,ty));O.append((Q[k]*a+[tx,ty]).round(2).tolist())
open(S+'gfx/glass.js','w').write('const GL='+json.dumps(O)+';')
r=sp.Popen(f'ffmpeg -v error -ss 149.6 -i {S}foot/IMG_3955.mov -frames:v {N} -vf fps=30,scale=in_color_matrix=bt709 -f rawvideo -pix_fmt bgr24 -',shell=True,stdout=sp.PIPE)
o=sp.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -vf "scale=out_color_matrix=bt709,eq=contrast=1.05:saturation=1.12,fps=30,settb=AVTB,format=yuv420p" -colorspace bt709 -c:v libx264 -preset veryfast -crf 14 {S}clips/s1.mp4',shell=True,stdin=sp.PIPE)
for k in range(N):
    f=np.frombuffer(r.stdout.read(2160*3840*3),np.uint8).reshape(3840,2160,3)
    if k==70:
        a=cv2.resize(f,(1080,1920),interpolation=3).astype(int);print('sync',[round(abs(a-cv2.imread(f'{S}drv/s/{k+1+d:03d}.png')).mean(),2) for d in(-2,-1,0,1,2)])
    a,tx,ty=M[k];o.stdin.write(cv2.warpAffine(f,np.float32([[a/2,0,tx],[0,a/2,ty]]),(1080,1920),flags=cv2.INTER_CUBIC).tobytes())
o.stdin.close();o.wait();print(N,'frames; zoom',z[:N].max().round(2),z[N-1].round(2))
