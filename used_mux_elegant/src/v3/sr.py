import cv2,numpy as np,onnxruntime as o,sys,time
so=o.SessionOptions();so.intra_op_num_threads=4;S=o.InferenceSession('../mdl/x4v3.onnx',so,providers=['CPUExecutionProvider'])
for n in sys.argv[1:]:
    t=time.time();f=cv2.imread(f'../dl/p/{n}.jpg');h,w=f.shape[:2];x=cv2.cvtColor(f,cv2.COLOR_BGR2RGB).transpose(2,0,1)[None].astype(np.float32)/255;out=np.zeros((h*2,w*2,3),np.float32);B=360;P=12
    for y in range(0,h,B):
        for q in range(0,w,B):
            a,b=max(0,y-P),max(0,q-P);e,g=min(h,y+B+P),min(w,q+B+P);r=S.run(None,{'x':x[:,:,a:e,b:g]})[0][0].transpose(1,2,0)
            r=cv2.resize(r,((g-b)*2,(e-a)*2),interpolation=cv2.INTER_AREA);ye,qe=min(h,y+B),min(w,q+B)
            out[y*2:ye*2,q*2:qe*2]=r[(y-a)*2:(ye-a)*2,(q-b)*2:(qe-b)*2]
    base=cv2.resize(f,(w*2,h*2),interpolation=cv2.INTER_CUBIC)[...,::-1].astype(np.float32)/255
    r=out*.75+base*.25           # keep some of the original grain so it doesn't look plastic
    cv2.imwrite(f'x{n}.jpg',(r.clip(0,1)*255).astype(np.uint8)[...,::-1],[1,95]);print(n,time.time()-t,flush=True)
