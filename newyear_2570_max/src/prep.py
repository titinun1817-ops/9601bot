import cv2,numpy as np,onnxruntime as o,time,sys,subprocess
R={'9417':(0,14.36),'9418':(1.2,12.0),'9425':(1.3,7.0),'9424':(2.4,7.6),'9427':(1.3,6.7),'9409':(0,4.8),'9411':(1.2,9.1),'9426':(3.8,6.66),'9412':(2.1,12.9),'9414':(.9,15.3)}
so=o.SessionOptions();so.intra_op_num_threads=1;S=o.InferenceSession('../mdl/rvm.onnx',so,providers=['CPUExecutionProvider']);xs=np.arange(720)
for c in sys.argv[1:]:
    t0=time.time();a,z=R[c]
    subprocess.run(f'ffmpeg -v error -y -threads 2 -i src/{c}.mov -map 0:v:0 -an -vf fps=30,trim={a}:{z},setpts=PTS-STARTPTS,scale=1620:2880:flags=bicubic -c:v libx264 -preset ultrafast -crf 10 -g 15 -pix_fmt yuv420p p/{c}.mp4',shell=True,check=True)
    v=cv2.VideoCapture(f'p/{c}.mp4');r=[np.zeros((1,1,1,1),np.float32)]*4;P=[]
    while 1:
        k,f=v.read()
        if not k:break
        x=cv2.cvtColor(cv2.resize(f,(720,1280),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB).transpose(2,0,1)[None].astype(np.float32)/255
        for _ in range(1 if P else 3):fg,al,*r=S.run(None,{'src':x,**{f'r{i+1}i':r[i] for i in range(4)},'downsample_ratio':np.array([.4],np.float32)})
        P.append((al[0,0]*255).astype(np.uint8))
    P=np.array(P);n=len(P);np.save(f'p/{c}.npy',P);cx=[];hy=[]
    for p in P:
        q=p.astype(np.float32);w=np.where(q.sum(1)/255>14)[0];t=w[0] if len(w) else 480;hy.append(t/1280);q=q[t:t+150];cx.append((q.sum(0)*xs).sum()/max(1,q.sum())/720)
    def sm(a,k=31):a=np.array([np.median(a[max(0,i-7):i+8]) for i in range(n)]);w=np.hanning(k+2)[1:-1];return np.convolve(np.pad(a,k//2,mode='edge'),w/w.sum(),'valid')
    np.savez(f'p/{c}_t.npz',cx=sm(cx),hy=sm(hy),off=a);print(c,n,'s',round(time.time()-t0),'cx',sm(cx)[::45].round(2),'hy',sm(hy)[::45].round(2),flush=True)
