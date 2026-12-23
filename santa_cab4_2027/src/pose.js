// what Santa does in each scene (poses for s3.js) and where the rendered sprite sits on the car
const fn=t=>String(Math.min(NF-1,Math.round(t*30))).padStart(4,'0');
const SP=[{w:440,h:300,ppu:250,ox:220,oy:514},{w:760,h:500,ppu:202,ox:310,oy:415},{w:700,h:860,ppu:186,ox:350,oy:740},{w:740,h:680,ppu:218,ox:390,oy:540},{w:720,h:600,ppu:245,ox:360,oy:440}];
const DS={w:400,h:300,ppu:225,ox:200,oy:488},AS={w:400,h:400,ppu:215,ox:330,oy:330};
// timeline: cut starts are whole frames 149/302/422/600, the slide lasts 4 frames
const NF=765,SL=[149,302,422,600].map(f=>f/30),SD=4/30,CT=[0,...SL.map(s=>s+SD/2),25.5],THR=[16.18,16.71,17.27,18.37];
const c01=x=>Math.max(0,Math.min(1,x)),ss=x=>{x=c01(x);return x*x*(3-2*x)},mx=(a,b,q)=>a.map((v,i)=>v+(b[i]-v)*q),bk=x=>x<=0?0:x>=1?1:1+2.7*Math.pow(x-1,3)+1.7*Math.pow(x-1,2);
function pose(t){const sc=CT.findIndex((c,i)=>t<CT[i+1]),m=ENV[Math.min(NF-1,Math.round(t*30))]||0,S=Math.sin,bl=(t%2.7)>2.58?1:0,L=t<1.2,J=t>23.9;
const o={mouth:m,blink:bl,happy:+(L||J),pom:[.52,.36+S(t*6.3)*.05,.04+S(t*5)*.03],hr:S(t*3.1)*.06+(L?S(t*17)*.05:0),hy:S(t*2.1)*.12,hp:m*-.06};const jig=L?Math.abs(S(t*17))*.05:S(t*12)*.008;
if(sc==0){const st=S(t*3.4)*(t<3.6?.22:.08);Object.assign(o,{legsOn:0,wheelOn:1,wst:st,shad:0,hip:[0,.42+jig,0],wheelP:[0,.7,.72],hL:[.36,.93+st*-.3,.66],bL:[1,-.7,0],hR:[-.5,.3,.3],cam:[.05,0,0],happy:+(L||t>3.7)});}
if(sc==1){const k=S(t*9)*.16,u=t-CT[1],pt=u>1.6&&u<2.7?Math.abs(S(t*11)):0;Object.assign(o,{cam:[.12,.55,0],hip:[0,.33,-.75],tpitch:1.25,head:[0,.73+jig,.02],hy:.42+S(t*2)*.16,hp:.05-m*.08,hR:mx([-.2,.2,.3],[-.62,.12+pt*.3,.42],pt>0||u>1.6&&u<2.7?1:0),bR:[-1,-.4,0],hL:[.27,.2,.3],bL:[1,-.4,0],
fR:[-.2,.85+k,-1.15],fL:[.2,.85-k,-1.15],kbR:[0,-1,-.6],kbL:[0,-1,-.6],tR:[-.1,1,.1],tL:[.1,1,.1],happy:+(u<.6||u>2.6)});}
if(sc==2){const op=ss((t-10.95)/.45),up=ss((t-11.68)/.18)*(1-ss((t-12.6)/.35)),wv=S(t*16)*.1*up,g=ss((t-12.75)/.3);Object.assign(o,{cam:[.2,0,0],hip:[0,.36+jig+Math.abs(S(t*13))*.05*up,0],giftOn:1,shad:.7*ss((t-10.5)/.12),giftP:[0,.32,.72],lid:t>11.6?30:op*1.75,hp:.12-.22*up-m*.05,happy:+(t>11.66&&t<12.7),
hR:mx([-.34,.5,.62],[-.55,1.2+wv,.25],up),hL:mx([.34,.5,.62],[.55,1.2-wv,.25],up),bR:mx([-1,-.5,0],[-1,-.2,0],up),bL:mx([1,-.5,0],[1,-.2,0],up),fR:[-.33,.1,.5],fL:[.33,.1,.5],tR:[-.45,.1,1],tL:[.45,.1,1]});if(g>0)o.hL=mx(o.hL,[.62,.98+S(t*13)*.05,.35],g*(1-ss((t-13.75)/.3)));}
if(sc==3){let th=0,near=0;for(const q of THR){const d=t-q;if(d>-.3&&d<.32){th=d<-.1?0:Math.sin(c01((d+.1)/.42)*3.14);near=1}}const hy=t>19.18?ss((t-19.18)/.2):0,k=S(t*5)*.09;
Object.assign(o,{cam:[.12,0,0],hip:[-.45,.36+jig+Math.abs(S(t*13))*.05*hy,0],bagOn:1,shad:0,bagP:[.52,0,-.12],hy:.3*(1-hy)+S(t*2)*.1,happy:+(hy>0||t<14.8),
hL:hy?mx([.2,.95,.22],[.12,1.22+S(t*16)*.08,.2],hy):mx([.22,.92,.2],[.12,1.25,.25],th),bL:[1,-.4,.2],hR:mx([-1.0,.55,.35],[-1.0,1.2-S(t*16)*.08,.2],hy),bR:[-1,-.3,0],fR:[-.62,.02+k,.5],fL:[-.26,.02-k,.5],tR:[-.2,-.2+k,1],tL:[.2,-.2-k,1]});}
if(sc==4){const e=bk((t-20.2)/.4),w=S(t*(J?11:9))*.16;Object.assign(o,{legsOn:0,shad:0,cam:[.06,-.1,0],hip:[0,-.34-(1-e)*1.7+jig,-.1],tpitch:.2,troll:.08+S(t*2)*.03,head:[-.05,.62-(1-e)*1.7+jig,.18],hy:.1+S(t*1.7)*.12,hR:[-.62-w*.8,.46-(1-e)*1.7,.3],bR:[-1,-.6,0],hL:[.5,.12-(1-e)*1.7,.36],bL:[1,-.2,-.3],hr:.1+S(t*3.1)*.06});}
return[sc,o]}
const deerPose=t=>({who:'deer',shad:0,cam:[.03,0,0],head:[0,1.2-(1-bk((t-1.45)/.45))*1.9+Math.sin(t*12+1)*.01,0],hr:Math.sin(t*4)*.09,hy:-.12+Math.sin(t*2)*.12});
const armPose=t=>{const a=.5+Math.sin(t*(t<1.2?15:9))*.27;return{body:2,shad:0,cam:[0,0,0],hip:[.27,-.36,0],hR:[-Math.sin(a+.2)*.52,Math.cos(a+.2)*.5,.12],bR:[-1,-.8,0]}};
function sprite(kind,t){const d=kind=='d'?DS:kind=='a'?AS:SP[pose(t)[0]],o=kind=='d'?deerPose(t):kind=='a'?armPose(t):pose(t)[1];return Object.assign(o,{ss:2,fov:d.h/d.ppu,off:[(d.w/2-d.ox)/d.ppu,(d.oy-d.h/2)/d.ppu],W:d.w,H:d.h})}
function anc(t,sc){const s0=[0,...SL][sc],A=AN[sc];return A[Math.max(0,Math.min(A.length-1,Math.round((t-s0)*30)))]}
function slide(t){let x=0;SL.forEach((s,i)=>{const q=(t-s+1e-6)/SD;if(i&&q>=0&&q<.5)x=(i%2?1:-1)*1080*q;if(q>=.5&&q<1)x=(i%2?-1:1)*1080*(1-q)});return x}
const BED=78; // pickup: Santa sits down inside the bed, cut off by the tailgate edge
function actor(t,sc){const d=SP[sc],a=anc(t,sc),k=a[2],u=t-CT[sc];let dx=0,dy=0,r=0;
if(sc==1){const q=1-bk(u/.5);dx=q*620;dy=14}if(sc==2){const q=c01(u/.42);dy=-520*(1-q)*(1-q)+(q>=1?Math.exp(-(u-.42)*9)*Math.sin((u-.42)*30)*10:0)}if(sc==3){const q=c01(u/.45);dy=-600*(1-q)*(1-q)+(q>=1?Math.exp(-(u-.45)*9)*Math.sin((u-.45)*30)*10:0)+BED*k;dx=-20*k}
const x=a[0]+dx-d.ox*k+slide(t),y=a[1]+dy-d.oy*k;let cl='';if(sc==3)cl=`clip-path:polygon(0 -900px,${d.w*k}px -900px,${d.w*k}px ${a[1]-y}px,0 ${a[1]-y}px);`;if(sc==4){const s=d.oy*k-2,sl=.1+.025*c01(u/5.4);cl=`clip-path:polygon(0 0,${d.w*k}px 0,${d.w*k}px ${s+sl*(d.w-d.ox)*k}px,0 ${s-sl*d.ox*k}px);`}
return `<img src="sp/${fn(t)}.png" style="position:absolute;left:${x}px;top:${y}px;width:${d.w*k}px;height:${d.h*k}px;${cl}">`}
function bagTop(t){const a=anc(t,3),k=a[2]*SP[3].ppu;return[a[0]+.4*k,a[1]+BED*a[2]-.9*k]}
