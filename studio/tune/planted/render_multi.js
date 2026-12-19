// Draws the multi-fault pages of multi.json: pics-multi/<template>-n<level>.png and .json (tagged screen), and a label with the faults applied.
const fs = require('fs');
const path = require('path');
const { webkit } = require(process.env.LEAN_PLAYWRIGHT || 'playwright');
const extract = require('../extract.js');
const HERE = __dirname;
const OUT = path.join(HERE, 'pics-multi');
fs.mkdirSync(OUT, { recursive: true });
function plant(arg) {
  let a = arg.seed >>> 0;
  const rnd = () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const R = (r) => [...document.querySelectorAll('[data-role~="' + r + '"]')];
  const touch = (e) => { e.dataset.touched = '1'; return e; };
  const hide = (e) => { if (e.parentElement) touch(e.parentElement); e.style.display = 'none'; };
  try { return new Function('R', 'touch', 'hide', 'p', 'rnd', arg.js)(R, touch, hide, arg.params, rnd) || 0; } catch (e) { return -1; }
}
(async () => {
  const { levels, plan } = JSON.parse(fs.readFileSync(path.join(HERE, 'multi.json'), 'utf8'));
  const browser = await webkit.launch({ headless: true });
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2, colorScheme: 'light' });
  const page = await ctx.newPage();
  const labels = {};
  for (const { template, order } of plan) {
    for (const level of levels) {
      await page.goto('file://' + path.join(HERE, 'templates', template + '.html'));
      await page.evaluate(() => document.fonts.ready);
      const applied = [];
      for (const f of order) {
        if (applied.length >= level) break;
        const n = await page.evaluate(plant, f);
        if (n > 0) applied.push({ id: f.id, rule: f.rule, fault: f.fault, changed: n });
      }
      await page.waitForTimeout(80);
      const screen = await page.evaluate(extract, { root: '.app', unit: 2 });
      delete screen._text; delete screen._scene_box; delete screen._touched;
      const name = `${template}-n${level}`;
      await (await page.$('#plate')).screenshot({ path: path.join(OUT, name + '.png') });
      fs.writeFileSync(path.join(OUT, name + '.json'), JSON.stringify(screen, null, 1));
      labels[name] = { template, requested: level, applied: applied.length, faults: applied };
    }
  }
  fs.writeFileSync(path.join(OUT, 'labels.json'), JSON.stringify(labels, null, 1));
  await browser.close();
  console.log(Object.values(labels).map((l) => l.template + ':' + l.requested + '->' + l.applied).join(' '));
})().catch((e) => { console.error(e); process.exit(1); });
