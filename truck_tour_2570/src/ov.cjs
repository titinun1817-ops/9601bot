// overlay frames. usage: OUT=dir node ov.cjs clip from to  |  node ov.cjs clip @t1,t2,...
const{chromium}=require('playwright');(async()=>{const[k,a,b]=process.argv.slice(2);const L=a[0]=='@'?a.slice(1).split(',').map(Number):Array.from({length:b-a},(_,i)=>(+a+i)/30);
const w=await chromium.launch(),p=await w.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error(e);process.exit(1)});
await p.goto('file://'+__dirname+'/ov.html#'+k);await p.evaluate(()=>ready);
for(const t of L){await p.evaluate(t=>draw(t),t);await p.screenshot({path:`${process.env.OUT}/${String(Math.round(t*30)).padStart(4,'0')}.png`,omitBackground:true})}await w.close()})()
