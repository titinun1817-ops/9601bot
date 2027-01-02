// node sp.js frame... | node sp.js all k n
const {chromium}=require('playwright'),fs=require('fs');(async()=>{let a=process.argv.slice(2),J=[];if(a[0]=='all'){for(let i=0;i<765;i++){J.push(['',i]);if(i<184)J.push(['d',i],['a',i])}J=J.filter((_,i)=>i%+a[2]==+a[1])}else for(const f of a.map(Number)){J.push(['',f]);if(f<184)J.push(['d',f],['a',f])}
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}),p=await b.newPage();p.on('pageerror',e=>console.log(e.message));await p.goto('file://'+__dirname+'/sp.html');const T=Date.now();
for(const[k,f]of J){const u=await p.evaluate(([k,f])=>{const o=sprite(k,f/30),key=o.W+'x'+o.H;window.Z=window.Z||{};const s=Z[key]=Z[key]||new S3(o.W,o.H);return s.render(o).toDataURL('image/png')},[k,f]);fs.writeFileSync(`${__dirname}/sp/${k}${String(f).padStart(4,'0')}.png`,Buffer.from(u.split(',')[1],'base64'))}
console.log(J.length,'sprites',((Date.now()-T)/1000).toFixed(0)+'s');await b.close()})()
