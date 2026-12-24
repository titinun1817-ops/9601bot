from PIL import Image;import subprocess
K=.75;im=Image.open('door.jpg');im=im.resize((int(4032*K),int(3024*K)),Image.LANCZOS)
def seg(out,n,a,b):
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','eq=contrast=1.05:saturation=1.04:gamma=1.06,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    for i in range(n):
        u=i/(n-1);u=u*u*(3-2*u)*.5+u*.5;cx,cy,h=[(p0+(p1-p0)*u)*K for p0,p1 in zip(a,b)];s=h/1920;w=1080*s
        p.stdin.write(im.transform((1080,1920),Image.AFFINE,(s,0,cx-w/2,0,s,cy-h/2),Image.BICUBIC).tobytes())
    p.stdin.close();p.wait()

seg('s4.mp4',39,(2140,1700,2420),(2140,1740,2260))

seg('s3.mp4',96,(1850,1512,3020),(2430,1512,3020))
seg('s5.mp4',102,(2150,1500,2900),(2150,1330,1820))
