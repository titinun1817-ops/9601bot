// v9 animated overlay renderer (style of พี่แก่น v6): spec.json -> transparent .mov (qtrle, 1080x1920, 30fps)
// usage: node gfx/motion_v9.cjs <spec.json> <logodir> <out.mov>
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
const [SPEC, LOGO, OUT] = process.argv.slice(2);
const spec = JSON.parse(fs.readFileSync(SPEC, 'utf8'));
const b64 = f => 'data:image/png;base64,' + fs.readFileSync(path.join(LOGO, f)).toString('base64');
const FPS = 30, N = Math.round(spec.total * FPS);

const html = `<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Kanit:wght@300;400;500;600;700;800&display=block" rel="stylesheet">
<style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;background:transparent;font-family:'Kanit',sans-serif;overflow:hidden;color:#fff}
.e{position:absolute;opacity:0;will-change:transform,opacity}
.w{display:inline-block;opacity:0;will-change:transform,opacity}
.red{color:#E3202A}
/* headline */
.head{left:56px;top:330px;max-width:960px}
.head .k{font-size:30px;font-weight:400;letter-spacing:1px;text-shadow:0 2px 8px rgba(0,0,0,.8);display:flex;align-items:center;gap:14px}
.head .k .bar{display:inline-block;height:4px;width:44px;background:#E3202A;transform-origin:left}
.head .t{font-size:100px;font-weight:800;line-height:1.08;text-shadow:0 4px 22px rgba(0,0,0,.6),0 0 2px rgba(0,0,0,.5)}
.head .t .w{margin-right:22px}
.head .t .w.red{-webkit-text-stroke:4px #fff;paint-order:stroke fill}
.head .chips{display:flex;gap:14px;margin-top:16px;flex-wrap:wrap}
.chip{display:inline-block;opacity:0;font-size:36px;font-weight:600;padding:6px 26px 8px;border-radius:40px;background:rgba(23,24,28,.72);border:2px solid rgba(255,255,255,.85)}
.chip.r{background:#E3202A;border-color:#E3202A}
.plate{position:absolute;left:-60px;top:-30px;right:-80px;bottom:-30px;background:radial-gradient(120% 100% at 0% 50%,rgba(0,0,0,.45),rgba(0,0,0,0) 70%);z-index:-1}
/* subtitle */
.sub{left:50px;right:50px;top:1235px;text-align:center;font-size:54px;font-weight:600;line-height:1.32;
  -webkit-text-stroke:9px #17181C;paint-order:stroke fill;text-shadow:0 4px 14px rgba(0,0,0,.55)}
.sub .w{margin:0 6px}
.sub .w.red{color:#FF3030}
/* ui card */
.ui{left:56px;top:640px;width:560px;border-radius:20px;background:rgba(23,24,28,.78);border:1.5px solid rgba(255,255,255,.25);padding:22px 26px 24px;
  box-shadow:0 18px 40px rgba(0,0,0,.35)}
.ui .top{display:flex;justify-content:space-between;align-items:center}
.ui .ttl{font-size:34px;font-weight:800;letter-spacing:2px;background:#1E63D6;padding:2px 16px;border-radius:8px}
.ui .live{font-size:24px;font-weight:500;display:flex;align-items:center;gap:8px}
.ui .dot{width:14px;height:14px;border-radius:50%;background:#E3202A}
.ui .l1{font-size:34px;font-weight:600;margin-top:16px}
.ui .l2{font-size:26px;font-weight:300;opacity:.85;margin-top:2px}
.ui .bar2{height:8px;border-radius:4px;background:rgba(255,255,255,.18);margin-top:14px;overflow:hidden}
.ui .bar2 i{display:block;height:100%;width:0;background:#5BB947}
.ui .al{margin-top:16px;display:flex;align-items:center;gap:14px;background:#E3202A;border-radius:12px;padding:10px 16px;font-size:30px;font-weight:600;opacity:0}
/* counter */
.cnt{left:56px;top:320px}
.cnt .k{font-size:30px;font-weight:400;display:flex;align-items:center;gap:14px;text-shadow:0 2px 8px rgba(0,0,0,.8)}
.cnt .k .bar{display:inline-block;height:4px;width:44px;background:#E3202A}
.cnt .num{font-size:220px;font-weight:800;line-height:1;letter-spacing:-4px;font-variant-numeric:tabular-nums;text-shadow:0 6px 30px rgba(0,0,0,.55)}
.cnt .u{font-size:80px;font-weight:700;color:#E3202A;-webkit-text-stroke:3px #fff;paint-order:stroke fill;margin-left:14px;letter-spacing:0}
/* lower third */
.lt{left:56px;top:1040px}
.lt .n{display:inline-block;background:#fff;color:#17181C;font-size:48px;font-weight:700;padding:6px 26px 4px;border-left:12px solid #E3202A}
.lt .r{display:block;width:max-content;margin-top:6px;background:#17181C;color:#fff;font-size:30px;font-weight:300;padding:6px 26px}
/* tag */
.tag{right:36px;top:330px;font-size:26px;font-weight:500;padding:6px 16px;border-radius:8px;background:rgba(227,32,42,.92)}
.tag.wait{background:#F4C70F;color:#17181C}
/* slate */
.slate{inset:0;background:#17181C;overflow:hidden}
.slate .grid{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.05) 2px,transparent 2px),linear-gradient(90deg,rgba(255,255,255,.05) 2px,transparent 2px);background-size:90px 90px}
.slate .box{position:absolute;left:90px;right:90px;top:560px;height:780px;border:4px dashed rgba(255,255,255,.45);border-radius:28px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:18px}
.slate .pill{font-size:32px;font-weight:600;padding:8px 26px;border-radius:40px;background:#E3202A}
.slate.wait .pill{background:#F4C70F;color:#17181C}
.slate .st{font-size:74px;font-weight:800;line-height:1.15;padding:0 30px}
.slate .ss{font-size:32px;font-weight:300;opacity:.8;padding:0 40px}
.slate .scan{position:absolute;left:0;right:0;height:180px;background:linear-gradient(rgba(255,255,255,0),rgba(255,255,255,.06),rgba(255,255,255,0))}
/* white card */
.card{inset:0;background:#F3F4F6;overflow:hidden}
.card .grid{position:absolute;inset:0;background-image:linear-gradient(rgba(23,24,28,.05) 2px,transparent 2px),linear-gradient(90deg,rgba(23,24,28,.05) 2px,transparent 2px);background-size:90px 90px}
.card .no{position:absolute;left:0;right:0;top:700px;text-align:center}
.card .no span{display:inline-block;width:96px;height:96px;border-radius:50%;background:#fff;color:#E3202A;font-size:58px;font-weight:800;line-height:96px;box-shadow:0 6px 20px rgba(0,0,0,.12)}
.card .tx{position:absolute;left:60px;right:60px;top:830px;text-align:center;color:#17181C;font-size:84px;font-weight:800;line-height:1.15}
.card .tx .w{margin:0 10px}
.card .ul{position:absolute;left:340px;width:400px;top:1100px;height:10px;background:#E3202A;border-radius:5px;transform-origin:left}
/* end */
.end{inset:0;background:#fff}
.end img{position:absolute;opacity:0}
.end .x{position:absolute;left:0;right:0;top:860px;text-align:center;font-size:60px;color:#9aa0a6;opacity:0}
.end .m{position:absolute;left:0;right:0;top:960px;text-align:center;font-size:76px;font-weight:800;color:#17181C;opacity:0}
/* logos */
.logos img{position:absolute}
.vf{position:absolute;width:56px;height:56px;border-color:rgba(255,255,255,.75);border-style:solid;border-width:0}
</style></head><body>
<div id="root"></div>
<script>
const SPEC = ${JSON.stringify(spec)};
const LIFE = '${b64('lifecycle_crop.png')}', HEAD = '${b64('head-02.png')}';
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const expoOut=x=>x>=1?1:1-Math.pow(2,-10*x);
const backOut=x=>{const c=1.70158;x=clamp(x)-1;return 1+(c+1)*x*x*x+c*x*x};
const cubicIn=x=>x*x*x;
const root=document.getElementById('root');
const els=[];
function mk(cls,html){const d=document.createElement('div');d.className='e '+cls;d.innerHTML=html||'';root.appendChild(d);return d}
const words=(arr,cls)=>arr.map(w=>w.w==='<br>'?'<span class="w" style="display:none"></span><br>':'<span class="w'+(w.red?' red':'')+'">'+w.w+'</span>').join(cls||'');
for(const ev of SPEC.events){
  let d;
  if(ev.type==='logos'){d=mk('logos','<img src="'+LIFE+'" style="left:40px;top:190px;width:200px;border-radius:8px"><img src="'+HEAD+'" style="right:36px;top:196px;width:300px">'
     +'<div class="vf" style="left:28px;top:150px;border-left-width:4px;border-top-width:4px;display:none"></div>');}
  else if(ev.type==='head'){d=mk('head','<div class="plate"></div><div class="k"><span class="bar"></span><span>'+(ev.k||'')+'</span></div>'
     +ev.lines.map(l=>'<div class="t">'+words(l)+'</div>').join('')+'<div class="chips">'+(ev.chips||[]).map(c=>'<span class="chip'+(c.red?' r':'')+'">'+c.w+'</span>').join('')+'</div>');
     if(ev.y) d.style.top=ev.y+'px';}
  else if(ev.type==='sub'){d=mk('sub',words(ev.words,' '));}
  else if(ev.type==='ui'){d=mk('ui','<div class="top"><span class="ttl">'+ev.title+'</span><span class="live"><span class="dot"></span>LIVE</span></div>'
     +'<div class="l1">'+ev.l1+'</div><div class="l2">'+(ev.l2||'')+'</div><div class="bar2"><i></i></div>'
     +(ev.alert?'<div class="al"><svg width="34" height="30" viewBox="0 0 34 30"><path d="M17 2 L32 28 L2 28 Z" fill="#fff"/><rect x="15.5" y="10" width="3" height="10" fill="#E3202A"/><rect x="15.5" y="22.5" width="3" height="3" fill="#E3202A"/></svg><span>'+ev.alert.text+'</span></div>':''));
     if(ev.y) d.style.top=ev.y+'px';}
  else if(ev.type==='count'){d=mk('cnt','<div class="plate" style="position:absolute;left:-60px;top:-20px;right:-120px;bottom:-20px;background:radial-gradient(120% 100% at 0% 50%,rgba(0,0,0,.55),rgba(0,0,0,0) 72%);z-index:-1"></div><div class="k"><span class="bar"></span><span>'+ev.k+'</span></div><div><span class="num">0</span><span class="u">'+ev.unit+'</span></div>');}
  else if(ev.type==='lt'){d=mk('lt','<div class="n">'+ev.n+'</div><div class="r">'+ev.r+'</div>');}
  else if(ev.type==='tag'){d=mk('tag '+(ev.kind||''),ev.text);}
  else if(ev.type==='slate'){d=mk('slate '+(ev.kind||''),'<div class="grid"></div><div class="scan"></div><div class="box"><svg width="120" height="90" viewBox="0 0 120 90"><rect x="4" y="18" width="80" height="60" rx="10" fill="none" stroke="#fff" stroke-width="6"/><path d="M88 40 L116 24 L116 72 L88 56 Z" fill="none" stroke="#fff" stroke-width="6"/></svg>'
     +'<div class="pill">'+ev.pill+'</div><div class="st">'+ev.title+'</div><div class="ss">'+(ev.sub||'')+'</div></div>');}
  else if(ev.type==='card'){d=mk('card','<div class="grid"></div>'+(ev.no?'<div class="no"><span>'+ev.no+'</span></div>':'')+'<div class="tx">'+ev.lines.map(l=>'<div>'+words(l)+'</div>').join('')+'</div><div class="ul"></div>');}
  else if(ev.type==='end'){d=mk('end','<img src="'+LIFE+'" style="left:330px;top:560px;width:420px"><div class="x">×</div><div class="m">เมอร์เมดโลจิสติกส์</div><img src="'+HEAD+'" style="left:290px;top:1120px;width:500px">');}
  els.push({ev,d});
}
function setT(t){
  const sig=[];
  for(const {ev,d} of els){
    const on=t>=ev.t0-0.001&&t<ev.t1;
    if(!on){ if(d.style.opacity!=='0'){d.style.opacity='0'} continue; }
    const a=t-ev.t0, r=ev.t1-t;
    let op=1, tf='';
    const full=['slate','card','end'].includes(ev.type);
    if(ev.type==='logos'){ op=1; }
    else if(full){ // whip in from side
      const p=expoOut(a/0.32); const q=r<0.2?cubicIn(1-r/0.2):0;
      tf='translateX('+((1-p)*(ev.dir||1)*1080 - q*(ev.dir||1)*1080)+'px)';
    } else {
      op=clamp(a/0.12)*clamp(r/0.18);
      tf= r<0.18 ? 'translateY('+(-(1-r/0.18)*24)+'px)' : '';
    }
    d.style.opacity=op; d.style.transform=tf;
    sig.push(ev.type+op.toFixed(3)+tf);
    // inner animations
    if(ev.type==='head'||ev.type==='sub'||ev.type==='card'){
      const ws=d.querySelectorAll('.w'); const flat=(ev.lines?ev.lines.flat():ev.words);
      ws.forEach((w,i)=>{const at=flat[i].at; const p=clamp((t-at)/0.32);
        const e=expoOut(p);
        if(ev.type==='sub'){w.style.opacity=clamp((t-at)/0.1);w.style.transform='translateY('+((1-e)*14)+'px)';}
        else {w.style.opacity=clamp((t-at)/0.12);w.style.transform='translateY('+((1-e)*46)+'px) scale('+(1+(1-e)*0.18)+')';w.style.filter=p<1?'blur('+((1-e)*8).toFixed(1)+'px)':'none';}
        sig.push(i+':'+p.toFixed(3));});
      if(ev.type==='head'){ const bar=d.querySelector('.bar'); const pb=expoOut(a/0.4); bar.style.transform='scaleX('+pb+')';
        const k=d.querySelector('.k'); k.style.opacity=clamp(a/0.2); k.style.transform='translateX('+((1-pb)*-30)+'px)';
        d.querySelectorAll('.chip').forEach((c,i)=>{const p=clamp((t-ev.chips[i].at)/0.35); c.style.opacity=clamp(p*3); c.style.transform='scale('+(0.6+0.4*backOut(p))+')'; sig.push('c'+p.toFixed(3));});
        sig.push('h'+pb.toFixed(3)); }
      if(ev.type==='card'){ const ul=d.querySelector('.ul'); const p=expoOut((a-0.35)/0.5); ul.style.transform='scaleX('+clamp(p)+')'; sig.push('u'+p.toFixed(3));
        const no=d.querySelector('.no span'); if(no){const q=clamp((a-0.1)/0.35); no.style.transform='scale('+backOut(q)+')'; sig.push('n'+q.toFixed(3));} }
    }
    if(ev.type==='ui'){ const p=expoOut(a/0.45); d.style.transform='translateX('+((1-p)*-640)+'px)'+(r<0.18?' translateY('+(-(1-r/0.18)*24)+'px)':'');
      const dot=d.querySelector('.dot'); const bl=(Math.floor(t*2)%2)?1:0.25; dot.style.opacity=bl;
      const bi=d.querySelector('.bar2 i'); const pb=clamp((a-0.3)/1.6); bi.style.width=(expoOut(pb)*78)+'%';
      sig.push('ui'+p.toFixed(3)+bl+pb.toFixed(3));
      if(ev.alert){const al=d.querySelector('.al'); const q=clamp((t-ev.alert.at)/0.3); al.style.opacity=clamp(q*2);
        const sh=q<1&&q>0?Math.sin(q*30)*8*(1-q):0; al.style.transform='translateX('+sh+'px) scale('+(0.85+0.15*backOut(q))+')'; sig.push('al'+q.toFixed(3));} }
    if(ev.type==='count'){ const num=d.querySelector('.num');
      const p=clamp((t-ev.c0)/(ev.c1-ev.c0)); let txt=String(Math.round(ev.from+(ev.to-ev.from)*expoOut(p)));
      let sc=1; if(ev.final&&t>=ev.final.at){txt=ev.final.text; const q=clamp((t-ev.final.at)/0.3); sc=1+0.12*(1-expoOut(q)); sig.push('f'+q.toFixed(3));}
      else if(p>=1){const q=clamp((t-ev.c1)/0.25); sc=1+0.1*(1-expoOut(q));}
      num.textContent=txt; num.style.display='inline-block'; num.style.transform='scale('+sc+')'; num.style.transformOrigin='left bottom';
      sig.push('n'+txt+sc.toFixed(3)); }
    if(ev.type==='slate'){ const sc=d.querySelector('.scan'); const y=((a*420)%2300)-200; sc.style.transform='translateY('+y+'px)'; sig.push('s'+Math.round(y));}
    if(ev.type==='lt'){ const p=expoOut(a/0.4); d.querySelector('.n').style.transform='translateX('+((1-p)*-500)+'px)';
      const q=expoOut((a-0.12)/0.4); d.querySelector('.r').style.transform='translateX('+((1-q)*-500)+'px)'; sig.push('lt'+p.toFixed(3)+q.toFixed(3)); }
    if(ev.type==='end'){ const im=d.querySelectorAll('img'); const st=[0.25,0.6]; im.forEach((m,i)=>{const p=clamp((a-st[i])/0.4); m.style.opacity=clamp(p*2); m.style.transform='scale('+(1.15-0.15*expoOut(p))+')'; sig.push('e'+i+p.toFixed(3));});
      const x=d.querySelector('.x'), m=d.querySelector('.m'); const p=clamp((a-0.45)/0.4); x.style.opacity=p; m.style.opacity=p; m.style.transform='translateY('+((1-expoOut(p))*30)+'px)'; sig.push('m'+p.toFixed(3)); }
  }
  return sig.join('|');
}
window.setT=setT;
</script></body></html>`;

(async () => {
  const br = await chromium.launch();
  const pg = await br.newPage({ viewport: { width: 1080, height: 1920 } });
  await pg.setContent(html, { waitUntil: 'networkidle' });
  await pg.evaluate(() => document.fonts.ready);
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'png', '-framerate', String(FPS), '-i', '-',
    '-c:v', 'qtrle', '-pix_fmt', 'argb', OUT], { stdio: ['pipe', 'inherit', 'inherit'] });
  let prev = null, buf = null, shots = 0;
  for (let f = 0; f < N; f++) {
    const sig = await pg.evaluate(t => window.setT(t), f / FPS);
    if (sig !== prev || !buf) { buf = await pg.screenshot({ omitBackground: true }); prev = sig; shots++; }
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 300 === 0) console.log('frame', f, '/', N, 'shots', shots);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  await br.close(); console.log('done', OUT, 'unique', shots);
})();
