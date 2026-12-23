// 3D Santa + reindeer, raymarched signed-distance models. render(pose) -> transparent canvas
const COMMON=`#version 300 es
precision highp float;out vec4 O;uniform vec2 R;uniform vec3 cam;uniform vec2 off;uniform float fov,ss;uniform vec3 V[20];uniform mat3 HR,TR;uniform float mouth,blink,happy,seat,shad,bagOn,giftOn,lid,wheelOn,legsOn,body,wst;uniform vec3 bagP,giftP,pom,wheelP;
float smin(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
float smax(float a,float b,float k){return -smin(-a,-b,k);}
float el(vec3 p,vec3 r){float a=length(p/r),b=length(p/(r*r));return a<1e-4?-min(r.x,min(r.y,r.z)):a*(a-1.)/b;}
float cap(vec3 p,vec3 a,vec3 b,float r1,float r2){vec3 q=p-a,d=b-a;float h=clamp(dot(q,d)/dot(d,d),0.,1.);return length(q-d*h)-mix(r1,r2,h);}
float bx(vec3 p,vec3 b,float r){vec3 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r;}
float tor(vec3 p,float a,float b){return length(vec2(length(p.xz)-a,p.y))-b;}
float hsh(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float ns(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(hsh(i),hsh(i+vec3(1,0,0)),f.x),mix(hsh(i+vec3(0,1,0)),hsh(i+vec3(1,1,0)),f.x),f.y),mix(mix(hsh(i+vec3(0,0,1)),hsh(i+vec3(1,0,1)),f.x),mix(hsh(i+vec3(0,1,1)),hsh(i+vec3(1,1,1)),f.x),f.y),f.z);}
vec2 U(vec2 a,vec2 b){return a.x<b.x?a:b;}
`;
// mats 1 red 2 fur 3 skin 4 nose 5 black gloss(eyes) 6 beard 7 mouth 8 leather 9 gold 10 mitten 11 boot 12 sack 13 rope 14 gift 15 ribbon 16 wheel 17 brown 18 cream 19 antler 20 glasses 21 scarf 22 rednose
const SANTA=`
vec2 head(vec3 p){vec3 h=(p-V[2])*HR;float b=length(h-vec3(.08,.12,0))-1.05;if(b>.25)return vec2(b,0);vec2 r=vec2(1e3,0);
vec3 s=vec3(abs(h.x),h.yz);float sx=sign(h.x);
float sk=el(h,vec3(.45,.43,.42));sk=smin(sk,length(s-vec3(.27,-.09,.29))-.13,.12);sk=smin(sk,el(s-vec3(.455,-.02,-.02),vec3(.07,.1,.06)),.04);r=vec2(sk,3);
r=U(r,vec2(el(h-vec3(0,-.045,.485),vec3(.105,.092,.09)),4));
vec3 e=s-vec3(.165,.07,.398);
if(happy>.5){float a=length(vec2(e.x,max(e.y,-.02)))-.0;vec2 q=vec2(length(e.xy+vec2(0,.028))-.062,e.z+.004);float d=length(q)-.0165;d=max(d,-(e.y+.012));r=U(r,vec2(d,5));}
else r=U(r,vec2(el(e,vec3(.054,max(.009,.074*(1.-blink)),.035)),5));
float br=cap(s,vec3(.095,.225,.41),vec3(.17,.245,.39),.03,.036);br=smin(br,cap(s,vec3(.17,.245,.39),vec3(.262,.185,.35),.034,.02),.03);
float fz=(ns(h*vec3(16.,9.,16.))-.5);
r=U(r,vec2(br+fz*.012,6));
float bd=el(h-vec3(0,-.33,.13),vec3(.435,.33,.33));bd=smin(bd,el(s-vec3(.405,-.1,.06),vec3(.095,.27,.17)),.09);
bd=smin(bd,length(h-vec3(0,-.62,.24))-.13,.2);bd=smin(bd,length(s-vec3(.17,-.55,.24))-.13,.1);bd=smin(bd,length(s-vec3(.33,-.4,.2))-.12,.1);
bd+=sin(h.x*17.+sin(h.y*7.)*1.4)*.009*smoothstep(-.1,-.35,h.y)+fz*.014;
float mo=el(h-vec3(0,-.255-.045*mouth,.47),vec3(.085+.035*mouth,.022+.085*mouth,.12));
if(-mo>bd-.0){bd=smax(bd,-mo,.02);r=U(r,vec2(bd,7));}else r=U(r,vec2(smax(bd,-mo,.02),6));
float ms=cap(s,vec3(.055,-.135,.475),vec3(.2,-.185,.45),.078,.07);ms=smin(ms,cap(s,vec3(.2,-.185,.45),vec3(.37,-.1,.34),.066,.018),.05);ms=smin(ms,1e2,.01);
ms+=sin(s.y*46.-s.x*22.)*.005+fz*.008;r=U(r,vec2(ms,6));
vec3 k=h;k.y-=.1;k.yz=mat2(.98,.2,-.2,.98)*k.yz;
float ht=cap(k,vec3(0,.3,-.02),vec3(.03,.52,-.05),.37,.25);ht=smin(ht,cap(k,vec3(.03,.52,-.05),vec3(.25,.68,-.05),.25,.14),.14);ht=smin(ht,cap(k,vec3(.25,.68,-.05),pom+vec3(0,.1,0),.14,.06),.1);ht=max(ht,.2-k.y);
ht+=sin(k.y*26.+k.x*14.)*.006*smoothstep(.45,.7,k.y);r=U(r,vec2(ht,1));
float bm=length(vec2(length(k.xz*vec2(1.,1.02))-.375,(k.y-.265)*.86))-.085;r=U(r,vec2(bm+(ns(h*13.)-.5)*.03,2));
r=U(r,vec2(length(k-pom)-.125+(ns(h*13.)-.5)*.03,2));return r;}
float limb(vec3 p,vec3 a,vec3 b,vec3 c,float r1,float r2,float r3){return smin(cap(p,a,b,r1,r2),cap(p,b,c,r2,r3),.05);}
vec2 hand(vec3 p,vec3 e,vec3 w,float sx){vec3 d=normalize(w-e);float c=cap(p,w-d*.05,w+d*.015,.142,.142)+(ns(p*13.)-.5)*.022;vec2 r=vec2(c,2);
vec3 m=w+d*.17;float g=smin(length(p-m)-.125,length(p-m-d*.11)-.115,.1);vec3 th=normalize(cross(d,vec3(0,0,1))+1e-3)*sx;g=smin(g,cap(p,m-d*.02+th*.07,m+d*.07+th*.17,.055,.052),.05);return U(r,vec2(g,10));}
vec2 foot(vec3 p,vec3 k,vec3 a,vec3 f){float s=smin(cap(p,mix(k,a,.45),a,.142,.142),cap(p,a,a+f*.2,.15,.145),.08);vec2 r=vec2(s,11);vec3 d=normalize(a-k);r=U(r,vec2(cap(p,mix(k,a,.42)-d*.01,mix(k,a,.42)+d*.02,.158,.158)+(ns(p*13.)-.5)*.022,2));return r;}
vec2 map(vec3 p){if(body>1.5)return U(vec2(limb(p,V[3],V[4],V[5],.17,.15,.12),1),hand(p,V[4],V[5],-1.));vec2 r=head(p);
if(body>.5){vec3 q=(p-V[0])*TR;float L=length(V[1]-V[0]);
float t=cap(q,vec3(0,0,0),vec3(0,L,0),.41,.29);t=smin(t,el(q-vec3(0,.05,.08),vec3(.41,.33,.42)),.12);
float tb=t;
float a=min(limb(p,V[3],V[4],V[5],.15,.14,.115),limb(p,V[6],V[7],V[8],.15,.14,.115));
float red=smin(t,a,.09);
if(legsOn>.5){float l=min(limb(p,V[9],V[10],V[11],.19,.165,.13),limb(p,V[12],V[13],V[14],.19,.165,.13));red=smin(red,l,.06);
r=U(r,foot(p,V[10],V[11],V[15]));r=U(r,foot(p,V[13],V[14],V[16]));}
r=U(r,vec2(red,1));
r=U(r,vec2(smax(smax(tb-.03,abs(q.x)-.07,.03),-q.z,.03)+(ns(q*13.)-.5)*.018,2));
if(legsOn>.5)r=U(r,vec2(smax(tb-.055,abs(q.y+.2)-.065,.05)+(ns(q*13.)-.5)*.022,2));
r=U(r,vec2(smax(tb-.04,abs(q.y-.12)-.062,.02),8));
vec3 bk=q-vec3(0,.12,.525);float bo=bx(bk,vec3(.105,.09,.03),.02),bi=bx(bk,vec3(.055,.042,.08),.01);r=U(r,vec2(max(bo,-bi),9));
r=U(r,hand(p,V[4],V[5],-1.));r=U(r,hand(p,V[7],V[8],1.));}
if(wheelOn>.5){vec3 w=p-wheelP;w.yz=mat2(.42,-.907,.907,.42)*w.yz;w.xz=mat2(cos(wst),sin(wst),-sin(wst),cos(wst))*w.xz;float d=tor(w,.42,.045);d=min(d,cap(w,vec3(-.4,0,0),vec3(.4,0,0),.03,.03));d=min(d,el(w,vec3(.13,.05,.11)));r=U(r,vec2(d,16));}
if(bagOn>.5){vec3 b=p-bagP;float d=el(b-vec3(0,.3,0),vec3(.42,.36,.36));d=smin(d,el(b-vec3(.02,.1,0),vec3(.46,.2,.4)),.15);d=smin(d,cap(b,vec3(0,.5,0),vec3(.02,.72,0),.2,.09),.12);
float an=atan(b.z,b.x);d+=sin(an*9.)*.012*smoothstep(.3,.7,b.y)+(ns(b*7.)-.5)*.03;r=U(r,vec2(d,12));
vec3 c=b-vec3(.02,.86,0);float ruf=max(abs(length(c.xz)-.02-(.08+c.y*.75)-sin(an*8.)*.02)-.022,abs(c.y)-.1);r=U(r,vec2(ruf*.7,12));
r=U(r,vec2(tor(b-vec3(.02,.735,0),.105,.034),13));}
if(giftOn>.5){vec3 g=p-giftP;float d=bx(g,vec3(.27,.2,.22),.03);r=U(r,vec2(d,14));r=U(r,vec2(min(max(d-.012,abs(g.x)-.055),max(d-.012,abs(g.z)-.055)),15));
vec3 l=g-vec3(lid*.9,.24+lid*1.9,-lid*.3);float ca=cos(lid*3.),sa=sin(lid*3.);l.xy=mat2(ca,-sa,sa,ca)*l.xy;float D=bx(l,vec3(.3,.055,.25),.025);r=U(r,vec2(D,14));r=U(r,vec2(min(max(D-.012,abs(l.x)-.055),max(D-.012,abs(l.z)-.055)),15));
vec3 o=vec3(abs(l.x),l.yz)-vec3(.11,.13,0);o.xy=mat2(.85,.52,-.52,.85)*o.xy;float bw=length(vec2(length(o.xy*vec2(.75,1.25))-.075,max(abs(o.z)-.035,0.)))-.02;r=U(r,vec2(min(bw,length(l-vec3(0,.085,0))-.05),15));}
return r;}`;
const DEER=`
vec2 map(vec3 p){vec3 h=(p-V[2])*HR;vec3 s=vec3(abs(h.x),h.yz);vec2 r=vec2(1e3,0);
float d=el(h-vec3(0,.02,0),vec3(.36,.4,.36));d=smin(d,cap(p,V[2]+vec3(0,-.2,-.1),V[2]+vec3(0,-1.,-.2),.22,.3),.12);d=smin(d,el(h-vec3(0,-.2,.2),vec3(.27,.23,.27)),.1);
vec3 e=s-vec3(.47,.16,-.02);e.xy=mat2(.9,-.43,.43,.9)*e.xy;float ea=el(e,vec3(.2,.095,.06));d=smin(d,ea,.05);r=vec2(d,17);r=U(r,vec2(el(e-vec3(.01,-.005,.04),vec3(.14,.055,.035)),18));
r=U(r,vec2(el(h-vec3(0,-.23,.3),vec3(.24,.185,.22)),18));r=U(r,vec2(el(h-vec3(0,-.12,.5),vec3(.11,.095,.085)),22));
vec3 m=h-vec3(0,-.27,.5);float sm=length(vec2(length(m.xy)-.085,m.z+abs(m.x)*.5))-.013;r=U(r,vec2(max(sm,m.y+.035),5));
float a=cap(s,vec3(.13,.36,-.03),vec3(.24,.6,-.06),.042,.038);a=smin(a,cap(s,vec3(.24,.6,-.06),vec3(.2,.86,-.05),.038,.028),.04);a=smin(a,cap(s,vec3(.23,.58,-.06),vec3(.42,.74,-.02),.033,.028),.04);a=smin(a,cap(s,vec3(.18,.46,-.04),vec3(.33,.5,.02),.03,.026),.04);r=U(r,vec2(a,19));
vec3 g=s-vec3(.165,.1,.36-s.x*.12);float gl=bx(g,vec3(.135,.092,.03),.045);gl=min(gl,cap(h,vec3(-.1,.13,.37),vec3(.1,.13,.37),.02,.02));gl=min(gl,cap(s,vec3(.29,.13,.31),vec3(.37,.12,0.),.016,.016));r=U(r,vec2(gl,20));
vec3 k=p-V[2]-vec3(0,-.56,-.08);r=U(r,vec2(tor(k,.24,.105)+(ns(p*vec3(9,22,9))-.5)*.02,21));return r;}`;
const MAIN=`
vec3 nrm(vec3 p){vec2 e=vec2(.0016,-.0016);return normalize(e.xyy*map(p+e.xyy).x+e.yyx*map(p+e.yyx).x+e.yxy*map(p+e.yxy).x+e.xxx*map(p+e.xxx).x);}
float sh(vec3 o,vec3 d){float r=1.,t=.03;for(int i=0;i<22;i++){float h=map(o+d*t).x;r=min(r,9.*h/t);t+=clamp(h,.03,.2);if(r<.01||t>2.6)break;}r=clamp(r,0.,1.);return r*r*(3.-2.*r);}
float ao(vec3 p,vec3 n){float o=0.,s=1.;for(int i=1;i<5;i++){float h=.05*float(i);o+=(h-map(p+n*h).x)*s;s*=.72;}return clamp(1.-1.9*o,0.,1.);}
vec4 px(vec2 f){vec2 uv=(f-.5*R)/R.y*fov+off;float cp=cos(cam.x),sp=sin(cam.x),cy=cos(cam.y),sy=sin(cam.y);
vec3 fw=-vec3(sy*cp,sp,cy*cp),rt=vec3(cy,0,-sy),up=cross(rt,fw);float D=7.;vec3 ro=-fw*D+vec3(0,cam.z,0),rd=normalize(fw*D+(rt*uv.x+up*uv.y));
float t=4.6,m=0.;bool hit=false;for(int i=0;i<90;i++){vec2 h=map(ro+rd*t);if(h.x<.0016){hit=true;m=h.y;break;}t+=h.x*.86;if(t>9.6)break;}
vec3 S=normalize(vec3(-.5,.85,.62));
if(!hit){if(shad<.01||rd.y>-.001)return vec4(0);float tp=(seat-ro.y)/rd.y;vec3 p=ro+rd*tp;float d=map(p+vec3(0,.02,0)).x;if(d>1.)return vec4(0);float a=(1.-sh(p,normalize(S+vec3(0,.7,0))))*.45+.55*exp(-max(d,0.)*9.);return vec4(0,0,0,clamp(a*shad*smoothstep(1.,.2,d),0.,.75));}
vec3 p=ro+rd*t,n=nrm(p);vec3 h=(p-V[2])*HR;vec3 c=vec3(.8);float sp0=.15,gl=20.,wrap=.15,rim=.25;vec3 sss=vec3(0);
if(m==1.||m==0.){c=vec3(.78,.025,.03);sp0=.10;gl=14.;rim=.35;n=normalize(n+(vec3(ns(p*60.),ns(p*60.+9.),ns(p*60.+23.))-.5)*.10);}
if(m==2.){c=vec3(.88,.88,.9);n=normalize(n+(vec3(ns(p*42.),ns(p*42.+9.),ns(p*42.+23.))-.5)*.55);wrap=.45;sp0=.02;}
if(m==3.){c=vec3(.96,.62,.44);vec3 s=vec3(abs(h.x),h.yz);c=mix(c,vec3(.95,.28,.22),.6*exp(-dot(s-vec3(.29,-.06,.36),s-vec3(.29,-.06,.36))*55.));wrap=.35;sss=vec3(.25,.05,.02);sp0=.16;gl=26.;}
if(m==4.){c=vec3(.95,.36,.25);wrap=.35;sss=vec3(.28,.05,.02);sp0=.4;gl=40.;}
if(m==5.){c=vec3(.02,.012,.012);sp0=.9;gl=90.;rim=.1;}
if(m==6.){c=vec3(.86,.86,.88);float st=ns(vec3(h.x*30.+sin(h.y*9.)*2.,h.y*6.,h.z*18.));n=normalize(n+vec3(st-.5,0.,0.)*.38);wrap=.45;sp0=.04;}
if(m==7.){c=mix(vec3(.35,.02,.03),vec3(.9,.22,.22),smoothstep(-.27,-.36,h.y));sp0=.1;}
if(m==8.){c=vec3(.03);sp0=.5;gl=40.;}if(m==9.){c=vec3(1.,.62,.08);sp0=1.1;gl=30.;}
if(m==10.){c=vec3(.03,.3,.09);sp0=.06;rim=.4;n=normalize(n+(vec3(ns(p*50.),ns(p*50.+9.),ns(p*50.+23.))-.5)*.2);}
if(m==11.){c=vec3(.035,.03,.032);sp0=.7;gl=36.;}
if(m==12.){c=vec3(.50,.24,.075);n=normalize(n+(vec3(sin(p.x*130.),sin(p.y*130.),0.))*.09);sp0=.04;}
if(m==13.||m==15.){c=vec3(1.,.66,.05);sp0=.4;gl=30.;}if(m==14.){c=vec3(.03,.42,.12);sp0=.35;gl=40.;}
if(m==16.){c=vec3(.05);sp0=.5;gl=30.;}if(m==17.){c=vec3(.48,.21,.075);n=normalize(n+(vec3(ns(p*40.),ns(p*40.+9.),ns(p*40.+23.))-.5)*.25);wrap=.25;}
if(m==18.){c=vec3(.88,.62,.38);wrap=.3;}if(m==19.){c=vec3(.74,.48,.24);}if(m==20.){c=vec3(.015);sp0=1.2;gl=60.;}if(m==21.){c=vec3(.03,.36,.1);if(sin(atan(p.x-V[2].x,p.z)*9.)>.55)c=vec3(.9);wrap=.3;}if(m==22.){c=vec3(.85,.03,.03);sp0=1.;gl=70.;sss=vec3(.2,0,0);}
float o=ao(p,n),nl=dot(n,S),df=clamp((nl+wrap)/(1.+wrap),0.,1.);float s=nl>-wrap?sh(p+n*.02,S):0.;s=mix(s,1.,wrap*.5);
vec3 v=-rd,H=normalize(S+v);float fr=pow(1.-max(dot(n,v),0.),3.);
vec3 L=c*(df*s*vec3(1.8,1.68,1.48)+o*(mix(vec3(.42,.38,.34),vec3(.62,.75,.95),n.y*.5+.5))*.85)+sss*(.4+.6*df)*o;
L+=sp0*pow(max(dot(n,H),0.),gl)*s*1.4+fr*rim*o*vec3(.6,.75,1.)*(.4+c);
if(m==5.&&happy<.5){vec3 e=vec3(abs(h.x),h.yz)-vec3(.165+sign(h.x)*-.018,.1,.42);e.x=h.x>0.?h.x-.148:h.x+.182;if(length(e.xy)<.019)L=vec3(1.4);}
if(m==5.||m==20.||m==22.||m==11.||m==8.){vec3 rf=reflect(rd,n);L+=mix(vec3(.05),vec3(.5,.65,.9),smoothstep(0.,.5,rf.y))*(.06+.5*fr)*o;}
L=L*(1.+L*.12)/(1.+L*.62)*1.12;return vec4(pow(clamp(L,0.,1.),vec3(1./2.2)),1.);}
void main(){vec4 a=vec4(0);int N=int(ss);for(int i=0;i<N;i++)for(int j=0;j<N;j++){vec4 c=px(gl_FragCoord.xy+(vec2(i,j)+.5)/float(N)-.5);a+=vec4(c.rgb*c.a,c.a);}O=a/float(N*N);}`;
const M={mul:(a,b)=>{const r=[];for(let c=0;c<3;c++)for(let i=0;i<3;i++)r.push(a[i]*b[c*3]+a[3+i]*b[c*3+1]+a[6+i]*b[c*3+2]);return r},
X:a=>[1,0,0,0,Math.cos(a),Math.sin(a),0,-Math.sin(a),Math.cos(a)],Y:a=>[Math.cos(a),0,-Math.sin(a),0,1,0,Math.sin(a),0,Math.cos(a)],Z:a=>[Math.cos(a),Math.sin(a),0,-Math.sin(a),Math.cos(a),0,0,0,1],
ap:(m,v)=>[0,1,2].map(i=>m[i]*v[0]+m[3+i]*v[1]+m[6+i]*v[2])};
const add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),mulS=(a,s)=>a.map(x=>x*s),len=a=>Math.hypot(...a),nor=a=>mulS(a,1/(len(a)||1)),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
function ik(a,c,l,h){let d=sub(c,a),L=len(d);if(L>2*l*.999){c=add(a,mulS(nor(d),2*l*.999));d=sub(c,a);L=len(d)}const u=nor(d);let o=sub(h,mulS(u,dot(h,u)));o=nor(o);return[add(add(a,mulS(d,.5)),mulS(o,Math.sqrt(Math.max(0,l*l-L*L/4)))),c]}
class S3{constructor(w,h){this.c=document.createElement('canvas');this.c.width=w;this.c.height=h;const g=this.g=this.c.getContext('webgl2',{alpha:true,premultipliedAlpha:true,preserveDrawingBuffer:true,antialias:false});this.P={santa:this.mk(SANTA),deer:this.mk(DEER)}}
mk(m){const g=this.g,p=g.createProgram();for(const[t,s]of[[g.VERTEX_SHADER,`#version 300 es
void main(){vec2 p=vec2(gl_VertexID%2,gl_VertexID/2)*4.-1.;gl_Position=vec4(p,0,1);}`],[g.FRAGMENT_SHADER,COMMON+m+MAIN]]){const o=g.createShader(t);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(o));g.attachShader(p,o)}g.linkProgram(p);return p}
render(o){const g=this.g,p=this.P[o.who||'santa'];g.viewport(0,0,this.c.width,this.c.height);g.clearColor(0,0,0,0);g.clear(16384);g.useProgram(p);const u=n=>g.getUniformLocation(p,n);
const hip=o.hip||[0,.45,0],TR=M.mul(M.Y(o.tyaw||0),M.mul(M.Z(o.troll||0),M.X(o.tpitch||0))),at=v=>add(hip,M.ap(TR,v));const chest=at([0,.4,0]),hd=o.head||at([0,.92,.05]);
const sR=at([-.27,.36,0]),sL=at([.27,.36,0]);const[eR,hR]=ik(sR,o.hR||at([-.5,0,.3]),.27,o.bR||[-1,-.6,-.2]),[eL,hL]=ik(sL,o.hL||at([.5,0,.3]),.27,o.bL||[1,-.6,-.2]);
const lR=at([-.19,-.08,.02]),lL=at([.19,-.08,.02]);const[kR,fR]=ik(lR,o.fR||at([-.2,-.42,.02]),.24,o.kbR||[0,.3,1]),[kL,fL]=ik(lL,o.fL||at([.2,-.42,.02]),.24,o.kbL||[0,.3,1]);
const V=[hip,chest,hd,sR,eR,hR,sL,eL,hL,lR,kR,fR,lL,kL,fL,nor(o.tR||[-.2,0,1]),nor(o.tL||[.2,0,1]),[0,0,0],[0,0,0],[0,0,0]];
g.uniform3fv(u('V'),V.flat());g.uniformMatrix3fv(u('TR'),false,TR);g.uniformMatrix3fv(u('HR'),false,M.mul(M.Y(o.hy||0),M.mul(M.X(-(o.hp||0)),M.Z(o.hr||0))));
g.uniform2f(u('R'),this.c.width,this.c.height);g.uniform3fv(u('cam'),o.cam||[.08,0,1]);g.uniform2fv(u('off'),o.off||[0,0]);
const f={fov:2.6,ss:1,mouth:0,blink:0,happy:0,seat:0,shad:1,bagOn:0,giftOn:0,lid:0,wheelOn:0,legsOn:1,body:1,wst:0};for(const k in f)g.uniform1f(u(k),+(o[k]??f[k]));
const v={bagP:[.75,0,-.1],giftP:[0,.8,.6],pom:[.52,.36,.04],wheelP:[0,.75,.62]};for(const k in v)g.uniform3fv(u(k),o[k]||v[k]);g.drawArrays(g.TRIANGLES,0,3);g.finish();return this.c}}
