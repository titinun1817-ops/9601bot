# scenes 1-4: track an anchor on the car, slow-mo with optical flow, reframe lower so Santa has room. -> clips/s2..5.mp4, gfx/anch.js
import cv2,numpy as np,json,subprocess as sp,sys
S='/tmp/claude-0/s/116196149655/scratchpad/'
sm=lambda x:x*x*(3-2*x)
# part, src start, src end, out frames, keyframes{srcsec:(x,y)}, box(dx0,dy0,dx1,dy1), target(x,y), zoom
SC=[(2,33.7,37.29,108,{33.7:(595,820),35.5:(697,815),37.2:(742,703)},(-110,-22,110,50),(600,1030),1.04,1.10),
(3,15.6,20.29,141,{15.7:(540,925),18:(612,905),20.2:(533,925)},(-260,-190,260,260),(540,1165),1.04,1.12),
(0,13.4,15.8,176,{13.5:(800,738),14.5:(686,758),15.2:(675,792),15.8:(574,812)},(-130,-12,130,90),(560,1130),1.06,1.2),
(2,20.3,24.1,203,{21.5:(247,985),24:(290,985)},(-200,-90,330,240),(330,1240),1.22,1.3)]
def frames(p,a,n):
    r=sp.Popen(f'ffmpeg -v error -ss {p*46+a} -i {S}foot/IMG_3955.mov -frames:v {n} -vf fps=30,scale=in_color_matrix=bt709 -f rawvideo -pix_fmt bgr24 -',shell=True,stdout=sp.PIPE)
    o=[]
    for _ in range(n):
        b=r.stdout.read(2160*3840*3)
        if len(b)<2160*3840*3:break
        o.append(cv2.resize(np.frombuffer(b,np.uint8).reshape(3840,2160,3),(1620,2880),interpolation=cv2.INTER_AREA))
    return o
res={}
only=[int(x) for x in sys.argv[1:]] or [1,2,3,4]
for si,(p,a,b,N,K,B,T,z0,z1) in enumerate(SC,1):
    if si not in only:continue
    n=int(round((b-a)*30))+2;F=frames(p,a,n);n=len(F)
    G=[cv2.createCLAHE(3,(12,12)).apply(cv2.cvtColor(cv2.resize(f,(1080,1920),interpolation=cv2.INTER_AREA),6)) for f in F]
    def step(i,j,q):
        m=np.zeros_like(G[0]);x,y,s=q;x0,y0,x1,y1=[int(v) for v in(x+B[0],y+B[1],x+B[2],y+B[3])];m[max(0,y0):y1,max(0,x0):min(1080,x1)]=255
        P=cv2.goodFeaturesToTrack(G[i],300,.01,6,mask=m);kw=dict(winSize=(25,25),maxLevel=4);A,s1,_=cv2.calcOpticalFlowPyrLK(G[i],G[j],P,None,**kw);R,s2,_=cv2.calcOpticalFlowPyrLK(G[j],G[i],A,None,**kw)
        ok=(s1[:,0]&s2[:,0]).astype(bool)&(np.linalg.norm((R-P)[:,0],axis=1)<.7)
        M,_=cv2.estimateAffinePartial2D(P[ok],A[ok],ransacReprojThreshold=1.5);v=M@[x,y,1];return np.array([v[0],v[1],s*np.hypot(M[0,0],M[1,0])])
    ks=sorted((int(np.clip(round((t-a)*30),0,n-1)),v) for t,v in K.items());Q=[None]*n
    fw={ks[0][0]:np.array([*ks[0][1],1.])}
    for i in range(ks[0][0],n-1):fw[i+1]=step(i,i+1,fw[i])
    for i in range(ks[0][0],0,-1):fw[i-1]=step(i,i-1,fw[i])
    corr=[(k,np.array(v)-fw[k][:2]) for k,v in ks];print(si,'frames',n,'drift',[c[1].round(1).tolist() for c in corr])
    kx=[c[0] for c in corr];Q=np.array([fw[i] for i in range(n)])
    for d in(0,1):Q[:,d]+=np.interp(range(n),kx,[c[1][d] for c in corr])
    u=np.minimum(np.arange(N)*(b-a)*30/(N-1),n-1.001);A=np.array([[np.interp(x,range(n),Q[:,d]) for d in range(3)] for x in u])
    tt=np.linspace(0,1,N);fx,fy=[np.polyval(np.polyfit(tt,A[:,d],5),tt) for d in(0,1)]
    z=z0+(z1-z0)*sm(tt);out=[]
    w=sp.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -vf "scale=out_color_matrix=bt709,eq=contrast=1.05:saturation=1.12,fps=30,settb=AVTB,format=yuv420p" -colorspace bt709 -c:v libx264 -preset veryfast -crf 14 {S}clips/s{si+1}.mp4',shell=True,stdin=sp.PIPE)
    dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);cache=None;gy,gx=np.mgrid[0:2880,0:1620].astype(np.float32);slow=(b-a)*30/N<.9
    for k in range(N):
        i=int(u[k]);f=u[k]-i
        if slow and .04<f<.96:
            if cache is None or cache[0]!=i:
                h=[cv2.resize(cv2.cvtColor(F[j],6),(540,960)) for j in(i,i+1)]
                cache=(i,*[cv2.resize(cv2.GaussianBlur(dis.calc(*q,None),(0,0),2),(1620,2880))*3 for q in((h[0],h[1]),(h[1],h[0]))])
            _,f01,f10=cache
            I0=cv2.remap(F[i],*[v.astype(np.float32) for v in(gx-f*f01[...,0],gy-f*f01[...,1])],1,borderMode=1);I1=cv2.remap(F[i+1],*[v.astype(np.float32) for v in(gx-(1-f)*f10[...,0],gy-(1-f)*f10[...,1])],1,borderMode=1);im=cv2.addWeighted(I0,1-f,I1,f,0)
        else:im=F[i+(f>=.5)]
        tx=T[0]-z[k]*fx[k];ty=T[1]-z[k]*fy[k];tx=min(0,max(1080-1080*z[k],tx))
        t=k/30
        if si==2 and 1.85<t<2.6:e=np.exp(-(t-1.85)*6);tx+=14*np.sin(t*75)*e;ty+=20*np.cos(t*62)*e
        w.stdin.write(cv2.warpAffine(im,np.float32([[z[k]/1.5,0,tx],[0,z[k]/1.5,ty]]),(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).tobytes())
        out.append([round(A[k,0]*z[k]+tx,2),round(A[k,1]*z[k]+ty,2),round(A[k,2]/A[0,2]*z[k]/z0,4)])
    w.stdin.close();w.wait();o=np.array(out);print('  anchor out',o[0],o[N//2],o[-1],'ty max',(T[1]-z*fy).max().round())
    json.dump(out,open(f'{S}drv/an{si}.json','w'))
import os
open(S+'gfx/anch.js','w').write('const AN=['+','.join(['0']+[open(f'{S}drv/an{i}.json').read() if os.path.exists(f'{S}drv/an{i}.json') else '[]' for i in(1,2,3,4)])+'];')
