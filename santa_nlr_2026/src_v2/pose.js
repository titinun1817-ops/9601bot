// NLR clip: what Santa does in each scene (poses for s3.js)
const CT=[0,6.65,11.2,16.7,20.95,28],NF=840,fn=t=>String(Math.min(NF-1,Math.round(t*30))).padStart(4,'0'),THR=[11.45,12.05,12.65,13.25];
const SP=[{w:440,h:300,ppu:250,ox:220,oy:514},{w:560,h:560,ppu:192,ox:280,oy:455},{w:620,h:660,ppu:200,ox:310,oy:545},{w:760,h:860,ppu:285,ox:380,oy:680},{w:640,h:560,ppu:220,ox:320,oy:530}];
const DS={w:400,h:300,ppu:225,ox:200,oy:488},AS={w:400,h:400,ppu:215,ox:330,oy:330};
const c01=x=>Math.max(0,Math.min(1,x)),ss=x=>{x=c01(x);return x*x*(3-2*x)},mx=(a,b,q)=>a.map((v,i)=>v+(b[i]-v)*q),bk=x=>x<=0?0:x>=1?1:1+2.7*Math.pow(x-1,3)+1.7*Math.pow(x-1,2);
const LA=t=>t<1.1||t>25.1;
function pose(t){let sc=CT.findIndex((c,i)=>t<CT[i+1]);if(sc<0)sc=4;const m=ENV[Math.min(NF-1,Math.round(t*30))]||0,S=Math.sin,L=LA(t);
const o={mouth:m,blink:(t%2.7)>2.58?1:0,happy:+L,pom:[.52,.36+S(t*6.3)*.05,.04+S(t*5)*.03],hr:S(t*3.1)*.06+(L?S(t*17)*.05:0),hy:S(t*2.1)*.12,hp:m*-.06};const jig=L?Math.abs(S(t*17))*.05:S(t*12)*.008;
if(sc==0){const st=S(t*3.4)*(t<5.6?.22:.08);Object.assign(o,{legsOn:0,wheelOn:1,wst:st,shad:0,hip:[0,.42+jig,0],wheelP:[0,.7,.72],hL:[.36,.93+st*-.3,.66],bL:[1,-.7,0],hR:[-.5,.3,.3],cam:[.05,0,0],happy:+(L||t>5.7)});}
if(sc==1){const g=ss((t-9.7)/.25)*(1-ss((t-10.95)/.2)),w=S(t*9)*.12,k=S(t*(g>.5?12:6))*.1;
Object.assign(o,{cam:[.12,0,0],hip:[0,.36+Math.abs(S(t*10))*.02+jig,0],troll:S(t*4)*.05,shad:.6,happy:+(t>9.7||t<7.1),hy:S(t*2)*.16,
hR:mx([-.62,1.05+w,.25],[-.58,1.24+w,.25],g),hL:mx([.36,.4,.4],[.58,1.24-w,.25],g),bR:[-1,-.3,.1],bL:[1,-.3,.1],fR:[-.26,-.06+k,.55],fL:[.26,-.06-k,.55],tR:[-.2,.1+k*2,1],tL:[.2,.1-k*2,1]});}
if(sc==2){const inn=ss((t-14.12)/.2),j=t>13.95&&t<14.4?S(c01((t-13.95)/.45)*3.14):0;let th=0;for(const q of THR){const d=t-q;if(d>-.2&&d<.35)th=Math.max(th,S(c01((d+.2)/.5)*3.14))}
const wv=S(t*13)*.12,up=Math.max(inn,j),b=Math.abs(S(t*9))*.05*inn;
Object.assign(o,{cam:[.08,0,0],hip:[0,.5+b,0],shad:.8*(1-j),hy:mx([.5],[S(t*2.4)*.2],inn)[0],troll:S(t*4.5)*.06*inn,happy:+(t>14.2||th>.5),
hR:mx(mx([-.5,.75,.4],[-.3,1.35,.3],th),[-.68,1.3+wv,.25],up),hL:mx(mx([.5,.75,.4],[.62,1.45,.3],th),[.68,1.3-wv,.25],up),bR:[-1,-.4,.1],bL:[1,-.4,.1]});}
if(sc==3){const op=ss((t-19.25)/.3),U=q=>ss((t-q)/.18)*(1-ss((t-q-1.0)/.3)),up=Math.max(U(17.95)*.9,U(19.75)),wv=S(t*16)*.1*up;Object.assign(o,{cam:[.2,0,0],hip:[0,.36+jig+Math.abs(S(t*13))*.05*up,0],giftOn:1,shad:.8,giftP:[0,.32,.72],lid:t>19.95?30:op*1.75,hp:.12-.22*up-m*.05,happy:+(up>.2),
hR:mx([-.34,.5,.62],[-.55,1.2+wv,.25],up),hL:mx([.34,.5,.62],[.55,1.2-wv,.25],up),bR:mx([-1,-.5,0],[-1,-.2,0],up),bL:mx([1,-.5,0],[1,-.2,0],up),fR:[-.33,.1,.5],fL:[.33,.1,.5],tR:[-.45,.1,1],tL:[.45,.1,1]});}
if(sc==4){const w=S(t*(L?13:9))*.16;Object.assign(o,{legsOn:0,shad:0,cam:[-.05,0,0],hip:[0,.36+jig,0],hy:.1+S(t*1.7)*.14,troll:S(t*2.2)*.04,hR:[-.6-w*.7,1.18,.3],bR:[-1,-.6,0],hL:[.6+w*.7*(L?1:.2),(L?1.18:.62),.32],bL:[1,-.5,0],happy:+(L||t<21.6)});}
return[sc,o]}
const deerPose=t=>({who:'deer',shad:0,cam:[.03,0,0],head:[0,1.2+Math.sin(t*12+1)*.012,0],hr:Math.sin(t*4)*.09,hy:-.12+Math.sin(t*2)*.12});
const armPose=t=>{const a=.5+Math.sin(t*(t<1.1?15:9))*.27;return{body:2,shad:0,cam:[0,0,0],hip:[.27,-.36,0],hR:[-Math.sin(a+.2)*.52,Math.cos(a+.2)*.5,.12],bR:[-1,-.8,0]}};
function sprite(kind,t){const d=kind=='d'?DS:kind=='a'?AS:SP[pose(t)[0]],o=kind=='d'?deerPose(t):kind=='a'?armPose(t):pose(t)[1];return Object.assign(o,{ss:2,fov:d.h/d.ppu,off:[(d.w/2-d.ox)/d.ppu,(d.oy-d.h/2)/d.ppu],W:d.w,H:d.h})}
