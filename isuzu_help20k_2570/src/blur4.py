# python3 blur4.py <subdir> <outdir>: averages the 5 sub-frames of each moving frame (premultiplied alpha)
import sys,glob,os,numpy as np;from PIL import Image;from multiprocessing import Pool
A,B=sys.argv[1:3]
def go(f):
    s=np.zeros((1000,1080,4),np.float32)
    for j in range(5):
        a=np.asarray(Image.open(f"{A}/{f}_{j}.png").convert("RGBA"),np.float32);k=a[...,3:]/255;s[...,:3]+=a[...,:3]*k;s[...,3:]+=k
    k=s[...,3:];o=np.concatenate([s[...,:3]/np.maximum(k,1e-6),k*51],-1);Image.fromarray((o+.5).clip(0,255).astype(np.uint8)).save(f"{B}/{f}.png",compress_level=1)
if __name__=="__main__":
    with Pool(4) as p:p.map(go,sorted({os.path.basename(x)[:4] for x in glob.glob(A+"/*_0.png")}))
