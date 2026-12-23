# virtual camera on the 4K source, locked to the car: clips/s0..s4.mp4 + glass.js / anch.js  (WORK=scratch dir, footage in $WORK/../foot)
import cv2,numpy as np,json,subprocess as sp,sys,os
W=os.environ['WORK'];H=os.path.dirname(os.path.abspath(__file__));FO=os.environ.get('FOOT',W+'/../foot')
sm=lambda x:x*x*(3-2*x)
# clip, -ss, first proxy frame, out frames, target x, target y (start,end), zoom (start,end), sprite scale
# v2: whole car in frame in every shot; last value = top extension: 0 mirror (trees), 1 stretched sky
SC=[(7577,4.4,8,153,525,(1015,1010),(530,575),1,1),(7548,3.0,1,157,540,(1000,1000),(1,1),.83,0),(7577,27.9,2,124,382,(1160,1160),(1.36,1.42),.76,1),(7562,.2,1,182,540,(1140,1140),(1,1.04),.8,1),(7542,.5,1,165,600,(1165,1165),(1,1.05),.56,1)]
MEAN=122  # target luma of the car half; v1 was 122-155 against 102-119 in the MU-X clip
FLOOR=(1-.42*sm(np.linspace(0,1,670))**.8)[:,None,None].astype(np.float32)*1  # sunlit paving under the car fades down
def curve(x,g):return .92*(.7*x**g+.3*x)  # mids and whites come down, tyres and grille keep detail
def grade(im):  # weakest gamma that reaches MEAN, never past 1.6 so the paint stays its real grey
    y=cv2.cvtColor(im,6)[900:].ravel()/255;g=1.15
    while g<1.6 and curve(y,g).mean()*255>MEAN:g+=.05
    return g,(curve(np.arange(256)/255,g)*255).round().astype(np.uint8)
def run(k,dry=False):
    n,ss,f0,N,X,Y,Z,K,sky=SC[k];t=np.linspace(0,1,N);u=sm(t);fit=lambda v,d=6:np.polyval(np.polyfit(t,v,d),t)
    if k==0:
        Q=np.array(json.load(open(W+'/drv/q.json')))[f0-8:f0-8+N];c=Q.mean(1);w=fit(np.linalg.norm(Q[:,2]-Q[:,3],axis=1),5);z=np.minimum((Z[0]+(Z[1]-Z[0])*u)/w,2.1)
    else:
        d=json.load(open(f'{W}/drv/a{k}.json'));Q=np.array(d['a'])[f0-d['first']:f0-d['first']+N];c=Q[:,:2];assert len(c)==N
        z=Z[0]+(Z[1]-Z[0])*u
        if k==2:z=z/fit(Q[:,2],4)
    fx,fy=fit(c[:,0]),fit(c[:,1]);y=Y[0]+(Y[1]-Y[0])*u;M=[];O=[]
    for i in range(N):
        a=z[i];tx=min(0,max(1080-1080*a,X-a*fx[i]));ty=max(1920-1920*a,y[i]-a*fy[i]);M.append((a,tx,ty))
        O.append((Q[i]*a+[tx,ty]).round(2).tolist() if k==0 else [round(c[i,0]*a+tx,2),round(c[i,1]*a+ty,2),round(Q[i,2]*a*K,4)])
    if k:
        b=O[0][2]
        for o in O:o[2]=round(o[2]/b*K,4)
    print(k,'zoom',z.min().round(2),z.max().round(2),'top gap',round(max(m[2] for m in M)),'anchor',O[0] if k else O[0][3],O[-1] if k else O[-1][3],flush=True)
    json.dump(O,open(f'{W}/drv/o{k}.json','w'))
    if dry:return
    r=sp.Popen(f'ffmpeg -v error -ss {ss} -i {FO}/{n}.mov -frames:v {f0-1+N} -vf "lut3d={W}/hlg.cube,format=bgr24" -fps_mode passthrough -f rawvideo -',shell=True,stdout=sp.PIPE)
    o=sp.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -vf "scale=out_color_matrix=bt709,eq=contrast=1.04:saturation=1.08,settb=AVTB,format=yuv420p" -colorspace bt709 -c:v libx264 -preset veryfast -crf 14 {W}/clips/s{k}.mp4',shell=True,stdin=sp.PIPE)
    S=2160*3840*3;off=int(k==2)  # clip 2 seeks one frame later than its proxy (see sync line)
    for i in range(1-f0+off,N):
        b=r.stdout.read(S)
        if i<0:continue
        f=np.frombuffer(b,np.uint8).reshape(3840,2160,3)
        if i==40:
            g=cv2.resize(f,(1080,1920),interpolation=3).astype(int);print(k,'sync',[round(abs(g-cv2.imread(f'{W}/trk/{k}/{f0+i+q:03d}.jpg')).mean(),2) for q in(-2,-1,0,1,2)],flush=True)
        a,tx,ty=M[i];im=cv2.warpAffine(f,np.float32([[a/2,0,tx],[0,a/2,ty]]),(1080,1920),flags=cv2.INTER_CUBIC if a>1.2 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
        if sky and ty>1:h=int(np.ceil(ty))+3;im[:h]=cv2.GaussianBlur(im[h:h+12].mean(0,keepdims=True).astype(np.float32),(301,1),0).round()
        if i==0:
            g,LT=grade(im);print(k,'gamma',round(g,2),flush=True)
        im=cv2.LUT(im,LT);im[1250:]=(im[1250:]*FLOOR).astype(np.uint8);o.stdin.write(im.tobytes())
    o.stdin.close();o.wait()
dry='dry' in sys.argv;ks=[int(x) for x in sys.argv[1:] if x.isdigit()] or range(5)
for k in ks:run(k,dry)
