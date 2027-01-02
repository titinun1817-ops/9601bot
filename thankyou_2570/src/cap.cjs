const {chromium}=require('playwright'),fs=require('fs'),W=process.env.WORK;(async()=>{
const b64=f=>'data:font/woff2;base64,'+fs.readFileSync(__dirname+'/'+f).toString('base64');
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:480}});
const caps=JSON.parse(fs.readFileSync(W+'/caps.json'));
for(let i=0;i<caps.length;i++){await p.setContent(`<style>@font-face{font-family:P;src:url(${b64('playpen-sans-thai-thai-800-normal.woff2')});unicode-range:U+0E00-0E7F}@font-face{font-family:P;src:url(${b64('playpen-sans-thai-latin-800-normal.woff2')});unicode-range:U+0000-024F}
body{margin:0;height:480px;display:flex;flex-direction:column;justify-content:center;align-items:center;font:800 70px/1.35 P;background:transparent}div{white-space:nowrap;paint-order:stroke fill;-webkit-text-stroke:17px #2a1410;-webkit-text-stroke-linejoin:round;color:#fff}.k{font-size:122px;color:#FFC91F;-webkit-text-stroke-width:23px;line-height:1.3;margin-top:-8px}.b{font-size:160px;color:#FFC91F;-webkit-text-stroke-width:28px}</style>`+caps[i].map(([k,t])=>`<div class=${k}>${t}</div>`).join(''));
await p.evaluate(async()=>{await document.fonts.ready;for(const d of document.querySelectorAll('div')){const w=d.getBoundingClientRect().width;if(w>860)d.style.fontSize=parseFloat(getComputedStyle(d).fontSize)*860/w+'px'}});
await p.screenshot({path:`${W}/cap/${i}.png`,omitBackground:true})}await b.close()})()
