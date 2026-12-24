const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:800}});
for(const k of ['p1','p2','p3']){await p.goto('file://'+path.resolve('plan.html')+'?p='+k);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
await p.screenshot({path:`../race50k_${k}.png`,fullPage:true});}
await b.close();})();
