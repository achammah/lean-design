// Functionality defect 5: Edit cannot save an empty note.
import { start } from './lib.mjs';
const t = await start('f5-edit-empty'); const { page: p, check } = t;
await t.open(p, 'index.html'); await p.evaluate(() => localStorage.clear()); await t.open(p, 'index.html');
await t.addNote(p, 'HIER-1', 'keep me');
await t.open(p, 'notes.html');
await p.locator('[data-editn]').first().click(); await p.fill('[data-edit] [data-txt]', '   '); await p.click('[data-save]'); await p.waitForTimeout(150);
const s = await t.stored(p);
check('an empty edit is refused: the stored text is unchanged', s.notes[0].text === 'keep me', s.notes[0]);
check('the toast says Write the note first', (await p.locator('.toast').innerText()).includes('Write the note first'), await p.locator('.toast').innerText());
check('the edit form stays open', (await p.locator('[data-edit]').count()) === 1, '');
await t.finish();
