import cv2,numpy as np,json,sys
from concurrent.futures import ThreadPoolExecutor
# whole-car cutouts from the sharpened photos + a ground shadow built from each car's own tyre line
def go(n):
    a=cv2.imread(f'../cut/{n}.png',-1)[:,:,3];x=cv2.imread(f'../w3/x{n}.jpg');h,w=x.shape[:2]
    a=cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC).astype(np.float32);a=np.clip((a-70)/160,0,1)
    k,l,st,_=cv2.connectedComponentsWithStats((a>.5).astype(np.uint8));j=1+np.argmax(st[1:,4]);m=cv2.dilate((l==j).astype(np.uint8),np.ones((9,9)));a*=m
    # pull edge colour from just inside the car so no old background rims it
    inn=(a>.97).astype(np.float32);inn=cv2.erode(inn,np.ones((3,3)));f=x.astype(np.float32);num=cv2.GaussianBlur(f*inn[...,None],(0,0),4);den=cv2.GaussianBlur(inn,(0,0),4)[...,None]
    ed=np.where(den>1e-3,num/np.maximum(den,1e-3),f);t=((a<.97)&(a>0))[...,None];x=np.where(t,ed,f)
    ys,xs=np.where(a>.5);x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    P=360;W=x1-x0+2*P;H=y1-y0+2*P
    pts=np.stack([xs[::7],ys[::7]],1);hull=cv2.convexHull(pts.astype(np.int32))[:,0]
    base=np.zeros((H,W),np.float32);cy=y0+(y1-y0)*.72;q=np.array([[p[0]-x0+P,max(p[1],cy)-y0+P] for p in hull],np.int32)
    cv2.fillPoly(base,[q],1.);under=cv2.GaussianBlur(base,(0,0),14)*.80
    sq=base.copy();M=np.float32([[1,0,0],[0,1,26]]);wide=cv2.GaussianBlur(cv2.warpAffine(sq,M,(W,H)),(0,0),75)*.42
    s=np.clip(1-(1-under)*(1-wide),0,1);ramp=np.clip((np.arange(H)-(P+(y1-y0)*.70))/((y1-y0)*.16),0,1)[:,None];s*=ramp
    s8=cv2.resize((s*255).astype(np.uint8),None,fx=.35,fy=.35,interpolation=cv2.INTER_AREA);cv2.imwrite(f's{n}.png',np.dstack([s8*0+14,s8*0+10,s8*0+10,s8]))
    o=np.dstack([np.clip(x,0,255),a*255])[y0:y1,x0:x1].astype(np.uint8);z=min(1,2000/(x1-x0));o=cv2.resize(o,None,fx=z,fy=z,interpolation=cv2.INTER_AREA);cv2.imwrite(f'c{n}.webp',o,[cv2.IMWRITE_WEBP_QUALITY,94])
    pw=cv2.imread(f'../dl/p/{n}.jpg').shape[1]
    return n,[int(x1-x0),int(y1-y0),P,int(x0),int(y0),w,pw]
r=dict(ThreadPoolExecutor(3).map(go,(512,514,516,518,519)));print(r);open('cars.js','w').write('const CAR='+json.dumps(r))
