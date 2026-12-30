// storyline / storyboard / work plan, one image each for all four clips
const S=require('./spec.cjs'),{chromium}=require('playwright'),W=process.env.WORK,fs=require('fs');
const css=fs.readFileSync(__dirname+'/font.css','utf8').replace(/fonts\//g,'file://'+__dirname+'/fonts/')+`
*{box-sizing:border-box}body{margin:0;width:1080px;background:#FFF6E5;color:#17181C;font:500 29px/1.45 M;padding:52px 44px}
h1{font:700 60px/1.25 M;margin:0}h1 b{color:#F0484E}.sub{color:#555b66;margin:6px 0 26px;font-size:30px}
.st{background:#17181C;color:#fff;border-radius:22px;padding:24px 30px;font-size:28px;margin-bottom:34px}.st b{color:#F4C70F}
.c{background:#fff;border-radius:22px;padding:28px 30px;margin-bottom:28px}.c h2{font:700 40px/1.3 M;margin:0 0 4px;color:#F0484E}.c h2 span{color:#17181C}
.p{color:#555b66;font-size:27px;margin-bottom:14px}.r{display:flex;gap:20px;padding:11px 0;border-top:2px solid #e6e8ec}.r i{font-style:normal;color:#F0484E;width:150px;flex:none;font-variant-numeric:tabular-nums}
.g{display:grid;grid-template-columns:repeat(4,1fr);gap:18px 16px}.g img{width:100%;height:330px;object-fit:cover;object-position:50% 60%;border-radius:12px;display:block}.g div{font-size:23px;line-height:1.35}.g em{font-style:normal;color:#F0484E}.g u{text-decoration:none;color:#555b66}
li{margin:9px 0}ul{margin:6px 0 0;padding-left:34px}`;
const sty=`<div class=st><b>สไตล์</b> ป้ายแดง เวอร์ชันน่ารัก แนวตั้ง 9:16<br><b>ฟอนต์</b> Mitr กลมมน + Fredoka เฉพาะตัวเลข<br><b>สี</b> แดงคอรัล เหลือง ครีม + สีประจำคลิป (ชมพู ฟ้า มิ้นต์ ส้มอ่อน)<br><b>ตัวหนังสือ</b> สติกเกอร์ขอบขาว เด้งดึ๋ง ขึ้นตรงคำพูด<br><b>ตัวการ์ตูน</b> หมี กระต่าย แมว ช้าง คลิปละตัว ช่วยยกป้าย<br><b>เสียง</b> พากย์ ElevenLabs (Anan) + อูคูเลเล่ กระดิ่ง 120 BPM + เสียงป๊อป/ดึ๋ง/วิ้ง</div>`;
const fx={hook:'คำถามเด้งดึ๋ง',name:'ชื่อรุ่นแบบสติกเกอร์',price:'เลขวิ่ง + หัวใจกระจาย',rate:'ป้ายเหลืองเด้ง',list:'ป้ายติ๊กถูกเด้งทีละใบ',stamp:'สติกเกอร์แปะดึ๋ง',point:'คำหลักเด้งเข้า',cta:'ปุ่มเด้ง + โลโก้'};
const rng=(sc,i)=>{let a=0;for(let j=0;j<i;j++)a+=sc[j].est;return `${a.toFixed(1)}–${(a+sc[i].est).toFixed(1)}`};
const all=f=>Object.entries(S).map(([k,c],n)=>f(k,c,n+1)).join(''),hd=(c,n)=>`<h2>${n}. <span>${c.name}</span></h2>`;
const pg={
'1_storyline':`<h1>โปรป้ายแดง 4 คลิป<br><b>Storyline</b></h1><div class=sub>หนึ่งคลิป หนึ่งรุ่น หนึ่งโปร (เวลาโดยประมาณ)</div>${sty}`+all((k,c,n)=>`<div class=c>${hd(c,n)}<div class=p>จำให้ได้อย่างเดียว: ${c.pin}</div>${c.sc.map((s,i)=>`<div class=r><i>${rng(c.sc,i)}</i><div>“${s.vo}”</div></div>`).join('')}</div>`),
'2_storyboard':`<h1>โปรป้ายแดง 4 คลิป<br><b>Storyboard</b></h1><div class=sub>ฟุตเทจจริงจากไดรฟ์ ไม่มีลุงซานต้าแล้ว</div>${sty}`+all((k,c,n)=>`<div class=c>${hd(c,n)}<div class=p>จุดพีค: ${c.focal} · เปลี่ยนฉาก: ${c.tr}</div><div class=g>${c.sc.map((s,i)=>`<div><img src="file://${W}/th/${k}${i}_1.jpg"><em>${rng(c.sc,i)} วิ</em><br>${s.k=='cta'?'สนใจทักแชท + โลโก้':[s.lead,...s.tx,s.end].filter(Boolean).join(' / ')}<br><u>${fx[s.k]}</u></div>`).join('')}</div></div>`),
'3_workplan':`<h1>โปรป้ายแดง 4 คลิป<br><b>Work plan</b></h1><div class=sub>ตัดใหม่จากโปรเจ็กต์เดือน ธ.ค.</div>${sty}
<div class=c><h2>ใช้ของเก่าอะไรบ้าง</h2><ul><li>MU-X, SPACE CAB, CAB4: ฟุตเทจดิบชุดเดียวกับคลิปลุงซานต้า</li><li>NLR: ฟุตเทจตู้แห้งขอบชมพูในไดรฟ์</li><li>ยอดดาวน์และของแถม: ตามคลิปเดือน ธ.ค. ทุกตัว ไม่เพิ่มโปรใหม่</li></ul></div>
<div class=c><h2>ขั้นตอน</h2><ul><li>เลือกช็อต ปรับสี เบลอป้ายทะเบียนท้าย NLR</li><li>พากย์ใหม่ คลิปละ 1 รอบ แล้วถอดเสียงเช็กคำ</li><li>จับตัวหนังสือให้ตรงคำพูด ใส่ตัวการ์ตูน เพลง และเอฟเฟกต์น่ารัก</li><li>เช็กทุกฉากก่อนส่ง แล้วส่งทีละคลิป</li></ul></div>
<div class=c><h2>สิ่งที่จะได้</h2><ul><li>MP4 4 ไฟล์ 1080x1920 เปิดบนมือถือได้</li><li>แคปชันพร้อมก๊อปครบทั้ง 4 คลิป</li></ul></div>
<div class=c><h2>ต้องเช็กก่อนโพสต์</h2><ul><li>ยอด 169,000 / 0.99% / 29,000 / 39,000 ยังใช้ได้หลังสิ้นปีไหม</li><li>คลิปไม่ได้บอกวันหมดเขต เพราะของเดิมไม่มีวันระบุ</li><li>โปร V-Cross 149,000 ไม่ได้ทำ เพราะหมดไป 30 พ.ย.</li></ul></div>`};
(async()=>{const b=await chromium.launch();await Promise.all(Object.entries(pg).map(async([n,h])=>{const f=`${W}/${n}.html`;fs.writeFileSync(f,`<meta charset=utf8><style>${css}</style>${h}`);const p=await b.newPage({viewport:{width:1080,height:1000}});await p.goto('file://'+f);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:`../boards/${n}.png`,fullPage:true})}));await b.close()})()
