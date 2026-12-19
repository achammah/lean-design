// J1: Go through the rules and note one.  PW=<playwright-core index.js> node tests/journeys/j1.mjs
import { start, txt, idAt } from './lib.mjs';
import { TOTAL, GROUPS } from '../expect.mjs';
const { page, check, open, finish } = await start('J1');
await open('index.html');
// J1.1 the page loads and the person moves the pointer on a rule
const nItems = await page.locator('.item').count();
check(`J1.1 the rules are listed with ${GROUPS} groups`, nItems === TOTAL && (await page.locator('.list > .gh').count()) === GROUPS && (await page.locator('.nav').count()) === GROUPS, `${nItems} rules`);
check('J1.1 the notes column is there and empty', (await page.locator('.rail').count()) === 1 && (await txt(page, '.rail .head .mark')) === '0', await txt(page, '.rail .head'));
const before = await txt(page, '.seenline');
const staged = page.locator('.item:has(.stage[data-stage])').first();
if (await staged.count()) {
  const id = await staged.getAttribute('data-item');
  await staged.locator('h3').scrollIntoViewIfNeeded(); await staged.locator('h3').hover();
  await page.waitForSelector(`[data-seen="${id}"]:has-text("Seen")`, { timeout: 10000 }).catch(() => {});
  const after = await txt(page, '.seenline');
  check('J1.1 hovering a rule with a scene marks it Seen and the count grows', (await txt(page, `[data-seen="${id}"]`)).includes('Seen') && after !== before, `${id}: ${before} -> ${after}`);
} else console.log('NOTE J1.1 no scene is drawn yet: the Seen mark by hover is not asserted');
// J1.2 a note on the first rule
const id = await idAt(page, 0);
const group = await page.locator(`[data-item="${id}"]`).evaluate((el) => { let p = el.previousElementSibling; while (p && !p.classList.contains('gh')) p = p.previousElementSibling; return p.dataset.gh; });
await page.click(`[data-compose="${id}"]`);
check('J1.2 the note box shows the three kinds', (await page.locator(`[data-box="${id}"] [data-kind]`).allInnerTexts()).join() === 'Comment,Challenge,Update', 'kinds');
await page.click(`[data-add="${id}"]`);
check('J1.2 an empty field is refused with "Write the note first"', (await txt(page, '.toast')) === 'Write the note first' && (await page.locator('.rail .note').count()) === 0, await txt(page, '.toast'));
const words = 'My first pass note on ' + id;
await page.fill(`[data-box="${id}"] [data-txt]`, words);
await page.click(`[data-add="${id}"]`);
check('J1.2 the note stands in the notes column', (await page.locator('.rail .note').count()) === 1 && (await txt(page, '.rail .note')).includes(words), await txt(page, '.rail .note'));
check('J1.2 the column count is 1', (await txt(page, '.rail .head .mark')) === '1', await txt(page, '.rail .head'));
check('J1.2 the Note button shows the count', (await txt(page, `[data-item="${id}"] [data-compose="${id}"]`)) === 'Note 1', await txt(page, `[data-item="${id}"] [data-compose="${id}"]`));
check('J1.2 the group gets a dot in the left list', (await page.locator(`.nav[data-group="${group}"] .dot`).count()) === 1, group);
// J1.3 a group in the left list
await page.click('.nav[data-group="Colour"]');
const top = await page.waitForFunction(() => { const l = document.querySelector('.list'), t = l.getBoundingClientRect().top; const h = document.querySelector('[data-gh="Colour"]'); return Math.abs(h.getBoundingClientRect().top - t) < 6 && document.querySelector('.nav[aria-current="true"]').dataset.group === 'Colour'; }, null, { timeout: 8000 }).then(() => true, () => false);
check('J1.3 the list moves to Colour at the top and the group is marked', top, await txt(page, '.nav[aria-current="true"]'));
await finish();
