// v7 9:16 overlay + card PNGs (1080x1920). usage: node gfx/build_v7.cjs <outdir> <logodir>
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const out = process.argv[2], LOGO = process.argv[3];
fs.mkdirSync(out, { recursive: true });
const b64 = f => 'data:image/png;base64,' + fs.readFileSync(path.join(LOGO, f)).toString('base64');
const RED = '#E3202A', INK = '#17181C';

const base = `<link href="https://fonts.googleapis.com/css2?family=Kanit:wght@300;400;500;700;800&display=block" rel="stylesheet">
<style>*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;background:transparent;font-family:'Kanit',sans-serif;overflow:hidden}
.a{position:absolute}
.sub{position:absolute;left:60px;right:60px;top:1250px;text-align:center;font-size:54px;font-weight:500;line-height:1.35;color:#fff;
  text-shadow:0 0 3px #000,0 0 3px #000,0 3px 10px rgba(0,0,0,.85)}
.sub b{color:#FF3B3B;font-weight:700}
.sub span{background:rgba(23,24,28,.55);padding:4px 18px;border-radius:12px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.lt{position:absolute;left:56px;top:1030px}
.lt .n{display:inline-block;background:#fff;color:${INK};font-size:50px;font-weight:700;padding:8px 26px 4px;border-left:12px solid ${RED}}
.lt .r{display:block;width:max-content;margin-top:6px;background:${INK};color:#fff;font-size:30px;font-weight:300;padding:6px 26px}
.todo{position:absolute;right:36px;top:330px;font-size:24px;color:#fff;background:rgba(227,32,42,.9);padding:4px 14px;border-radius:6px}
.head{position:absolute;left:56px;top:330px}
.head .k{font-size:28px;color:#fff;font-weight:400;letter-spacing:1px;text-shadow:0 2px 8px rgba(0,0,0,.7)}
.head .k:before{content:'';display:inline-block;width:40px;height:3px;background:${RED};vertical-align:middle;margin-right:12px}
.head .t{font-size:92px;font-weight:800;line-height:1.05;color:#fff;text-shadow:0 4px 18px rgba(0,0,0,.55)}
.head .t i{font-style:normal;color:${RED};-webkit-text-stroke:3px #fff;paint-order:stroke fill;text-shadow:0 4px 14px rgba(0,0,0,.5)}
.head{background:linear-gradient(90deg,rgba(0,0,0,.28),rgba(0,0,0,0));padding:10px 30px 14px 0;border-radius:0 12px 12px 0}
</style>`;
const P = {};

// logos (TL life cycle, TR dealer badge) - same placement as พี่แก่น v6
P.logos = `<img class="a" src="${b64('lifecycle_crop.png')}" style="left:40px;top:190px;width:200px;border-radius:8px">
<img class="a" src="${b64('head-02.png')}" style="right:36px;top:196px;width:300px">`;

// white cards (v7: การ์ดขาว 1-3)
const card = t => `<div class="a" style="inset:0;background:#fff"></div>
<div class="a" style="left:80px;right:80px;top:880px;text-align:center;font-size:64px;font-weight:700;color:${INK};line-height:1.25">${t}</div>
<div class="a" style="left:390px;width:300px;top:1080px;height:8px;background:${RED}"></div>`;
P.card1 = card('ก้าวแรกของ<br>การเป็นเจ้าของรถ');
P.card2 = card('ตัวช่วยพัฒนาคนขับ<br>เพิ่มความปลอดภัย');
P.card3 = card('ตัวช่วยด้านการดูแลรถ<br>อย่างมีคุณภาพ');

// Life Cycle wheel icon (corner) 1/3, 2/3, full
const wheel = (n) => {
  const r = 62, c = 2 * Math.PI * r, seg = c / 3;
  return `<div class="a" style="right:44px;top:1460px;width:190px;text-align:center">
  <svg width="170" height="170" viewBox="0 0 170 170"><circle cx="85" cy="85" r="${r}" fill="rgba(255,255,255,.9)" stroke="#d6d8dc" stroke-width="16"/>
  <circle cx="85" cy="85" r="${r}" fill="none" stroke="${RED}" stroke-width="16" stroke-dasharray="${seg * n - 6} ${c}" transform="rotate(-90 85 85)" stroke-linecap="round"/>
  <text x="85" y="80" text-anchor="middle" font-family="Kanit" font-weight="700" font-size="22" fill="${INK}">LIFE</text>
  <text x="85" y="104" text-anchor="middle" font-family="Kanit" font-weight="700" font-size="22" fill="${INK}">CYCLE</text></svg>
  <div style="font-size:24px;color:#fff;text-shadow:0 1px 6px #000;margin-top:2px">${n}/3</div></div>`;
};
P.wheel1 = wheel(1); P.wheel2 = wheel(2); P.wheel3 = wheel(3);

// lower thirds
P.lt_owner = `<div class="lt"><div class="n">คุณ [ชื่อเจ้าของ]</div><div class="r">เจ้าของ บจก.เมอร์เมดโลจิสติกส์</div></div>`;
P.lt_female = `<div class="lt"><div class="n">คุณ [ชื่อคนขับ · รอยินยอม]</div><div class="r">พนักงานขับรถหัวลาก · เมอร์เมด</div></div>`;
P.lt_driver = `<div class="lt"><div class="n">คุณ [ชื่อพี่คนขับ]</div><div class="r">พนักงานขับรถ · เมอร์เมดโลจิสติกส์</div></div>`;
P.todo = `<div class="todo">ยังไม่ได้ถ่าย</div>`;
P.todo_ai = `<div class="todo">เสียง AI ชั่วคราว</div>`;

// headlines (on-screen words from v7 บนจอ)
P.h_price = `<div class="head"><div class="k">ตอนเลือกรถ</div><div class="t">ไม่ได้ดู<br><i>แค่ราคา</i></div></div>`;
P.h_teletec = `<div class="head"><div class="k">ระบบติดตามการขับขี่</div><div class="t"><i>TELETEC</i></div></div>`;
P.h_rep = `<div class="head"><div class="k">[ชื่อรายการแข่ง · ปี]</div><div class="t">ตัวแทน<br><i>เมอร์เมด</i></div></div>`;
P.h_2mai = `<div class="head"><div class="k">รถที่วิ่งงานกับเรา</div><div class="t"><i>2 ไม่</i></div>
<div style="margin-top:18px;font-size:54px;font-weight:700;color:#fff;text-shadow:0 3px 12px rgba(0,0,0,.6)">ไม่สาย · ไม่จอดเสีย</div></div>`;
P.h_hours = `<div class="head"><div class="k">ขับต่อเที่ยว</div><div class="t"><i>10–16</i> ชม.</div></div>`;
P.h_route = `<div class="head"><div class="k">เส้นทางส่งของ</div><div class="t">ทั่ว<i>ประเทศไทย</i></div></div>`;

// subtitles
const subs = {
  o1: 'งานผม... <b>รถหยุดไม่ได้</b>ครับ',
  o2: 'สินค้าต้องถึงคลังทุกวัน<br>รถที่เราเลือกเลยต้อง<b>ทนงานหนัก</b>',
  o2b: 'และพร้อมออกรอบ<b>ทุกเช้า</b>',
  o3: 'วันนี้ในบริษัท เรามีรถอีซูซุอยู่ [จำนวน] คัน',
  o4: 'ตอนเลือกรถ เราไม่ได้ดูแค่ราคาครับ',
  o4b: 'เราดูว่าซื้อไปแล้ว <b>มีใครดูแลเราต่อ</b>',
  o5: 'ถ้าให้ผมเลือกรถมาทำงานหนักสักคัน<br>ผมนึกถึงยี่ห้ออื่นไม่ออกจริงๆ',
  o6: 'เราขนส่งสินค้าอุปโภคบริโภคไปทั่วประเทศ',
  o6b: 'เลยมองหาพาร์ทเนอร์<br>ที่ดูแลเราได้<b>ทั้งรถและคนขับ</b>',
  o7: 'อีซูซุเข้ามาอบรมคนขับให้เรา',
  o7b: 'แล้วก็มี <b>TELETEC</b> ที่ทำให้เราเห็นว่า<br>แต่ละคันขับกันยังไง',
  o7c: 'เราไม่ได้เอาข้อมูลไปตำหนิใคร',
  o7d: 'เราเอากลับมาคุย <b>มาพัฒนาคนขับ</b>ของเรา',
  k1: 'TELETEC ก็ช่วยในการขับขี่ของผม<br>ได้ดีมากครับ',
  k2: 'ทำให้ผมไม่ใช้<b>ความเร็ว</b>มากเกินไป',
  k3: '<b>เตือน</b>ให้ผมเหยียบเบรก<br>ไม่กระชั้นชิดมากเกินไป',
  k4: 'ให้ผม<b>พักผ่อน</b>ได้เพียงพอครับ',
  k5: 'การขับรถต่อเที่ยวก็อยู่ประมาณ<br><b>10 ชั่วโมง ถึง 16 ชั่วโมง</b> ครับผม',
  o8: 'ผลที่เห็นชัดที่สุด<br>คือคนขับหัวลากของเรา',
  o8b: 'พัฒนาจนบริษัทกล้าส่งเธอไปแข่ง<br>เป็นตัวแทนของเรา',
  o8c: 'ถึงยังไม่ได้รางวัล<br>แต่เราเห็นว่าเขา<b>ขับดีขึ้นจริง</b>',
  f1: 'ตอนแรกที่รู้ว่ามี TELETEC<br>ก็กังวลนิดนึงค่ะ',
  f1b: 'พอได้ดูข้อมูลจริง<br>เลยรู้ว่าเราเบรกแรงตรงไหน',
  f1c: 'เข้าเกียร์ไม่เหมาะตรงไหน<br>ก็ค่อยๆ ปรับ',
  f2: 'ไปแข่งครั้งนี้ ถึงไม่ได้รางวัล<br>แต่ได้เห็นว่าตัวเอง<b>พัฒนามาไกล</b>แค่ไหนค่ะ',
  o9: 'รถเราวิ่งตั้งแต่เหนือถึงใต้',
  o9b: 'รถที่วิ่งงานกับเราต้องมี 2 ไม่...<br><b>ไม่สาย ไม่จอดเสีย</b>',
  o10: 'อีซูซุช่วยเราตรงนี้ได้<br>เพราะมี<b>ศูนย์บริการ</b>ครอบคลุมทุกเส้นทาง',
  o10b: 'ถึงรอบเข้าศูนย์ก็มีเตือน [ยืนยัน]<br>รถเราเลยพร้อมวิ่งต่อ',
  o11: 'ถ้ารถต้องทำงานหนัก...<br><b>ต้องอีซูซุครับ</b>',
  o12: 'อีซูซุดูแลเรา<b>ทั้งรถและคน</b><br>ตลอดการใช้งาน',
};
for (const [k, v] of Object.entries(subs)) P['sub_' + k] = `<div class="sub"><span>${v}</span></div>`;

// end card
P.end = `<div class="a" style="inset:0;background:#fff"></div>
<img class="a" src="${b64('lifecycle_crop.png')}" style="left:290px;top:560px;width:500px">
<div class="a" style="left:0;right:0;top:960px;text-align:center;font-size:44px;font-weight:300;color:#999">×</div>
<div class="a" style="left:0;right:0;top:1040px;text-align:center;font-size:84px;font-weight:800;color:${INK};line-height:1.05">เมอร์เมดโลจิสติกส์</div>
<img class="a" src="${b64('head-02.png')}" style="left:240px;top:1220px;width:600px">`;

// sketch placeholders in the storyboard's own drawing style (red line art on light grey)
const sk = (svg, cap) => `<div class="a" style="inset:0;background:#EDEEF0"></div>
<svg class="a" style="left:0;top:-170px" width="1080" height="1920" viewBox="0 0 1080 1920" fill="none" stroke-linecap="round" stroke-linejoin="round">
<line x1="0" y1="1240" x2="1080" y2="1240" stroke="#9a9ca1" stroke-width="6"/>${svg}</svg>
<div class="a" style="left:0;right:0;top:1560px;text-align:center;font-size:34px;color:#6b6e75">${cap}</div>`;
const person = (x, y, s = 1, col = RED) => `<g transform="translate(${x},${y}) scale(${s})" stroke="${col}" stroke-width="10">
<circle cx="0" cy="-260" r="70"/><path d="M-150 60 Q-150 -150 0 -150 Q150 -150 150 60"/></g>`;
const truck = (x, y, s = 1, col = '#9a9ca1') => `<g transform="translate(${x},${y}) scale(${s})" stroke="${col}" stroke-width="10">
<rect x="0" y="-150" width="110" height="120" rx="8"/><rect x="120" y="-200" width="300" height="170" rx="6"/>
<circle cx="50" cy="-10" r="26"/><circle cx="260" cy="-10" r="26"/><circle cx="370" cy="-10" r="26"/></g>`;
P.sk_owner_mid = sk(`${person(420, 1240, 1.6)}<rect x="210" y="1110" width="420" height="30" stroke="${INK}" stroke-width="10"/>${truck(640, 1240, 0.9)}`, 'สัมภาษณ์เจ้าของ · ภาพกลาง');
P.sk_owner_close = sk(`<g stroke="${RED}" stroke-width="12"><circle cx="540" cy="760" r="230"/><circle cx="470" cy="740" r="14" fill="${RED}"/><circle cx="610" cy="740" r="14" fill="${RED}"/>
<path d="M120 1240 Q120 1020 540 1020 Q960 1020 960 1240"/></g>`, 'สัมภาษณ์เจ้าของ · ภาพใกล้');
P.sk_owner_lens = sk(`<g stroke="${RED}" stroke-width="12"><circle cx="540" cy="760" r="230"/><circle cx="470" cy="740" r="14" fill="${RED}"/><circle cx="610" cy="740" r="14" fill="${RED}"/>
<path d="M450 850 Q540 920 630 850"/><path d="M120 1240 Q120 1020 540 1020 Q960 1020 960 1240"/></g>`, 'เจ้าของมองเลนส์');
P.sk_female = sk(`${person(400, 1240, 1.6)}<path d="M330 -40" /><rect x="190" y="1110" width="420" height="30" stroke="${INK}" stroke-width="10"/>${truck(620, 1240, 0.9)}`, 'สัมภาษณ์คนขับหัวลากหญิง ข้างรถ');
P.sk_female_drive = sk(`<rect x="140" y="560" width="800" height="560" rx="30" stroke="${INK}" stroke-width="12"/>
<line x1="220" y1="680" x2="460" y2="680" stroke="#9a9ca1" stroke-width="10" stroke-dasharray="40 30"/>
<circle cx="600" cy="960" r="130" stroke="${INK}" stroke-width="14"/>${person(640, 900, 0.7)}`, 'คนขับหัวลากหญิงขับจริง (ภาพเงียบ)');
P.sk_contest = sk(`<rect x="560" y="740" width="460" height="100" stroke="${INK}" stroke-width="10"/>
<text x="790" y="810" text-anchor="middle" font-family="Kanit" font-weight="700" font-size="46" fill="${INK}" stroke="none">DRIVER CONTEST</text>
${person(420, 1240, 1.2)}<rect x="360" y="1000" width="120" height="80" stroke="${RED}" stroke-width="8"/>${truck(560, 1240, 0.9)}`, 'ภาพวันแข่ง · ป้ายชื่อผู้เข้าแข่ง');
P.sk_service = sk(`<rect x="120" y="700" width="840" height="540" stroke="${INK}" stroke-width="12"/>
<text x="760" y="790" text-anchor="middle" font-family="Kanit" font-weight="800" font-size="64" fill="${RED}" stroke="none">ISUZU</text>
<rect x="200" y="850" width="380" height="390" stroke="#9a9ca1" stroke-width="10"/>${truck(240, 1230, 0.75, RED)}`, 'ศูนย์บริการอีซูซุ + FRR สตาร์ทเครื่อง');
P.sk_sign = sk(`<rect x="160" y="640" width="760" height="300" stroke="${RED}" stroke-width="14"/>
<text x="540" y="830" text-anchor="middle" font-family="Kanit" font-weight="800" font-size="80" fill="${INK}" stroke="none">MERMAID &amp; PRIME</text>
<line x1="360" y1="940" x2="360" y2="1240" stroke="${INK}" stroke-width="14"/><line x1="720" y1="940" x2="720" y2="1240" stroke="${INK}" stroke-width="14"/>`, 'ป้าย Mermaid &amp; Prime (ช็อต 1–2)');

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const [name, body] of Object.entries(P)) {
    await p.setContent(`<!doctype html><html><head><meta charset="utf-8">${base}</head><body>${body}</body></html>`);
    await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(120);
    await p.screenshot({ path: path.join(out, name + '.png'), omitBackground: true });
  }
  await b.close(); console.log('rendered', Object.keys(P).length);
})();
