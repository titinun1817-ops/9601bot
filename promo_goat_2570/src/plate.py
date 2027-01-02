# NLR shot 9089: blur the customer's number plate, following it as the camera pulls back
import cv2,numpy as np,os,subprocess as sp
W=os.environ['WORK'];q=['-v','error','-nostdin']
r=sp.Popen(['ffmpeg',*q,'-i',W+'/nlr/9089.mov','-vf','fps=60,scale=1080:1920,zscale=tin=bt709:min=bt2020nc:pin=bt2020:rin=tv:t=linear,format=gbrpf32le,zscale=p=bt709,zscale=t=bt709:m=bt709:r=tv,format=yuv444p,scale=in_color_matrix=bt709:in_range=tv,format=bgr24','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=sp.PIPE)
o=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','60','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','12','-pix_fmt','yuv420p',W+'/9089_raw_plate.mp4'],stdin=sp.PIPE)
K=np.array([[2.7,140,500,62],[3.2,140,455,60],[3.7,140,421,58],[4.2,137,394,50],[4.7,132,366,44],[5.2,135,354,40],[5.7,134,345,38],[6.2,133,342,38]]);K[:,1:]*=4;i=0
while True:
    b=r.stdout.read(1080*1920*3)
    if len(b)<1080*1920*3:break
    f=np.frombuffer(b,np.uint8).reshape(1920,1080,3).copy();t=i/60;i+=1
    if t>=2.7:
        x,y,w=[np.interp(t,K[:,0],K[:,j]) for j in(1,2,3)];y+=w*.08;hw,hh=int(w*.72),int(w*.52)
        x0,x1,y0,y1=int(max(0,x-hw)),int(min(1080,x+hw)),int(max(0,y-hh)),int(min(1920,y+hh))
        if y1-y0>8:
            c=f[y0:y1,x0:x1].astype(np.float32);b2=cv2.GaussianBlur(cv2.resize(cv2.resize(c,(7,3),interpolation=cv2.INTER_AREA),(x1-x0,y1-y0),interpolation=cv2.INTER_CUBIC),(0,0),9);m=np.zeros(c.shape[:2],np.float32);e=max(4,int(hh*.16));m[e:-e,e:-e]=1;m=cv2.GaussianBlur(m,(0,0),e/2)[...,None];f[y0:y1,x0:x1]=(b2*m+c*(1-m)).astype(np.uint8)
    o.stdin.write(f.tobytes())
o.stdin.close();o.wait()
