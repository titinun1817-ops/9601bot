// Santa cartoon rig, viewBox 0 0 640 820. P: {mouth 0..1, armR deg, armL deg, blink 0..1, head deg, sway deg, brow}
const K='#3b1518',W=9;
function santa(P){const m=P.mouth||0,bl=P.blink||0,mh=6+m*44,br=-(P.brow||0)*10;
const st=`stroke="${K}" stroke-width="${W}" stroke-linejoin="round" stroke-linecap="round"`;
return `<g transform="rotate(${P.sway||0} 320 800)">
<ellipse cx="320" cy="800" rx="230" ry="18" fill="#000" opacity=".28"/>
<g transform="rotate(${(P.sway||0)*-1.5} 470 760)"><path d="M400 760C330 620 380 440 470 400C520 380 560 400 575 430C660 520 650 700 600 772Q500 800 400 760Z" fill="#b5722f" ${st}/>
<path d="M455 410Q510 440 580 432" fill="none" stroke="#f4c70f" stroke-width="16" stroke-linecap="round"/><path d="M560 520Q600 600 575 700" fill="none" stroke="#8a5220" stroke-width="8" stroke-linecap="round"/>
<path d="M480 392l-26 -52 44 22 22 -46 22 44 44 -18 -26 54z" fill="#c98441" ${st}/></g>
<path d="M215 690h90v80h-110q-14 -44 20 -80z" fill="#26262c" ${st}/><path d="M335 690h90q34 36 20 80h-110z" fill="#26262c" ${st}/>
<rect x="205" y="672" width="106" height="34" rx="16" fill="#fff" ${st}/><rect x="329" y="672" width="106" height="34" rx="16" fill="#fff" ${st}/>
<path d="M190 420C120 520 130 640 190 680Q320 710 450 680C510 640 520 520 450 420Q320 370 190 420Z" fill="#e3202a" ${st}/>
<path d="M430 440C485 530 480 630 440 668" fill="none" stroke="#a9131c" stroke-width="20" stroke-linecap="round" opacity=".6"/>
<path d="M298 400h44v292h-44z" fill="#fff" ${st}/>
<path d="M146 566Q320 610 494 566L496 614Q320 660 144 614Z" fill="#26262c" ${st}/><rect x="274" y="574" width="92" height="66" rx="12" fill="#f4c70f" ${st}/><rect x="298" y="594" width="44" height="26" rx="5" fill="#26262c"/>
<g transform="rotate(${P.armL||0} 440 450)"><path d="M412 440Q470 420 500 470L530 560Q500 600 456 580Z" fill="#e3202a" ${st}/><rect x="450" y="552" width="98" height="36" rx="17" transform="rotate(-18 499 570)" fill="#fff" ${st}/><path d="M470 590q50 -30 78 0q12 44 -30 52q-48 4 -48 -52z" fill="#1f7a3d" ${st}/></g>
<g transform="rotate(${P.head||0} 320 400)">
<path d="M150 250C110 400 190 520 320 535C450 520 530 400 490 250Z" fill="#fff" ${st}/>
<path d="M185 400q20 50 62 66M455 400q-20 50 -62 66M290 480q30 22 60 0" fill="none" stroke="#cfd8e3" stroke-width="9" stroke-linecap="round"/>
<path d="M178 230Q178 340 240 356H400Q462 340 462 230Q320 170 178 230Z" fill="#ffd0ac" ${st}/>
<circle cx="214" cy="304" r="27" fill="#ff8f86" opacity=".75"/><circle cx="426" cy="304" r="27" fill="#ff8f86" opacity=".75"/>
<path d="M262 ${386}q58 14 116 0q-6 ${mh+22} -58 ${mh+24}q-52 -2 -58 -${mh+24}z" fill="#6b1016" ${st} transform="translate(0,-6)"/>
${m>.25?`<ellipse cx="320" cy="${394+mh*.72}" rx="${20+m*10}" ry="${6+m*9}" fill="#ff6b6b"/>`:''}
<path d="M320 340C280 318 206 330 176 392C214 418 290 414 320 380C350 414 426 418 464 392C434 330 360 318 320 340Z" fill="#fff" ${st}/>
<ellipse cx="320" cy="322" rx="37" ry="29" fill="#ff9d86" ${st}/><ellipse cx="308" cy="312" rx="10" ry="6" fill="#fff" opacity=".8"/>
${[262,378].map(x=>P.happy?`<path d="M${x-22} 286q22 -34 44 0" fill="none" ${st}/>`:`<g transform="translate(${x} 280) scale(1 ${Math.max(.08,1-bl)})"><ellipse rx="20" ry="26" fill="${K}"/><circle cx="7" cy="-9" r="8" fill="#fff"/></g>`).join('')}
<path d="M228 ${236+br}q30 -26 64 -6M412 ${236+br}q-30 -26 -64 -6" fill="none" stroke="${K}" stroke-width="30" stroke-linecap="round"/><path d="M228 ${236+br}q30 -26 64 -6M412 ${236+br}q-30 -26 -64 -6" fill="none" stroke="#fff" stroke-width="16" stroke-linecap="round"/>
<path d="M172 176C190 50 330 0 440 50C520 86 548 150 552 ${206+(P.pom||0)}C510 160 480 150 456 160L468 176Z" fill="#e3202a" ${st}/><path d="M440 78q50 30 74 74" fill="none" stroke="#a9131c" stroke-width="12" stroke-linecap="round" opacity=".7"/>
<circle cx="552" cy="${226+(P.pom||0)}" r="34" fill="#fff" ${st}/>
<rect x="146" y="140" width="348" height="62" rx="31" fill="#fff" ${st}/></g>
<g transform="rotate(${P.armR||0} 196 450)"><path d="M226 436Q160 420 130 372L78 300Q50 310 40 344L96 452Q150 530 214 520Z" fill="#e3202a" ${st}/>
<rect x="22" y="288" width="98" height="36" rx="17" transform="rotate(-38 71 306)" fill="#fff" ${st}/>
<path d="M30 292C-8 236 -10 150 34 128C76 110 108 150 112 206C122 186 150 178 160 196C168 222 140 262 106 286Q66 312 30 292Z" fill="#1f7a3d" ${st}/><path d="M112 206q-2 22 -12 36" fill="none" stroke="#125229" stroke-width="8" stroke-linecap="round"/></g></g>`}
function deer(){const st=`stroke="${K}" stroke-width="9" stroke-linejoin="round" stroke-linecap="round"`;return `
<path d="M130 120Q90 80 100 20M108 70Q70 66 56 30M270 120Q310 80 300 20M292 70Q330 66 344 30" fill="none" stroke="${K}" stroke-width="30" stroke-linecap="round"/><path d="M130 120Q90 80 100 20M108 70Q70 66 56 30M270 120Q310 80 300 20M292 70Q330 66 344 30" fill="none" stroke="#d9a566" stroke-width="14" stroke-linecap="round"/>
<path d="M110 160Q40 130 24 180Q60 220 118 200ZM290 160Q360 130 376 180Q340 220 282 200Z" fill="#a8672f" ${st}/>
<path d="M110 440V300H290V440Z" fill="#a8672f" ${st}/><path d="M104 330q96 40 192 0v44q-96 40 -192 0z" fill="#1f7a3d" ${st}/>
<path d="M200 100C110 100 92 180 112 240C120 310 150 340 200 340C250 340 280 310 288 240C308 180 290 100 200 100Z" fill="#a8672f" ${st}/>
<ellipse cx="200" cy="284" rx="66" ry="50" fill="#e8c090" ${st}/><ellipse cx="200" cy="258" rx="30" ry="23" fill="#e3202a" ${st}/><ellipse cx="190" cy="250" rx="8" ry="5" fill="#fff"/><path d="M172 302q28 22 56 0" fill="none" ${st}/>
<path d="M100 176H300M116 178h76v22q-8 34 -38 34t-38 -34zM208 178h76v22q-8 34 -38 34t-38 -34z" fill="#17181c" ${st}/><path d="M134 192l18 0M226 192l18 0" stroke="#fff" stroke-width="7" stroke-linecap="round"/>`}
if(typeof module!=='undefined')module.exports={santa,deer};
