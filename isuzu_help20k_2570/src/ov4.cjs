// node ov4.cjs <outdir> all <part> <parts> [subdir] | node ov4.cjs <outdir> t1 t2 ...   (graphics live in the top 1000 px)
// "all": still frames go to outdir, moving frames as 5 sub-frames (180 deg shutter) to subdir -> blur4.py
const {chromium}=require('playwright'),path=require('path');(async()=>{const[,,o,...a]=process.argv,all=a[0]=='all';
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+path.join(__dirname,'ov4.html'));
await p.evaluate(async()=>{await Promise.all([...document.fonts].map(f=>f.load()));await Promise.all([...document.images].map(i=>i.decode()));ready=0});
const EV=await p.evaluate(()=>EV),n=f=>String(f).padStart(4,'0'),shot=async(t,f)=>{await p.evaluate(t=>render(t),t);await p.screenshot({path:f,omitBackground:true,clip:{x:0,y:0,width:1080,height:1000}})};
if(!all)for(const t of a)await shot(Math.round(t*30)/30,`${o}/${n(Math.round(t*30))}.png`);
else for(let f=+a[1];f<600;f+=+a[2]){const t=f/30;if(EV.some(e=>t>=e[0]-.034&&t<=e[1]))for(let j=0;j<5;j++)await shot(t+j*.1/30,`${a[3]}/${n(f)}_${j}.png`);else await shot(t,`${o}/${n(f)}.png`)}
await b.close()})()
