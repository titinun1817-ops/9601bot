# dealer logo with a white contour so its grey line stays readable on dark scenes; artwork itself is untouched
import cv2,numpy as np
q=cv2.imread('logo_src.png',-1);q=cv2.copyMakeBorder(q,90,90,90,90,cv2.BORDER_CONSTANT,value=(0,0,0,0));a=q[...,3:].astype(np.float32)/255
E=lambda n:cv2.getStructuringElement(2,(n,n))
d=cv2.dilate(cv2.morphologyEx((q[...,3]>40).astype(np.uint8)*255,cv2.MORPH_CLOSE,E(61)),E(29));d=np.uint8(cv2.GaussianBlur(d,(0,0),7)>127)*255;d=cv2.GaussianBlur(d,(0,0),1.5)
o=np.dstack([q[...,:3]*a+255*(1-a),d]).astype(np.uint8);r=np.where(d.max(1)>2)[0];c=np.where(d.max(0)>2)[0];o=o[r[0]:r[-1]+1,c[0]:c[-1]+1]
cv2.imwrite('logo.png',cv2.resize(o,(372,round(o.shape[0]*372/o.shape[1])),interpolation=cv2.INTER_AREA))
