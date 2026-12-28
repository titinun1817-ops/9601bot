import cv2,numpy as np,sys
from concurrent.futures import ProcessPoolExecutor
from prep import src,grade
def go(n):
    cv2.setNumThreads(1)
    for i,f in enumerate(src(n)):
        p=f'fr/{n}/m{i:05d}.webp';a=cv2.imread(p,-1)[...,3];cv2.imwrite(p,np.dstack([grade(f),a]),[cv2.IMWRITE_WEBP_QUALITY,90])
if __name__=='__main__':
    with ProcessPoolExecutor(4) as e:list(e.map(go,['a1','a2','a10','a11','a12']))
