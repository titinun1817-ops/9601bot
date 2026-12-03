#!/usr/bin/env node
// 9601 Cut project CLI — keeps every clip as an editable project under video/projects/
//
//   node video/editor/tools/cut.cjs new <slug> [--name "ชื่อ"] [--ratio 9:16|16:9|1:1|4:5|3:4]
//   node video/editor/tools/cut.cjs list
//   node video/editor/tools/cut.cjs check  <project> [--fix]
//   node video/editor/tools/cut.cjs render <project> [--frames 1,3.5,7] [--note "what changed"]
//   node video/editor/tools/cut.cjs bundle <project>
//
// <project> = folder path, or any part of a folder name under video/projects/
'use strict';
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const EDITOR = path.resolve(__dirname, '..');
const ROOT = path.resolve(EDITOR, '..', 'projects');
const RATIOS = { '9:16': [1080, 1920], '16:9': [1920, 1080], '1:1': [1080, 1080], '4:5': [1080, 1350], '3:4': [1080, 1440] };

const argv = process.argv.slice(2);
const cmd = argv.shift();
const opt = (k, d) => { const i = argv.indexOf('--' + k); if (i < 0) return d; const v = argv[i + 1]; argv.splice(i, 2); return v; };
const flag = (k) => { const i = argv.indexOf('--' + k); if (i < 0) return false; argv.splice(i, 1); return true; };
const die = (m) => { console.error('✗ ' + m); process.exit(1); };
const today = () => new Date().toISOString().slice(0, 10);
const now = () => new Date().toISOString().slice(0, 16).replace('T', ' ');

function resolveProject(q) {
  if (!q) die('ระบุโปรเจกต์ (ชื่อโฟลเดอร์ หรือบางส่วนของชื่อ)');
  if (fs.existsSync(q) && fs.statSync(q).isDirectory()) return path.resolve(q);
  if (fs.existsSync(q) && q.endsWith('.json')) return path.dirname(path.resolve(q));
  const all = fs.existsSync(ROOT) ? fs.readdirSync(ROOT).filter((d) => fs.existsSync(path.join(ROOT, d, 'project.cutproj.json'))) : [];
  const hit = all.filter((d) => d.toLowerCase().includes(q.toLowerCase()));
  if (hit.length === 1) return path.join(ROOT, hit[0]);
  if (!hit.length) die(`ไม่พบโปรเจกต์ "${q}" (มี: ${all.join(', ') || '-'})`);
  die(`"${q}" ตรงหลายโปรเจกต์: ${hit.join(', ')}`);
}
const projFile = (dir) => path.join(dir, 'project.cutproj.json');
const load = (dir) => JSON.parse(fs.readFileSync(projFile(dir), 'utf8'));
const probe = (f) => { try { return +(+execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).toString().trim()).toFixed(3); } catch { return null; } };
const dur = (c) => (c.in != null && c.out != null ? (c.out - c.in) / (c.speed || 1) : +c.duration || 0);
const appendNote = (dir, line) => fs.appendFileSync(path.join(dir, 'NOTES.md'), `- ${now()} ${line}\n`);

function cmdNew() {
  const slug = (argv.shift() || '').replace(/[^\w\-ก-๙]+/g, '-').replace(/^-|-$/g, '');
  if (!slug) die('ใช้: new <slug> [--name "ชื่อ"] [--ratio 9:16]');
  const ratio = opt('ratio', '9:16'), name = opt('name', slug);
  if (!RATIOS[ratio]) die('ratio ต้องเป็น ' + Object.keys(RATIOS).join(' '));
  const dir = path.join(ROOT, `${today()}-${slug}`);
  if (fs.existsSync(dir)) die('มีโปรเจกต์นี้แล้ว: ' + dir);
  fs.mkdirSync(path.join(dir, 'media'), { recursive: true });
  fs.mkdirSync(path.join(dir, 'renders'), { recursive: true });
  const [width, height] = RATIOS[ratio];
  const proj = { format: 'cutproj', version: 1, name, width, height, fps: 30, background: '#000000', magnetic: true, media: [],
    tracks: [{ id: 'main', type: 'video', name: 'หลัก', clips: [] }, { id: 'text1', type: 'text', name: 'ข้อความ', clips: [] }, { id: 'bgm', type: 'audio', name: 'เพลง', clips: [] }] };
  fs.writeFileSync(projFile(dir), JSON.stringify(proj, null, 2) + '\n');
  fs.writeFileSync(path.join(dir, 'NOTES.md'), `# ${name}\n\nโจทย์: \n\nแหล่งฟุตเทจ / พรอมต์ที่ใช้เจน: \n\n## ประวัติ\n- ${now()} สร้างโปรเจกต์ (${ratio})\n`);
  console.log(dir);
}

function cmdList() {
  if (!fs.existsSync(ROOT)) return console.log('(ยังไม่มีโปรเจกต์)');
  const rows = fs.readdirSync(ROOT).filter((d) => fs.existsSync(path.join(ROOT, d, 'project.cutproj.json'))).sort();
  if (!rows.length) return console.log('(ยังไม่มีโปรเจกต์)');
  for (const d of rows) {
    const dir = path.join(ROOT, d); let p;
    try { p = load(dir); } catch (e) { console.log(`${d}  ⚠ อ่าน JSON ไม่ได้`); continue; }
    const D = Math.max(0, ...p.tracks.flatMap((t) => t.clips.map((c) => (+c.start || 0) + dur(c))));
    const texts = p.tracks.filter((t) => t.type === 'text').flatMap((t) => t.clips).filter((c) => c.kind !== 'shape').map((c) => c.text).slice(0, 3);
    const renders = fs.existsSync(path.join(dir, 'renders')) ? fs.readdirSync(path.join(dir, 'renders')).filter((f) => f.endsWith('.mp4')) : [];
    console.log(`${d}\n   "${p.name}" · ${p.width}x${p.height} · ${D.toFixed(1)} วิ · สื่อ ${p.media.length} · เรนเดอร์ ${renders.length}${texts.length ? '\n   ข้อความ: ' + texts.map((t) => JSON.stringify(t)).join(', ') : ''}`);
  }
}

function cmdCheck(fix) {
  const dir = resolveProject(argv.shift()); const p = load(dir); const probs = []; let changed = false;
  if (p.format !== 'cutproj' || !Array.isArray(p.tracks) || !Array.isArray(p.media)) probs.push('ไม่ใช่รูปแบบ cutproj');
  const ids = new Set();
  for (const m of p.media) {
    const f = path.join(dir, 'media', m.name);
    if (!fs.existsSync(f)) { probs.push(`ขาดไฟล์ media/${m.name}`); continue; }
    const size = fs.statSync(f).size; if (size > 90 * 1048576) probs.push(`media/${m.name} ใหญ่ ${(size / 1048576).toFixed(0)} MB (เกินที่ GitHub รับ ห้าม commit)`);
    if (m.type !== 'image') { const d = probe(f); if (d && Math.abs((m.duration || 0) - d) > 0.05) { if (fix) { m.duration = d; changed = true; } else probs.push(`media ${m.name} duration ${m.duration} ≠ จริง ${d} (ใช้ --fix)`); } }
  }
  for (const t of p.tracks) {
    if (!['video', 'text', 'audio'].includes(t.type)) probs.push(`แทร็ก ${t.id} type "${t.type}" ไม่รู้จัก`);
    const cs = t.clips.slice().sort((a, b) => a.start - b.start);
    cs.forEach((c, i) => {
      if (c.id) { if (ids.has(c.id)) probs.push(`id ซ้ำ ${c.id}`); ids.add(c.id); }
      if (t.type !== 'text') {
        const m = p.media.find((x) => x.id === c.media);
        if (!m) probs.push(`คลิป ${c.id} อ้าง media "${c.media}" ที่ไม่มี`);
        else if (m.duration && c.out != null && c.out > m.duration + 0.05) { if (fix) { c.out = m.duration; changed = true; } else probs.push(`คลิป ${c.id} out=${c.out} เกินความยาวไฟล์ ${m.duration}`); }
      } else if (c.kind !== 'shape' && typeof c.text !== 'string') probs.push(`คลิปข้อความ ${c.id} ไม่มี text`);
      if (i && cs[i - 1].start + dur(cs[i - 1]) > c.start + 1e-3) probs.push(`แทร็ก ${t.name || t.id}: คลิป ${cs[i - 1].id} ทับ ${c.id} (คลิปที่เล่นพร้อมกันต้องอยู่คนละแทร็ก)`);
      for (const [k, arr] of Object.entries(c.keys || {})) if (arr.some((x) => x.t < -1e-3 || x.t > dur(c) + 1e-3)) probs.push(`คลิป ${c.id} คีย์เฟรม ${k} อยู่นอกช่วงคลิป`);
    });
  }
  if (changed) fs.writeFileSync(projFile(dir), JSON.stringify(p, null, 2) + '\n');
  if (probs.length) { console.log(probs.map((x) => '✗ ' + x).join('\n')); process.exitCode = 1; } else console.log('✓ ' + path.basename(dir) + ' พร้อมเรนเดอร์' + (changed ? ' (แก้ duration แล้ว)' : ''));
}

async function cmdRender() {
  const frames = opt('frames', ''), note = opt('note', '');
  const dir = resolveProject(argv.shift()); const p = load(dir);
  const mediaFiles = p.media.map((m) => path.join(dir, 'media', m.name));
  const missing = mediaFiles.filter((f) => !fs.existsSync(f));
  if (missing.length) die('ขาดไฟล์: ' + missing.map((f) => path.relative(dir, f)).join(', '));
  const { chromium } = require('playwright');
  const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
  try {
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 }, acceptDownloads: true });
    const errs = []; page.on('pageerror', (e) => errs.push(e.message));
    await page.goto('file://' + path.join(EDITOR, 'index.html'));
    await page.setInputFiles('#fIn', [projFile(dir)]);
    await page.waitForTimeout(300);
    if (mediaFiles.length) await page.setInputFiles('#fIn', mediaFiles);
    const t0 = Date.now();
    while (Date.now() - t0 < 180000) { const m = await page.evaluate(() => window.cut.missing()); if (!m.length) break; await page.waitForTimeout(200); }
    const left = await page.evaluate(() => window.cut.missing()); if (left.length) throw new Error('เชื่อมไฟล์ไม่ได้: ' + left.join(', '));
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(500);
    await page.evaluate(() => window.cut.exportFast());
    const [dl] = await Promise.all([page.waitForEvent('download'), page.click('#modal a[download] button')]);
    const ext = path.extname(dl.suggestedFilename()) || '.mp4';
    const rdir = path.join(dir, 'renders'); fs.mkdirSync(rdir, { recursive: true });
    const n = fs.readdirSync(rdir).filter((f) => /^v\d+\./.test(f) && !f.endsWith('.png')).length + 1;
    const out = path.join(rdir, `v${n}${ext}`);
    await dl.saveAs(out);
    if (errs.length) console.warn('page errors:', errs.join(' | '));
    console.log(out);
    if (frames) {
      const ts = frames.split(',').map(Number).filter((x) => x >= 0);
      const tmp = ts.map((t, i) => { const f = path.join(rdir, `.f${i}.png`); execFileSync('ffmpeg', ['-loglevel', 'error', '-y', '-ss', String(t), '-i', out, '-frames:v', '1', '-vf', 'scale=360:-2', f]); return f; });
      const sheet = path.join(rdir, `v${n}-frames.png`);
      if (tmp.length === 1) fs.copyFileSync(tmp[0], sheet);
      else execFileSync('ffmpeg', ['-loglevel', 'error', '-y', ...tmp.flatMap((f) => ['-i', f]), '-filter_complex', `${tmp.map((_, i) => `[${i}:v]`).join('')}hstack=inputs=${tmp.length}`, sheet]);
      tmp.forEach((f) => fs.unlinkSync(f));
      console.log(sheet);
    }
    appendNote(dir, `เรนเดอร์ v${n}${note ? ' — ' + note : ''}`);
  } finally { await browser.close(); }
}

function cmdBundle() {
  const dir = resolveProject(argv.shift()); const name = path.basename(dir);
  const out = path.join(dir, 'renders', `${name}-edit-kit.zip`);
  const stage = fs.mkdtempSync(path.join(require('os').tmpdir(), 'cutkit-'));
  const kit = path.join(stage, name); fs.mkdirSync(kit);
  fs.cpSync(EDITOR, path.join(kit, 'editor'), { recursive: true, filter: (s) => !s.includes(path.join('editor', 'examples')) });
  fs.cpSync(projFile(dir), path.join(kit, 'project.cutproj.json'));
  if (fs.existsSync(path.join(dir, 'media'))) fs.cpSync(path.join(dir, 'media'), path.join(kit, 'media'), { recursive: true });
  fs.writeFileSync(path.join(kit, 'อ่านก่อน.txt'), 'วิธีแก้คลิปนี้\n1. เปิด editor/index.html ด้วย Google Chrome\n2. กด "เปิด" แล้วเลือก project.cutproj.json\n3. กด "เปิด" อีกครั้ง แล้วเลือกไฟล์ทั้งหมดในโฟลเดอร์ media\n4. แก้ตามต้องการ แล้วกด "ส่งออก"\n5. กด "บันทึกโปรเจกต์" ถ้าอยากส่งกลับให้ Claude แก้ต่อ\n');
  fs.mkdirSync(path.dirname(out), { recursive: true }); if (fs.existsSync(out)) fs.unlinkSync(out);
  execFileSync('zip', ['-qr', out, name], { cwd: stage });
  fs.rmSync(stage, { recursive: true, force: true });
  console.log(out);
}

(async () => {
  try {
    if (cmd === 'new') cmdNew();
    else if (cmd === 'list') cmdList();
    else if (cmd === 'check') cmdCheck(flag('fix'));
    else if (cmd === 'render') await cmdRender();
    else if (cmd === 'bundle') cmdBundle();
    else die('คำสั่ง: new | list | check | render | bundle  (ดูหัวไฟล์ cut.cjs)');
  } catch (e) { die(e.message || String(e)); }
})();
