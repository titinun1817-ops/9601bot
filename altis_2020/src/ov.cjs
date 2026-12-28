// node ov.cjs clip worker workers | node ov.cjs clip still t1,t2..
const {chromium}=require('playwright');const fs=require('fs');const C=require('./caps.js');
(async()=>{const [c,k,n]=process.argv.slice(2);const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/ov.html?c='+c);await p.evaluate(()=>Promise.all([document.fonts.load('900 20px K'),document.fonts.load('700 20px K'),document.fonts.ready]));
const clip={x:0,y:0,width:1080,height:900};
const wide=await p.evaluate(()=>{const o=[];for(const[g,d,it]of E){seek(g.b-.2);for(const[l,e]of it){const r=e.getBoundingClientRect();if(r.left<50||r.right>1030||r.bottom>890)o.push([l[2],r.left|0,r.right|0,r.bottom|0])}}return o});if(k==='0'||k==='still')console.log('overflow',JSON.stringify(wide));
fs.mkdirSync('ov'+c,{recursive:true});const N=Math.round(C[c].end*30);const L=k==='still'?n.split(',').map(t=>Math.round(t*30)):[...Array(N).keys()].filter(i=>i%n==k);
for(const i of L){await p.evaluate(t=>seek(t),i/30);await p.screenshot({path:`ov${c}/${String(i).padStart(5,'0')}.png`,omitBackground:true,clip})}
await b.close()})()
