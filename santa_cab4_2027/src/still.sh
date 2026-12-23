# contact sheet of stills: still.sh out.jpg cols frame...
o=$1;c=$2;shift 2;python3 - $o $c "$@" <<'P'
import cv2,sys,os,numpy as np
o,c,*F=sys.argv[1:];c=int(c);v=cv2.VideoCapture(os.environ['WORK']+'/clips/base.mp4');L=[]
for f in map(int,F):
    v.set(1,f);b=v.read()[1].astype(float);g=cv2.imread(f'st/{f}.png',-1).astype(float);a=g[...,3:]/255;im=b*(1-a)+g[...,:3]*a;L.append(cv2.resize(im.astype(np.uint8),(480,853),interpolation=3))
cv2.imwrite(o,np.vstack([np.hstack(L[i:i+c]) for i in range(0,len(L),c)]))
P
