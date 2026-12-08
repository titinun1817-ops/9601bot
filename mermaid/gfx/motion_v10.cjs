// v10 overlay renderer — copies the พี่แก่น v6 graphic language, all graphics in the top band.
// Adds animated pictograms (viz) for spoken words. spec.json -> transparent .mov (qtrle argb, 1080x1920@30)
// usage: node gfx/motion_v10.cjs <spec.json> <logodir> <out.mov>
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
const [SPEC, LOGO, OUT] = process.argv.slice(2);
const spec = JSON.parse(fs.readFileSync(SPEC, 'utf8'));
const TH = JSON.parse(fs.readFileSync(path.join(__dirname, 'thailand.json'), 'utf8'));
const b64 = f => 'data:image/png;base64,' + fs.readFileSync(path.join(LOGO, f)).toString('base64');
const FPS = 30, N = Math.round(spec.total * FPS);

const html = `<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Kanit:wght@300;400;500;600;700;800&display=block" rel="stylesheet">
<style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;background:transparent;font-family:'Kanit',sans-serif;overflow:hidden;color:#fff;
  -webkit-font-smoothing:antialiased;text-rendering:geometricPrecision}
.e{position:absolute;opacity:0}
.w{display:inline-block;opacity:0}
.r{color:#FF2B2B}
.sh{text-shadow:0 2px 3px rgba(0,0,0,.55),0 0 18px rgba(0,0,0,.25)}
/* logos */
.lcs{position:absolute;left:36px;top:182px;width:210px;height:128px;background:#fff;border-radius:12px;display:flex;align-items:center;justify-content:center;box-shadow:0 4px 14px rgba(0,0,0,.18)}
.lcs img{width:178px}
.dlr{position:absolute;right:34px;top:194px;width:300px}
/* kicker + headline (v6) */
.hd{left:56px;top:345px;width:980px}
.kk{display:flex;align-items:center;gap:12px;font-size:29px;font-weight:400;letter-spacing:1.5px;height:40px}
.kk .dot{width:11px;height:11px;border-radius:50%;background:#FF2B2B;flex:none}
.kk .ln{height:2px;width:170px;background:rgba(255,255,255,.75);transform-origin:left;flex:none}
.tt{font-size:98px;font-weight:700;line-height:1.08;margin-top:4px;white-space:nowrap}
.tt .w{margin-right:24px}
.chips{display:flex;gap:14px;margin-top:20px}
.chip{display:flex;align-items:center;gap:10px;opacity:0;font-size:36px;font-weight:500;padding:6px 22px 8px;background:rgba(15,17,22,.62);border:1.5px solid rgba(255,255,255,.35);border-radius:6px}
.chip .dot{width:10px;height:10px;border-radius:50%;background:#FF2B2B}
/* subtitle (v6 karaoke) */
.sub{left:40px;right:40px;top:1300px;text-align:center;font-size:52px;font-weight:600;line-height:1.3}
.sub .w{margin:0 7px;transform-origin:50% 80%}
/* TELETEC frame */
.tf{inset:0}
.tf .cn{position:absolute;width:64px;height:64px;border:0 solid rgba(255,255,255,.9)}
.badge{position:absolute;left:96px;top:560px}
.badge .b{display:inline-block;background:linear-gradient(90deg,#0B4EA2,#1E7BE0);padding:6px 40px 8px 24px;clip-path:polygon(0 0,100% 0,92% 100%,0 100%);
  font-size:54px;font-weight:800;font-style:italic;letter-spacing:3px;color:#fff}
.badge .s{font-size:26px;font-weight:400;margin-top:8px;opacity:.9}
.live{position:absolute;right:120px;top:532px;font-size:26px;font-weight:500;letter-spacing:3px;display:flex;align-items:center;gap:10px}
.live i{display:block;width:13px;height:13px;border-radius:50%;background:#FF2B2B}
/* alert (v6) */
.al{left:56px;top:560px;width:760px;height:112px;display:flex;align-items:center;gap:20px;padding:0 22px;
  background:linear-gradient(90deg,rgba(120,8,12,.72),rgba(60,0,0,.45));border:2px solid #FF2B2B;border-radius:4px}
.al .ic{width:66px;height:66px;background:#FF2B2B;border-radius:6px;display:flex;align-items:center;justify-content:center;flex:none}
.al .lb{font-size:20px;letter-spacing:4px;color:#FF8A8A;font-weight:500}
.al .tx{font-size:40px;font-weight:600;line-height:1.1}
/* counter (v6) */
.ct{left:56px;top:345px}
.ct .num{font-size:230px;font-weight:700;line-height:.95;letter-spacing:-6px;font-variant-numeric:tabular-nums;display:inline-block;transform-origin:left bottom}
.ct .un{font-size:72px;font-weight:600;margin-left:16px}
.ticks{display:flex;gap:26px;margin-top:22px;height:30px;align-items:flex-end}
.ticks i{display:block;width:3px;height:22px;background:rgba(255,255,255,.35)}
.ticks i.on{background:#fff}
.ticks i:nth-child(5n+1){height:32px}
/* viz */
.vz{width:440px;height:400px}
.vz svg{width:100%;height:100%;overflow:visible}
.vz .cap{position:absolute;left:0;right:0;bottom:-6px;text-align:center;font-size:28px;font-weight:500;letter-spacing:1px}
/* lower third */
.lt{left:56px;top:1110px}
.lt .n{display:inline-block;background:#fff;color:#17181C;font-size:46px;font-weight:700;padding:6px 26px 4px;border-left:12px solid #E3202A}
.lt .p{display:block;width:max-content;margin-top:6px;background:rgba(23,24,28,.9);color:#fff;font-size:29px;font-weight:300;padding:6px 26px}
/* slate */
.sl{inset:0;background:#15161A;overflow:hidden}
.sl .grid{position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.045) 2px,transparent 2px),linear-gradient(90deg,rgba(255,255,255,.045) 2px,transparent 2px);background-size:90px 90px}
.sl .box{position:absolute;left:90px;right:90px;top:470px;height:760px;border:4px dashed rgba(255,255,255,.4);border-radius:28px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:18px}
.sl .pill{font-size:32px;font-weight:600;padding:8px 26px;border-radius:40px;background:#E3202A}
.sl.wait .pill{background:#F4C70F;color:#17181C}
.sl .st{font-size:76px;font-weight:700;line-height:1.15;padding:0 30px}
.sl .ss{font-size:32px;font-weight:300;opacity:.8;padding:0 40px}
.sl .scan{position:absolute;left:0;right:0;height:200px;background:linear-gradient(rgba(255,255,255,0),rgba(255,255,255,.05),rgba(255,255,255,0))}
/* white card */
.cd{inset:0;background:#F3F4F6;overflow:hidden}
.cd .grid{position:absolute;inset:0;background-image:linear-gradient(rgba(23,24,28,.05) 2px,transparent 2px),linear-gradient(90deg,rgba(23,24,28,.05) 2px,transparent 2px);background-size:90px 90px}
.cd .no{position:absolute;left:0;right:0;top:690px;text-align:center}
.cd .no span{display:inline-block;width:100px;height:100px;border-radius:50%;background:#E3202A;color:#fff;font-size:60px;font-weight:700;line-height:100px}
.cd .tx{position:absolute;left:50px;right:50px;top:830px;text-align:center;color:#17181C;font-size:86px;font-weight:700;line-height:1.15}
.cd .tx .w{margin:0 10px}
.cd .ul{position:absolute;left:340px;width:400px;top:1110px;height:10px;background:#E3202A;border-radius:5px;transform-origin:left}
/* end */
.en{inset:0;background:#fff}
.en img{position:absolute;opacity:0}
.en .x{position:absolute;left:0;right:0;top:930px;text-align:center;font-size:60px;color:#9aa0a6;opacity:0}
.en .m{position:absolute;left:0;right:0;top:1020px;text-align:center;font-size:78px;font-weight:700;color:#17181C;opacity:0}
</style></head><body><div id="root"></div>
<script>
const SPEC=${JSON.stringify(spec)}, TH=${JSON.stringify(TH)};
const LCS='${b64('lcs_logo.png')}', LCST='${b64('lcs_logo_tag.png')}', DLR='${b64('head-02.png')}';
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), E=x=>x>=1?1:1-Math.pow(2,-10*Math.max(0,x));
const B=x=>{x=cl(x);const c=1.70158;x-=1;return 1+(c+1)*x*x*x+c*x*x}, IO=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
const root=document.getElementById('root'); const items=[];
const mk=(cls,h)=>{const d=document.createElement('div');d.className='e '+cls;d.innerHTML=h||'';root.appendChild(d);return d};
const wspan=(a,sep)=>a.map(w=>w.w==='<br>'?'<span class="w" style="display:none"></span><br>':'<span class="w'+(w.red?' r':'')+'">'+w.w+'</span>').join(sep||'');
const W='#fff', RD='#FF2B2B';
const drawP=(el,p)=>{el.style.strokeDashoffset=String(1-cl(p))};

// ---------------- pictograms: each returns {svg, upd(a) -> sig}
const VIZ={
 speedo(ev){ // needle sweeps toward red then settles in safe zone; alert ring at ev.alertAt
  const ticks=[...Array(11)].map((_,i)=>{const a=(-210+24*i)*Math.PI/180;return '<line x1="'+(220+150*Math.cos(a))+'" y1="'+(220+150*Math.sin(a))+'" x2="'+(220+(i%5?132:122)*Math.cos(a))+'" y2="'+(220+(i%5?132:122)*Math.sin(a))+'" stroke="#fff" stroke-width="'+(i%5?4:6)+'"/>'}).join('');
  return {svg:'<path class="d" pathLength="1" d="M'+(220+170*Math.cos(-210*Math.PI/180))+','+(220+170*Math.sin(-210*Math.PI/180))+' A170,170 0 1 1 '+(220+170*Math.cos(30*Math.PI/180))+','+(220+170*Math.sin(30*Math.PI/180))+'" fill="none" stroke="#fff" stroke-width="10" stroke-dasharray="1" stroke-linecap="round"/>'
   +'<path d="M'+(220+170*Math.cos(-30*Math.PI/180))+','+(220+170*Math.sin(-30*Math.PI/180))+' A170,170 0 0 1 '+(220+170*Math.cos(30*Math.PI/180))+','+(220+170*Math.sin(30*Math.PI/180))+'" fill="none" stroke="'+RD+'" stroke-width="22" class="rz"/>'
   +ticks+'<g class="nd"><line x1="220" y1="220" x2="220" y2="85" stroke="'+RD+'" stroke-width="9" stroke-linecap="round"/></g><circle cx="220" cy="220" r="20" fill="#fff"/><circle class="ring" cx="220" cy="220" r="190" fill="none" stroke="'+RD+'" stroke-width="6"/>',
   upd(a,t){const p=E(a/0.5); drawP(this.q('.d'),p); const swing=a<1.2? -120+190*IO(a/1.2): 70-60*IO((a-1.2)/0.8);
     this.q('.nd').setAttribute('transform','rotate('+swing.toFixed(1)+' 220 220)');
     const r=ev.alertAt?cl((t-ev.alertAt)/0.6):0; const ring=this.q('.ring'); ring.setAttribute('r',190+40*r); ring.style.opacity=r>0&&r<1?(1-r):0;
     this.q('.rz').style.opacity=a>0.9&&a<1.6?(Math.floor(a*8)%2?1:.35):1; return swing.toFixed(0)+r.toFixed(2)}};
 },
 brake(ev){ // two trucks closing gap, red brake pulse, gap holds
  const tk=(x,f)=>'<g transform="translate('+x+',0)'+(f?' scale(-1,1)':'')+'"><rect x="0" y="150" width="120" height="80" rx="6" fill="none" stroke="#fff" stroke-width="7"/><path d="M120,175 h40 l26,28 v27 h-66z" fill="none" stroke="#fff" stroke-width="7"/><circle cx="35" cy="242" r="16" fill="#15161A" stroke="#fff" stroke-width="7"/><circle cx="150" cy="242" r="16" fill="#15161A" stroke="#fff" stroke-width="7"/></g>';
  return {svg:'<g class="a">'+tk(0)+'</g><g transform="translate(250,0)">'+tk(0)+'<rect class="bl" x="-12" y="165" width="10" height="50" fill="'+RD+'"/></g><line x1="0" y1="275" x2="440" y2="275" stroke="#fff" stroke-width="4" stroke-dasharray="18 14" class="rd"/><g class="gap"><line x1="196" y1="120" x2="246" y2="120" stroke="'+RD+'" stroke-width="5"/><path d="M196,108 v24 M246,108 v24" stroke="'+RD+'" stroke-width="5"/></g>',
   upd(a){const x=-160+150*E(a/1.1); this.q('.a').setAttribute('transform','translate('+x.toFixed(1)+',0)');
     this.q('.rd').setAttribute('stroke-dashoffset',String((a*90)%32)); const on=a>0.6?(Math.floor(a*6)%2?1:.25):0; this.q('.bl').style.opacity=on; this.q('.gap').style.opacity=cl((a-1)/0.3); return x.toFixed(1)+on+Math.floor(a*30)}};
 },
 rest(ev){ return {svg:'<path class="d" pathLength="1" d="M40,300 V170 M40,250 H400 V300 M40,250 V215 H140 V250" fill="none" stroke="#fff" stroke-width="9" stroke-linejoin="round" stroke-dasharray="1"/><rect x="150" y="205" width="250" height="45" rx="10" fill="none" stroke="#fff" stroke-width="9" class="mt"/>'
   +'<path class="moon" d="M330,40 a60,60 0 1 0 60,85 a48,48 0 1 1 -60,-85z" fill="'+RD+'"/>'+[0,1,2].map(i=>'<text class="z'+i+'" x="'+(250+i*40)+'" y="160" font-size="'+(40+i*12)+'" font-weight="700" fill="#fff" font-family="Kanit">Z</text>').join(''),
   upd(a){drawP(this.q('.d'),E(a/0.7)); this.q('.mt').style.opacity=cl((a-0.3)/0.3); const m=this.q('.moon'); m.style.opacity=cl((a-0.4)/0.3); m.setAttribute('transform','translate(0,'+(10*Math.sin(a*2)).toFixed(1)+')');
     let s=''; for(let i=0;i<3;i++){const z=this.q('.z'+i); const ph=((a-0.5-i*0.35)%1.5+1.5)%1.5; const on=a>0.5+i*0.35; z.style.opacity=on?(1-ph/1.5):0; z.setAttribute('transform','translate('+(ph*14)+','+(-ph*50)+')'); s+=ph.toFixed(2)} return s}};
 },
 wide(ev){ return {svg:'<path class="d" pathLength="1" d="M90,300 V120 Q90,70 140,70 H300 Q350,70 350,120 V300 Z M110,110 H330 V180 H110 Z" fill="none" stroke="#fff" stroke-width="9" stroke-linejoin="round" stroke-dasharray="1"/>'
   +'<g class="ar"><path d="M220,240 H20 M20,240 l30,-24 M20,240 l30,24 M220,240 H420 M420,240 l-30,-24 M420,240 l-30,24" stroke="'+RD+'" stroke-width="10" stroke-linecap="round" fill="none"/></g>',
   upd(a){drawP(this.q('.d'),E(a/0.6)); const p=B((a-0.5)/0.5); this.q('.ar').setAttribute('transform','translate(220,0) scale('+(0.2+0.8*p).toFixed(3)+',1) translate(-220,0)'); this.q('.ar').style.opacity=cl((a-0.5)/0.15); return p.toFixed(3)}};
 },
 goods(ev){ // three products drop into a truck box at ev.ats
  const ic=['<rect x="-45" y="-55" width="90" height="110" rx="8" fill="none" stroke="#fff" stroke-width="8"/><path d="M-45,-20 H45" stroke="'+RD+'" stroke-width="8"/>',
   '<path d="M-35,55 V-20 L-20,-45 V-60 H20 V-45 L35,-20 V55 Z" fill="none" stroke="#fff" stroke-width="8" stroke-linejoin="round"/><rect x="-35" y="0" width="70" height="26" fill="'+RD+'"/>',
   '<path d="M-55,10 L-25,-30 H55 L25,10 Z M-55,10 V45 H25 V10 M25,45 L55,5 V-30" fill="none" stroke="#fff" stroke-width="8" stroke-linejoin="round"/>'];
  const lab=ev.labels||['ขนม','นม','เนย'];
  return {svg:'<rect x="10" y="230" width="420" height="120" rx="10" fill="none" stroke="#fff" stroke-width="8" class="bx"/>'+ic.map((s,i)=>'<g class="g'+i+'">'+s+'<text x="0" y="100" text-anchor="middle" font-size="34" font-weight="600" fill="#fff" font-family="Kanit">'+lab[i]+'</text></g>').join(''),
   upd(a,t){let s=''; for(let i=0;i<3;i++){const g=this.q('.g'+i); const p=cl((t-ev.ats[i])/0.45); const y=-140+(380)*B(p); g.setAttribute('transform','translate('+(80+140*i)+','+y.toFixed(1)+')'); g.style.opacity=cl(p*4); s+=p.toFixed(2)} this.q('.bx').style.opacity=cl(a/0.3); return s}};
 },
 clock(ev){ // hour hand sweeps; red arc from h0 to h1
  const ang=h=>(h%12)*30-90, P=(h,r)=>[220+r*Math.cos(ang(h)*Math.PI/180),220+r*Math.sin(ang(h)*Math.PI/180)];
  const ticks=[...Array(12)].map((_,i)=>{const a=P(i,150),b=P(i,i%3?135:122);return '<line x1="'+a[0]+'" y1="'+a[1]+'" x2="'+b[0]+'" y2="'+b[1]+'" stroke="#fff" stroke-width="'+(i%3?4:7)+'"/>'}).join('');
  return {svg:'<circle cx="220" cy="220" r="170" fill="rgba(0,0,0,.25)" stroke="#fff" stroke-width="9" class="fc"/>'+ticks+'<path class="arc" fill="none" stroke="'+RD+'" stroke-width="20" stroke-linecap="round"/><g class="hh"><line x1="220" y1="220" x2="220" y2="120" stroke="#fff" stroke-width="12" stroke-linecap="round"/></g><g class="mh"><line x1="220" y1="220" x2="220" y2="80" stroke="#fff" stroke-width="7" stroke-linecap="round"/></g><circle cx="220" cy="220" r="14" fill="'+RD+'"/>',
   upd(a,t){const h0=ev.h0||10,h1=ev.h1||16; const p=IO(cl((t-ev.c0)/(ev.c1-ev.c0))); const h=h0+(h1-h0)*p; const A0=ang(h0),A=ang(h);
     this.q('.hh').setAttribute('transform','rotate('+(h*30)+' 220 220)'); this.q('.mh').setAttribute('transform','rotate('+(h*360)+' 220 220)');
     const r=190,a0=A0*Math.PI/180,a1=A*Math.PI/180; const big=(A-A0)>180?1:0;
     this.q('.arc').setAttribute('d',p>0.001?'M'+(220+r*Math.cos(a0))+','+(220+r*Math.sin(a0))+' A'+r+','+r+' 0 '+big+' 1 '+(220+r*Math.cos(a1))+','+(220+r*Math.sin(a1)):'');
     return h.toFixed(3)}};
 },
 road(ev){ // route A -> B with truck moving, dashed path drawing
  return {svg:'<path class="pth" pathLength="1" d="M40,300 C140,300 120,120 240,140 S360,60 400,60" fill="none" stroke="#fff" stroke-width="8" stroke-dasharray="0.02 0.02"/><circle cx="40" cy="300" r="16" fill="#fff"/>'
   +'<g class="pin"><path d="M400,62 c-30,-30 -30,-70 0,-70 s30,40 0,70z" fill="'+RD+'" transform="translate(0,-10)"/><circle cx="400" cy="-28" r="10" fill="#fff"/></g><circle class="dotm" r="14" fill="'+RD+'"/>',
   upd(a){const p=IO(a/1.6); const pa=this.q('.pth'); const L=pa.getTotalLength(); const pt=pa.getPointAtLength(L*p);
     const m=this.q('.dotm'); m.setAttribute('cx',pt.x); m.setAttribute('cy',pt.y); this.q('.pin').setAttribute('transform','translate(0,'+(-20*(1-B((a-0.3)/0.4))).toFixed(1)+')'); this.q('.pin').style.opacity=cl((a-0.3)/0.2); return p.toFixed(3)}};
 },
 fuel(ev){ return {svg:'<path class="d" pathLength="1" d="M60,330 V70 Q60,40 90,40 H220 Q250,40 250,70 V330 Z M90,80 H220 V160 H90 Z M250,150 H290 Q310,150 310,170 V280 Q310,300 330,300 Q350,300 350,280 V120 L310,80" fill="none" stroke="#fff" stroke-width="9" stroke-linejoin="round" stroke-dasharray="1"/>'
   +'<path class="drop" d="M155,200 c-30,40 -30,70 0,70 s30,-30 0,-70z" fill="'+RD+'"/><g class="lf"><path d="M330,40 q60,-10 70,-60 q-60,0 -70,60z" fill="#5BB947"/></g>',
   upd(a){drawP(this.q('.d'),E(a/0.7)); const p=B((a-0.4)/0.4); this.q('.drop').setAttribute('transform','translate(155,235) scale('+(0.3+0.7*p).toFixed(3)+') translate(-155,-235)'); this.q('.drop').style.opacity=cl((a-0.4)/0.1); this.q('.lf').style.opacity=cl((a-0.7)/0.2); return p.toFixed(3)}};
 },
 calendar(ev){ // 7 day cells check on one by one
  const cells=[...Array(7)].map((_,i)=>'<rect x="'+(30+i*56)+'" y="180" width="46" height="46" rx="6" fill="none" stroke="#fff" stroke-width="5"/><path class="c'+i+'" pathLength="1" d="M'+(40+i*56)+',204 l10,10 l18,-20" fill="none" stroke="'+RD+'" stroke-width="7" stroke-dasharray="1" stroke-linecap="round"/>').join('');
  return {svg:'<rect x="10" y="80" width="420" height="180" rx="16" fill="none" stroke="#fff" stroke-width="8" class="fr"/><path d="M10,140 H430" stroke="#fff" stroke-width="6"/><path d="M100,60 v40 M340,60 v40" stroke="#fff" stroke-width="10" stroke-linecap="round"/>'+cells,
   upd(a){let s=''; for(let i=0;i<7;i++){const p=E((a-0.3-i*0.14)/0.25); drawP(this.q('.c'+i),p); s+=p.toFixed(2)} return s}};
 },
 sunrise(ev){ return {svg:'<clipPath id="hz"><rect x="0" y="-100" width="440" height="330"/></clipPath><g clip-path="url(#hz)"><g class="sun"><circle cx="220" cy="230" r="80" fill="'+RD+'"/>'+[...Array(9)].map((_,i)=>{const a=(-180+i*22.5)*Math.PI/180;return '<line x1="'+(220+105*Math.cos(a))+'" y1="'+(230+105*Math.sin(a))+'" x2="'+(220+140*Math.cos(a))+'" y2="'+(230+140*Math.sin(a))+'" stroke="#fff" stroke-width="8" stroke-linecap="round"/>'}).join('')+'</g></g><line x1="10" y1="230" x2="430" y2="230" stroke="#fff" stroke-width="8" stroke-linecap="round"/>',
   upd(a){const y=140*(1-E(a/0.9)); this.q('.sun').setAttribute('transform','translate(0,'+y.toFixed(1)+')'); return y.toFixed(1)}};
 },
 price(ev){ // price tag gets crossed, then shield+wrench pops (care after sale) at ev.swapAt
  return {svg:'<g class="tag"><path d="M40,170 L150,60 H270 V180 L160,290 Z" fill="none" stroke="#fff" stroke-width="9" stroke-linejoin="round"/><circle cx="235" cy="95" r="14" fill="#fff"/><text x="155" y="210" text-anchor="middle" font-size="70" font-weight="700" fill="#fff" font-family="Kanit" transform="rotate(-45 155 190)">฿</text>'
   +'<path class="x" pathLength="1" d="M30,60 L290,300" stroke="'+RD+'" stroke-width="14" stroke-linecap="round" stroke-dasharray="1"/></g>'
   +'<g class="sh"><path d="M330,80 L420,110 V190 Q420,260 330,300 Q240,260 240,190 V110 Z" fill="'+RD+'"/><path d="M300,190 l22,22 l42,-46" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round"/></g>',
   upd(a,t){drawP(this.q('.x'),E((a-0.5)/0.35)); const p=ev.swapAt?cl((t-ev.swapAt)/0.4):0; const s=this.q('.sh'); s.style.opacity=cl(p*3); s.setAttribute('transform','translate(330,190) scale('+B(p).toFixed(3)+') translate(-330,-190)'); this.q('.tag').style.opacity=1-0.55*p; return a.toFixed(2)+p.toFixed(2)}};
 },
 care(ev){ // truck + driver inside a shield
  return {svg:'<path class="d" pathLength="1" d="M220,20 L400,70 V190 Q400,320 220,380 Q40,320 40,190 V70 Z" fill="none" stroke="'+RD+'" stroke-width="10" stroke-dasharray="1" stroke-linejoin="round"/>'
   +'<g class="tk"><rect x="90" y="170" width="120" height="80" rx="6" fill="none" stroke="#fff" stroke-width="8"/><path d="M210,190 h34 l22,26 v34 h-56z" fill="none" stroke="#fff" stroke-width="8"/><circle cx="125" cy="262" r="15" fill="#15161A" stroke="#fff" stroke-width="7"/><circle cx="235" cy="262" r="15" fill="#15161A" stroke="#fff" stroke-width="7"/></g>'
   +'<g class="pp"><circle cx="320" cy="160" r="26" fill="none" stroke="#fff" stroke-width="8"/><path d="M280,260 q0,-60 40,-60 q40,0 40,60" fill="none" stroke="#fff" stroke-width="8"/></g>',
   upd(a,t){drawP(this.q('.d'),E(a/0.7)); const p1=cl((t-(ev.at1||ev.t0+0.3))/0.35), p2=cl((t-(ev.at2||ev.t0+0.6))/0.35);
     const tk=this.q('.tk'),pp=this.q('.pp'); tk.style.opacity=cl(p1*3); pp.style.opacity=cl(p2*3); tk.setAttribute('transform','translate(0,'+(30*(1-B(p1))).toFixed(1)+')'); pp.setAttribute('transform','translate(0,'+(30*(1-B(p2))).toFixed(1)+')'); return a.toFixed(2)+p1.toFixed(2)+p2.toFixed(2)}};
 },
 train(ev){ return {svg:'<rect x="90" y="30" width="260" height="160" rx="10" fill="none" stroke="#fff" stroke-width="8" class="bd"/><path class="ch" pathLength="1" d="M120,160 L180,120 L230,140 L310,70" fill="none" stroke="'+RD+'" stroke-width="10" stroke-dasharray="1" stroke-linecap="round"/>'
   +[0,1,2,3].map(i=>'<g class="p'+i+'"><circle cx="'+(70+i*100)+'" cy="270" r="26" fill="none" stroke="#fff" stroke-width="8"/><path d="M'+(30+i*100)+',360 q0,-50 40,-50 q40,0 40,50" fill="none" stroke="#fff" stroke-width="8"/></g>').join(''),
   upd(a){drawP(this.q('.ch'),E((a-0.3)/0.6)); let s=''; for(let i=0;i<4;i++){const p=cl((a-0.1-i*0.12)/0.3); const g=this.q('.p'+i); g.style.opacity=cl(p*3); g.setAttribute('transform','translate(0,'+(25*(1-B(p))).toFixed(1)+')'); s+=p.toFixed(2)} return s+a.toFixed(2)}};
 },
 chart(ev){ return {svg:'<path d="M30,340 H420 M30,340 V30" stroke="#fff" stroke-width="7" fill="none"/>'+[0,1,2,3].map(i=>'<rect class="b'+i+'" x="'+(60+i*90)+'" width="60" fill="'+(i==3?RD:'#fff')+'"/>').join('')+'<path class="tr" pathLength="1" d="M60,280 L170,230 L260,170 L380,70 M350,70 H385 V105" fill="none" stroke="'+RD+'" stroke-width="9" stroke-dasharray="1" stroke-linecap="round" stroke-linejoin="round"/>',
   upd(a){const hs=[90,140,190,260]; let s=''; for(let i=0;i<4;i++){const p=E((a-0.1-i*0.12)/0.5); const h=hs[i]*p; const r=this.q('.b'+i); r.setAttribute('y',340-h); r.setAttribute('height',h); s+=p.toFixed(2)} drawP(this.q('.tr'),E((a-0.6)/0.5)); return s}};
 },
 gear(ev){ return {svg:'<path d="M110,90 V310 M220,90 V310 M330,90 V310 M110,200 H330" stroke="#fff" stroke-width="10" stroke-linecap="round" fill="none"/>'+['1','2','3','4','5','6'].map((g,i)=>'<text x="'+(110+110*Math.floor(i/2))+'" y="'+(i%2?355:70)+'" text-anchor="middle" font-size="36" font-weight="600" fill="#fff" font-family="Kanit">'+g+'</text>').join('')+'<circle class="kn" r="34" fill="'+RD+'"/>',
   upd(a){const pts=[[110,90],[110,200],[220,200],[220,90]]; const k=cl(a/1.8)*3; const i=Math.min(2,Math.floor(k)); const f=IO(k-i); const x=pts[i][0]+(pts[i+1][0]-pts[i][0])*f, y=pts[i][1]+(pts[i+1][1]-pts[i][1])*f;
     const kn=this.q('.kn'); kn.setAttribute('cx',x); kn.setAttribute('cy',y); return x.toFixed(1)+y.toFixed(1)}};
 },
 wheel(ev){ // steering wheel spins in + checkered flag waves (contest, no trophy)
  const chk=[...Array(12)].map((_,i)=>'<rect x="'+(300+(i%4)*24)+'" y="'+(40+Math.floor(i/4)*24)+'" width="24" height="24" fill="'+((i+Math.floor(i/4))%2?'#fff':'#15161A')+'"/>').join('');
  return {svg:'<g class="wh"><circle cx="170" cy="230" r="130" fill="none" stroke="#fff" stroke-width="16"/><circle cx="170" cy="230" r="34" fill="none" stroke="#fff" stroke-width="12"/><path d="M50,210 Q170,190 290,210 M170,264 V355" stroke="#fff" stroke-width="16" fill="none"/></g>'
   +'<g class="fl"><line x1="300" y1="40" x2="300" y2="330" stroke="'+RD+'" stroke-width="10" stroke-linecap="round"/><g class="fg">'+chk+'</g></g>',
   upd(a){const p=E(a/0.8); this.q('.wh').setAttribute('transform','rotate('+(-140*(1-p)).toFixed(1)+' 170 230)'); this.q('.wh').style.opacity=cl(a/0.2);
     const f=this.q('.fl'); f.style.opacity=cl((a-0.4)/0.2); this.q('.fg').setAttribute('transform','skewY('+(6*Math.sin(a*6)).toFixed(2)+')'); return p.toFixed(3)+Math.floor(a*30)}};
 },
 bell(ev){ return {svg:'<g class="bl"><path d="M220,40 q-110,0 -110,130 v80 l-40,50 h300 l-40,-50 v-80 q0,-130 -110,-130z" fill="none" stroke="#fff" stroke-width="10" stroke-linejoin="round"/><circle cx="220" cy="330" r="26" fill="#fff"/></g><circle cx="320" cy="80" r="40" fill="'+RD+'" class="bd"/><text x="320" y="96" text-anchor="middle" font-size="46" font-weight="700" fill="#fff" font-family="Kanit" class="bd">!</text>',
   upd(a){const r=Math.sin(a*14)*14*Math.exp(-a*1.2); this.q('.bl').setAttribute('transform','rotate('+r.toFixed(1)+' 220 40)'); const p=B((a-0.3)/0.35); this.q('.bd').forEach?0:0;
     this.root.querySelectorAll('.bd').forEach(e=>{e.style.opacity=cl((a-0.3)/0.1); e.setAttribute('transform','translate(320,80) scale('+p.toFixed(3)+') translate(-320,-80)')}); return r.toFixed(1)+p.toFixed(2)}};
 },
 trucks(ev){ // fleet: small truck icons pop in a grid (no number)
  const n=ev.n||12; let s=''; for(let i=0;i<n;i++){const x=20+(i%4)*105,y=40+Math.floor(i/4)*110; s+='<g class="t'+i+'" transform="translate('+x+','+y+')"><rect x="0" y="10" width="62" height="44" rx="4" fill="'+(i%5==2?RD:'none')+'" stroke="#fff" stroke-width="6"/><path d="M62,22 h18 l12,14 v18 h-30z" fill="none" stroke="#fff" stroke-width="6"/><circle cx="18" cy="62" r="9" fill="#15161A" stroke="#fff" stroke-width="5"/><circle cx="78" cy="62" r="9" fill="#15161A" stroke="#fff" stroke-width="5"/></g>'}
  return {svg:s, upd(a){let q=''; for(let i=0;i<n;i++){const p=cl((a-0.05*i)/0.3); const g=this.q('.t'+i); g.style.opacity=cl(p*3); const x=20+(i%4)*105,y=40+Math.floor(i/4)*110; g.setAttribute('transform','translate('+x+','+(y+20*(1-B(p))).toFixed(1)+')'); q+=p.toFixed(2)} return q}};
 },
 nonstop(ev){ // truck runs on a road with speed lines (รถหยุดไม่ได้)
  return {svg:'<line x1="0" y1="300" x2="440" y2="300" stroke="#fff" stroke-width="7"/><g class="ln">'+[0,1,2,3,4,5].map(i=>'<line x1="'+(i*90)+'" y1="320" x2="'+(i*90+50)+'" y2="320" stroke="#fff" stroke-width="5" opacity=".6"/>').join('')+'</g>'
   +'<g class="tk"><rect x="140" y="150" width="150" height="110" rx="8" fill="'+RD+'"/><path d="M290,180 h44 l30,36 v44 h-74z" fill="none" stroke="#fff" stroke-width="9"/><circle cx="180" cy="275" r="22" fill="#15161A" stroke="#fff" stroke-width="8"/><circle cx="320" cy="275" r="22" fill="#15161A" stroke="#fff" stroke-width="8"/>'
   +[0,1,2].map(i=>'<line x1="'+(40-i*10)+'" y1="'+(170+i*35)+'" x2="'+(110-i*10)+'" y2="'+(170+i*35)+'" stroke="#fff" stroke-width="7" stroke-linecap="round"/>').join('')+'</g>',
   upd(a){this.q('.ln').setAttribute('transform','translate('+(-(a*400)%90).toFixed(1)+',0)'); const b=Math.sin(a*30)*2; this.q('.tk').setAttribute('transform','translate('+(-60*(1-E(a/0.5))).toFixed(1)+','+b.toFixed(1)+')'); return Math.floor(a*30)}};
 },
 twono(ev){ // ไม่สาย (clock+check) / ไม่จอดเสีย (hazard triangle crossed)
  return {svg:'<g class="g0"><circle cx="110" cy="170" r="90" fill="none" stroke="#fff" stroke-width="9"/><path d="M110,110 V170 L150,195" stroke="#fff" stroke-width="9" fill="none" stroke-linecap="round"/><circle cx="175" cy="235" r="34" fill="#5BB947"/><path d="M158,236 l12,12 l22,-24" stroke="#fff" stroke-width="8" fill="none" stroke-linecap="round"/></g>'
   +'<g class="g1"><path d="M330,85 L420,250 H240 Z" fill="none" stroke="#fff" stroke-width="9" stroke-linejoin="round"/><path d="M330,140 V195 M330,215 v6" stroke="#fff" stroke-width="10" stroke-linecap="round"/><path class="x" pathLength="1" d="M240,80 L425,265" stroke="'+RD+'" stroke-width="13" stroke-linecap="round" stroke-dasharray="1"/></g>',
   upd(a,t){const p0=cl((t-ev.ats[0])/0.35), p1=cl((t-ev.ats[1])/0.35); const g0=this.q('.g0'),g1=this.q('.g1'); g0.style.opacity=cl(p0*3); g1.style.opacity=cl(p1*3);
     g0.setAttribute('transform','translate(110,170) scale('+B(p0).toFixed(3)+') translate(-110,-170)'); g1.setAttribute('transform','translate(330,170) scale('+B(p1).toFixed(3)+') translate(-330,-170)'); drawP(this.q('.x'),E((t-ev.ats[1]-0.25)/0.3)); return p0.toFixed(2)+p1.toFixed(2)+(t-ev.ats[1]).toFixed(2)}};
 },
};
// ---------------- Thailand map (v6): outline draws, fills red, routes from BKK to pins, labels
function mapEl(ev){
  const k=(ev.size||560)/TH.h, w=TH.w*k, pts=TH.pts; const P=n=>[pts[n][0]*k,pts[n][1]*k];
  const pins=(ev.pins||['n','ne','s']).map(n=>{const [x,y]=P(n),[bx,by]=P('bkk');return '<path class="rt" pathLength="1" d="M'+bx+','+by+' L'+x+','+y+'" stroke="#fff" stroke-width="4" stroke-dasharray="1" fill="none"/><circle class="pn" cx="'+x+'" cy="'+y+'" r="12" fill="#fff" stroke="'+RD+'" stroke-width="5"/>'
    +(ev.labels?'<text class="pl" x="'+(x+18)+'" y="'+(y-12)+'" font-size="22" letter-spacing="2" fill="#fff" font-family="Kanit" font-weight="500">'+({n:'NORTH',ne:'NORTHEAST',s:'SOUTH',e:'EAST',w:'WEST',bkk:'BANGKOK'}[n])+'</text>':'')}).join('');
  const [bx,by]=P('bkk');
  const svg='<svg width="'+(w+200)+'" height="'+(TH.h*k+20)+'" viewBox="-10 -10 '+(w+200)+' '+(TH.h*k+20)+'" style="overflow:visible"><defs><filter id="gl"><feGaussianBlur stdDeviation="4"/></filter></defs><g transform="scale('+k+')"><path class="fill" d="'+TH.d+'" fill="#E3202A" fill-opacity=".85"/><path class="olg" d="'+TH.d+'" fill="none" stroke="#fff" stroke-width="'+(6/k)+'" filter="url(#gl)" opacity=".7"/><path class="ol" pathLength="1" d="'+TH.d+'" fill="none" stroke="#fff" stroke-width="'+(3.5/k)+'" stroke-dasharray="1" stroke-linejoin="round"/></g>'
    +pins+'<circle class="bk" cx="'+bx+'" cy="'+by+'" r="14" fill="'+RD+'" stroke="#fff" stroke-width="5"/></svg>';
  return svg;
}
// ---------------- build elements
for(const ev of SPEC.events){
  let d, it={ev};
  const ty=ev.type;
  if(ty==='logos'){d=mk('',''); d.style.cssText='position:absolute;inset:0;opacity:0'; d.innerHTML='<div class="lcs"><img src="'+LCS+'"></div><img class="dlr" src="'+DLR+'">';}
  else if(ty==='head'){d=mk('hd','<div class="kk sh"><span class="dot"></span><span class="kt">'+(ev.k||'')+'</span><span class="ln"></span></div>'+ev.lines.map(l=>'<div class="tt sh">'+wspan(l)+'</div>').join('')
     +'<div class="chips">'+(ev.chips||[]).map(c=>'<span class="chip"><span class="dot"></span>'+c.w+'</span>').join('')+'</div>'); if(ev.y)d.style.top=ev.y+'px';}
  else if(ty==='sub'){d=mk('sub sh',wspan(ev.words,' '));}
  else if(ty==='teletec'){d=mk('tf','<div class="cn" style="left:60px;top:520px;border-left-width:4px;border-top-width:4px"></div><div class="cn" style="right:60px;top:520px;border-right-width:4px;border-top-width:4px"></div>'
     +'<div class="cn" style="left:60px;top:1040px;border-left-width:4px;border-bottom-width:4px"></div><div class="cn" style="right:60px;top:1040px;border-right-width:4px;border-bottom-width:4px"></div>'
     +'<div class="live sh"><i></i>LIVE</div><div class="badge"><div class="b">TELETEC</div><div class="s sh">'+(ev.s||'GPS ติดตามรถ · ข้อมูลการขับรายคัน')+'</div></div>'
     +'<svg style="position:absolute;left:96px;top:720px" width="320" height="320" viewBox="0 0 320 320"><circle cx="160" cy="160" r="150" fill="none" stroke="rgba(255,255,255,.55)" stroke-width="3"/><circle cx="160" cy="160" r="95" fill="none" stroke="rgba(255,255,255,.35)" stroke-width="3"/><path d="M160,10 V310 M10,160 H310" stroke="rgba(255,255,255,.3)" stroke-width="2"/><path class="sw" d="M160,160 L160,10 A150,150 0 0 1 266,54 Z" fill="rgba(255,43,43,.55)"/><circle class="gp" cx="215" cy="105" r="10" fill="#FF2B2B"/></svg>');}
  else if(ty==='alert'){d=mk('al','<div class="ic"><svg width="40" height="36" viewBox="0 0 40 36"><path d="M20 2 L38 34 H2 Z" fill="#fff"/><rect x="18" y="12" width="4" height="12" fill="#FF2B2B"/><rect x="18" y="27" width="4" height="4" fill="#FF2B2B"/></svg></div><div><div class="lb">'+ev.lb+'</div><div class="tx">'+ev.text+'</div></div>'); if(ev.y)d.style.top=ev.y+'px';}
  else if(ty==='count'){d=mk('ct','<div class="kk sh"><span class="dot"></span><span>'+ev.k+'</span><span class="ln"></span></div><div class="sh" style="white-space:nowrap"><span class="num">0</span><span class="un">'+ev.unit+'</span></div><div class="ticks">'+'<i></i>'.repeat(ev.nt||16)+'</div>');}
  else if(ty==='map'){d=mk('mp',mapEl(ev)); d.style.left=(ev.x||560)+'px'; d.style.top=(ev.y||520)+'px';}
  else if(ty==='viz'){const v=VIZ[ev.kind](ev); d=mk('vz','<svg viewBox="0 0 440 400">'+v.svg+'</svg>'+(ev.cap?'<div class="cap sh">'+ev.cap+'</div>':'')); d.style.left=(ev.x!=null?ev.x:580)+'px'; d.style.top=(ev.y||560)+'px';
     if(ev.scale){d.style.transformOrigin='0 0';} it.v=v; v.root=d; v.q=s=>d.querySelector(s);}
  else if(ty==='lt'){d=mk('lt','<div class="n">'+ev.n+'</div><div class="p">'+ev.r+'</div>');}
  else if(ty==='slate'){d=mk('sl '+(ev.kind||''),'<div class="grid"></div><div class="scan"></div><div class="box"><svg width="120" height="90" viewBox="0 0 120 90"><rect x="4" y="18" width="80" height="60" rx="10" fill="none" stroke="#fff" stroke-width="6"/><path d="M88 40 L116 24 L116 72 L88 56 Z" fill="none" stroke="#fff" stroke-width="6"/></svg><div class="pill">'+ev.pill+'</div><div class="st">'+ev.title+'</div><div class="ss">'+(ev.sub||'')+'</div></div>');}
  else if(ty==='card'){d=mk('cd','<div class="grid"></div>'+(ev.no?'<div class="no"><span>'+ev.no+'</span></div>':'')+'<div class="tx">'+ev.lines.map(l=>'<div>'+wspan(l)+'</div>').join('')+'</div><div class="ul"></div>');}
  else if(ty==='end'){d=mk('en','<img src="'+LCST+'" style="left:290px;top:520px;width:500px"><div class="x">×</div><div class="m">เมอร์เมดโลจิสติกส์</div><img src="'+DLR+'" style="left:270px;top:1150px;width:540px">');}
  it.d=d; items.push(it);
}
function setT(t){
  const sig=[];
  for(const it of items){const {ev,d}=it; const on=t>=ev.t0-1e-3&&t<ev.t1;
    if(!on){if(d.style.opacity!=='0')d.style.opacity='0'; continue}
    const a=t-ev.t0, r=ev.t1-t, ty=ev.type; let op=1, tf='', fl='';
    const full=ty==='slate'||ty==='card'||ty==='end';
    if(ty==='logos'){op=1}
    else if(full){const p=E(a/0.3), q=r<0.18?Math.pow(1-r/0.18,3):0, dir=ev.dir||1; tf='translateX('+((1-p)*dir*1080-q*dir*1080).toFixed(1)+'px)'}
    else {op=cl(a/0.1)*cl(r/0.2); if(r<0.2){tf='translateY('+(-(1-r/0.2)*26).toFixed(1)+'px)'; fl='blur('+((1-r/0.2)*6).toFixed(1)+'px)'}}
    d.style.opacity=op; d.style.transform=tf; d.style.filter=fl; sig.push(ty+op.toFixed(3)+tf+fl);
    if(ty==='head'||ty==='sub'||ty==='card'){const ws=d.querySelectorAll('.w'), flat=ev.lines?ev.lines.flat():ev.words;
      ws.forEach((w,i)=>{const at=flat[i].at, p=cl((t-at)/0.3), e=E(p);
        if(ty==='sub'){w.style.opacity=cl((t-at)/0.08); const pop=flat[i].red?1+0.16*Math.sin(Math.PI*cl((t-at)/0.35)):1; w.style.transform='translateY('+((1-e)*12).toFixed(1)+'px) scale('+pop.toFixed(3)+')'}
        else {w.style.opacity=cl((t-at)/0.1); w.style.transform='translateY('+((1-e)*40).toFixed(1)+'px)'; w.style.filter=p<1?'blur('+((1-e)*7).toFixed(1)+'px)':'none'}
        sig.push(p.toFixed(3))});
      if(ty==='head'){const p=E(a/0.45); d.querySelector('.ln').style.transform='scaleX('+p.toFixed(3)+')'; const kt=d.querySelector('.kk'); kt.style.opacity=cl(a/0.15); kt.style.transform='translateX('+((1-p)*-24).toFixed(1)+'px)';
        d.querySelectorAll('.chip').forEach((c,i)=>{const q=cl((t-ev.chips[i].at)/0.3); c.style.opacity=cl(q*3); c.style.transform='translateY('+((1-E(q))*18).toFixed(1)+'px)'; sig.push('c'+q.toFixed(2))}); sig.push(p.toFixed(3))}
      if(ty==='card'){const p=E((a-0.35)/0.5); d.querySelector('.ul').style.transform='scaleX('+cl(p).toFixed(3)+')'; const no=d.querySelector('.no span'); if(no){const q=cl((a-0.1)/0.35); no.style.transform='scale('+B(q).toFixed(3)+')'; sig.push(q.toFixed(2))} sig.push(p.toFixed(3))}}
    if(ty==='teletec'){const p=E(a/0.4); d.querySelectorAll('.cn').forEach((c,i)=>{const dx=(i%2?1:-1)*(1-p)*60, dy=(i<2?-1:1)*(1-p)*60; c.style.transform='translate('+dx.toFixed(1)+'px,'+dy.toFixed(1)+'px)'});
      const bd=d.querySelector('.badge'); bd.style.transform='translateX('+((1-E((a-0.1)/0.4))*-500).toFixed(1)+'px)';
      d.querySelector('.live i').style.opacity=(Math.floor(t*2)%2)?1:.2; d.querySelector('.sw').setAttribute('transform','rotate('+((a*140)%360).toFixed(1)+' 160 160)');
      d.querySelector('.gp').style.opacity=(Math.floor(t*3)%2)?1:.3; sig.push('tf'+p.toFixed(3)+Math.floor(a*30))}
    if(ty==='alert'){const p=E(a/0.35); d.style.transform='translateX('+((1-p)*-820).toFixed(1)+'px)'+(r<0.2?' translateY('+(-(1-r/0.2)*26).toFixed(1)+'px)':''); const fl2=a<0.7?(Math.floor(a*14)%2?1:.55):1; d.style.opacity=op*fl2; sig.push('al'+p.toFixed(3)+fl2)}
    if(ty==='count'){const num=d.querySelector('.num'); const p=cl((t-ev.c0)/(ev.c1-ev.c0)); let txt=String(Math.round(ev.from+(ev.to-ev.from)*E(p))); let sc=1;
      if(ev.final&&t>=ev.final.at){txt=ev.final.text; const q=cl((t-ev.final.at)/0.3); sc=1+0.1*(1-E(q))} else if(p>=1){sc=1+0.08*(1-E((t-ev.c1)/0.25))}
      num.textContent=txt; num.style.transform='scale('+sc.toFixed(3)+')'; const lp=E(a/0.45); d.querySelector('.ln').style.transform='scaleX('+lp.toFixed(3)+')';
      const ti=d.querySelectorAll('.ticks i'); const on=Math.round(ti.length*(ev.final&&t>=ev.final.at?1:E(p))); ti.forEach((x,i)=>x.className=i<on?'on':''); sig.push('n'+txt+sc.toFixed(3)+on+lp.toFixed(2))}
    if(ty==='map'){const ol=d.querySelector('.ol'), olg=d.querySelector('.olg'), fi=d.querySelector('.fill'); const pd=E((t-(ev.drawAt||ev.t0))/1.1); drawP(ol,pd); olg.style.opacity=0.7*pd;
      const pf=cl((t-(ev.fillAt||ev.t0+1.0))/0.4); fi.style.opacity=pf; const rts=d.querySelectorAll('.rt'), pns=d.querySelectorAll('.pn'), pls=d.querySelectorAll('.pl');
      rts.forEach((x,i)=>{const at=(ev.pinAts||[])[i]||(ev.t0+1.3+0.25*i); const q=E((t-at)/0.4); drawP(x,q); pns[i].style.opacity=cl((t-at-0.2)/0.1); pns[i].setAttribute('r',(12*B((t-at-0.2)/0.3)).toFixed(1)); if(pls[i])pls[i].style.opacity=cl((t-at-0.3)/0.2); sig.push(q.toFixed(2))});
      const bk=d.querySelector('.bk'); bk.style.opacity=cl((t-(ev.fillAt||ev.t0+1.0))/0.2); d.style.transform+=' translateX('+((1-E(a/0.4))*60).toFixed(1)+'px)'; sig.push('m'+pd.toFixed(3)+pf.toFixed(2)+a.toFixed(2))}
    if(ty==='viz'){const p=E(a/0.35); d.style.transform+=' scale('+(0.85+0.15*B(cl(a/0.35))).toFixed(3)+')'; d.style.transformOrigin='50% 50%'; sig.push('v'+it.v.upd(a,t)+p.toFixed(3))}
    if(ty==='slate'){const sc=d.querySelector('.scan'); const y=((a*420)%2300)-200; sc.style.transform='translateY('+y.toFixed(0)+'px)'; sig.push('s'+Math.round(y))}
    if(ty==='lt'){const p=E(a/0.4), q=E((a-0.12)/0.4); d.querySelector('.n').style.transform='translateX('+((1-p)*-520).toFixed(1)+'px)'; d.querySelector('.p').style.transform='translateX('+((1-q)*-520).toFixed(1)+'px)'; sig.push('lt'+p.toFixed(3)+q.toFixed(3))}
    if(ty==='end'){const im=d.querySelectorAll('img'), st=[0.25,0.65]; im.forEach((m,i)=>{const p=cl((a-st[i])/0.45); m.style.opacity=cl(p*2); m.style.transform='scale('+(1.12-0.12*E(p)).toFixed(3)+')'; sig.push(p.toFixed(3))});
      const p=cl((a-0.45)/0.4); d.querySelector('.x').style.opacity=p; const m=d.querySelector('.m'); m.style.opacity=p; m.style.transform='translateY('+((1-E(p))*30).toFixed(1)+'px)'; sig.push(p.toFixed(3))}
  }
  return sig.join('|');
}
window.setT=setT;
</script></body></html>`;

(async () => {
  const br = await chromium.launch();
  const pg = await br.newPage({ viewport: { width: 1080, height: 1920 } });
  pg.on('pageerror', e => { console.error('PAGEERR', e.message); process.exit(2); });
  await pg.setContent(html, { waitUntil: 'networkidle' });
  await pg.evaluate(() => document.fonts.ready);
  if (process.env.STILLS) { // debug: render stills at given times
    for (const t of process.env.STILLS.split(',').map(Number)) { await pg.evaluate(t => window.setT(t), t); await pg.screenshot({ path: `${OUT}_${t}.png`, omitBackground: true }); }
    await br.close(); return;
  }
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'png', '-framerate', String(FPS), '-i', '-', '-c:v', 'qtrle', '-pix_fmt', 'argb', OUT], { stdio: ['pipe', 'inherit', 'inherit'] });
  let prev = null, buf = null, shots = 0;
  for (let f = 0; f < N; f++) {
    const sig = await pg.evaluate(t => window.setT(t), f / FPS);
    if (sig !== prev || !buf) { buf = await pg.screenshot({ omitBackground: true }); prev = sig; shots++; }
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 600 === 0) console.log('frame', f, '/', N, 'unique', shots);
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
  await br.close(); console.log('done', OUT, 'unique', shots);
})();
