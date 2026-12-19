// J5: Come back later.  PW=<playwright-core index.js> node tests/journeys/j5.mjs
import { start, txt, idAt, addNote, BASE } from './lib.mjs';
import { TOTAL } from '../expect.mjs';
const { page, ctx, check, open, finish } = await start('J5');
await open('index.html');
const a = await idAt(page, 0);
const b = await page.locator('[data-gh="Colour"] + .item').getAttribute('data-item');   // the place ends in another group than the first
await addNote(page, a, { text: 'Journey five note' });
await page.click(`[data-item="${b}"] summary`);
await page.waitForSelector(`[data-seen="${b}"]:has-text("Seen")`, { timeout: 5000 });
await page.click('.nav[data-group="Colour"]');
await page.waitForFunction(() => { const l = document.querySelector('.list'), h = document.querySelector('[data-gh="Colour"]'); return Math.abs(h.getBoundingClientRect().top - l.getBoundingClientRect().top) < 6; });   // the smooth scroll has settled
await page.click(`[data-item="${b}"] [data-compose="${b}"]`);   // sets the place on rule b
await page.waitForFunction((g) => document.querySelector('.nav[aria-current="true"]').dataset.group === g, 'Colour');
const before = { seen: await txt(page, '.seenline'), notes: await txt(page, '.rail .notes'), count: await txt(page, '.rail .head .mark'), place: await txt(page, '.nav[aria-current="true"]') };
const bGroup = await page.evaluate((id) => window.RULES_SRC[id].group, b);
console.log('before closing:', JSON.stringify(before));
// the person closes the page and opens it again (new page in the same browser profile)
await page.close();
const p2 = await ctx.newPage();
const errs = []; p2.on('pageerror', (e) => errs.push(String(e)));
await p2.goto(BASE + 'index.html', { waitUntil: 'load' }); await p2.waitForSelector('#root .app');
const after = { seen: await txt(p2, '.seenline'), notes: await txt(p2, '.rail .notes'), count: await txt(p2, '.rail .head .mark'), place: await txt(p2, '.nav[aria-current="true"]') };
console.log('after reopening:', JSON.stringify(after));
check('J5.1 his note is still in the column', after.notes === before.notes && after.notes.includes('Journey five note') && after.count === '1', after.notes);
check(`J5.1 "Seen n of ${TOTAL}" is the same and not zero`, after.seen === before.seen && !after.seen.startsWith('Seen 0'), after.seen);
check('J5.1 the group where he stopped is marked', after.place === before.place && after.place.startsWith(bGroup), after.place);
await p2.click('[data-filter="unseen"]');
const rest = await p2.locator('.item').evaluateAll((els) => els.map((e) => e.dataset.item));
check('J5.1 "Not seen" gives the rest: not the rules he has seen', rest.length === TOTAL - +after.seen.match(/\d+/)[0] && !rest.includes(a) && !rest.includes(b), `${rest.length} left`);
await p2.click('[data-filter="noted"]');
check('J5.1 "With a note" still holds his noted rule', (await p2.locator('.item').evaluateAll((els) => els.map((e) => e.dataset.item))).join() === a, a);
check('J5.1 no error', errs.length === 0, errs.join('|') || 'none');
await finish();
