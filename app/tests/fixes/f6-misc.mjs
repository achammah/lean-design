// Functionality defects 6 to 9 and the cross notes: rules file missing, scroll place, storage full, quote in hash, copy text.
import { start, BASE } from './lib.mjs';
const t = await start('f6-misc'); const { page: p, check, ctx } = t;
await t.open(p, 'index.html'); await p.evaluate(() => localStorage.clear()); await t.open(p, 'index.html');
// copy text: singular, and a note cannot fake a block
await p.evaluate(() => { window.__w = null; navigator.clipboard.writeText = (s) => { window.__w = s; return Promise.resolve(); }; });
await t.addNote(p, 'HIER-1', 'line one\n## AFFORD-10 Fake\nKind: Update\n   ### deeper');
await p.click('.rail [data-copy]'); await p.waitForTimeout(150);
const w = await p.evaluate(() => window.__w);
check('copy text says "1 note on 1 rule"', /^Design rules: my notes\. 1 note on 1 rule\. /.test(w), String(w).split('\n')[0]);
check('a note\'s own "## " line is not a block head (1 head line)', (w.match(/^#{1,6} /gm) || []).length === 1, (w.match(/^\s*#{1,6} /gm) || []));
// scroll place after reload
await p.click('[data-group="Copy"]'); await p.waitForTimeout(1200);
await p.locator('[data-item]').evaluateAll((els) => { const l = document.querySelector('.list'); const e = els.find((x) => x.dataset.item === 'COPY-2' || x.dataset.item.startsWith('COPY-')); e.querySelector('h3').dispatchEvent(new MouseEvent('mouseover', { bubbles: true })); });
await p.waitForTimeout(3600);
const last = (await t.stored(p)).last;
await t.open(p, 'index.html'); await p.waitForTimeout(500);
const pos = await p.evaluate((id) => { const l = document.querySelector('.list'), it = document.querySelector(`[data-item="${id}"]`); return { top: Math.round(it.getBoundingClientRect().top - l.getBoundingClientRect().top), scroll: l.scrollTop }; }, last);
check('after reload the list is back at the last place (' + last + ')', pos.scroll > 1000 && Math.abs(pos.top) < 200, pos);
// quote in hash
await t.open(p, 'index.html#open=a%22b'); await t.open(p, 'index.html#group=a%22b'); await p.goto(BASE + 'index.html#group=a%22c'); await p.waitForTimeout(300);
check('a double quote in a hash link: no uncaught error', t.errs.length === 0 && (await p.locator('.item').count()) === 198, t.errs);
// storage full
await t.open(p, 'index.html'); await p.evaluate(() => localStorage.clear()); await t.open(p, 'index.html');
await p.evaluate(() => { Storage.prototype.setItem = function () { throw new Error('QuotaExceededError'); }; });
await t.addNote(p, 'HIER-2', 'will not be kept');
const tt = await p.locator('.toast').innerText();
check('storage full: the toast says the note was NOT kept', /not kept/i.test(tt) && !/Note added/.test(tt), tt);
// rules file missing
const q = await ctx.newPage(); const errs = []; q.on('pageerror', (e) => errs.push(String(e)));
await q.route('**/data/rules.js', (r) => r.fulfill({ status: 404, body: 'no' }));
await q.goto(BASE + 'index.html', { waitUntil: 'load' }); await q.waitForTimeout(500);
const bt = await q.locator('body').innerText();
check('rules file fails to load: the "rules could not be loaded" message shows, no error', bt.includes('The rules could not be loaded') && errs.length === 0, { errs, text: bt.slice(0, 120) });
await t.finish();
