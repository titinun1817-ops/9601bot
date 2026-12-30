import cv2,numpy as np
# foreground car layers in photo coordinates (for parallax) + soften the unrelated promo poster behind the car in 519
for n in(516,518,519,514):
    a=cv2.imread(f'../cut/{n}.png',-1)[:,:,3];x=cv2.imread(f'x{n}.jpg');h,w=x.shape[:2]
    a=cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC);a=(np.clip((a.astype(np.float32)-25)/215,0,1)*255).astype(np.uint8)
    if n==519:
        b=x[0:900,0:420].copy();b=cv2.GaussianBlur(b,(0,0),26);m=np.zeros((900,420),np.float32);m[90:860,0:345]=1;m=cv2.GaussianBlur(m,(0,0),12)*(1-a[0:900,0:420]/255.);m=m[...,None]
        x[0:900,0:420]=(x[0:900,0:420]*(1-m)+b*m).astype(np.uint8);cv2.imwrite('x519.jpg',x,[1,95])
    cv2.imwrite(f'f{n}.webp',np.dstack([x,a]),[cv2.IMWRITE_WEBP_QUALITY,95])
