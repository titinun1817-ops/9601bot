// Santa driving + reindeer passenger, pinned to the tracked windscreen (GL = 4 corners per frame, box 1000x300)
function h3(q,w,h){const[[x0,y0],[x1,y1],[x2,y2],[x3,y3]]=q,sx=x0-x1+x2-x3,sy=y0-y1+y2-y3,a=x1-x2,b=x3-x2,c=y1-y2,d=y3-y2,D=a*d-b*c,g=(sx*d-b*sy)/D,k=(a*sy-sx*c)/D;
return `matrix3d(${[(x1-x0+g*x1)/w,(y1-y0+g*y1)/w,0,g/w,(x3-x0+k*x3)/h,(y3-y0+k*y3)/h,0,k/h,0,0,1,0,x0,y0,0,1].join()})`}
const MIT=`stroke="#3b1518" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"`;
function santaHead(P){const s=santa(P),a=s.indexOf('<g transform="rotate('+(P.head||0)+' 320 400)">'),b=s.lastIndexOf('<g transform="rotate('+(P.armR||0)+' 196 450)">');return s.slice(a,b)}
function cab(t,m,laugh,bl){const q=GL[Math.min(GL.length-1,Math.round(t*30))],sl=t>4.63?-1080*Math.min(1,(t-4.63)/.14):0;
const j=laugh?Math.abs(Math.sin(t*17))*-12:Math.sin(t*12)*-3,st=Math.sin(t*3.4)*(t<3.6?14:5),dq=back(p(t,2.0,.45));
const head={mouth:m,blink:bl,happy:laugh||t>3.3,head:Math.sin(t*3.1)*4+(laugh?Math.sin(t*17)*3:0)+1e-4,armR:0,brow:m,pom:Math.sin(t*6.3)*8};
const glass=`<div style="position:absolute;left:0;top:0;width:1000px;height:300px;transform-origin:0 0;transform:${h3(q,1000,300)}"><svg width=1000 height=300 viewBox="0 0 1000 300" style="overflow:hidden">
<defs><clipPath id=gc><path d="M34 9H966Q986 9 988 32L991 262Q990 283 968 283H30Q9 283 9 262L12 32Q14 9 34 9Z"/></clipPath><radialGradient id=gw><stop offset=0 stop-color=#ffb45a stop-opacity=.6 /><stop offset=1 stop-color=#ffb45a stop-opacity=0 /></radialGradient><linearGradient id=gt x1=0 y1=0 x2=0 y2=1><stop offset=0 stop-color=#0d1a2e stop-opacity=.55 /><stop offset=.35 stop-color=#0d1a2e stop-opacity=0 /><stop offset=.8 stop-color=#0d1a2e stop-opacity=0 /><stop offset=1 stop-color=#0d1a2e stop-opacity=.5 /></linearGradient></defs>
<g clip-path="url(#gc)"><ellipse cx=275 cy=170 rx=300 ry=210 fill="url(#gw)"/><ellipse cx=745 cy=180 rx=260 ry=200 fill="url(#gw)" opacity=${cl(dq)} />
<path d="M95 330Q100 215 200 205H350Q450 215 455 330Z" fill=#e3202a ${MIT}/>
<g transform="translate(${275-320*.75} ${-34+j}) scale(.75 .66)">${santaHead(head)}</g>
<g transform="translate(275 338) rotate(${st})"><ellipse rx=150 ry=92 fill=none stroke=#101116 stroke-width=30 /><ellipse rx=150 ry=92 fill=none stroke=#4a4d57 stroke-width=8 />
<path d="M-146 -78q24 -34 58 -14q18 26 -4 50q-34 22 -56 -2z" fill=#1f7a3d ${MIT}/><path d="M146 -78q-24 -34 -58 -14q-18 26 4 50q34 22 56 -2z" fill=#1f7a3d ${MIT}/></g>
<g transform="translate(${745-200*.8} ${8+(1-dq)*330+Math.sin(t*12+1)*3}) rotate(${Math.sin(t*4)*4} 144 200) scale(.8 .7)">${deer()}</g>
<rect width=1000 height=300 fill="url(#gt)"/><path d="M430 0H560L430 300H300ZM590 0H622L492 300H460Z" fill=#dff0ff opacity=.13 /></g></svg></div>`;
// waving arm out of the driver's window, hidden behind the A-pillar line
const[TL,,BR,BL]=q,w=BR[0]-BL[0],lean=(TL[0]-BL[0])/w,off=w*(.035+.11*cl(1-(lean+.05)/.17)),A=[TL[0]-off,TL[1]],B=[BL[0]-off,BL[1]],px=A[0]*.45+B[0]*.55,py=A[1]*.45+B[1]*.55,k=w/820*.62,ap=1;
const arm=`<svg width=1080 height=1920><defs><clipPath id=pc><path d="M-400 0H${A[0]+(A[0]-B[0])*3}L${A[0]} ${A[1]}L${B[0]} ${B[1]}V1920H-400Z"/></clipPath></defs><g clip-path="url(#pc)"><g transform="translate(${px+20} ${py}) scale(${k}) translate(${(1-ap)*260} 0) rotate(${34+Math.sin(t*(laugh?15:9))*15})"><path d="M60 -46L-96 -96L-128 -14L50 62Z" fill=#e3202a stroke=#3b1518 stroke-width=11 stroke-linejoin=round /><rect x=-150 y=-112 width=48 height=116 rx=22 transform="rotate(20 -126 -54)" fill=#fff stroke=#3b1518 stroke-width=11 />
<g transform="translate(-150 -72) rotate(-22)"><path d="M10 44C-50 62 -78 20 -74 -40C-72 -118 -24 -136 14 -122C56 -108 62 -60 52 -24C64 -46 94 -50 98 -26C100 6 62 36 10 44Z" fill=#1f7a3d stroke=#3b1518 stroke-width=11 stroke-linejoin=round /></g></g></g></svg>`;
const tq=back(p(t,2.25,.4))*(1-p(t,4.4,.2)),C=q[1];
const tag=tq>0?`<div style="position:absolute;left:${Math.min(700,C[0]-190)}px;top:${C[1]-112}px;transform-origin:30% 120%;transform:scale(${tq}) rotate(${4+Math.sin(t*7)*2}deg)"><span class="i box" style="font-size:50px;line-height:1.45;padding:0 24px;background:#1f7a3d">ลาพักร้อน~</span><svg width=40 height=34 style="left:60px;top:78px"><path d="M4 0L10 32L38 0Z" fill=#fff /></svg></div>`:'';
return `<div style="position:absolute;inset:0;transform:translateX(${sl}px)">${arm}${glass}${tag}</div>`}
