# graded frames (fr/N/00000.jpg) and cut-outs (fr/N/m00000.webp).  prep.py frames | prep.py matte N..
import cv2,numpy as np,os,sys
from concurrent.futures import ProcessPoolExecutor
x=np.arange(256)/255;s=x+.16*np.sin(2*np.pi*(x-.5))*-.0  # base curve below
curve=np.clip(x-.055*np.sin(2*np.pi*x),0,1)
L=np.stack([curve*.985+.015*(1-x),curve,np.clip(curve*1.02,0,1)],1);L=(L*255).round().astype(np.uint8)[None]  # cool shadows, warm highlights
def src(n):
    c=cv2.VideoCapture(f'bl/{n}.mp4' if os.path.exists(f'bl/{n}.mp4') else f'seg/{n}.mp4');o=[]
    while 1:
        ok,f=c.read()
        if not ok:return o
        o.append(f)
def grade(f):
    f=cv2.LUT(f,L);h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV);h[...,1]=cv2.convertScaleAbs(h[...,1],alpha=1.15);f=cv2.cvtColor(h,cv2.COLOR_HSV2BGR)
    b=cv2.GaussianBlur(cv2.resize(cv2.subtract(f,(190,)*4),(270,480)),(0,0),9);return cv2.add(f,cv2.convertScaleAbs(cv2.resize(b,(1080,1920)),alpha=.55)) # highlight bloom
def frames(n):
    cv2.setNumThreads(1);os.makedirs(f'fr/{n}',exist_ok=True);F=src(n)
    for i,f in enumerate(F):cv2.imwrite(f'fr/{n}/{i:05d}.jpg',grade(f),[1,93])
    return n,len(F)
def matte(n):
    from mat import sess,isnet
    S=sess('m/isnet.onnx',2);H=sess('m/human.onnx',2) if n=='a9' else None;A=[];F=src(n)
    for f in F:
        a=isnet(S,f)
        if H:
            z=cv2.resize(f,(320,320))[:,:,::-1].astype('f4');z=(z/z.max()-np.float32([.485,.456,.406]))/np.float32([.229,.224,.225])
            h=H.run(None,{H.get_inputs()[0].name:z.transpose(2,0,1)[None]})[0][0,0];h=cv2.GaussianBlur(cv2.dilate(cv2.resize(h,(1080,1920)),np.ones((25,25))),(0,0),6);a=a*np.clip(h*1.6-.2,0,1);a=np.clip((a-.45)/.45,0,1)
        else:a=np.clip((a-.12)/.76,0,1)
        A.append(cv2.erode(a,np.ones((3,3))))
    for i,f in enumerate(F):
        a=.2*A[max(0,i-1)]+.6*A[i]+.2*A[min(len(A)-1,i+1)]
        cv2.imwrite(f'fr/{n}/m{i:05d}.webp',np.dstack([grade(f),(a*255).astype(np.uint8)]),[cv2.IMWRITE_WEBP_QUALITY,90])
    print(n,'matte',len(F),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='frames':
        with ProcessPoolExecutor(4) as e:print(list(e.map(frames,'a1 a2 a4 a5 a6 a7 a8 a9 a10 a11 a12'.split())))
        # studio car: real logo card over the licence plate
        c=cv2.imread('cut_9118.png',-1);l=cv2.imread('logo05.png',-1).astype('f4');l=l/(257 if l.max()>255 else 1);P=np.full((640,1300,3),246,'f4');q=cv2.resize(l,(1180,294));a=q[...,3:]/255;P[173:467,60:1240]=q[...,:3]*a+P[173:467,60:1240]*(1-a)
        o=np.float32([1380,740]);Q=np.float32([[143,193],[812,150],[824,515],[150,554]])/3+o;M=cv2.getPerspectiveTransform(np.float32([[0,0],[1300,0],[1300,640],[0,640]]),Q)
        W=cv2.warpPerspective(cv2.GaussianBlur(P,(0,0),2.2),M,(c.shape[1],c.shape[0]),flags=cv2.INTER_AREA);m=cv2.warpPerspective(np.ones((640,1300),'f4'),M,(c.shape[1],c.shape[0]))[...,None]
        b=(W*.9*m+c[...,:3]*(1-m)).astype(np.uint8);al=c[...,3].astype('f4')/255;al=cv2.erode(np.clip((al-.1)/.8,0,1),np.ones((3,3)))
        cv2.imwrite('car34.webp',np.dstack([b,(al*255).astype(np.uint8)]),[cv2.IMWRITE_WEBP_QUALITY,95])
        c=cv2.imread('cut_9124.png',-1);al=cv2.erode(np.clip((c[...,3]/255.-.1)/.8,0,1),np.ones((3,3)));cv2.imwrite('carside.webp',np.dstack([c[...,:3],(al*255).astype(np.uint8)]),[cv2.IMWRITE_WEBP_QUALITY,95])
        cv2.imwrite('../sh/plate.jpg',cv2.resize(b,None,fx=.5,fy=.5))
    else:
        for n in sys.argv[2:]:matte(n)
