import cv2,numpy as np
# rotational blur on the rims so the car reads as moving: ellipse -> unit circle -> average of rotations -> back
W={'519':[(665,531,63,106,-5),(1205,457,38,79,-5)],'514':[(499,566,55,115,-4),(65,480,25,79,-3)]}
for k,ws in W.items():
    im=cv2.imread(f'../w/c{k}.png',-1);h,w=im.shape[:2]
    for cx,cy,rx,ry,tl in ws:
        yy,xx=np.mgrid[0:h,0:w].astype(np.float32);a=np.deg2rad(tl);dx,dy=xx-cx,yy-cy
        u=(dx*np.cos(a)+dy*np.sin(a))/rx;v=(-dx*np.sin(a)+dy*np.cos(a))/ry;r=np.hypot(u,v)
        acc=np.zeros((h,w,3),np.float32);N=31
        for s in np.linspace(-20,20,N):
            q=np.deg2rad(s);U=(u*np.cos(q)-v*np.sin(q))*rx;V=(u*np.sin(q)+v*np.cos(q))*ry
            acc+=cv2.remap(im[:,:,:3],(cx+U*np.cos(a)-V*np.sin(a)).astype(np.float32),(cy+U*np.sin(a)+V*np.cos(a)).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        m=(np.clip((1.0-r)/.05,0,1)*np.clip((r-.17)/.06,0,1))[...,None]
        im[:,:,:3]=(im[:,:,:3]*(1-m)+acc/N*m).astype(np.uint8)
    cv2.imwrite(f'c{k}.png',im)
