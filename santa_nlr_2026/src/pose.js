// NLR clip: what Santa does in each scene (poses for s3.js)
const CT=[0,5.6,9.4,14.35,18.4,23.8,29.5],NF=885,fn=t=>String(Math.min(NF-1,Math.round(t*30))).padStart(4,'0'),THR=[18.55,21.35,22.5];
const SP=[{w:440,h:300,ppu:250,ox:220,oy:514},{w:500,h:560,ppu:178,ox:250,oy:425},{w:560,h:560,ppu:192,ox:280,oy:455},{w:760,h:860,ppu:285,ox:380,oy:680},{w:580,h:530,ppu:192,ox:250,oy:470},{w:640,h:560,ppu:220,ox:320,oy:530}];
const DS={w:400,h:300,ppu:225,ox:200,oy:488},AS={w:400,h:400,ppu:215,ox:330,oy:330};
const c01=x=>Math.max(0,Math.min(1,x)),ss=x=>{x=c01(x);return x*x*(3-2*x)},mx=(a,b,q)=>a.map((v,i)=>v+(b[i]-v)*q),bk=x=>x<=0?0:x>=1?1:1+2.7*Math.pow(x-1,3)+1.7*Math.pow(x-1,2);
const LA=t=>t<1.15||t>26.9;
function pose(t){let sc=CT.findIndex((c,i)=>t<CT[i+1]);if(sc<0)sc=5;const m=ENV[Math.min(NF-1,Math.round(t*30))]||0,S=Math.sin,L=LA(t);
const o={mouth:m,blink:(t%2.7)>2.58?1:0,happy:+L,pom:[.52,.36+S(t*6.3)*.05,.04+S(t*5)*.03],hr:S(t*3.1)*.06+(L?S(t*17)*.05:0),hy:S(t*2.1)*.12,hp:m*-.06};const jig=L?Math.abs(S(t*17))*.05:S(t*12)*.008;
if(sc==0){const st=S(t*3.4)*(t<4.4?.22:.08);Object.assign(o,{legsOn:0,wheelOn:1,wst:st,shad:0,hip:[0,.42+jig,0],wheelP:[0,.7,.72],hL:[.36,.93+st*-.3,.66],bL:[1,-.7,0],hR:[-.5,.3,.3],cam:[.05,0,0],happy:+(L||t>4.8)});}
if(sc==1){const u=t-5.6,no=t>6.6&&t<7.6?1:0,fr=ss((t-8.1)/.25),k=S(t*(fr?13:7))*(.13+.12*fr);// legs swing free: no clutch
Object.assign(o,{cam:[.1,0,0],hip:[0,.36+jig,0],shad:.6*ss((u-.35)/.1),hy:no?S((t-6.6)*15)*.34:S(t*2)*.14,hp:.08*(1-fr)-m*.06,happy:+(fr>0||u<.5),
hR:mx([-.3,.34,.4],[-.6,1.22+S(t*13)*.07,.25],fr),hL:mx([.3,.34,.4],[.6,1.22-S(t*13)*.07,.25],fr),bR:mx([-1,-.3,0],[-1,-.2,0],fr),bL:mx([1,-.3,0],[1,-.2,0],fr),
fR:[-.24-.06*fr,-.06+k,.55+Math.abs(k)*.4],fL:[.24+.06*fr,-.06-k,.55+Math.abs(k)*.4],tR:[-.2,.1+k*2,1],tL:[.2,.1-k*2,1]});}
if(sc==2){const cold=ss((t-12.85)/.25),g=[11.15,12.0].reduce((a,q)=>{const d=t-q;return a+(d>-.15&&d<.55?S(c01((d+.15)/.7)*3.14):0)},0),w=S(t*9)*.12;const sh=cold*S(t*55)*.022;
Object.assign(o,{cam:[.12,0,0],hip:[sh,.36+Math.abs(S(t*10))*.02,0],troll:S(t*4)*.04,shad:.6,hy:-.18*(1-cold)+S(t*2)*.12,happy:+(t<10.2||t>13.4),hr:S(t*3)*.07+sh*2,
hR:mx(mx([-.62,1.05+w,.25],[-.45,1.3,.3],c01(g)),[.2,.66,.46],cold),hL:mx(mx([.4,.3,.35],[.5,1.25,.3],c01(g)),[-.2,.6,.5],cold),bR:[-1,-.4,.1],bL:[1,-.4,.1],
fR:[-.24,-.06+S(t*6)*.08,.55],fL:[.24,-.06-S(t*6)*.08,.55],tR:[-.2,.1,1],tL:[.2,.1,1]});}
if(sc==3){const op=ss((t-14.75)/.4),U=q=>ss((t-q)/.18)*(1-ss((t-q-.75)/.3)),up=Math.max(U(15.15),U(17.0)),wv=S(t*16)*.1*up;Object.assign(o,{cam:[.2,0,0],hip:[0,.36+jig+Math.abs(S(t*13))*.05*up,0],giftOn:1,shad:.8,giftP:[0,.32,.72],lid:t>15.5?30:op*1.75,hp:.12-.22*up-m*.05,happy:+(up>.2),
hR:mx([-.34,.5,.62],[-.55,1.2+wv,.25],up),hL:mx([.34,.5,.62],[.55,1.2-wv,.25],up),bR:mx([-1,-.5,0],[-1,-.2,0],up),bL:mx([1,-.5,0],[1,-.2,0],up),fR:[-.33,.1,.5],fL:[.33,.1,.5],tR:[-.45,.1,1],tL:[.45,.1,1]});}
if(sc==4){let th=0;for(const q of THR){const d=t-q;if(d>-.2&&d<.4)th=S(c01((d+.12)/.5)*3.14)}th=Math.max(0,th);const hy=ss((t-22.9)/.2),k=S(t*5)*.09;
Object.assign(o,{cam:[-.05,0,0],hip:[-.42,.42+jig+Math.abs(S(t*13))*.05*hy,0],bagOn:1,shad:0,bagP:[.55,.05,-.12],hy:.3*(1-hy)+S(t*2)*.1,happy:+(hy>0||th>.4),
hL:mx(mx([.2,.95,.22],[.12,1.3,.25],th),[.16,1.26+S(t*16)*.08,.2],hy),bL:[1,-.4,.2],hR:mx([-.92,.7,.35],[-.98,1.25-S(t*16)*.08,.2],hy),bR:[-1,-.3,0],fR:[-.62,.02+k,.5],fL:[-.26,.02-k,.5]});}
if(sc==5){const w=S(t*(L?13:9))*.16;Object.assign(o,{legsOn:0,shad:0,cam:[-.05,0,0],hip:[0,.36+jig,0],hy:.1+S(t*1.7)*.14,troll:S(t*2.2)*.04,hR:[-.6-w*.7,1.18,.3],bR:[-1,-.6,0],hL:[.6+w*.7*(L?1:.2),(L?1.18:.62),.32],bL:[1,-.5,0],happy:+(L||t<24.4)});}
return[sc,o]}
const deerPose=t=>({who:'deer',shad:0,cam:[.03,0,0],head:[0,1.2+Math.sin(t*12+1)*.012,0],hr:Math.sin(t*4)*.09,hy:-.12+Math.sin(t*2)*.12});
const armPose=t=>{const a=.5+Math.sin(t*(t<1.15?15:9))*.27;return{body:2,shad:0,cam:[0,0,0],hip:[.27,-.36,0],hR:[-Math.sin(a+.2)*.52,Math.cos(a+.2)*.5,.12],bR:[-1,-.8,0]}};
function sprite(kind,t){const d=kind=='d'?DS:kind=='a'?AS:SP[pose(t)[0]],o=kind=='d'?deerPose(t):kind=='a'?armPose(t):pose(t)[1];return Object.assign(o,{ss:2,fov:d.h/d.ppu,off:[(d.w/2-d.ox)/d.ppu,(d.oy-d.h/2)/d.ppu],W:d.w,H:d.h})}
