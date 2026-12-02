// Render svg/*.svg to print PDFs (306 x 306 mm, fonts embedded) and PNG previews,
// plus a shelf preview of all four grades. Run after `python3 build.py`.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const dir = __dirname;
const grades = ['small', 'medium', 'large', 'jumbo'];
const fonts = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500&family=Lora:ital,wght@0,400;0,500;0,600;1,400&display=swap">';
const page = (body, css = '') => `<!doctype html><html><head>${fonts}<style>@page{size:306mm 306mm;margin:0}html,body{margin:0}${css}</style></head><body>${body}</body></html>`;

(async () => {
  fs.mkdirSync(path.join(dir, 'pdf'), { recursive: true });
  fs.mkdirSync(path.join(dir, 'png'), { recursive: true });
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1157, height: 1157 }, deviceScaleFactor: 2 });
  const p = await ctx.newPage();
  const svgs = {};
  for (const g of grades) {
    const svg = fs.readFileSync(path.join(dir, 'svg', `mkg-tray-cover-${g}.svg`), 'utf8').replace(/<style>.*?<\/style>/s, '');
    svgs[g] = svg;
    await p.setContent(page(svg, 'svg{display:block;width:306mm;height:306mm}'), { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    await p.pdf({ path: path.join(dir, 'pdf', `mkg-tray-cover-${g}.pdf`), width: '306mm', height: '306mm', printBackground: true });
    await p.locator('svg').screenshot({ path: path.join(dir, 'png', `mkg-tray-cover-${g}.png`) });
  }
  // Shelf preview: four grades side by side, stacked two deep, slight film sheen.
  await p.setViewportSize({ width: 1600, height: 900 });
  const tile = g => `<div class="t">${svgs[g].replace(/width="306mm" height="306mm"/, '')}</div>`;
  const row = grades.map(tile).join('');
  await p.setContent(page(`<div class="shelf"><div class="row">${row}</div><div class="edge"></div><div class="row">${row}</div><div class="edge"></div></div>`,
    `body{background:#d9d7d4}.shelf{padding:40px 30px}.row{display:flex;gap:18px;justify-content:center}
     .t{width:360px;height:360px;border-radius:6px;overflow:hidden;box-shadow:0 6px 18px rgba(0,0,0,.18);position:relative}
     .t svg{width:100%;height:100%;display:block}
     .t:after{content:"";position:absolute;inset:0;background:linear-gradient(120deg,rgba(255,255,255,.28),rgba(255,255,255,0) 40%,rgba(255,255,255,.12) 70%,rgba(255,255,255,0))}
     .edge{height:22px;margin:10px 0 24px;background:#f4f4f2;border-bottom:4px solid #bdbab5;box-shadow:0 4px 8px rgba(0,0,0,.15)}`), { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(dir, 'png', 'mkg-tray-cover-shelf-preview.png'), fullPage: true });
  await browser.close();
  console.log('done');
})();
