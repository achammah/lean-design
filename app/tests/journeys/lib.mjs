// Shared helper for the journey tests J1 to J5. Headless WebKit only.
// Usage: PW=<playwright-core index.js> [FAULT=<name>] node tests/journeys/jN.mjs
// FAULT serves a patched COPY of src/app.js to the browser (see faults.mjs); src/ is never changed.
import { createRequire } from 'node:module';
import { FAULTS } from './faults.mjs';
const require = createRequire(import.meta.url);
const { webkit } = require(process.env.PW || 'playwright-core');
export const BASE = process.env.BASE || 'http://127.0.0.1:8485/';
export async function start(name) {
  const browser = await webkit.launch();
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 1000 } });
  const page = await ctx.newPage();
  const errs = [];
  page.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); });
  page.on('pageerror', (e) => errs.push(String(e)));
  const fault = process.env.FAULT || '';
  if (fault) {
    if (!FAULTS[fault]) throw new Error('unknown FAULT ' + fault);
    const [from, to] = FAULTS[fault];
    await ctx.route('**/src/app.js', async (route) => {
      const res = await route.fetch(); const body = await res.text();
      if (!body.includes(from)) throw new Error('fault target not in app.js: ' + from);
      await route.fulfill({ response: res, body: body.replace(from, to) });
    });
  }
  page.setDefaultTimeout(8000);
  let ok = 0, fails = 0;
  // A crash (a control that is missing, a timeout) is a failure of the journey: it ends with a RESULT line and exit 1.
  process.on('uncaughtException', async (e) => {
    console.log('FAIL crash |', String(e.message).split('\n')[0]);
    console.log(`RESULT: ${name} FAIL${fault ? ' (fault ' + fault + ')' : ''}, crashed after ${ok} checks passed`);
    process.exitCode = 1; await browser.close().catch(() => {}); process.exit(1);
  });
  const check = (label, cond, got) => { cond ? ok++ : fails++; console.log(cond ? 'PASS' : 'FAIL', label, '|', got); };
  const open = async (u) => { await page.goto(BASE + u, { waitUntil: 'load' }); await page.waitForSelector('#root .app'); };
  const finish = async () => {
    console.log('console errors:', errs.length, errs.slice(0, 3).join(' | '));
    if (errs.length) fails++;
    console.log(`RESULT: ${name} ${fails ? 'FAIL' : 'PASS'}${fault ? ' (fault ' + fault + ')' : ''}, ${ok} checks passed, ${fails} failed`);
    await browser.close(); process.exitCode = fails ? 1 : 0;
  };
  return { page, ctx, check, open, finish };
}
export const txt = async (page, sel) => (await page.locator(sel).first().innerText()).replace(/\s+/g, ' ').trim();
// Writes a note by the click path: Note button, kind, text, Add note. Returns nothing.
export async function addNote(page, id, { kind = 'Comment', text = '', neu = null } = {}) {
  await page.click(`[data-item="${id}"] [data-compose="${id}"]`);
  if (kind !== 'Comment') await page.click(`[data-box="${id}"] [data-kind="${kind}"]`);
  if (neu !== null) await page.fill(`[data-box="${id}"] [data-new]`, neu);
  if (text) await page.fill(`[data-box="${id}"] [data-txt]`, text);
  await page.click(`[data-add="${id}"]`);
}
// Id of the n-th rule shown in the list (never depends on a scene being drawn).
export const idAt = (page, i) => page.locator('.item').nth(i).getAttribute('data-item');
