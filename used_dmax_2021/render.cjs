// node render.cjs [from] [to] [outdir] [step]
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{
 const FPS=30, from=+(process.argv[2]||0), to=+(process.argv[3]||32.5), out=process.argv[4]||'out_frames', step=+(process.argv[5]||1);
 fs.mkdirSync(out,{recursive:true});
 const FR={};for(const r of (process.env.FRAMES?[process.env.FRAMES]:['frames','gframes','rframes']))if(fs.existsSync(r))for(const d of fs.readdirSync(r))FR[d]=fs.readdirSync(r+'/'+d).length;
 const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 await p.goto('file://'+path.resolve(process.env.PAGE||'clip.html'));await p.evaluate(()=>document.fonts.ready);
 await p.evaluate(fr=>window.setFR(fr),FR);
 const n0=Math.round(from*FPS), n1=Math.round(to*FPS);
 for(let n=n0;n<n1;n+=step){const t=n/FPS;
  await p.evaluate(t=>window.seek(t),t);
  await p.screenshot({path:`${out}/${String(n).padStart(5,'0')}.jpg`,type:'jpeg',quality:94});}
 await b.close();})();
