import subprocess
from concurrent.futures import ThreadPoolExecutor
from edl import *
def x(s):
    n,c,t,d,z,cx,cy=s;w=round(1/z,4);X=min(max(cx-w/2,0),1-w);Y=min(max(cy-w/2,0),1-w)
    subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-ss',str(t),'-i',f'../dl/IMG_{c}.MOV','-t',str(d+.2),'-an','-vf',f'crop=iw*{w}:ih*{w}:iw*{X:.4f}:ih*{Y:.4f},scale=1080:1920:flags=lanczos,fps=30,setsar=1','-c:v','libx264','-preset','veryfast','-crf','12','-threads','2',f'seg/{n}.mp4'],check=True)
with ThreadPoolExecutor(3) as e: list(e.map(x,C1+C2))
