# the matte drops the paper slip he holds: add cream pixels between the hands back in
import cv2,numpy as np
P=np.load('p/9411.npy');T=np.load('p/9411_t.npz');v=cv2.VideoCapture('p/9411.mp4');o=[];n=0;ar=[]
for i in range(len(P)):
    f=cv2.resize(v.read()[1],(720,1280),interpolation=cv2.INTER_AREA);h=cv2.cvtColor(f,cv2.COLOR_BGR2HSV);cx=T['cx'][i]*720;y0=int((T['hy'][i]+.16)*1280)
    m=((h[...,2]>150)&(h[...,1]<75)).astype(np.uint8);m[:y0]=0;m[y0+330:]=0;m[:,:int(cx-130)]=0;m[:,int(cx+110):]=0;m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9)));k,L,s,_=cv2.connectedComponentsWithStats(m)
    if k<2:ar.append(0);continue
    j=1+np.argmax(s[1:,4]);ar.append(s[j,4])
    if s[j,4]<900:continue
    c=cv2.convexHull(cv2.findContours((L==j).astype(np.uint8),0,2)[0][0]);z=np.zeros((1280,720),np.uint8);cv2.fillPoly(z,[c],255);z=cv2.GaussianBlur(cv2.dilate(z,np.ones((3,3))),(0,0),1);P[i]=np.maximum(P[i],z);n+=1
    if i%45==40:o.append(np.hstack([f[500:1100,120:600],np.repeat(P[i][500:1100,120:600,None],3,2)]))
np.save('p/9411.npy',P);print(n,len(P),ar[::20]);cv2.imwrite('pp.jpg',np.hstack(o)[::2,::2])
