#!/usr/bin/env node
// สร้างไฟล์ .cutproj.json จากรายการช่วงที่ตัด เพื่อเปิดแก้ต่อใน 9601 Cut (video/editor/index.html)
//
// node video/editor/tools/cutproj.mjs out.cutproj.json [ตัวเลือก] ไฟล์:เริ่ม-จบ ...
//   --size 1080x1920        ขนาดวิดีโอ (ค่าเริ่มต้น 1080x1920)
//   --name "ชื่อ"           ชื่อโปรเจกต์
//   --music เพลง.mp3        ใส่เพลงพื้นหลังยาวเท่าวิดีโอ
//   --music-vol 0.4         ระดับเสียงเพลง
//   --text "0-2.5=ข้อความ"   ใส่ข้อความ (ใส่ซ้ำได้หลายอัน)
// ตัวอย่าง:
//   node cutproj.mjs out.cutproj.json --music bgm.mp3 --text "0-2=สวัสดี" a.mp4:1-4 b.mp4:2.5-6 a.mp4
import { execFileSync } from 'node:child_process';
import { writeFileSync } from 'node:fs';
import { basename } from 'node:path';

const args = process.argv.slice(2);
const out = args.shift();
if (!out || !out.endsWith('.json')) {
  console.error('ใช้: node cutproj.mjs out.cutproj.json [--size WxH] [--music f] [--text "s-e=ข้อความ"] file[:in-out] ...');
  process.exit(1);
}
let [width, height] = [1080, 1920], name = basename(out).replace(/\.cutproj\.json$|\.json$/, ''), music = null, musicVol = 0.4;
const texts = [], cuts = [];
while (args.length) {
  const a = args.shift();
  if (a === '--size') [width, height] = args.shift().split('x').map(Number);
  else if (a === '--name') name = args.shift();
  else if (a === '--music') music = args.shift();
  else if (a === '--music-vol') musicVol = Number(args.shift());
  else if (a === '--text') {
    const m = args.shift().match(/^([\d.]+)-([\d.]+)=(.*)$/s);
    if (!m) throw new Error('--text ต้องเป็นรูปแบบ "เริ่ม-จบ=ข้อความ"');
    texts.push({ start: +m[1], duration: +m[2] - +m[1], text: m[3] });
  } else {
    const m = a.match(/^(.*?)(?::([\d.]+)-([\d.]+))?$/);
    cuts.push({ file: m[1], in: m[2] != null ? +m[2] : null, out: m[3] != null ? +m[3] : null });
  }
}

const probe = (f) => {
  try {
    return +execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).toString().trim();
  } catch {
    return null;
  }
};
const media = new Map();
const mediaFor = (file, type) => {
  if (!media.has(file)) media.set(file, { id: 'm' + (media.size + 1), name: basename(file), type, duration: probe(file) });
  return media.get(file);
};

let t = 0;
const main = [];
for (const c of cuts) {
  const m = mediaFor(c.file, /\.(png|jpe?g|webp)$/i.test(c.file) ? 'image' : 'video');
  if (m.type === 'image') {
    const d = c.out != null ? c.out - (c.in ?? 0) : 3;
    main.push({ id: 'c' + (main.length + 1), media: m.id, start: t, duration: d });
    t += d;
  } else {
    const i = c.in ?? 0, o = c.out ?? m.duration ?? i + 5;
    main.push({ id: 'c' + (main.length + 1), media: m.id, start: +t.toFixed(3), in: i, out: o, speed: 1, volume: 1 });
    t += o - i;
  }
}
const tracks = [{ id: 'main', type: 'video', name: 'หลัก', clips: main }];
if (texts.length)
  tracks.push({
    id: 'subs', type: 'text', name: 'ข้อความ',
    clips: texts.map((x, i) => ({ id: 't' + (i + 1), ...x, style: { font: 'Kanit', size: 78, weight: 700, color: '#ffffff', stroke: '#000000', strokeWidth: 8 }, transform: { x: 0.5, y: 0.8 }, anim: 'pop' })),
  });
if (music) {
  const m = mediaFor(music, 'audio');
  tracks.push({ id: 'bgm', type: 'audio', name: 'เพลง', clips: [{ id: 'bgm1', media: m.id, start: 0, in: 0, out: Math.min(t, m.duration ?? t), volume: musicVol, fadeOut: 1 }] });
}
const proj = { format: 'cutproj', version: 1, name, width, height, fps: 30, background: '#000000', media: [...media.values()], tracks };
writeFileSync(out, JSON.stringify(proj, null, 2));
console.log(`เขียน ${out}: ${main.length} คลิป ยาว ${t.toFixed(2)} วิ`);
