// Visual checks, measured in the browser.
import { start } from './lib.mjs';
const t = await start('f7-visual'); const { page: p, check } = t;
const lum = (c) => { const [r, g, b] = c.match(/[\d.]+/g).slice(0, 3).map(Number).map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
const cr = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return +((x + 0.05) / (y + 0.05)).toFixed(2); };
await t.open(p, 'index.html'); await p.evaluate(() => localStorage.clear());
await t.seed(p, { notes: [{ n: 1, rule: 'HIER-1', kind: 'Comment', text: 'one', neu: '' }, { n: 2, rule: 'COLOR-3', kind: 'Update', text: 'why', neu: 'new words for it' }], seen: [], seq: 2, last: '' });
await t.open(p, 'notes.html');
await p.locator('[data-editn]').nth(1).click(); await p.waitForTimeout(100);
const css = (sel) => p.evaluate((s) => { const e = document.querySelector(s), c = getComputedStyle(e), r = e.getBoundingClientRect(); return { color: c.color, bg: c.backgroundColor, h: Math.round(r.height) }; }, sel);
let sv = await css('[data-save]');
check('V1 Save is the black solid button', sv.bg === 'rgb(29, 31, 37)' && sv.color === 'rgb(255, 255, 255)' && sv.h >= 30, sv);
let cn = await css('[data-cancel]'); check('V1 Cancel is readable (4.5:1)', cr(cn.color, 'rgb(255,255,255)') >= 4.5, cn);
await p.click('[data-cancel]'); const ed = await css('[data-editn]'); check('V1 Edit is readable (4.5:1)', cr(ed.color, 'rgb(255,255,255)') >= 4.5, ed);
const meta = await css('.side .brand i'); check('V3 faint text is 4.5:1 on white and on the current row', cr(meta.color, 'rgb(255,255,255)') >= 4.5 && cr(meta.color, 'rgb(236,237,239)') >= 4.5, [meta.color, cr(meta.color, 'rgb(236,237,239)')]);
const al = await p.evaluate(() => { const R = (s, i = 0) => document.querySelectorAll(s)[i].getBoundingClientRect(); return { brand: R('.side .brand').left + 20, seen: R('.seenline').left, bc: R('.side .brand i').right, nc: R('.nav:last-child .n').right, n0: (() => { const r = document.createRange(); r.selectNodeContents(document.querySelector('.nav')); return r.getBoundingClientRect().left; })() }; });
const lbl = await p.evaluate(() => { const r = document.createRange(); r.selectNodeContents(document.querySelector('.side .brand')); const a = r.getBoundingClientRect().left; r.selectNodeContents(document.querySelector('.seenline')); const b = r.getBoundingClientRect().left; r.selectNodeContents(document.querySelector('.nav')); const c = r.getBoundingClientRect().left; return { a, b, c }; });
check('V9 left text edge is one: brand, Seen line and group labels within 1 px', Math.abs(lbl.a - lbl.c) <= 1 && Math.abs(lbl.b - lbl.c) <= 1, lbl);
check('V9 right number edge is one: brand count and group counts within 1 px', Math.abs(al.bc - al.nc) <= 1, al);
const wd = await p.evaluate(() => { const e = document.querySelector('.np .note .words'); return [...e.children].map((c) => ({ h: Math.round(c.getBoundingClientRect().height), sc: c.scrollHeight, ch: c.clientHeight })); });
check('V4 Notes: old words box shows its whole text', wd.every((x) => x.sc <= x.ch), wd);
await p.evaluate(() => localStorage.clear()); await t.open(p, 'notes.html');
const nb = await p.evaluate(() => { const e = document.querySelector('.none'), r = document.createRange(); r.selectNodeContents(e.firstChild); const c = document.querySelector('.crumbs').getBoundingClientRect(); return { x: Math.round(r.getBoundingClientRect().left), crumbs: Math.round(c.left), copy: document.querySelector('.np [data-copy]').className, go: e.querySelector('a').className }; });
check('V7 Notes empty text sits at the crumbs edge', nb.x === nb.crumbs, nb);
check('V8 with no note Copy all is outlined and Go to the rules is solid', !/pri/.test(nb.copy) && /pri/.test(nb.go), nb);
await t.open(p, 'index.html');
check('V8 Rules rail: Copy all outlined with no note', !/pri/.test(await p.locator('.rail [data-copy]').getAttribute('class')), '');
await p.click('.search input'); const sf = await p.evaluate(() => { const c = getComputedStyle(document.querySelector('.search')); return { b: c.borderColor, o: c.outlineStyle + ' ' + c.outlineWidth }; });
check('V6 search box shows a focus ring', sf.o.startsWith('solid') && sf.b === 'rgb(59, 111, 245)', sf);
await p.click('[data-compose="COLOR-3"]'); await p.click('[data-box="COLOR-3"] [data-kind="Update"]'); await p.waitForTimeout(150);
const pr = await p.evaluate(() => { const o = document.querySelector('.notebox .old'), n = document.querySelector('.notebox [data-new]'), a = o.getBoundingClientRect(), b = n.getBoundingClientRect(); return { oldH: Math.round(a.height), newH: Math.round(b.height), newScroll: n.scrollHeight, newClient: n.clientHeight, oldScroll: o.scrollHeight, oldClient: o.clientHeight, oldColor: getComputedStyle(o).color, oldBg: getComputedStyle(o).backgroundColor }; });
check('V4 Update box: both boxes the same height and show their whole text', Math.abs(pr.oldH - pr.newH) <= 1 && pr.newScroll <= pr.newClient && pr.oldScroll <= pr.oldClient, pr);
check('V5 old words reach 4.5:1', cr(pr.oldColor, pr.oldBg) >= 4.5, [pr.oldColor, pr.oldBg, cr(pr.oldColor, pr.oldBg)]);
for (const w of [1024, 1152, 1280, 1440]) {
  await p.setViewportSize({ width: w, height: 900 }); await p.waitForTimeout(200);
  const m = await p.evaluate(() => { const it = document.querySelector('.item'), s = it.querySelector('.stage').getBoundingClientRect(), tx = it.querySelector('h3').getBoundingClientRect(), rail = document.querySelector('.rail').getBoundingClientRect(); const rg = document.createRange(); rg.selectNodeContents(it.querySelector('p')); return { textW: Math.round(tx.width), stageBottom: Math.round(s.bottom), textTop: Math.round(tx.top), stageRight: Math.round(s.right), textRight: Math.round(Math.max(...[...it.querySelectorAll('p,h3,dl,.acts')].map((e) => e.getBoundingClientRect().right))), railLeft: Math.round(rail.left), fs: parseFloat(getComputedStyle(it.querySelector('p')).fontSize) }; });
  check(`V2 at ${w} px the text keeps 45 characters (about ${Math.round(m.textW / (m.fs * 0.55))}) and clears the notes column`, m.textW / (m.fs * 0.55) >= 45 && m.textRight <= m.railLeft, m);
  if (w === 1280) { // two columns (the animation card beside the text) and the notes head on one line with nothing cut
    const g = await p.evaluate(() => { const it = document.querySelector('.item'), h = document.querySelector('.rail .head'), hb = h.getBoundingClientRect(); const rg = document.createRange(); rg.selectNodeContents(h.firstChild && h.firstChild.nodeType === 3 ? h.firstChild : h); const kids = [...h.children].map((c) => c.getBoundingClientRect()); const words = [...h.childNodes].filter((n) => n.nodeType === 3 && n.textContent.trim()).map((n) => { const r = document.createRange(); r.selectNodeContents(n); return r.getBoundingClientRect(); });
      return { tracks: getComputedStyle(it).gridTemplateColumns.split(' ').length, headH: Math.round(hb.height), clipped: h.scrollWidth > h.clientWidth, lineH: Math.max(...words.map((r) => Math.round(r.height)), ...kids.map((r) => Math.round(r.height))), centres: [...words, ...kids].map((r) => Math.round((r.top + r.bottom) / 2)), lastRight: Math.round(Math.max(...kids.map((r) => r.right))), headRight: Math.round(hb.right), texts: [h.textContent.replace(/\s+/g, ' ').trim()] }; });
    check('V2 at 1280 px the item has two columns and the notes head (Notes, Review, Copy all) is on one line with no cut text', g.tracks === 2 && !g.clipped && g.lineH <= 36 && Math.max(...g.centres) - Math.min(...g.centres) <= 12 && g.lastRight <= g.headRight - 8 && /Notes/.test(g.texts[0]) && /Review/.test(g.texts[0]) && /Copy all/.test(g.texts[0]), g);
  }
}
await t.finish();
