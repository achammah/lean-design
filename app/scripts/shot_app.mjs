// Usage: PW=<playwright-core index.js> node scripts/shot_polish.mjs   (headless WebKit only)
// Drives the app (index.html, notes.html) on all 198 rules and saves captures to shots/.
import { createRequire } from 'node:module';
import { mkdirSync } from 'node:fs';
const require = createRequire(import.meta.url);
const { webkit } = require(process.env.PW || 'playwright-core');
mkdirSync('shots', { recursive: true });
const B = process.env.BASE || 'http://127.0.0.1:8485/';
const W = +(process.argv[2] || 1440), HH = +(process.argv[3] || 1000), tag = process.argv[2] ? `-${W}` : '';
const b = await webkit.launch(); const ctx = await b.newContext({ viewport: { width: W, height: HH } }); const p = await ctx.newPage();
const errs = []; p.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); }); p.on('pageerror', (e) => errs.push(String(e)));
const go = async (u) => { await p.goto('about:blank'); const r = await p.goto(B + u, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(700); return r; };
const shot = (n) => p.screenshot({ path: `shots/${n}${tag}.png` });
let ok = 0, bad = 0; const check = (name, cond, got) => { cond ? ok++ : bad++; console.log(cond ? 'PASS' : 'FAIL', name, '|', got); };
let r = await go('index.html'); await p.evaluate(() => { localStorage.clear(); }); r = await go('index.html');
const n = await p.evaluate(() => ({ items: document.querySelectorAll('.item').length, heads: document.querySelectorAll('.list > .gh').length, scenes: document.querySelectorAll('.stage[data-stage]').length, ph: document.querySelectorAll('.stage.ph').length,
  overflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth, ms: window.LAST_RENDER_MS, sizes: [...new Set([...document.querySelectorAll('#root *')].filter((e) => e.children.length === 0 && e.textContent.trim() && !e.closest('.scene')).map((e) => Math.round(parseFloat(getComputedStyle(e).fontSize))))].sort((x, y) => x - y),
  weights: [...new Set([...document.querySelectorAll('#root *')].filter((e) => !e.closest('.scene')).map((e) => getComputedStyle(e).fontWeight))].sort() }));
check('all rules are loaded by group', [200, 304].includes(r.status()) && n.items === 198 && n.heads === 22 && n.scenes + n.ph === 198 && n.overflowX === 0, JSON.stringify(n));
check('the list renders within the budget of one interaction (100 ms)', n.ms <= 100, n.ms + ' ms');
await p.waitForTimeout(900); await shot('rules-loaded');
await p.click('[data-group="Colour"]'); await p.waitForTimeout(900);
check('a group click moves the list and marks the group', (await p.locator('.nav[aria-current="true"]').innerText()).startsWith('Colour'), (await p.locator('.nav[aria-current="true"]').innerText()).replace(/\n/g, ' ')); await shot('rules-colour');
await p.hover('[data-item="COLOR-3"] h3'); await p.waitForTimeout(3500);
check('a scene plays under the pointer and marks the rule seen', (await p.locator('[data-seen="COLOR-3"]').innerText()).includes('Seen'), await p.locator('.seenline').innerText());
await p.click('[data-item="COLOR-3"] summary'); await p.waitForTimeout(300);
check('the full text is filled when opened', (await p.locator('[data-item="COLOR-3"] details pre').innerText()).includes('Objective test'), (await p.locator('[data-item="COLOR-3"] details pre').innerText()).length + ' characters');
await p.click('[data-compose="COLOR-3"]'); await p.click('[data-kind="Update"]'); await p.fill('[data-new]', 'Keep the screen in ink and grey; colour marks the one line to act on.'); await p.fill('[data-txt]', 'Shorter.'); await p.waitForTimeout(250); await shot('rules-update');
await p.keyboard.press('Meta+Enter'); await p.waitForTimeout(300);
check('Command and Enter add the note', (await p.locator('.rail .note').count()) === 1, (await p.locator('.rail .note').innerText()).replace(/\n/g, ' / ').slice(0, 90));
await p.click('[data-compose="COLOR-5"]'); await p.keyboard.press('Escape'); await p.waitForTimeout(200);
check('Escape closes the note box', (await p.locator('[data-box]').count()) === 0, 'boxes open: ' + (await p.locator('[data-box]').count()));
await p.fill('.search input', 'contrast'); await p.waitForTimeout(300); const found = await p.locator('.item').count();
check('the search narrows the list', found > 0 && found < 198, (await p.locator('.crumbs').innerText()) + '; first head: ' + (await p.locator('.gh').first().innerText()).replace(/\n/g, ' ')); await shot('rules-search');
await p.fill('.search input', 'zzzz'); await p.waitForTimeout(200); check('no match offers a way back', (await p.locator('[data-clear]').count()) === 1, await p.locator('.none').innerText()); await p.click('[data-clear]');
await p.click('[data-filter="unseen"]'); await p.waitForTimeout(200); check('the filter Not seen leaves the rest', (await p.locator('.item').count()) === 197, (await p.locator('.item').count()) + ' rules'); await p.click('[data-filter="all"]');
await p.click('.rail [data-copy]'); await p.waitForTimeout(300); check('Copy all confirms on the button', (await p.locator('.rail [data-copy]').innerText()).includes('Copied 1'), await p.locator('.rail [data-copy]').innerText());
await p.click('.rail a[href="notes.html"]'); await p.waitForLoadState('load'); await p.waitForTimeout(500);
check('the Notes screen shows the note and the text to copy', (await p.locator('.grp').count()) === 1 && (await p.locator('.np pre').innerText()).includes('New words: Keep the screen in ink and grey'), await p.locator('.crumbs').innerText()); await shot('notes');
await go('notes.html#demo=1'); check('the Notes screen with three kinds of note', (await p.locator('.grp').count()) === 3 && (await p.locator('.words').count()) === 1, (await p.locator('.crumbs').innerText())); await shot('notes-demo');
await go('notes.html#state=empty'); check('the Notes screen with no note', (await p.locator('.none').count()) === 1, (await p.locator('.none').innerText()).slice(0, 40));
for (const s of ['loading', 'error']) { await go('index.html#state=' + s); check('state ' + s, (await p.locator(s === 'loading' ? '.skel' : '.err').count()) > 0, s); await shot('rules-' + s); }
console.log('console errors:', errs.length, errs.slice(0, 3).join(' | ')); console.log(`RESULT: ${bad === 0 && errs.length === 0 ? 'PASS' : 'FAIL'}, ${ok} checks passed, ${bad} failed`);
await b.close(); process.exit(bad === 0 && errs.length === 0 ? 0 : 1);
