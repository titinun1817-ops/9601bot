// node render.cjs <car> <frames root> <out dir> <k> <n>  |  ... at t,t,t
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const [,,car,fr,out,a,b]=process.argv;fs.mkdirSync(out,{recursive:true});const br=await chromium.launch(),p=await br.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>console.log(m.text()));
await p.goto('file://'+path.join(__dirname,(process.env.STYLE?'clip_'+process.env.STYLE:'clip')+'.html')+'?car='+car);
const root=path.resolve(fr),N=fs.readdirSync(path.join(root,car)).reduce((o,d)=>(o[d]=fs.readdirSync(path.join(root,car,d)).length,o),{});
await p.evaluate(([f,n])=>init(f,n),['file://'+root+'/'+car+'/',N]);
const end=await p.evaluate(()=>C.end),ts=[];if(a=='at')b.split(',').forEach(x=>ts.push(+x));else for(let n=+a;n<Math.round(end*30);n+=+b)ts.push(n/30);
for(const t of ts){await p.evaluate(t=>seek(t),t);await p.screenshot({path:`${out}/${a=='at'?car+'_'+t.toFixed(2).padStart(5,'0'):String(Math.round(t*30)).padStart(5,'0')}.jpg`,type:'jpeg',quality:93})}
await br.close()})()
