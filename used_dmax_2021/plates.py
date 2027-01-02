# Track license plates by template matching and blur them in place. Run with an OpenCV python.
import cv2, glob, json, sys, numpy as np
INIT={'g2':(764,1272,120,68),'g5':(630,1184,110,60),'g6':(100,1384,230,115),'g7':(232,1268,110,64),
 'g8':(864,1212,104,56),'g9':(148,1158,104,58),'g10':(730,1160,96,54),'g11':(800,1212,108,58),
 'g12':(400,1160,110,58),'g14':(1000,1130,175,165),'g16':(240,1272,84,50)}
KEYS={'g15':[(1,468,1072,40,26),(60,514,1096,58,32),(120,556,1164,80,44)]}
dbg=sys.argv[1] if len(sys.argv)>1 else None
def blur(im,cx,cy,w,h,sx=1.35,sy=1.5):
    w,h=int(w*sx),int(h*sy); x0,y0=max(0,int(cx-w/2)),max(0,int(cy-h/2)); x1,y1=min(1080,x0+w),min(1920,y0+h)
    if x1<=x0 or y1<=y0: return
    roi=im[y0:y1,x0:x1]; b=cv2.GaussianBlur(cv2.resize(cv2.resize(roi,(max(1,(x1-x0)//10),max(1,(y1-y0)//10))),(x1-x0,y1-y0)),(0,0),6)
    m=np.zeros((y1-y0,x1-x0),np.float32); cv2.rectangle(m,(4,4),(x1-x0-5,y1-y0-5),1,-1); m=cv2.GaussianBlur(m,(0,0),3)[...,None]
    im[y0:y1,x0:x1]=(b*m+roi*(1-m)).astype(np.uint8)
log={}
ONLY=sys.argv[2:] or list(INIT)
for n,(cx,cy,w,h) in [(k,INIT[k]) for k in ONLY if k in INIT]:
    fs=sorted(glob.glob(f'gframes/{n}/*.jpg')); ims=[cv2.imread(f) for f in fs]
    g=cv2.cvtColor(ims[0],cv2.COLOR_BGR2GRAY); tpl=g[cy-h//2:cy+h//2,cx-w//2:cx+w//2].copy() if cx-w//2>=0 else None
    boxes=[]; lost=False; carry=0
    for i,im in enumerate(ims):
        if i>0 and not lost and tpl is not None:
            g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); best=(-1,)
            for s in (0.95,1,1.05):
                t=cv2.resize(tpl,None,fx=s,fy=s); th,tw=t.shape; r=int(max(w,h)*0.9)
                X0,Y0=max(0,int(cx-tw/2-r)),max(0,int(cy-th/2-r)); X1,Y1=min(1080,int(cx+tw/2+r)),min(1920,int(cy+th/2+r))
                if X1-X0<=tw or Y1-Y0<=th: continue
                res=cv2.matchTemplate(g[Y0:Y1,X0:X1],t,cv2.TM_CCOEFF_NORMED); _,v,_,p=cv2.minMaxLoc(res)
                if v>best[0]: best=(v,X0+p[0]+tw/2,Y0+p[1]+th/2,tw,th)
            if best[0]<0.4:
                if carry<10 and len(boxes)>1 and boxes[-1] and boxes[-2]:
                    carry+=1; cx+=boxes[-1][0]-boxes[-2][0]; cy+=boxes[-1][1]-boxes[-2][1]
                else: lost=True
            else:
                _,cx,cy,w,h=best; cx,cy,w,h=int(cx),int(cy),int(w),int(h)
                tpl=g[cy-h//2:cy+h//2,cx-w//2:cx+w//2].copy() if (cx-w//2>=0 and cy-h//2>=0 and cx+w//2<=1080) else tpl
        boxes.append(None if lost else (cx,cy,w,h))
    log[n]=[boxes[0],boxes[len(boxes)//2],boxes[-1],sum(b is None for b in boxes)]
    for f,im,b in zip(fs,ims,boxes):
        if b: blur(im,*b,*( (2.3,2.0) if n=='g12' else (1.35,1.5))); cv2.imwrite(f,im,[cv2.IMWRITE_JPEG_QUALITY,95])
for n,ks in [(k,v) for k,v in KEYS.items() if k in ONLY]:
    fs=sorted(glob.glob(f'gframes/{n}/*.jpg'))
    for i,f in enumerate(fs,1):
        for a,b in zip(ks,ks[1:]):
            if a[0]<=i<=b[0]:
                u=(i-a[0])/(b[0]-a[0]); v=[a[k]+(b[k]-a[k])*u for k in range(1,5)]; break
        im=cv2.imread(f); blur(im,*v); cv2.imwrite(f,im,[cv2.IMWRITE_JPEG_QUALITY,95])
print(json.dumps(log))
