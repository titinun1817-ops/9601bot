const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:800}});
await p.goto('file://'+__dirname+'/gloss.html');await p.evaluate(()=>document.fonts.ready);
for(const id of ['p1','p2','p3'])await (await p.$('#'+id)).screenshot({path:__dirname+'/gloss_'+id+'.png'});await b.close();})();
