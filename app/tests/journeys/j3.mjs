// J3: Find the rules on one subject.  PW=<playwright-core index.js> node tests/journeys/j3.mjs
import { start, txt, idAt, addNote } from './lib.mjs';
import { TOTAL } from '../expect.mjs';
const { page, check, open, finish } = await start('J3');
await open('index.html');
const total = await page.locator('.item').count();
// J3.1 search
const second = await idAt(page, 1);
const word = await idAt(page, 5);
await page.fill('.search input', word);
await page.waitForFunction((t) => document.querySelectorAll('.item').length < t, total, { timeout: 5000 }).catch(() => {});
const n = await page.locator('.item').count();
const crumbs = await txt(page, '.crumbs');
check(`J3.1 the list narrows and the head counts "n of ${TOTAL}"`, n > 0 && n < total && (await page.locator(`[data-item="${word}"]`).count()) === 1 && crumbs.includes(`${n} of ${TOTAL}`), `${n} items; ${crumbs}`);
const texts = await page.locator('.item').allInnerTexts();
check('J3.1 every rule shown matches the word (the id of one rule)', texts.every((t) => t.toLowerCase().includes(word.toLowerCase())), `${texts.length} checked`);
await page.fill('.search input', 'zzzzqq');
check('J3.1 no match says "No rule matches" with "Show all rules"', (await page.locator('.item').count()) === 0 && (await txt(page, '.none')).startsWith('No rule matches') && (await txt(page, '[data-clear]')) === 'Show all rules', await txt(page, '.none'));
await page.click('[data-clear]');
check('J3.1 "Show all rules" brings every rule back', (await page.locator('.item').count()) === total, `${await page.locator('.item').count()} rules`);
// J3.2 filters: one noted rule (note by click path), one seen rule (open Full text)
await addNote(page, second, { text: 'Journey three note' });
const noted = second;
await page.click(`[data-item="${await idAt(page, 3)}"] summary`);
const seenId = await idAt(page, 3);
await page.waitForSelector(`[data-seen="${seenId}"]:has-text("Seen")`, { timeout: 5000 });
await page.click('[data-filter="noted"]');
const only = await page.locator('.item').evaluateAll((els) => els.map((e) => e.dataset.item));
check('J3.2 "With a note" is marked and lists only the noted rule', (await page.getAttribute('[data-filter="noted"]', 'aria-pressed')) === 'true' && only.join() === noted, only.join());
await page.click('[data-filter="unseen"]');
const rest = await page.locator('.item').evaluateAll((els) => els.map((e) => e.dataset.item));
const seenCount = await page.evaluate(() => JSON.parse(localStorage.getItem('design-rules.state')).seen.length);
check('J3.2 "Not seen" is marked and leaves out exactly the seen rules', (await page.getAttribute('[data-filter="unseen"]', 'aria-pressed')) === 'true' && rest.length === total - seenCount && !rest.includes(seenId) && !rest.includes(noted), `${rest.length} left of ${total}, ${seenCount} seen`);
await page.click('[data-filter="all"]');
check('J3.2 "All" shows every rule again', (await page.locator('.item').count()) === total, 'all');
await finish();
