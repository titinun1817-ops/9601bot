import cv2,numpy as np,onnxruntime as ort,sys
def sess(p,t=4):
    o=ort.SessionOptions();o.intra_op_num_threads=t;return ort.InferenceSession(p,o,providers=['CPUExecutionProvider'])
def isnet(s,f):
    x=cv2.resize(f,(1024,1024))[:,:,::-1].astype('f4')/255-.5;y=s.run(None,{s.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0][0,0];y=(y-y.min())/(y.max()-y.min()+1e-6);return cv2.resize(y,(f.shape[1],f.shape[0]),interpolation=cv2.INTER_CUBIC).clip(0,1)
def biref(s,f):
    x=(cv2.resize(f,(1024,1024))[:,:,::-1].astype('f4')/255-np.float32([.485,.456,.406]))/np.float32([.229,.224,.225]);y=s.run(None,{s.get_inputs()[0].name:x.transpose(2,0,1)[None].astype('f4')})[0][0,0]
    if y.min()<-.01 or y.max()>1.01:y=1/(1+np.exp(-y))
    return cv2.resize(y,(f.shape[1],f.shape[0]),interpolation=cv2.INTER_CUBIC).clip(0,1)
