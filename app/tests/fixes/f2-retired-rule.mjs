// A stored note on a rule id the library no longer holds must not blank the page.
import { start } from './lib.mjs';
import { TOTAL } from '../expect.mjs';
const t = await start('f2-retired-rule'); const { page: p, check } = t;
await t.open(p, 'index.html');
await t.seed(p, { notes: [{ n: 1, rule: 'HIER-1', kind: 'Comment', text: 'kept wording', neu: '' }, { n: 2, rule: 'OLD-99', kind: 'Update', text: 'old reason words', neu: 'old new words' }], seen: ['HIER-1', 'OLD-99'], seq: 2, last: 'OLD-99' });
await t.open(p, 'index.html');
check(`Rules screen still lists ${TOTAL} rules`, (await p.locator('.item').count()) === TOTAL, String(await p.locator('.item').count()));
check('Rules rail lists both notes', (await p.locator('.rail .note').count()) === 2, String(await p.locator('.rail .note').count()));
await t.open(p, 'notes.html');
const txt = await p.locator('.np > .l').innerText();
check('Notes screen has the heading "Rules no longer in the library"', txt.includes('Rules no longer in the library'), txt.slice(0, 200).replace(/\n/g, ' / '));
check('the retired note shows its saved words', txt.includes('old reason words') && txt.includes('old new words') && txt.includes('OLD-99'), txt.replace(/\n/g, ' / ').slice(0, 300));
check('the known note is still shown', txt.includes('kept wording'), '');
await p.evaluate(() => { window.__w = null; navigator.clipboard.writeText = (s) => { window.__w = s; return Promise.resolve(); }; });
await p.click('.np .r [data-copy]'); await p.waitForTimeout(200);
const w = await p.evaluate(() => window.__w);
check('Copy all copies the retired note too', !!w && w.includes('OLD-99') && w.includes('old reason words') && w.includes('kept wording'), String(w).slice(0, 300));
await t.finish();
