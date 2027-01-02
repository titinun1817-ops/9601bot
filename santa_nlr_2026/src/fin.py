import sys,numpy as np,cv2
from pymatting import estimate_foreground_ml
S=sys.argv[1];W=2400;k=W/1600
bx={}
for f in sys.argv[2:]:
    im=cv2.imread(f'{S}/ph/{f}.jpg');H=round(im.shape[0]*W/im.shape[1]);im=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA)
    a=cv2.imread(f'{S}/ph/{f}_isa.png',0)/255.;a=cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
    a=np.clip((a-.45)/.4,0,1);a=a*a*(3-2*a)
    n,l,st,_=cv2.connectedComponentsWithStats((a>.05).astype(np.uint8));m=1+st[1:,4].argmax();a[l!=m]=0
    P=lambda p:(np.array(p)*k*16).round().astype(np.int32)
    if f=='5397':
        yy,xx=np.mgrid[0:H,0:W]/k;a[(yy<185+(xx-612)*.025)&(xx>560)]=0
    if f=='5400':
        q=np.zeros((H,W),np.uint8)
        for p in([(1394,581),(1395,540),(1398,503),(1405,499),(1413,503),(1418,535),(1419,560),(1415,578),(1409,581)],[(1347,565),(1352,560),(1359,564),(1366,585),(1367,600),(1363,607),(1356,603),(1349,585)]):cv2.fillPoly(q,[P(p)],255,cv2.LINE_AA,4)
        cv2.polylines(q,[P([(1262,617),(1300,618),(1345,619.5),(1390,620.5),(1402,614),(1408,602),(1408,580)])],False,255,10,cv2.LINE_AA,4)
        cv2.polylines(q,[P([(1364,602),(1372,618)])],False,255,6,cv2.LINE_AA,4)
        a=np.maximum(a,q/255.)
    if f=='5400':
        q=np.zeros((H,W),np.uint8);cv2.fillPoly(q,[P([(1250,617),(1284,618),(1285,650),(1279,656),(1250,652)])],255,cv2.LINE_AA,4);a=np.maximum(a,q/255.)
    if f=='5398':a[148+1080:148+1195,371-4:371+27]=0;a[148+1188:148+1300,371+1050:371+1200]=0
    a=cv2.GaussianBlur(a.astype(np.float32),(0,0),.8)
    F=estimate_foreground_ml((im[:,:,::-1]/255.).astype(np.float64),a.astype(np.float64))
    ys,xs=np.where(a>.1);b=(xs.min()-4,ys.min()-4,xs.max()+4,ys.max()+4);bx[f]=b
    o=np.dstack([F[:,:,::-1].clip(0,1),a])*255;cv2.imwrite(f'{S}/app/t{f}.png',o[b[1]:b[3],b[0]:b[2]].round().astype(np.uint8));print(f,(W,H),b,b[2]-b[0],b[3]-b[1])
