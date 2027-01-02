# virtual camera on the 4K source, locked to the car: clips/s0..s4.mp4 + glass.js / anch.js  (WORK=scratch dir, footage in $WORK/../foot)
import cv2,numpy as np,json,subprocess as sp,sys,os
W=os.environ['WORK'];H=os.path.dirname(os.path.abspath(__file__));FO=os.environ.get('FOOT',W+'/../foot')
sm=lambda x:x*x*(3-2*x)
# clip, source size, -ss, first source frame, source step per output frame, out frames, target x, target y, zoom (start,end), sprite scale, top extension (0 mirror trees, 1 stretched sky)
# steps under 1 are slow motion: in-between frames come from optical flow, so the whole truck stays in frame for the full line
SC=[(5893,1,66.8,60,.4286,183,500,1040,(1.25,1),1,1),(5874,2,.2,2,1,152,540,1010,(1,1.03),.83,1),(5872,2,.3,2,1,103,780,1160,(1,1.05),.76,1),(5882,2,0,1,.668,222,540,1140,(1,1.04),.8,0),(5893,1,4.9,20,.284,169,540,1090,(1.08,1),.62,1)]
def curve(x):return .975*(.35*x**1.35+.65*x)  # v1 glared, v2 was too dark: the truck stays close to the source footage, whites ease a touch
FLOOR=(1-.24*sm(np.linspace(0,1,670))**.8)[:,None,None].astype(np.float32)  # only the sunlit paving below the car eases down
def tone(im):
    im=cv2.LUT(im,LT);im[1250:]=(im[1250:]*FLOOR).astype(np.uint8);return im
LT=(curve(np.arange(256)/255)*255).round().astype(np.uint8)
def between(p,q,w):  # frame at fraction w between p and q by optical flow
    h=[cv2.resize(cv2.cvtColor(v,6),(540,960)) for v in(p,q)];d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);gy,gx=np.mgrid[0:1920,0:1080].astype(np.float32);o=[]
    for im,a,b,s in((p,h[0],h[1],w),(q,h[1],h[0],1-w)):
        f=cv2.resize(cv2.GaussianBlur(d.calc(a,b,None),(0,0),2),(1080,1920))*2;o.append(cv2.remap(im,gx-f[...,0]*s,gy-f[...,1]*s,1,borderMode=1))
    return cv2.addWeighted(o[0],1-w,o[1],w,0)
def run(k,dry=False):
    n,sz,ss,f0,st,N,X,Y,Z,K,sky=SC[k];t=np.linspace(0,1,N);u=sm(t);fit=lambda v,d=6:np.polyval(np.polyfit(t,v,d),t);P=f0+np.arange(N)*st
    d=json.load(open(f'{W}/drv/'+('q.json' if k==0 else f'a{k}.json')));Q=np.array(d['a']);sh=Q.shape;e=P-d['first'];assert e[0]>=0 and e[-1]<=len(Q)-1,(k,e[0],e[-1],len(Q))
    Q=Q.reshape(len(Q),-1);Q=np.array([np.interp(e,range(len(Q)),Q[:,c]) for c in range(Q.shape[1])]).T.reshape(N,*sh[1:])
    c=Q.mean(1) if k==0 else Q[:,:2];z=Z[0]+(Z[1]-Z[0])*u
    fx,fy=fit(c[:,0]),fit(c[:,1]);M=[];O=[]
    for i in range(N):
        a=z[i];tx=min(0,max(1080-1080*a,X-a*fx[i]));ty=max(1920-1920*a,Y-a*fy[i]);M.append((a,tx,ty))
        O.append((Q[i]*a+[tx,ty]).round(2).tolist() if k==0 else [round(c[i,0]*a+tx,2),round(c[i,1]*a+ty,2),round(Q[i,2]*a*K/z[0],4),round(Q[i,3],4)])
    print(k,'zoom',z.min().round(2),z.max().round(2),'top gap',round(max(m[2] for m in M)),'anchor',O[0] if k else O[0][3],O[-1] if k else O[-1][3],flush=True)
    json.dump(O,open(f'{W}/drv/o{k}.json','w'))
    if dry:return
    w,h=1080*sz,1920*sz;L=int(np.ceil(P[-1]))+1
    r=sp.Popen(f'ffmpeg -v error -ss {ss} -i {FO}/{n}.mov -frames:v {L} -vf "lut3d={W}/hlg.cube,format=bgr24" -fps_mode passthrough -f rawvideo -',shell=True,stdout=sp.PIPE)
    o=sp.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -vf "scale=out_color_matrix=bt709,eq=contrast=1.03:saturation=1.1,settb=AVTB,format=yuv420p" -colorspace bt709 -c:v libx264 -preset veryfast -crf 14 {W}/clips/s{k}.mp4',shell=True,stdin=sp.PIPE)
    def out(f,i):
        a,tx,ty=M[i];im=cv2.warpAffine(f,np.float32([[a/sz,0,tx],[0,a/sz,ty]]),(1080,1920),flags=cv2.INTER_CUBIC if a/sz>.6 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
        if sky and ty>1:h=int(np.ceil(ty))+3;im[:h]=cv2.GaussianBlur(im[h:h+12].mean(0,keepdims=True).astype(np.float32),(301,1),0).round()
        return im
    B={};j=-1
    def src(i):
        nonlocal j
        while j<i:
            b=r.stdout.read(w*h*3);j+=1;assert len(b)==w*h*3,(k,'source ended at',j);B[j]=np.frombuffer(b,np.uint8).reshape(h,w,3);B.pop(j-2,None)
            if j==f0+20:
                g=cv2.resize(B[j],(1080,1920),interpolation=3).astype(int);print(k,'sync',[round(float(abs(g-cv2.imread(f'{W}/trk/{k}/{j+q:03d}.jpg')).mean()),2) for q in(-2,-1,0,1,2)],flush=True)
        return B[i]
    for i in range(N):
        a=int(P[i]+1e-6);f=P[i]-a;im=out(src(a),i)
        if f>.02:im=between(im,out(src(a+1),i),float(f))
        o.stdin.write(tone(im).tobytes())
    o.stdin.close();o.wait();r.stdout.close();r.wait()
dry='dry' in sys.argv;ks=[int(x) for x in sys.argv[1:] if x.isdigit()] or range(5)
for k in ks:run(k,dry)
