const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:800}});
await p.goto('file://'+__dirname+'/race.html');await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:__dirname+'/race_style.png',fullPage:true});await b.close();})();
