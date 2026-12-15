// J2: Change the wording of a rule.  PW=<playwright-core index.js> node tests/journeys/j2.mjs
import { start, txt, idAt } from './lib.mjs';
const { page, check, open, finish } = await start('J2');
await open('index.html');
const id = await idAt(page, 2);
const item = `[data-item="${id}"]`;
await page.locator(item).scrollIntoViewIfNeeded();
// J2.1 Full text
await page.click(`${item} summary`);
await page.waitForFunction((s) => document.querySelector(s + ' details').open && document.querySelector(s + ' details pre').textContent.length > 0, item, { timeout: 5000 }).catch(() => {});
const full = await page.locator(`${item} details pre`).innerText();
check('J2.1 Full text opens with the rule, the test and the examples in place', (await page.locator(`${item} details`).evaluate((d) => d.open)) && full.length > 300 && /test/i.test(full) && /wrong/i.test(full), `${full.length} characters`);
await page.click(`${item} summary`);
check('J2.1 Full text closes again', !(await page.locator(`${item} details`).evaluate((d) => d.open)) && !(await page.locator(`${item} details pre`).isVisible()), 'closed');
// J2.2 Update
await page.click(`[data-compose="${id}"]`);
await page.click(`[data-box="${id}"] [data-kind="Update"]`);
const today = await page.locator(`[data-box="${id}"] .old`).innerText();
const start0 = await page.locator(`[data-box="${id}"] [data-new]`).inputValue();
check('J2.2 "Rule today" shows the old words and "Your wording" starts from them', today.trim().length > 20 && start0.trim() === today.trim(), `${today.length} characters both`);
check('J2.2 the three labels are there', (await page.locator(`[data-box="${id}"] label`).allInnerTexts()).join() === 'Rule today,Your wording,Reason', 'labels');
await page.click(`[data-add="${id}"]`);
check('J2.2 nothing changed: refused with "Write the note first"', (await txt(page, '.toast')) === 'Write the note first' && (await page.locator('.rail .note').count()) === 0, await txt(page, '.toast'));
const neu = 'Journey two wording: one clear sentence replaces the old words.', reason = 'Too long today.';
await page.fill(`[data-box="${id}"] [data-new]`, neu);
await page.fill(`[data-box="${id}"] [data-txt]`, reason);
await page.click(`[data-add="${id}"]`);
const note = await txt(page, '.rail .note');
check('J2.2 the note in the column shows the new words', (await page.locator('.rail .note').count()) === 1 && note.includes(neu) && note.startsWith('Update'), note);
check('J2.2 the note shows the reason', note.includes(reason), note);
await finish();
