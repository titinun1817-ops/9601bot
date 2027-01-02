// node ov.cjs <outdir> all <part> <parts> | node ov.cjs <outdir> t1 t2 ...
const {chromium}=require('playwright'),path=require('path');(async()=>{const[,,o,...a]=process.argv;
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+path.join(__dirname,process.env.OV||'ov.html'));
await p.evaluate(async()=>{await Promise.all([...document.fonts].map(f=>f.load()));await Promise.all([...document.images].map(i=>i.decode()))});
let F=a[0]=='all'?[...Array(600).keys()].filter(f=>f%a[2]==a[1]):a.map(t=>Math.round(t*30));
for(const f of F){await p.evaluate(t=>render(t),f/30);await p.screenshot({path:`${o}/${String(f).padStart(4,'0')}.png`,omitBackground:true})}await b.close()})()
