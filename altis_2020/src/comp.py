# comp.py clip lo hi  -> part file ; comp.py clip still t1,t2
import cv2,numpy as np,subprocess,sys,os
import edl,voice
c=int(sys.argv[1]);L=[edl.C1,edl.C2][c-1];ST=[voice.S1,voice.S2][c-1];N=round(ST['end']*30)
# hard cuts (continuous speech or same take); every other cut is a whip pan
HARD={'b3','b18'}|({'a3','a12'} )
PUNCH={'b1':[(1.3,1.1)],'b9':[(1.9,1.12)],'b10':[(1.9,1.1),(3.6,1.0)],'b11':[(1.25,1.12)],'b12':[(1.95,1.15)],'a1':[(1.4,1.12)],'a9':[(1.05,1.12)]}
cv2.setNumThreads(1)
fr0={s[0]:round(ST[s[0]]*30) for s in L};order=[s[0] for s in L]
caps={};pos={}
def get(n,i):
    if n not in caps:
        p=f'bl/{n}.mp4' if os.path.exists(f'bl/{n}.mp4') else f'seg/{n}.mp4';caps[n]=cv2.VideoCapture(p);pos[n]=(-1,None)
    k,f=pos[n]
    if i<k or i>k+40: caps[n].set(1,i);k=i-1
    while k<i:
        ok,g=caps[n].read()
        if not ok:break
        f=g;k+=1
    pos[n]=(k,f);return f
lut=np.clip(((np.arange(256)/255-.5)*1.05+.5)*255+3,0,255).astype(np.uint8)
def base(i):
    n=[o for o in order if fr0[o]<=i][-1];j=i-fr0[n];d=next(s[3] for s in L if s[0]==n);t=j/30
    f=get(n,j);z=1+.04*t/d
    for a,zz in PUNCH.get(n,[]):
        if t>=a: z=1+.04*t/d+(zz-1)*(1-(1-min(1,(t-a)/.15))**3)
    if n=='a1' : z=max(z,1)
    if z>1.002:
        cy=700 if n in PUNCH else 960;M=np.float32([[z,0,540*(1-z)],[0,z,cy*(1-z)]]);f=cv2.warpAffine(f,M,(1080,1920),flags=cv2.INTER_LINEAR)
    f=cv2.LUT(f,lut);h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV);h[...,1]=cv2.convertScaleAbs(h[...,1],alpha=1.08);f=cv2.cvtColor(h,cv2.COLOR_HSV2BGR)
    # whip pan: +-4 frames round the cut
    k=order.index(n);W=4;dx=0
    if k and n not in HARD and j<W: u=(W-j)/W;dx=(1 if k%2 else -1)*u**2*700
    if k+1<len(order) and order[k+1] not in HARD:
        r=fr0[order[k+1]]-i
        if r<=W: u=(W+1-r)/W;dx=-(1 if (k+1)%2 else -1)*u**2*450
    if dx:
        f=cv2.copyMakeBorder(f,0,0,900,900,cv2.BORDER_REFLECT_101);o=int(900-dx);f=f[:,max(0,o):max(0,o)+1080]
        f=cv2.blur(f,(max(3,int(abs(dx)*.28)|1),1))
    return f
def frame(i):
    f=base(i);p=f'ov{c}/{i:05d}.png'
    o=cv2.imread(p,-1)
    if o is not None:
        a=o[...,3:].astype(np.uint16);t=f[:900].astype(np.uint16);f=f.copy();f[:900]=((o[...,:3].astype(np.uint16)*a+t*(255-a)+127)//255).astype(np.uint8)
    return f
if sys.argv[2]=='still':
    X=[cv2.resize(frame(round(float(t)*30)),(270,480)) for t in sys.argv[3].split(',')]
    while len(X)%7:X.append(X[0]*0)
    cv2.imwrite(f'../sh/c{c}.jpg',np.vstack([np.hstack(X[i:i+7]) for i in range(0,len(X),7)]))
else:
    a,b=int(sys.argv[2])*N//4,(int(sys.argv[2])+1)*N//4
    o=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',f'part{c}_{sys.argv[2]}.mp4'],stdin=subprocess.PIPE)
    for i in range(a,b):o.stdin.write(frame(i).tobytes())
    o.stdin.close();o.wait()
