// Round 2: rules not loaded wording, the Undo toast covers no button, one faint colour.
import { start, BASE } from './lib.mjs';
const t = await start('f9-round2'); const { page: p, check, ctx } = t;
await t.open(p, 'index.html'); await p.evaluate(() => localStorage.clear());
await t.seed(p, { notes: [{ n: 1, rule: 'HIER-1', kind: 'Update', text: 'why', neu: 'new words' }], seen: ['HIER-1'], seq: 1, last: '' });
const q = await ctx.newPage(); await q.route('**/data/rules.js', (r) => r.fulfill({ status: 404, body: 'no' }));
await q.goto(BASE + 'index.html', { waitUntil: 'load' }); await q.waitForTimeout(400);
await q.evaluate(() => { window.__w = null; navigator.clipboard.writeText = (s) => { window.__w = s; return Promise.resolve(); }; });
await q.click('.rail [data-copy]'); await q.waitForTimeout(150);
const w = await q.evaluate(() => window.__w) || '', side = await q.locator('.seenline').innerText();
check('rules not loaded: copy text does not say "no longer in the library"', !/no longer in the library/.test(w) && /rules not loaded/.test(w), w);
check('rules not loaded: the side line has no "Seen n of" without a total', !/Seen \d+ of\s*$/.test(side) && /not loaded/i.test(side), side);
// toast covers no button
await t.open(p, 'index.html'); await p.evaluate(() => localStorage.clear()); await t.open(p, 'index.html');
await t.addNote(p, 'HIER-1', 'one'); await p.locator('.rail [data-del]').first().click(); await p.waitForTimeout(400);
for (const [w1, h1] of [[1440, 1000], [1024, 800]]) {
  await p.setViewportSize({ width: w1, height: h1 }); await p.waitForTimeout(300);
  const r = await p.evaluate(() => { const T = document.querySelector('.toast.on').getBoundingClientRect(); const hits = [...document.querySelectorAll('button, a, input, summary')].filter((e) => { if (e.closest('.toast')) return false; const b = e.getBoundingClientRect(); return b.width && b.left < T.right && b.right > T.left && b.top < T.bottom && b.bottom > T.top; }).map((e) => e.textContent.trim().slice(0, 20) || e.tagName); return { toast: [Math.round(T.left), Math.round(T.top), Math.round(T.width)], hits }; });
  check(`the Undo toast covers no control at ${w1}`, r.hits.length === 0, r);
}
const col = await p.evaluate(() => [getComputedStyle(document.querySelector('.side .brand i')).color, getComputedStyle(document.querySelector('.seenline')).color]);
check('counts and labels share one colour', col[0] === col[1], col);
await t.finish();
