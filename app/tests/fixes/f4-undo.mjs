// Functionality defect 4: Remove shows "Note removed" with an Undo button that restores the note.
import { start } from './lib.mjs';
const t = await start('f4-undo'); const { page: p, check } = t;
await t.open(p, 'index.html'); await p.evaluate(() => localStorage.clear()); await t.open(p, 'index.html');
await t.addNote(p, 'HIER-1', 'one'); await t.addNote(p, 'HIER-2', 'two'); await t.addNote(p, 'HIER-3', 'three');
await p.locator('.rail [data-del]').nth(1).click(); await p.waitForTimeout(150);
check('the toast says Note removed and has an Undo button', (await p.locator('.toast').innerText()).includes('Note removed') && (await p.locator('.toast button').count()) === 1, (await p.locator('.toast').innerText()).replace(/\n/g, ' '));
check('the note is gone', (await t.stored(p)).notes.length === 2, '');
await p.waitForTimeout(2600);
check('the Undo button is still there after 2.6 s (about 8 s)', (await p.locator('.toast.on button').count()) === 1, '');
await p.locator('.toast button').click(); await p.waitForTimeout(150);
const s = await t.stored(p);
check('Undo restores the note at its place', s.notes.length === 3 && s.notes[1].text === 'two', s.notes.map((n) => n.text));
check('the rail shows 3 notes again', (await p.locator('.rail .note').count()) === 3, '');
await t.finish();
