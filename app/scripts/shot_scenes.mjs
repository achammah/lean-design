// Usage: PW=<playwright-core index.js> [BASE=file:///<folder that holds the pages>] node scripts/shot_scenes.mjs <folder, e.g. pilot> ID [ID ...]   (headless WebKit only)
// Opens mockups/<folder>/index.html, captures each scene in its wrong and its right state, and says whether the two pictures differ.
import { createRequire } from 'node:module';
import { mkdirSync, readFileSync } from 'node:fs';
const require = createRequire(import.meta.url);
const { webkit } = require(process.env.PW || 'playwright-core');
const [folder, ...ids] = process.argv.slice(2);
mkdirSync(`${folder}/shots`, { recursive: true });
const b = await webkit.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
const errs = []; p.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); }); p.on('pageerror', (e) => errs.push(String(e)));
const base = process.env.BASE || 'http://127.0.0.1:8485';
await p.goto(`${base}/${folder}/index.html`, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500);
let bad = 0;
for (const id of ids) {
  const el = p.locator(`[data-stage="${id}"]`);
  if (!(await el.count())) { bad++; console.log('FAIL', id, 'no stage on the page'); continue; }
  const pics = [];
  for (const s of ['wrong', 'right']) { await el.locator(`[data-set="${s}"]`).click(); await p.waitForTimeout(1100); const f = `${folder}/shots/${id}-${s}.png`; await el.screenshot({ path: f }); pics.push(readFileSync(f)); }
  const box = await el.locator('.scene > *').first().boundingBox(); const over = await el.evaluate((e) => { const s = e.querySelector('.scene'); return s.scrollWidth > s.clientWidth + 1 || s.scrollHeight > s.clientHeight + 1; });
  const same = pics[0].equals(pics[1]); if (same || over) bad++;
  console.log(same || over ? 'FAIL' : 'PASS', id, '| wrong and right differ:', !same, '| piece', Math.round(box.width) + 'x' + Math.round(box.height), '| overflows its stage:', over);
}
console.log('console errors:', errs.length, errs.slice(0, 3).join(' | '));
console.log(`RESULT: ${bad === 0 && errs.length === 0 ? 'PASS' : 'FAIL'}, ${ids.length} scenes captured, ${bad} failed`);
await b.close(); process.exit(bad === 0 && errs.length === 0 ? 0 : 1);
