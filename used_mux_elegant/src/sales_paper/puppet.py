# paper puppet: faceted white paper border, separate jaw piece, dark paper mouth behind it
import cv2,numpy as np,json
J={1:[[(419,414),(435,431),(460,437),(487,435),(510,424),(528,406)],[(536,440),(533,482),(515,500),(492,507),(469,509),(446,498),(430,479),(418,455),(414,435)]],
2:[[(523,398),(539,409),(562,413),(585,414),(607,412),(632,401)],[(640,430),(642,460),(625,480),(605,491),(585,494),(565,491),(546,481),(526,458),(519,430)]],
3:[[(495,384),(518,404),(545,418),(573,425),(591,423),(604,417)],[(614,432),(622,450),(618,478),(600,495),(575,506),(548,505),(520,494),(497,470),(489,440),(488,410)]],
4:[[(555,386),(582,397),(609,401),(636,397),(659,383)],[(668,410),(672,440),(655,464),(634,472),(611,474),(588,470),(568,460),(548,438),(547,410)]]}
SS=4
def poly(sh,pts,smooth=0):
    m=np.zeros((sh[0],sh[1]),np.uint8);p=(np.array(pts,float)*16).round().astype(np.int32);cv2.fillPoly(m,[p],255,cv2.LINE_AA,4)
    if smooth:m=((cv2.GaussianBlur(m,(0,0),smooth).astype(float)/255-.5)*smooth*2.2+.5).clip(0,1)*255
    return m.astype(np.float32)/255
for n,(lip,jaw) in J.items():
    a=cv2.imread(f'c{n}.png',-1).astype(np.float32);h={1:852,2:1034,3:1011,4:803}[n]*1.5;s=h/a.shape[0]
    a[...,:3]*=a[...,3:]/255;a=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_LANCZOS4).clip(0,255)
    P=30;a=cv2.copyMakeBorder(a,P,0,P,P,cv2.BORDER_CONSTANT);al=a[...,3]/255;al=np.where(al<.08,0,al)
    d=cv2.dilate((al>.5).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(39,39)))
    o=np.zeros_like(d)
    for c in cv2.findContours(d,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0]:cv2.fillPoly(o,[cv2.approxPolyDP(c,7,True)],255,cv2.LINE_AA)
    o=o.astype(np.float32)/255;A=np.maximum(al,o);rgb=(a[...,:3]+np.array([240,248,252.])*(o*(1-al))[...,None])/np.maximum(A,1e-3)[...,None]
    jm=poly(al.shape,lip+jaw,2.2)
    base=rgb.copy()
    ang=np.arctan2(lip[-1][1]-lip[0][1],lip[-1][0]-lip[0][0]);dn=np.array([-np.sin(ang),np.cos(ang)])
    low=[tuple(np.array(p)+dn*62) for p in lip[::-1]]
    mo=poly(al.shape,lip+low,1.5)*jm
    c=np.mean([lip[0],lip[-1]],0)+dn*52;W=np.hypot(*(np.array(lip[-1])-lip[0]))
    tg=np.zeros(al.shape,np.uint8);cv2.ellipse(tg,(int(c[0]),int(c[1])),(int(W*.27),24),np.degrees(ang),0,360,255,-1,cv2.LINE_AA);tg=tg.astype(np.float32)/255*mo
    base=base*(1-mo[...,None])+np.array([38,18,92.])*mo[...,None];base=base*(1-tg[...,None])+np.array([128,108,238.])*tg[...,None]
    cv2.imwrite(f'pb{n}.png',np.dstack([base,A*255]).clip(0,255).astype(np.uint8))
    # jaw piece with a thin cream cut edge
    e=cv2.dilate(jm,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)));q=(rgb*jm[...,None]+np.array([225,238,250.])*(e-jm)[...,None])/np.maximum(e,1e-3)[...,None]
    cv2.imwrite(f'pj{n}.png',np.dstack([q,e*255]).clip(0,255).astype(np.uint8))
    # mouth opening per 1/12 s from the voice, 5 steps like swapped paper pieces
    v=np.fromfile(f'voice{n}.f32','f4');N=450;r=[]
    for i in range(N*2+4):
        k=int((i/30+.02)*48000);w=v[max(0,k-960):k+960];r.append(np.sqrt(np.mean(w**2)) if len(w) else 0)
    r=np.array(r);r/=np.percentile(r[r>r.max()*.05],85);lo=np.array([r[max(0,i-4):i+5].min() for i in range(len(r))])
    m=(np.maximum(.35*r+.85*(r-lo),0)*(r>.1)).clip(0,1);m=m[::2][:N];m=np.round(m*4)/4
    for i in range(1,len(m)):
        if m[i]>0 and m[i-1]>0 and abs(m[i]-m[i-1])<=.25:m[i]=m[i-1]
    t=open(f'tl{n}.js').read().split(',MO=')[0].rstrip(';\n');open(f'tl{n}.js','w').write(t+',MO='+json.dumps(m.tolist())+f',DN={[round(float(x),3) for x in dn]};')
    print(n,'open share',round(float((m>0).mean()),2),'changes/s',round(float((np.diff(m)!=0).sum()/29.8),1))
rng=np.random.default_rng(3);g=lambda s:cv2.GaussianBlur(rng.standard_normal((1920,1080)).astype(np.float32),(0,0),s)
z=lambda x:x/x.std();T=244+3.2*z(g(1.1))+3*z(g(5))+2*z(cv2.GaussianBlur(rng.standard_normal((1920,1080)).astype(np.float32),(0,0),sigmaX=7,sigmaY=.8))
cv2.imwrite('paper.png',T.clip(200,255).astype(np.uint8))
