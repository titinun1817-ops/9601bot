// Render overlay PNGs (1080x1920, transparent) for the Mermaid 9:16 draft.
// usage: node gfx/build.js <outdir>
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const out = process.argv[2] || 'gfx/out';
fs.mkdirSync(out, { recursive: true });

const RED = '#E3202A', INK = '#17181C', PAPER = '#F3F4F6', BLUE = '#1E6FD9';
const base = `
<link href="https://fonts.googleapis.com/css2?family=Kanit:wght@300;400;600;800&display=block" rel="stylesheet">
<style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;background:transparent;font-family:'Kanit',sans-serif;overflow:hidden}
.abs{position:absolute}
.sub{position:absolute;left:70px;right:70px;top:1330px;text-align:center}
.sub span{display:inline;font-size:50px;line-height:1.45;font-weight:600;color:#fff;
  background:rgba(23,24,28,.72);padding:6px 22px;border-radius:14px;
  -webkit-box-decoration-break:clone;box-decoration-break:clone}
.tag{position:absolute;right:40px;top:230px;font-size:26px;font-weight:400;color:#fff;
  background:rgba(227,32,42,.92);padding:6px 16px;border-radius:8px;letter-spacing:.5px}
.name{position:absolute;left:60px;top:1060px}
.name .n{display:inline-block;background:#fff;color:${INK};font-size:52px;font-weight:600;padding:10px 26px 6px;border-left:12px solid ${RED}}
.name .r{display:block;width:max-content;margin-top:8px;background:${INK};color:#fff;font-size:32px;font-weight:300;padding:8px 26px}
</style>`;

const pages = {};
const sub = (t) => `<div class="sub"><span>${t}</span></div>`;
const tag = `<div class="tag">ภาพ/เสียงจำลอง AI · ยังไม่ได้ถ่าย</div>`;

// --- subtitles (one PNG each) ---
const subs = {
  s_hook1: 'ก่อนออกทุกเที่ยว',
  o1: 'เมอร์เมดเราวิ่งงานขนส่งทุกวัน',
  o2: 'รถจอดเมื่อไหร่ ของลูกค้าก็ไปไม่ถึงเมื่อนั้น',
  o3: 'สิ่งที่ผมห่วงที่สุดก็คือ<br>รถต้องพร้อม คนขับต้องพร้อม ทุกเที่ยว',
  o4: 'ตั้งแต่วันที่ซื้อรถ จนถึงวันที่ต้องเข้าศูนย์<br>ต้องเปลี่ยนอะไหล่',
  o5: 'ทางสงวนไทยดูแลให้ต่อเนื่อง<br>ผมไม่ต้องไปวิ่งหาหลายที่',
  o6: 'เวลาที่เหลือก็เอาไปดูแลงานลูกค้าได้เต็มที่',
  o7: 'เราโตมาได้เพราะมีคนขับที่ดี มีรถที่พร้อม',
  o8: 'และมีพาร์ทเนอร์ที่อยู่ข้างๆ กันตลอดครับ',
  d1: 'อีซูซุตอบโจทย์ผมมากครับ<br>เพราะรถผมวิ่งทางไกล',
  d2: 'แล้วก็ประหยัดน้ำมัน',
  d3: 'ช่วยในการขับขี่ของผมได้ดีมากครับ<br>ทำให้ผมไม่เมื่อยเกินไป',
  d4: 'ไม่ต้องเหยียบเบรกบ่อยเกินไป',
  d5: 'ห้องโดยสารของอีซูซุก็กว้าง<br>ทำให้ผมพักผ่อนได้เพียงพอครับ',
  d6: 'งานที่ผมวิ่งทั่วไปก็จะเป็น<br>ขนม นม เนื้อ ทั่วไปครับ',
  d7: 'น้ำหนักบรรทุกอยู่ที่ 26 ตัน ถึง 27 ตัน',
  d8: 'เส้นทางส่งของทั่วประเทศไทย<br>เหนือ ใต้ อีสาน',
  d9: 'ขับรถต่อเที่ยวประมาณ<br>10 ชั่วโมง ถึง 16 ชั่วโมง ครับผม',
  f1: 'ขับหัวลากมาหลายปีค่ะ',
  f2: 'ปีนี้ได้มีโอกาสไปลงแข่ง<br>กับคนขับจากหลายบริษัท',
  f3: 'ได้เห็นว่าคนอื่นเขาดูแลรถกันยังไง',
  f4: 'กลับมาก็เอามาใช้กับรถของเราทุกวันค่ะ',
};
for (const [k, v] of Object.entries(subs)) pages['sub_' + k] = sub(v);

pages.tag_ai = tag;

// --- hook text (top zone) ---
pages.hook = `<div class="abs" style="left:0;right:0;top:300px;text-align:center">
  <div style="font-size:54px;font-weight:400;color:#fff;text-shadow:0 3px 14px rgba(0,0,0,.6)">ก่อนออกทุกเที่ยว</div>
  <div style="font-size:150px;font-weight:800;color:#fff;line-height:1.05;text-shadow:0 6px 24px rgba(0,0,0,.55)">เช็คทุกคัน</div>
</div>`;

// --- title over drone ---
pages.title = `<div class="abs" style="left:60px;right:60px;top:520px;background:rgba(255,255,255,.96);border-radius:28px;padding:60px 50px;text-align:center;box-shadow:0 20px 60px rgba(0,0,0,.3)">
  <div style="font-size:40px;font-weight:300;color:#555">บจก.</div>
  <div style="font-size:96px;font-weight:800;color:${INK};line-height:1.05">เมอร์เมด<br>โลจิสติกส์</div>
  <div style="font-size:70px;font-weight:300;color:${RED};margin:18px 0 10px">×</div>
  <div style="font-size:58px;font-weight:800;color:${RED};letter-spacing:1px;line-height:1.1">ISUZU<br>LIFE CYCLE SOLUTIONS</div>
</div>`;

// --- name tags ---
pages.name_owner = `<div class="name"><div class="n">คุณ (ชื่อเจ้าของ)</div><div class="r">เจ้าของ บจก.เมอร์เมดโลจิสติกส์</div></div>`;
pages.name_driver = `<div class="name"><div class="n">คุณ (ชื่อคนขับ)</div><div class="r">พนักงานขับรถ · เมอร์เมดโลจิสติกส์</div></div>`;
pages.name_female = `<div class="name"><div class="n">คุณ (ชื่อคนขับหญิง)</div><div class="r">พนักงานขับรถหัวลาก · เมอร์เมดโลจิสติกส์</div></div>`;

// --- LIFE CYCLE wheel (full frame), 5 states: 0 = none lit ... 4 = all lit ---
const nodes = ['ซื้อรถ', 'ดูแลรักษา', 'อะไหล่แท้', 'คนขับ'];
function wheel(lit) {
  const R = 300, cx = 540, cy = 960;
  const pos = [[0, -1], [1, 0], [0, 1], [-1, 0]];
  let items = '';
  nodes.forEach((t, i) => {
    const on = i < lit;
    const x = cx + pos[i][0] * R, y = cy + pos[i][1] * R;
    items += `<div class="abs" style="left:${x - 135}px;top:${y - 135}px;width:270px;height:270px;border-radius:50%;
      background:${on ? RED : '#fff'};color:${on ? '#fff' : INK};border:6px solid ${on ? RED : '#d5d7dc'};
      display:flex;align-items:center;justify-content:center;flex-direction:column;font-size:46px;font-weight:600;
      box-shadow:0 14px 40px rgba(0,0,0,${on ? .25 : .08})">
      <div style="font-size:30px;font-weight:300;opacity:.8">0${i + 1}</div>${t}</div>`;
  });
  return `<div class="abs" style="inset:0;background:${PAPER}"></div>
  <div class="abs" style="inset:0;background-image:linear-gradient(#0000000a 2px,transparent 2px),linear-gradient(90deg,#0000000a 2px,transparent 2px);background-size:90px 90px"></div>
  <div class="abs" style="left:0;right:0;top:250px;text-align:center">
    <div style="font-size:44px;font-weight:300;color:#555">ดูแลตลอดอายุการใช้งาน</div>
    <div style="font-size:72px;font-weight:800;color:${RED};line-height:1.1">ISUZU<br>LIFE CYCLE SOLUTIONS</div>
  </div>
  <svg class="abs" style="left:0;top:0" width="1080" height="1920"><circle cx="${cx}" cy="${cy}" r="${R}" fill="none" stroke="${RED}" stroke-width="8" stroke-dasharray="${lit >= 4 ? '0' : '18 16'}" opacity=".55"/></svg>
  <div class="abs" style="left:${cx - 110}px;top:${cy - 60}px;width:220px;text-align:center;font-size:34px;font-weight:600;color:${INK};line-height:1.2">อีซูซุ<br><span style="color:${BLUE}">สงวนไทย</span></div>
  ${items}
  <div class="abs" style="left:60px;right:60px;top:1420px;text-align:center;font-size:28px;color:#888">* หัวข้อในวงล้อรอยืนยันกับเอกสารทางการของอีซูซุ</div>`;
}
for (let i = 0; i <= 4; i++) pages['wheel' + i] = wheel(i);

// --- AI placeholder scenes (illustrated, full frame) ---
function scene(kind) {
  const isOwner = kind === 'owner';
  const sky = isOwner ? 'linear-gradient(180deg,#cfd8e3 0%,#e9edf2 55%,#b9c1cb 100%)' : 'linear-gradient(180deg,#8fb8e8 0%,#cfe3f7 55%,#c9c9c4 56%,#b4b4ae 100%)';
  const person = `<svg class="abs" style="left:290px;top:${isOwner ? 640 : 700}px" width="500" height="1300" viewBox="0 0 500 1300">
    <circle cx="250" cy="170" r="120" fill="#2a2c33"/>
    ${isOwner ? '' : '<path d="M140 150 Q250 -10 360 150 L370 260 Q250 220 130 260Z" fill="#1c1d22"/>'}
    <path d="M40 1300 L60 470 Q70 330 250 320 Q430 330 440 470 L460 1300Z" fill="${isOwner ? '#2f3a4d' : '#1f2a44'}"/>
    ${isOwner ? '<path d="M215 330 L250 520 L285 330Z" fill="#e9edf2"/><path d="M240 360 L260 360 L270 560 L250 600 L230 560Z" fill="#E3202A"/>' :
      '<path d="M60 600 L440 600 L440 640 L60 640Z" fill="#c8d43a" opacity=".9"/><path d="M60 900 L440 900 L440 940 L60 940Z" fill="#c8d43a" opacity=".9"/>'}
  </svg>`;
  const bg = isOwner
    ? `<div class="abs" style="left:80px;top:420px;width:920px;height:620px;border:14px solid #8c96a3;background:linear-gradient(180deg,#9cc4ee,#e8f1fb 60%,#bfc3c7 61%)"></div>
       <div class="abs" style="left:150px;top:820px;width:330px;height:150px;background:#fff;border-radius:10px"></div>
       <div class="abs" style="left:480px;top:830px;width:420px;height:140px;background:#3b8fd6;border-radius:6px"></div>
       <div class="abs" style="left:0;right:0;top:1500px;height:420px;background:#6b5644"></div>`
    : `<div class="abs" style="left:-120px;top:520px;width:760px;height:760px;background:#f4f4f2;border-radius:40px 40px 10px 10px;box-shadow:0 20px 40px rgba(0,0,0,.2)"></div>
       <div class="abs" style="left:-80px;top:600px;width:640px;height:260px;background:#26313f;border-radius:20px"></div>
       <div class="abs" style="left:560px;top:620px;width:700px;height:640px;background:#3d8fd8"></div>
       <div class="abs" style="left:-40px;top:1200px;width:200px;height:200px;border-radius:50%;background:#222"></div>`;
  return `<div class="abs" style="inset:0;background:${sky}"></div>${bg}${person}
  <div class="abs" style="inset:0;background:radial-gradient(ellipse at 50% 45%,transparent 40%,rgba(0,0,0,.45))"></div>
  <div class="abs" style="left:0;right:0;top:${isOwner ? 1150 : 1180}px;text-align:center;font-size:30px;color:#fff;opacity:.85">
    ${isOwner ? 'ช็อตสัมภาษณ์เจ้าของ · มีเดียม คลอสอัป · หน้าต่างเห็นลานรถ' : 'ช็อตคนขับหญิง · ยืนข้างหัวลาก · แสงเช้า'}</div>`;
}
pages.ai_owner = scene('owner');
pages.ai_female = scene('female');

// --- end card ---
pages.end = `<div class="abs" style="inset:0;background:#fff"></div>
<div class="abs" style="left:0;right:0;top:620px;text-align:center">
  <div style="font-size:92px;font-weight:800;color:${INK};line-height:1.05">เมอร์เมด<br>โลจิสติกส์</div>
  <div style="font-size:64px;font-weight:300;color:#999;margin:26px 0">×</div>
  <div style="font-size:104px;font-weight:800;line-height:1"><span style="color:${RED}">อีซูซุ</span> <span style="color:${BLUE}">สงวนไทย</span></div>
  <div style="width:140px;height:6px;background:${RED};margin:50px auto 34px"></div>
  <div style="font-size:44px;font-weight:600;color:${INK};letter-spacing:1px">ISUZU LIFE CYCLE SOLUTIONS</div>
</div>`;

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const [name, body] of Object.entries(pages)) {
    await p.setContent(`<!doctype html><html><head><meta charset="utf-8">${base}</head><body>${body}</body></html>`);
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(150);
    await p.screenshot({ path: path.join(out, name + '.png'), omitBackground: true });
  }
  await b.close();
  console.log('rendered', Object.keys(pages).length);
})();
