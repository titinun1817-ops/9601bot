// still at the start / middle / end of every planned shot, straight from the footage
const S=require('./spec.cjs'),{execFile}=require('child_process'),W=process.env.WORK,q=[];
for(const c in S)S[c].sc.forEach((s,i)=>{const[f,a,v]=s.shot,d=c=='nlr'?'nlr':'foot',l=f=='3955'?'':`lut3d=${W}/hlg.cube,`;
 [0.1,s.est*v*.55,s.est*v].forEach((o,j)=>q.push(['-v','error','-y','-ss',String(a+o),'-i',`${W}/${d}/${f}.mov`,'-frames:v','1','-vf',`scale=360:-2:flags=area,${l}format=yuv420p`,`${W}/th/${c}${i}_${j}.jpg`]))});
const go=()=>q.length&&execFile('ffmpeg',q.shift(),(e,o,r)=>{if(r)console.log(r);go()});go();go();go();go();
