// Shared helper for the fix checks. Headless WebKit, a fresh browser context per check, exit 1 on any failure.
// Usage: PW=<playwright-core index.js> node tests/fixes/<name>.mjs
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const PWP = process.env.PW || 'playwright-core';
const { webkit } = require(PWP);
export const BASE = process.env.BASE || 'http://127.0.0.1:8485/';
export const KEY = 'design-rules.state';
export async function start(name, viewport = { width: 1440, height: 1000 }) {
  const browser = await webkit.launch();
  const ctx = await browser.newContext({ viewport });
  const errs = []; const watch = (p) => { p.on('pageerror', (e) => errs.push(String(e))); p.setDefaultTimeout(6000); return p; };
  const page = watch(await ctx.newPage());
  let ok = 0, fails = 0;
  process.on('uncaughtException', async (e) => { console.log('FAIL crash |', String(e.message).split('\n')[0]); console.log(`RESULT: ${name} FAIL, crashed after ${ok} checks passed`); await browser.close().catch(() => {}); process.exit(1); });
  const check = (label, cond, got) => { cond ? ok++ : fails++; console.log(cond ? 'PASS' : 'FAIL', label, '|', typeof got === 'string' ? got : JSON.stringify(got)); };
  const open = async (p, u) => { await p.goto(BASE + u, { waitUntil: 'load' }); await p.waitForSelector('#root .app, #root .err'); };
  const newPage = async () => watch(await ctx.newPage());
  const stored = (p) => p.evaluate((k) => JSON.parse(localStorage.getItem(k) || 'null'), KEY);
  const seed = (p, obj) => p.evaluate(([k, v]) => localStorage.setItem(k, JSON.stringify(v)), [KEY, obj]);
  const addNote = async (p, id, text) => { await p.click(`[data-compose="${id}"]`); await p.fill(`[data-box="${id}"] [data-txt]`, text); await p.click(`[data-add="${id}"]`); await p.waitForTimeout(150); };
  const finish = async () => { console.log('page errors:', errs.length, errs.slice(0, 3).join(' | ')); if (errs.length) fails++; console.log(`RESULT: ${name} ${fails ? 'FAIL' : 'PASS'}, ${ok} checks passed, ${fails} failed`); await browser.close(); process.exit(fails ? 1 : 0); };
  return { ctx, page, newPage, check, open, stored, seed, addNote, finish, errs };
}
