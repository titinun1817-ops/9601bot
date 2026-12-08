// measure.cjs <in.json> <out.json> : [{text,size,weight}] -> widths in px (Kanit, same as 9601 Cut)
const { chromium } = require('playwright');
const fs = require('fs');
const [IN, OUT] = process.argv.slice(2);
const items = JSON.parse(fs.readFileSync(IN, 'utf8'));
(async () => {
  const br = await chromium.launch();
  const pg = await br.newPage();
  await pg.setContent('<link href="https://fonts.googleapis.com/css2?family=Kanit:wght@300;400;500;600;700;800&display=block" rel="stylesheet"><div style="font-family:Kanit">ก</div>', { waitUntil: 'networkidle' });
  const w = await pg.evaluate(async (items) => {
    for (const wt of [300, 400, 500, 600, 700, 800]) await document.fonts.load(`${wt} 40px Kanit`, 'กA');
    const c = document.createElement('canvas').getContext('2d');
    return items.map(({ text, size, weight, ls }) => {
      c.font = `${weight} ${size}px "Kanit"`;
      if ('letterSpacing' in c) c.letterSpacing = (ls || 0) + 'px';
      return Math.max(...String(text).split('\n').map((l) => c.measureText(l.replace(/\*/g, '')).width));
    });
  }, items);
  fs.writeFileSync(OUT, JSON.stringify(w));
  await br.close();
})();
