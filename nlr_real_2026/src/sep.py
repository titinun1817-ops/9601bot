import onnxruntime as o,numpy as np,scipy.io.wavfile as w,scipy.signal as sg,sys
i,out=sys.argv[1:3];so=o.SessionOptions();so.intra_op_num_threads=3
S=o.InferenceSession('mdl/kim.onnx',so,providers=['CPUExecutionProvider']);n,h,F,T=7680,1024,3072,256
fs,v=w.read(i);v=sg.resample_poly(v.astype(np.float32)/32768,147,160).T
win=sg.get_window('hann',n).astype(np.float32);C=h*(T-1);tr=n//2;g=C-2*tr
L=v.shape[1];pad=g-L%g;x=np.concatenate([np.zeros((2,tr)),v,np.zeros((2,pad+tr))],1);res=np.zeros((2,L+pad))
for s in range(0,L+pad,g):
    c=x[:,s:s+C];p=np.pad(c,((0,0),(tr,tr)),mode='reflect')
    f=np.stack([np.fft.rfft(p[:,k*h:k*h+n]*win,axis=1) for k in range(T)],2)
    X=np.stack([f[0].real,f[0].imag,f[1].real,f[1].imag])[None,:,:F].astype(np.float32);X[:,:,:3]=0
    Y=S.run(None,{S.get_inputs()[0].name:X})[0][0]
    y=np.zeros((2,p.shape[1]));nm=np.zeros(p.shape[1])
    for ch in(0,1):
        Z=np.zeros((n//2+1,T),complex);Z[:F]=Y[2*ch]+1j*Y[2*ch+1]
        for k in range(T):y[ch,k*h:k*h+n]+=np.fft.irfft(Z[:,k],n)*win
    for k in range(T):nm[k*h:k*h+n]+=win**2
    y=(y/np.maximum(nm,1e-8))[:,tr:tr+C];res[:,s:s+g]=y[:,tr:tr+g]*1.009
r=sg.resample_poly(res[:,:L].T,160,147);w.write(out,48000,(np.clip(r,-1,1)*32767).astype(np.int16))
