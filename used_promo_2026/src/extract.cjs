// node extract.cjs <footage root> <frames root>   (footage: v493/ v9950/ v1701/)
const {CARS,T}=require('./cars.js'),{execFile}=require('child_process'),fs=require('fs'),path=require('path');
const [,,F,W]=process.argv,ONLY=process.argv[4];
const LIFT={'162659':1,'162624':1,'162639':1,'162904':1,'162718':1,'162752':1,'162525':1,'163305':1,'162816':1,'163118':1};
const J=[];
for(const [c,o] of Object.entries(CARS)){if(ONLY&&c!=ONLY)continue;o.shots.forEach(([a,src,ss],i)=>{const b=i+1<o.shots.length?T(o.shots[i+1][0]):o.end;const d=b-(i?T(a):0)+.25;
 const dir=path.join(W,c,'s'+i);J.push([c,i,src,ss,d,dir]);if(o.alt&&o.alt[i])J.push([c,i,...o.alt[i],d,dir+'c']);});}
let k=0,run=()=>{if(k>=J.length)return;const [c,i,src,ss,d,dir]=J[k++];fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true});
 const dd=path.join(F,'v'+c),f=path.join(dd,fs.readdirSync(dd).find(x=>x.startsWith(src)));
 const g=(LIFT[src]?"curves=all='0/0 0.2/0.27 0.45/0.57 0.75/0.84 1/1',":'')+(c=='1701'?"curves=all='0/0 0.25/0.27 0.5/0.56 0.8/0.86 1/1',":'')+'eq=contrast=1.05:saturation=1.14';
 execFile('ffmpeg',['-v','error','-threads','2','-ss',String(ss),'-t',d.toFixed(3),'-i',f,'-vf',`fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,${g},unsharp=5:5:0.35`,'-q:v','2',dir+'/%04d.jpg'],(e)=>{const n=fs.readdirSync(dir).length,need=Math.ceil((d-.25)*30);if(e||n<need)console.log('SHORT',c,i,src,n,'/',need,e?e.message:'');run()})};
for(let q=0;q<4;q++)run();
