CSS='''<meta charset=utf-8><style>@font-face{font-family:K;font-weight:600;src:url(../fonts/Kanit-SemiBold.ttf)}@font-face{font-family:K;font-weight:800;src:url(../fonts/Kanit-ExtraBold.ttf)}*{box-sizing:border-box;margin:0}body{width:1080px;background:#F3F4F6;font-family:K;font-weight:600;color:#17181C;font-size:36px;line-height:1.4}
header{background:#C4161F;color:#fff;padding:44px 50px 36px}h1{font-weight:800;font-size:84px;line-height:1.15}header p{font-size:38px}main{padding:36px 50px 50px}
.r{display:flex;gap:28px;padding:24px 0;border-bottom:3px solid #D5D8DE}.t{flex:0 0 190px;font-weight:800;color:#E3202A;font-size:38px}.r b{font-weight:800;font-size:42px;display:block;line-height:1.3}
.st{background:#17181C;color:#fff;border-radius:28px;padding:30px 36px;margin-top:36px}.st h2{font-size:48px;font-weight:800;color:#FFE08A}.st div{font-size:34px;padding:5px 0}.st i{font-style:normal;color:#FFE08A}.sw{display:inline-block;width:46px;height:46px;border-radius:10px;border:3px solid #fff;vertical-align:middle;margin-right:10px}
.g{display:grid;grid-template-columns:1fr 1fr;gap:26px}.c{background:#fff;border-radius:24px;overflow:hidden}.c img{width:100%;height:600px;object-fit:cover;object-position:50% 38%;display:block}.c p{padding:16px 22px 22px;font-size:32px;line-height:1.35}.c p b{font-weight:800;color:#E3202A;font-size:36px;display:block}</style>'''
STY='''<div class=st><h2>สไตล์</h2><div><i>ประเภท</i> C แฟสต์คัตรถมือสอง ธีมคริสต์มาส + การ์ตูน 2D</div><div><i>ฟอนต์</i> Kanit ตระกูลเดียว</div><div><i>สี</i> <span class=sw style="background:#E3202A"></span><span class=sw style="background:#1F7A3A"></span><span class=sw style="background:#fff"></span><span class=sw style="background:#FFC938"></span>แดง เขียว ขาว ทอง</div><div><i>ตัวหนังสือ</i> ป้ายหิมะหล่นลงมาแกว่ง ราคาวิ่งขึ้น คำเด้งตรงเสียงพูด</div><div><i>ตัดต่อ</i> ปาดด้วยลายไม้เท้าลูกกวาดแทน whip-pan</div><div><i>เสียง</i> ลุงซานต้า (ElevenLabs ToNCe) เพลง Jingle Bells 120 BPM กระดิ่ง + ป๊อป</div><div><i>สัดส่วน</i> 9:16 ยาว 33.6 วินาที</div></div>'''
R=lambda t,b,x:f'<div class=r><div class=t>{t}</div><div><b>{b}</b>{x}</div></div>'
def w(n,h,sub,body):open(n+'.html','w').write(CSS+f'<header><h1>{h}</h1><p>{sub}</p></header><main>{body}{STY}</main>')
w('1_storyline','เนื้อเรื่อง','ซานต้ามาขายกระบะ 3 คัน / สงวนไทยรถมือสอง',''.join([
R('0–3.6','โฮ่ โฮ่ โฮ่!','“ปีนี้ลุงไม่ได้แจกตุ๊กตา” แล้วโยนตุ๊กตาทิ้ง'),
R('3.6–6','ลุงเอากระบะมาให้ดู 3 คัน!','ถุงของขวัญเปิด รถ 3 คันเด้งออกมา (จังหวะแรงสุดของคลิป)'),
R('6–12.3','คันที่ 1: 4 ประตู 1.9S ปี 2021','ไมล์แท้ 34,076 กม. ราคา 547,000 ดาวน์ 50,000'),
R('12.3–17.3','คันที่ 2: แค็บ 3.0S ปี 2023','ไมล์แท้ 34,653 กม. ราคา 499,000 ดาวน์ 30,000'),
R('17.3–23','คันที่ 3: ไฮแลนเดอร์ ออโต้ ปี 2022','ราคา 719,000 แถมประกันชั้น 1 + ยางใหม่ 4 เส้น'),
R('23–28','ในถุงลุงยังมีอีก!','ฟรีค่าจอง จัดไฟแนนซ์ ประกันภัย แบตเตอรี่ เปลี่ยนถ่ายของเหลว'),
R('28–29.6','มุก: กวางลุงยังอยากได้','กวางโผล่มามองรถ มีหัวใจลอย'),
R('29.6–33.6','สนใจทักแชท','โลโก้สงวนไทยรถมือสอง ค้าง 4 วินาที ปิดด้วยโฮ่ โฮ่ โฮ่')]))
cs=[('1.40','0–1.7 เปิด','ซานต้าโผล่หน้ารถจริง หัวเราะท้องสั่น'),('2.50','1.7–3.6 มุก','ชูตุ๊กตาแล้วโยนทิ้ง ป้าย “ตุ๊กตา”'),('5.60','3.6–6 ถุงแตก','รูปรถจริง 3 คันเด้งจากถุง เสียงตึ้ง'),('6.80','6–10 คันที่ 1','ป้ายหิมะหล่น ซานต้าชี้รถ ตัดเข้าล้อแม็ก'),('11.60','10–12.3 ราคา','ราคาวิ่งขึ้น ซานต้าชี้ป้าย'),('13.30','12.3–15 คันที่ 2','ซานต้าสลับไปฝั่งขวา'),('16.80','15–17.3 ราคา','ราคา + ดาวน์ + ผ่อน'),('22.40','17.3–23 คันที่ 3','ป้ายของแถมเด้งทีละใบ'),('27.90','23–28 ของฟรี','กล่องของขวัญลอยจากถุง กลายเป็นรายการฟรี'),('29.20','28–29.6 กวาง','กวางโผล่ข้างซานต้า หัวใจลอย'),('30.40','29.6–33.6 ปิด','ปุ่มทักแชทเต้นตามจังหวะ + โลโก้')]
w('2_storyboard','สตอรี่บอร์ด','ภาพจากฉากจริงในคลิป','<div class=g>'+''.join(f'<div class=c><img src="th/{a}.jpg"><p><b>{b}</b>{c}</p></div>' for a,b,c in cs)+'</div>')
w('3_workplan','แผนงาน','ทำอะไร ใช้อะไร และอะไรที่ยังไม่ชัวร์',''.join([
R('ภาพรถ','ฟุตเทจจริงของทั้ง 3 คันจากไดรฟ์','เต็มจอ ไม่เบลอพื้น ไม่เบลอป้ายทะเบียน'),
R('ซานต้า','วาดเป็นการ์ตูน 2D ขยับได้','ปากขยับตามเสียงพูด กะพริบตา ชี้รถ ชี้ราคา'),
R('เสียง','พากย์ครั้งเดียว ตัดให้กระชับ','เพลงหลบเสียงพูด ความดัง −14 LUFS'),
R('ตรวจ','ดูทุกฉากก่อนส่ง','ตัวเลข คำสะกด คำต้องห้าม เสียงท้ายคลิป'),
R('ส่ง','MP4 1080×1920 + แคปชัน',''),
R('รอยืนยัน','3 คันนี้ใช่ในรีลไหม','เปิดเฟซบุ๊กจากที่นี่ไม่ได้ เลยใช้ 493 / 9950 / 1701 จากคลิปรวม 3 คันล่าสุด'),
R('รอยืนยัน','ราคายังเท่าเดิมไหม','ใช้ตัวเลขจากแคปชันล่าสุด คันที่ 3 ไม่มีจำนวนงวด จึงเขียนแค่ผ่อนเดือนละ 8,963')]))
