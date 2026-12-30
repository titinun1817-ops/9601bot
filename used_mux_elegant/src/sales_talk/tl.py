# voice edit per salesperson: drop phrases, tighten pauses, speed up <=1.12, write voice{S}.f32 + tl{S}.js (event times + loudness per frame)
import os,json,re,subprocess,numpy as np
S=int(os.environ.get('S','1'));SR=48000;END=29.8
def rd(f,a,z,sp):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-af',f'atrim={a}:{z},asetpts=PTS-STARTPTS,atempo={sp}','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).astype(float)
def build():
    out=[];V={};t=.08
    if S<4:
        from ph import W
        w=W[S];f=f'w{S}.mp3'
        e=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','silencedetect=-36dB:d=0.1','-f','null','-'],capture_output=True,text=True).stderr
        a=[float(x) for x in re.findall(r'silence_start: (-?[\d.]+)',e)];b=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',e)]
        sil=list(zip(a,b));iv=[];p=0 if sil[0][0]>.05 else sil[0][1]-.02
        big=[w[k] for k in('h2','me','reg','fee','rh','pr','fi','mo','fr','ct')]
        for x,y in sil:
            if x<.05 or y>w['end']-.3:continue
            g=.10 if any(abs(y-q)<.22 for q in big) else .05
            iv.append((p,x+g*.6));p=y-g*.4
        iv.append((p,w['end']-.05))
        ed=lambda q:min((y for x,y in sil if y>.05),key=lambda y:abs(y-q))   # pause that ends nearest a word start
        d0,d1=ed(w['int']),w['ct']-.03
        iv=[(x,y) for x,y in iv if not(x>=d0-.1 and y<=d1+.02)];iv=[(max(x,d1),y) if x<d1<y and x>=d0-.1 else (x,y) for x,y in iv]
        tot=sum(y-x for x,y in iv);sp=min(1.12,max(1.0,tot/28.9))
        mp=[]
        for x,y in iv:out.append((t,rd(f,x,y,sp)));mp.append((x,y,t));t+=(y-x)/sp
        def E(q):
            for x,y,o in mp:
                if q<=y:return o+max(0,q-x)/sp
            return t
        V={k:E(v) for k,v in w.items() if k not in('int','end')}
        print(S,'speech',round(tot,2),'speed',round(sp,3))
    else:
        sp=1.1;SEG=[('h1','vo',.05,2.56),('h2','vo',2.66,5.02),('me','w4',.08,1.62),('mu','vo',5.38,7.24),('reg','vo',9.14,11.22),('fee','vo',11.24,13.0),('rh','rh',.12,2.76),('pr','vo',15.30,18.54),('fi','vo',18.56,22.30),('mo','vo',22.36,24.46),('fr','vo',24.48,27.74),('sv','vo',28.06,30.36),('ct','v4',.08,1.16),('brand','v4',2.08,3.59)]
        T={};A={}
        for n,f,a,z in SEG:
            x=rd(f+'.mp3',a,z,sp);out.append((t,x*(.1/np.sqrt(np.mean(x[np.abs(x)>1e-3]**2)))));T[n]=t;A[n]=a;t+=(z-a)/sp
        E=lambda n,s:T[n]+(s-A[n])/sp
        V=dict(T,circ=E('h1',1.40),yet=E('h2',3.76),ili=E('mu',5.95),red=E('mu',6.64),name=E('reg',10.48),we=E('fee',12.28),dont=E('rh',.72),look=E('rh',1.68),p1=E('pr',16.2),p2=E('pr',16.72),p3=E('pr',17.52),pay=E('fi',19.6),n84=E('fi',21.4),mo2=E('mo',23.36),f1=E('fr',24.72),f2=E('fr',25.32),f3=E('fr',26.28),f4=E('fr',27.12),sv2=E('sv',29.16))
    v=np.zeros(int(END*SR))
    for o,x in out:
        k=int(.006*SR);r=np.linspace(0,1,k);x=x.copy();x[:k]*=r;x[-k:]*=r[::-1];i=int(o*SR);j=min(len(v),i+len(x));v[i:j]+=x[:j-i]
    V={k:round(float(q),3) for k,q in V.items()};V['END']=END
    return v,V,t
if __name__=='__main__':
    v,V,t=build();v.astype('f4').tofile(f'voice{S}.f32')
    n=SR//30;am=np.sqrt(np.mean(v[:len(v)//n*n].reshape(-1,n)**2,1));am=np.clip(am/np.percentile(am,92),0,1);am=np.convolve(am,[.25,.5,.25],'same')
    open(f'tl{S}.js','w').write('const V='+json.dumps(V)+',AM='+json.dumps([round(float(x),2) for x in am]));print(S,'voice ends',round(t,2),V)
