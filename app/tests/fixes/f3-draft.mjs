// Functionality defect 3: a draft being typed survives a kind switch, a search and an Edit click on another note.
import { start } from './lib.mjs';
const t = await start('f3-draft'); const { page: p, check } = t;
await t.open(p, 'index.html'); await p.evaluate(() => localStorage.clear()); await t.open(p, 'index.html');
await p.click('[data-compose="HIER-1"]'); await p.fill('[data-box="HIER-1"] [data-txt]', 'typed comment draft');
await p.click('[data-box="HIER-1"] [data-kind="Challenge"]');
let v = await p.inputValue('[data-box="HIER-1"] [data-txt]');
check('a kind switch keeps the typed text', v === 'typed comment draft', v);
await p.fill('.search input', 'h'); await p.waitForTimeout(200);
v = await p.inputValue('[data-box="HIER-1"] [data-txt]').catch(() => 'MISSING');
check('a search keeps the typed text', v === 'typed comment draft', v);
await p.fill('.search input', ''); await p.waitForTimeout(100);
await p.click('[data-add="HIER-1"]'); await t.addNote(p, 'HIER-2', 'note two');
await t.open(p, 'notes.html');
await p.locator('[data-editn]').nth(0).click(); await p.fill('[data-edit] [data-txt]', 'draft A typed');
await p.locator('[data-editn]').first().click(); await p.waitForTimeout(100);
const vals = await p.locator('[data-edit] [data-txt]').evaluateAll((els) => els.map((e) => e.value));
check('Edit on another note keeps the first note\'s typed edit', vals.includes('draft A typed'), vals);
await t.finish();
