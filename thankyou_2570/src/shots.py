import cv2,numpy as np,subprocess as sp,sys
from concurrent.futures import ThreadPoolExecutor
from edl import *
cv2.setNumThreads(1)
def im(n):return cv2.imread(f'{P}/{n}.jpg')
def win(g,cx,cy,w,h,z): # subpixel crop, aspect w:h, slow push
    H,Wd=g.shape[:2];s=min(Wd/w,H/h)/z;hw,hh=w*s/2,h*s/2;cx=min(max(cx,hw),Wd-hw);cy=min(max(cy,hh),H-hh)
    M=np.float32([[1/s,0,w/2-cx/s],[0,1/s,h/2-cy/s]]);return cv2.warpAffine(g,M,(w,h),flags=cv2.INTER_LANCZOS4 if s<1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
def go(i):
    a,s=SH[i];e=SH[i+1][0] if i+1<len(SH) else DUR;n=round(e*30)-round(a*30);o=f'{W}/seg/{i:02d}.mp4'
    enc=['-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-r','30',o]
    if s[0]=='v':sp.run(['ffmpeg','-v','error','-y','-ss',str(s[2]),'-i',f'{W}/raw/{s[1]}.mov','-an','-vf','fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,eq=contrast=1.05:saturation=1.1:brightness=0.02,setsar=1,tpad=stop_mode=clone:stop_duration=1','-frames:v',str(n)]+enc,check=True);return
    p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-']+enc,stdin=sp.PIPE)
    g=[im(s[1])] if s[0]=='p' else [im(s[1][0]),im(s[2][0])]
    for f in range(n):
        z=1+.05*f/n
        if s[0]=='p':x=win(g[0],s[2],g[0].shape[0]/2+60,1080,1920,z)
        else:x=np.vstack([win(g[0],*s[1][1:],1080,960,z),win(g[1],*s[2][1:],1080,960,1.05-.05*f/n)]);x[954:966]=255
        p.stdin.write(x.tobytes())
    p.stdin.close();assert p.wait()==0
with ThreadPoolExecutor(3) as ex:list(ex.map(go,range(int(os.environ.get('FROM',0)),len(SH))))
open(W+'/seg/l.txt','w').write(''.join(f"file '{i:02d}.mp4'\n" for i in range(len(SH))))
