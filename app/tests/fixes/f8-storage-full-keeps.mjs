// Round 2: after a failed save, the notes held on screen stay (and copy) through the next changes.
import { start } from './lib.mjs';
const t = await start('f8-storage-full-keeps'); const { page: p, check } = t;
await t.open(p, 'index.html'); await p.evaluate(() => localStorage.clear()); await t.open(p, 'index.html');
await t.addNote(p, 'HIER-1', 'stored note');
await p.evaluate(() => { window.__w = null; navigator.clipboard.writeText = (s) => { window.__w = s; return Promise.resolve(); }; window.__orig = Storage.prototype.setItem; Storage.prototype.setItem = function () { throw new Error('QuotaExceededError'); }; });
await t.addNote(p, 'HIER-2', 'not kept A'); await t.addNote(p, 'HIER-3', 'not kept B');
check('after two failed saves the rail still shows all 3 notes', (await p.locator('.rail .note').count()) === 3, String(await p.locator('.rail .note').count()));
await p.hover('[data-item="HIER-4"] h3'); await p.waitForTimeout(3600); // a Seen mark is a change too
await p.click('.rail [data-copy]'); await p.waitForTimeout(150);
const w = await p.evaluate(() => window.__w) || '';
check('Copy all holds all 3 notes', w.includes('stored note') && w.includes('not kept A') && w.includes('not kept B') && /3 notes/.test(w), w.split('\n')[0]);
await p.locator('.rail [data-del]').nth(1).click(); await p.waitForTimeout(100); await t.addNote(p, 'HIER-5', 'after removal');
const txt = await p.locator('.rail').innerText();
check('a note removed on screen stays removed; the others stay', !txt.includes('not kept A') && txt.includes('not kept B') && txt.includes('after removal') && txt.includes('stored note'), txt.replace(/\n/g, ' / '));
await p.evaluate(() => { Storage.prototype.setItem = window.__orig; });
await t.addNote(p, 'HIER-6', 'saved again'); await p.waitForTimeout(100);
const s = await t.stored(p);
check('once a save succeeds the held notes are written', s.notes.length === 4 && s.notes.some((n) => n.text === 'not kept B'), s.notes.map((n) => n.text));
await t.finish();
