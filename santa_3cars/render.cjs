// node render.cjs <frames dir> <out dir> <t0> <t1> | node render.cjs <frames dir> <out dir> at t,t,t
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const [,,fr,out,a,b]=process.argv;fs.mkdirSync(out,{recursive:true});const N={};for(const d of fs.readdirSync(fr))N[d]=fs.readdirSync(fr+'/'+d).length;
const br=await chromium.launch(),p=await br.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>console.log(m.text()));
await p.goto('file://'+path.join(__dirname,'clip.html'));await p.evaluate(([f,n])=>setFR(f,n),['file://'+path.resolve(fr)+'/',N]);
for(const w of [600,700,800,900])await p.evaluate(w=>document.fonts.load(w+' 40px K','ก1'),w);
const ts=a=='at'?b.split(',').map(Number):[];if(a!='at')for(let n=Math.round(a*30);n<Math.round(b*30);n++)ts.push(n/30);
for(const t of ts){await p.evaluate(t=>seek(t),t);await p.screenshot({path:`${out}/${a=='at'?'t'+t.toFixed(2):String(Math.round(t*30)).padStart(5,'0')}.jpg`,type:'jpeg',quality:93})}
await br.close()})()
