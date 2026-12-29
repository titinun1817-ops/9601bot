import cv2,numpy as np,subprocess,sys
from concurrent.futures import ProcessPoolExecutor
B={'a14':[(0,464,1400,196,114),(60,458,1328,168,98)],'a2':[(32,764,1225,124,103),(0,368,1098,120,78),(16,492,1166,138,100)],'a3':[(25,455,1362,155,98)],'a4':[(22,712,812,184,145)],'a10':[(33,442,1275,136,97),(0,445,1328,172,115)],'a11':[(41,285,1304,128,78)],'a12':[(46,304,1261,99,66)],'a13':[(50,204,1255,100,64)],'b16':[(33,690,950,130,72)],'b17':[(5,706,1416,110,114),(110,173,1253,108,102),(33,88,1420,180,225)]}
K={'a9':[(0,1005,1300,130,112),(76,991,1281,130,105)]}
LIM={('b17',2):(8,60),('a2',1):(0,12),('a2',2):(6,28),('a10',1):(0,20),('b17',0):(0,34),('b17',1):(58,999),('a2',0):(0,45)}
def blur(im,b,g=1.12):
    x,y,w,h=b;cx,cy=x+w/2,y+h/2;w*=g;h*=1.12
    x0,y0,x1,y1=[int(v) for v in(max(0,cx-w/2),max(0,cy-h/2),min(1080,cx+w/2),min(1920,cy+h/2))]
    if x1-x0<4 or y1-y0<4:return
    r=im[y0:y1,x0:x1];g=cv2.resize(cv2.resize(r,(max(1,(x1-x0)//24),max(1,(y1-y0)//24)),interpolation=cv2.INTER_AREA),(x1-x0,y1-y0),interpolation=cv2.INTER_CUBIC)
    m=np.zeros(r.shape[:2],np.float32);cv2.rectangle(m,(4,4),(x1-x0-5,y1-y0-5),1,-1);m=cv2.GaussianBlur(m,(0,0),2.5)[...,None]
    im[y0:y1,x0:x1]=(g*m+r*(1-m)).astype(np.uint8)
def run(n):
    cv2.setNumThreads(1);c=cv2.VideoCapture(f'seg/{n}.mp4');F=[]
    while 1:
        ok,f=c.read()
        if not ok:break
        F.append(f)
    T=[[] for _ in F];log=[]
    for j,(k,*b) in enumerate(B.get(n,[])):
        lo,hi=LIM.get((n,j),(0,999))
        for rng in(range(k,len(F)),range(k,-1,-1)):
            t=cv2.TrackerCSRT_create();t.init(F[k],tuple(b));p=b;lost=0
            for i in rng:
                if i!=k:
                    ok,q=t.update(F[i])
                    if not ok or q[0]+q[2]<8 or q[0]>1072: log.append((i,'lost'));break
                    p=q
                if not(i==k and rng.step<0) and lo<=i<=hi:T[i].append(p)
    if n in K:
        (a,*u),(b,*v)=K[n]
        for i in range(len(F)):T[i].append([p+(q-p)*(i-a)/(b-a) for p,q in zip(u,v)])
    o=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','12','-pix_fmt','yuv420p','-threads','1',f'bl/{n}.mp4'],stdin=subprocess.PIPE)
    d=[]
    for i,f in enumerate(F):
        for b in T[i]:blur(f,b,1.65 if n=='a10' else 1.12)
        o.stdin.write(f.tobytes())
        if i in(0,len(F)//4,len(F)//2,len(F)*3//4,len(F)-7):d.append(cv2.resize(f[750:1650],(378,315)))
    o.stdin.close();o.wait();cv2.putText(d[0],n,(5,30),0,1,(0,255,0),2);return np.hstack(d),(n,log)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as e:r=list(e.map(run,sys.argv[1:] or list(B)+list(K)))
    cv2.imwrite('../sh/bl.jpg',np.vstack([x[0] for x in r]));print([x[1] for x in r])
