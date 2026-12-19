// Draws the clean pages and every planted page of examples.json in headless WebKit (2 px per CSS px, 1280x800 CSS px).
// Writes pages/<id>.html (the planted page as it stands after the fault), pics/<id>-wrong.png and .json (its tagged screen),
// pics/<id>-right.(png|json) (the clean page of the same template, a hard link), labels/<id>.json (rule, fault, touched element names).
const fs = require('fs');
const path = require('path');
const { webkit } = require(process.env.LEAN_PLAYWRIGHT || 'playwright');
const extract = require('../extract.js');
const HERE = __dirname;
const PICS = path.join(HERE, 'pics'), PAGES = path.join(HERE, 'pages'), LABELS = path.join(HERE, 'labels');
[PICS, PAGES, LABELS].forEach((d) => fs.mkdirSync(d, { recursive: true }));

function plant(arg) {
  const rndSeed = arg.seed;
  let a = rndSeed >>> 0;
  const rnd = () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const R = (r) => [...document.querySelectorAll('[data-role~="' + r + '"]')];
  const touch = (e) => { e.dataset.touched = '1'; return e; };
  const hide = (e) => { if (e.parentElement) touch(e.parentElement); e.style.display = 'none'; };
  const fn = new Function('R', 'touch', 'hide', 'p', 'rnd', arg.js);
  return fn(R, touch, hide, arg.params, rnd);
}

(async () => {
  const examples = JSON.parse(fs.readFileSync(path.join(HERE, 'examples.json'), 'utf8'));
  const only = process.argv.slice(2);
  const browser = await webkit.launch({ headless: true });
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 2, colorScheme: 'light' });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  const shoot = async (file, name, planted) => {
    await page.goto('file://' + file);
    await page.evaluate(() => document.fonts.ready);
    let changed = null;
    if (planted) changed = await page.evaluate(plant, planted);
    await page.waitForTimeout(80);
    const screen = await page.evaluate(extract, { root: '.app', unit: 2 });
    const touched = screen._touched; delete screen._text; delete screen._scene_box; delete screen._touched;
    await (await page.$('#plate')).screenshot({ path: path.join(PICS, name + '.png') });
    fs.writeFileSync(path.join(PICS, name + '.json'), JSON.stringify(screen, null, 1));
    if (planted) fs.writeFileSync(path.join(PAGES, name.replace(/-wrong$/, '') + '.html'), '<!doctype html>' + (await page.evaluate(() => document.documentElement.outerHTML)));
    return { changed, touched, elements: screen.elements.length };
  };
  const templates = fs.readdirSync(path.join(HERE, 'templates')).filter((f) => f.endsWith('.html')).map((f) => f.slice(0, -5));
  const clean = {};
  for (const t of templates) clean[t] = await shoot(path.join(HERE, 'templates', t + '.html'), t + '-clean', null);
  const link = (from, to) => { try { fs.unlinkSync(to); } catch (e) { /* not there yet */ } fs.linkSync(from, to); };
  const log = {};
  for (const ex of examples) {
    if (only.length && !only.includes(ex.id)) continue;
    const r = await shoot(path.join(HERE, 'templates', ex.template + '.html'), ex.id + '-wrong', ex);
    link(path.join(PICS, ex.template + '-clean.png'), path.join(PICS, ex.id + '-right.png'));
    link(path.join(PICS, ex.template + '-clean.json'), path.join(PICS, ex.id + '-right.json'));
    const label = { id: ex.id, rule: ex.rule, fault: ex.fault, template: ex.template, params: ex.params, changed: r.changed, touched: r.touched };
    fs.writeFileSync(path.join(LABELS, ex.id + '.json'), JSON.stringify(label, null, 1));
    log[ex.id] = { changed: r.changed, touched: r.touched.length, elements: r.elements };
  }
  fs.writeFileSync(path.join(HERE, 'render-log.json'), JSON.stringify({ errors, clean, log }, null, 1));
  await browser.close();
  console.log('drawn', Object.keys(log).length, 'planted pages and', templates.length, 'clean pages; page errors', errors.length);
})().catch((e) => { console.error(e); process.exit(1); });
