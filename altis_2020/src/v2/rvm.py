# person-only cut-out (Robust Video Matting) -> fr/N/m*.webp
import cv2,numpy as np,onnxruntime as ort,sys
from prep import src,grade
from mat import sess
n=sys.argv[1];S=sess('m/rvm_mobilenetv3.onnx',2);r=[np.zeros((1,1,1,1),'f4')]*4;F=src(n);g=[]
def st(f,r):
    x=f[:,:,::-1].astype('f4').transpose(2,0,1)[None]/255;return S.run(None,{'src':x,'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':np.float32([.4])})
for f in [F[0]]*6:o=st(f,r);r=o[2:]
for i,f in enumerate(F):
    o=st(f,r);r=o[2:];a=np.clip((o[1][0,0]-.08)/.87,0,1);c=(o[0][0].transpose(1,2,0)[:,:,::-1].clip(0,1)*255).astype(np.uint8)
    cv2.imwrite(f'fr/{n}/m{i:05d}.webp',np.dstack([grade(c if n=='a9' else f),(a*255).astype(np.uint8)]),[cv2.IMWRITE_WEBP_QUALITY,90])
    if i in(5,34,50,75):q=a[...,None];g.append(cv2.resize((c*q+np.uint8([40,180,40])*(1-q)).astype(np.uint8),(480,853)))
cv2.imwrite(f'../sh/rvm_{n}.jpg',np.hstack(g))
