// Functionality defect 1: two tabs must never overwrite each other's notes.
import { start } from './lib.mjs';
const t = await start('f1-two-tabs');
const { page: a, check } = t; const b = await t.newPage();
await t.open(a, 'index.html'); await a.evaluate(() => localStorage.clear()); await t.open(a, 'index.html'); await t.open(b, 'index.html');
await t.addNote(a, 'HIER-1', 'first wording'); await t.addNote(b, 'HIER-2', 'from tab B');
let s = await t.stored(a);
check('both tabs add: storage holds both notes', s && s.notes.length === 2 && new Set(s.notes.map((n) => n.n)).size === 2, s && s.notes.map((n) => [n.n, n.rule, n.text]));
await a.waitForTimeout(400);
check('tab A rail shows both notes without a reload (storage event)', (await a.locator('.rail .note').count()) === 2, String(await a.locator('.rail .note').count()));
// a draft being typed in A survives B's change
await a.click('[data-compose="HIER-3"]'); await a.fill('[data-box="HIER-3"] [data-txt]', 'draft in A');
await t.addNote(b, 'HIER-4', 'from B again'); await a.waitForTimeout(400);
check('a draft in tab A survives a note added in tab B', (await a.inputValue('[data-box="HIER-3"] [data-txt]').catch(() => 'MISSING')) === 'draft in A', await a.inputValue('[data-box="HIER-3"] [data-txt]').catch(() => 'MISSING'));
// Rules tab + Notes tab: edit in Notes, then add in Rules
const c = await t.newPage(); await t.open(c, 'notes.html');
await c.locator('[data-editn]').first().click(); await c.fill('[data-edit] [data-txt]', 'corrected wording in Notes tab'); await c.click('[data-save]');
await t.addNote(a, 'HIER-5', 'after the edit');
s = await t.stored(a);
check('an edit made in Notes is not reverted by an add in Rules', s.notes.some((n) => n.text === 'corrected wording in Notes tab') && s.notes.length === 4, s.notes.map((n) => [n.n, n.text]));
// remove in Notes, add in Rules (tab a has stale state)
await c.reload({ waitUntil: 'load' }); await c.waitForSelector('#root .app');
const before = (await t.stored(a)).notes.length;
await c.locator('[data-del]').first().click(); await c.waitForTimeout(150);
await t.addNote(a, 'HIER-6', 'after the remove');
s = await t.stored(a);
check('a note removed in Notes does not come back after an add in Rules', s.notes.length === before && s.notes.some((n) => n.text === 'after the remove'), { before, after: s.notes.length });
await t.finish();
