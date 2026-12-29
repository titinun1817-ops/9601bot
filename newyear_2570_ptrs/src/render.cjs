// node render.cjs <framesDir> <outDir> [t1,t2,...]   (frames served under /fr)
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const [,,FR,OUT,TS]=process.argv,D=18.5,N=Math.round(D*30);
const mt={'.html':'text/html','.css':'text/css','.jpg':'image/jpeg','.png':'image/png','.woff2':'font/woff2'};
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);const f=u.startsWith('/fr/')?path.join(FR,path.basename(u)):path.join(__dirname,path.normalize(u));
 fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'content-type':mt[path.extname(f)]||''});r.end(d)})}).listen(0,'127.0.0.1',async()=>{
 const b=await chromium.launch(),J=TS?TS.split(',').map((t,i)=>[+t,'s'+String(i).padStart(2,'0')]):[...Array(N)].map((_,i)=>[i/30,String(i).padStart(4,'0')]);
 let k=0;await Promise.all([0,1,2,3].map(async()=>{const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log(e.message));
  await p.goto(`http://127.0.0.1:${srv.address().port}/clip.html`);await p.evaluate(()=>ready());
  while(k<J.length){const[t,n]=J[k++];await p.evaluate(t=>draw(t),t);await p.screenshot({path:`${OUT}/${n}.jpg`,type:'jpeg',quality:94})}}));await b.close();srv.close()});
