// node ov.cjs still t1 t2 .. | node ov.cjs k n [from frame]   -> transparent overlay PNG frames in $WORK/ov
const {chromium}=require('playwright'),fs=require('fs'),http=require('http'),path=require('path');
(async()=>{const W=process.env.WORK+'/ov';fs.mkdirSync(W,{recursive:true});
const sv=http.createServer((q,r)=>{const f=path.join(__dirname,path.basename(q.url.split('?')[0]));fs.readFile(f,(e,b)=>{r.setHeader('content-type',f.endsWith('html')?'text/html':f.endsWith('png')?'image/png':'application/octet-stream');r.end(e?'':b)})}).listen(0);
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log(e));
await p.goto(`http://localhost:${sv.address().port}/ov.html`);await p.evaluate(()=>window.ready);
const D=JSON.parse(fs.readFileSync(__dirname+'/edl.json')),N=Math.round(D.dur*30);let F=[];
const a=process.argv.slice(2);if(a[0]=='still')F=a.slice(1).map(t=>Math.round(t*30));else for(let i=+a[0]+(+a[2]||0);i<N;i+=+a[1])F.push(i);
for(const f of F){await p.evaluate(t=>{seek(t);return Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))},f/30+.0005);
await p.screenshot({path:`${W}/${String(f).padStart(5,'0')}.png`,omitBackground:true})}
await b.close();sv.close()})()
