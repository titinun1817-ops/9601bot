// 2D cartoon Santa. Origin = between the feet, y up is negative. Height ~780, width ~560.
// p: {mouth 0..1, blink 0..1, brow, look -1..1, aL:[shoulder,elbow], aR:[shoulder,elbow], hR:'point'|'open'|'mitt', hL, tilt, squash, hat}
(function(){
const R='#E3202A',RD='#B3121C',RL='#F4474B',W='#FFFFFF',WS='#DDE6EE',SK='#FFCFAE',SKD='#F2A988',INK='#2A1A1C',G='#FFC938',BK='#26262C';
const r=(a,x=0,y=0)=>`rotate(${a.toFixed(2)} ${x} ${y})`;
function hand(kind,flip){ // mitten at origin, pointing +y (down the forearm)
  const g='#2F8F46',gd='#226E35';
  let f='';
  if(kind=='point') f=`<rect x="-15" y="38" width="30" height="78" rx="15" fill="${g}"/><path d="M-38 18 q-2 48 34 50 h10 q34 -4 32 -50z" fill="${g}"/><path d="M4 66 q24 -2 24 -30" fill="none" stroke="${gd}" stroke-width="6" stroke-linecap="round"/>`;
  else if(kind=='open') f=`<path d="M-40 14 q-10 70 6 92 q30 22 64 0 q20 -30 10 -92z" fill="${g}"/><path d="M-6 104 v-34 M18 106 v-34" stroke="${gd}" stroke-width="6" stroke-linecap="round"/>`;
  else f=`<path d="M-40 12 q-10 60 8 78 q32 18 62 0 q18 -24 10 -78z" fill="${g}"/>`;
  return `<g transform="scale(${flip} 1)">${f}<path d="M-36 34 q-34 4 -34 30 q6 20 34 6z" fill="${g}"/><rect x="-54" y="-16" width="108" height="48" rx="24" fill="${W}"/><path d="M-50 14 q50 26 100 0 q-6 18 -26 18 h-48 q-20 0 -26 -18z" fill="${WS}"/></g>`;
}
function arm(x,y,a,kind,flip){
  return `<g transform="translate(${x} ${y}) ${r(a[0])}"><path d="M-48 -8 q0 -46 48 -46 q48 0 48 46 L42 122 q-42 26 -84 0z" fill="${R}"/><path d="M${flip>0?16:-48} -20 q32 40 ${flip>0?28:4} 146 q10 0 ${flip>0?-2:2} -4z" fill="${RD}" opacity=".0"/>
  <g transform="translate(0 112) ${r(a[1])}"><circle r="43" fill="${R}"/><path d="M-43 0 L-38 108 h76 L43 0z" fill="${R}"/><path d="M20 0 L18 108 h20 L43 0z" fill="${RD}" opacity=".55"/><g transform="translate(0 116)">${hand(kind,flip)}</g></g></g>`;
}
window.santa=function(p){
  p=Object.assign({mouth:0,blink:0,brow:0,look:0,aL:[18,-12],aR:[-18,12],hL:'mitt',hR:'mitt',tilt:0,squash:0,hat:0,front:'R'},p);
  const m=p.mouth, sq=p.squash, ey=Math.max(.08,1-p.blink);
  const legs=`<g><path d="M-120 -170 h108 v110 h-108z" fill="${R}"/><path d="M12 -170 h108 v110 h-108z" fill="${RD}"/>
   <path d="M-138 -72 h134 v72 h-160 q-20 -46 26 -72z" fill="${BK}"/><path d="M4 -72 h134 q46 26 26 72 h-160z" fill="${BK}"/><rect x="-140" y="-92" width="138" height="34" rx="17" fill="${W}"/><rect x="2" y="-92" width="138" height="34" rx="17" fill="${W}"/></g>`;
  const body=`<g transform="scale(${1+sq*.05} ${1-sq*.05})"><path d="M-150 -430 C-270 -330 -262 -160 -190 -128 Q0 -92 190 -128 C262 -160 270 -330 150 -430 Q0 -480 -150 -430z" fill="${R}"/>
   <path d="M150 -430 C270 -330 262 -160 190 -128 Q150 -118 104 -114 C190 -180 190 -340 110 -444z" fill="${RD}" opacity=".6"/>
   <path d="M-34 -440 h68 l10 330 q-44 4 -88 0z" fill="${W}"/><path d="M14 -440 h20 l10 330 q-14 2 -30 2z" fill="${WS}"/>
   <path d="M-236 -262 Q0 -200 236 -262 L230 -206 Q0 -146 -230 -206z" fill="${BK}"/><rect x="-54" y="-252" width="108" height="78" rx="14" fill="${G}"/><rect x="-30" y="-232" width="60" height="38" rx="8" fill="${BK}"/>
   <path d="M-204 -146 Q0 -92 204 -146 q20 40 -8 50 Q0 -56 -196 -96 q-28 -10 -8 -50z" fill="${W}"/><path d="M-196 -106 Q0 -66 196 -106 q6 8 0 10 Q0 -56 -196 -96z" fill="${WS}"/></g>`;
  const eye=(x)=>`<g transform="translate(${x} -562)"><g transform="scale(1 ${ey})"><ellipse rx="15" ry="20" fill="${INK}"/><circle cx="${5+p.look*3}" cy="-7" r="5.5" fill="#fff"/></g>${p.blink>.8?`<path d="M-18 2 q18 -16 36 0" stroke="${INK}" stroke-width="7" fill="none" stroke-linecap="round"/>`:''}</g>`;
  const mo=10+m*46;
  const head=`<g transform="${r(p.tilt,0,-470)} translate(0 ${-m*6})">
   <ellipse cx="-132" cy="-548" rx="24" ry="30" fill="${SKD}"/><ellipse cx="132" cy="-548" rx="24" ry="30" fill="${SKD}"/>
   <path d="M-130 -640 H130 V-520 Q120 -430 0 -430 Q-120 -430 -130 -520z" fill="${SK}"/>
   <path d="M-148 -596 C-190 -520 -196 -440 -150 -400 C-150 -352 -104 -330 -76 -338 C-54 -300 54 -300 76 -338 C104 -330 150 -352 150 -400 C196 -440 190 -520 148 -596 C140 -520 110 -506 70 -512 H-70 C-110 -506 -140 -520 -148 -596z" fill="${W}"/>
   <path d="M150 -400 C196 -440 190 -520 148 -596 C146 -560 140 -540 130 -526 C150 -470 130 -390 60 -356 C30 -340 -40 -336 -76 -338 C-54 -300 54 -300 76 -338 C104 -330 150 -352 150 -400z" fill="${WS}"/>
   <path d="M-46 -474 Q0 -462 46 -474 Q44 ${-474+mo*1.5} 0 ${-470+mo*1.55} Q-44 ${-474+mo*1.5} -46 -474z" fill="#7A1420"/>${m>.25?`<path d="M-26 ${-470+mo*1.05} Q0 ${-486+mo*1.05} 26 ${-470+mo*1.05} Q18 ${-470+mo*1.5} 0 ${-471+mo*1.52} Q-18 ${-470+mo*1.5} -26 ${-470+mo*1.05}z" fill="#F0606A"/>`:''}
   <path d="M0 -512 C-30 -536 -96 -520 -112 -470 C-84 -474 -40 -456 0 -478 C40 -456 84 -474 112 -470 C96 -520 30 -536 0 -512z" fill="${W}"/><path d="M-112 -470 C-84 -474 -40 -456 0 -478 C40 -456 84 -474 112 -470 C80 -486 40 -474 0 -492 C-40 -474 -80 -486 -112 -470z" fill="${WS}"/>
   <circle cx="-84" cy="-528" r="24" fill="#FF8F7E" opacity=".7"/><circle cx="84" cy="-528" r="24" fill="#FF8F7E" opacity=".7"/>
   ${eye(-50)}${eye(50)}
   <ellipse cx="0" cy="-530" rx="30" ry="26" fill="#FF9A7A"/><ellipse cx="-9" cy="-539" rx="9" ry="7" fill="#FFD0B8"/>
   <path d="M-84 ${-596-p.brow*14} q32 -26 66 -4" stroke="${W}" stroke-width="18" fill="none" stroke-linecap="round"/><path d="M84 ${-596-p.brow*14} q-32 -26 -66 -4" stroke="${W}" stroke-width="18" fill="none" stroke-linecap="round"/>
   <path d="M-138 -640 C-120 -780 20 -830 110 -770 C170 -730 190 -690 ${200+p.hat*.5} ${-610+p.hat*.3} C160 -650 140 -660 130 -640z" fill="${R}"/><path d="M60 -640 C110 -680 90 -740 40 -786 C70 -790 90 -782 110 -770 C170 -730 190 -690 ${200+p.hat*.5} ${-610+p.hat*.3} C160 -650 140 -660 130 -640z" fill="${RD}" opacity=".65"/>
   <circle cx="${204+p.hat*.5}" cy="${-592+p.hat*.3}" r="36" fill="${W}"/><path d="M${204+p.hat*.5+30} ${-612+p.hat*.3} a36 36 0 0 1 -56 48 a44 44 0 0 0 56 -48z" fill="${WS}"/>
   <rect x="-158" y="-676" width="316" height="70" rx="35" fill="${W}"/><path d="M-150 -624 q150 26 300 0 q-8 18 -28 18 h-244 q-20 0 -28 -18z" fill="${WS}"/></g>`;
  const L=arm(-168,-376,p.aL,p.hL,-1), Rr=arm(168,-376,p.aR,p.hR,1);
  return `<g>${legs}${body}${p.front=='none'?L+Rr+head:head+L+Rr}</g>`;
};
// red gift sack, origin bottom-centre. open 0..1, bulge for wobble
window.sack=function(open=1,w=0){
 return `<g transform="scale(${1+w*.06} ${1-w*.06})"><path d="M-190 0 C-280 -60 -250 -250 -130 -330 H130 C250 -250 280 -60 190 0 Q0 26 -190 0z" fill="#8A4B22"/><path d="M190 0 C280 -60 250 -250 130 -330 H70 C170 -230 190 -60 90 12 Q150 8 190 0z" fill="#6B3614"/>
 <ellipse cx="0" cy="-338" rx="${138+open*22}" ry="${22+open*20}" fill="#3A1B08"/>${open>0?`<g transform="translate(0 -318) scale(1 ${open}) translate(0 318)"><g transform="translate(-78 -318) rotate(-14)">${gift('#2FA656','#FFC938',.85)}</g><g transform="translate(80 -318) rotate(13)">${gift('#fff','#E3202A',.8)}</g><g transform="translate(2 -308) rotate(2)">${gift('#E3202A','#FFC938',1)}</g></g>`:''}<path d="M${-138-open*22} -338 a${138+open*22} ${22+open*20} 0 0 0 ${276+open*44} 0" fill="none" stroke="#A9632F" stroke-width="26" stroke-linecap="round"/>
 <path d="M-206 -210 q206 50 412 0" stroke="#FFC938" stroke-width="16" fill="none"/><path d="M0 -190 l14 30 32 4 -24 22 6 32 -28 -16 -28 16 6 -32 -24 -22 32 -4z" fill="#FFC938"/></g>`;
};
window.gift=function(c,rb,s=1){return `<g transform="scale(${s})"><rect x="-60" y="-100" width="120" height="100" rx="8" fill="${c}"/><rect x="-70" y="-124" width="140" height="36" rx="8" fill="${c}"/><rect x="-70" y="-94" width="140" height="8" fill="#000" opacity=".14"/><rect x="-13" y="-124" width="26" height="124" fill="${rb}"/><path d="M0 -124 q-52 -50 -54 -12 q4 18 54 12 q52 -50 54 -12 q-4 18 -54 12z" fill="${rb}"/></g>`;};
// reindeer head peeking up, origin = neck bottom
window.deer=function(p={}){const b=p.blink||0;return `<g transform="rotate(${p.tilt||0})"><path d="M-70 0 q-6 -150 10 -190 h120 q16 40 10 190z" fill="#A5673A"/><g stroke="#6B4123" stroke-width="20" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M-52 -330 q-20 -80 -90 -120 M-86 -404 q-50 0 -70 -26 M-66 -390 q10 -50 -8 -80"/><path d="M52 -330 q20 -80 90 -120 M86 -404 q50 0 70 -26 M66 -390 q-10 -50 8 -80"/></g>
<path d="M-92 -284 q-70 -30 -92 10 q30 44 96 20z M92 -284 q70 -30 92 10 q-30 44 -96 20z" fill="#8C532B"/><path d="M-100 -270 q0 -84 100 -84 q100 0 100 84 q0 90 -30 130 q-70 50 -140 0 q-30 -40 -30 -130z" fill="#B87745"/><ellipse cx="0" cy="-150" rx="76" ry="56" fill="#E2B383"/>
<g transform="translate(-42 -248) scale(1 ${1-b*.92})"><ellipse rx="15" ry="21" fill="#2A1A1C"/><circle cx="5" cy="-8" r="6" fill="#fff"/></g><g transform="translate(42 -248) scale(1 ${1-b*.92})"><ellipse rx="15" ry="21" fill="#2A1A1C"/><circle cx="5" cy="-8" r="6" fill="#fff"/></g>
<ellipse cx="0" cy="-184" rx="34" ry="28" fill="#E3202A"/><ellipse cx="-10" cy="-194" rx="10" ry="7" fill="#FF8D8D"/><path d="M-34 -128 q34 28 68 0" stroke="#6B4123" stroke-width="8" fill="none" stroke-linecap="round"/><rect x="-80" y="-66" width="160" height="34" rx="17" fill="#2F8F46"/><circle cx="0" cy="-30" r="24" fill="#FFC938"/></g>`;};
})();
