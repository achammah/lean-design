// J4: Review all notes and copy them.  PW=<playwright-core index.js> node tests/journeys/j4.mjs
import { start, txt, idAt, addNote } from './lib.mjs';
import { TOTAL } from '../expect.mjs';
const { page, check, open, finish } = await start('J4');
await open('index.html');
const a = await idAt(page, 0), b = await idAt(page, 1);
await addNote(page, a, { text: 'Journey four comment' });
const neu = 'Journey four new wording.';
await addNote(page, b, { kind: 'Update', neu, text: 'Journey four reason' });
const oldWords = await page.evaluate((id) => window.RULES_SRC[id].rule, b);
const version = await page.evaluate(() => window.RULES_VERSION || 'unknown');
// J4.1 Review
await page.click('.rail a[href="notes.html"]');
await page.waitForURL('**/notes.html'); await page.waitForSelector('.np');
check('J4.1 the count reads "2 on 2 rules"', (await txt(page, '.crumbs')).includes('2 on 2 rules'), await txt(page, '.crumbs'));
check('J4.1 notes are grouped by rule', (await page.locator('.grp').count()) === 2 && (await txt(page, '.grp .gh .id')).startsWith(a), (await page.locator('.grp .gh .id').allInnerTexts()).join(' | '));
const words = await txt(page, '.words');
check('J4.1 the update shows old and new words side by side', words.includes('Rule today') && words.includes('Your wording') && words.includes(neu), words.slice(0, 120));
const pre = await page.locator('.np aside pre').innerText();
check('J4.1 the text to copy is on the right', pre.includes('## ' + a) && pre.includes('## ' + b) && pre.includes('New words: ' + neu), pre.split('\n')[0]);
// J4.2 Edit and Remove
await page.locator('[data-editn]').first().click();
check('J4.2 Edit shows the note as fields with Save and Cancel', (await page.locator('[data-edit] textarea').count()) >= 1 && (await page.locator('[data-save]').count()) === 1 && (await page.locator('[data-cancel]').count()) === 1, 'fields');
await page.fill('[data-edit] [data-txt]', 'Journey four comment, edited');
await page.click('[data-save]');
const pre2 = await page.locator('.np aside pre').innerText();
check('J4.2 Save changes the note and the text to copy at once', (await txt(page, '.grp')).includes('edited') && pre2.includes('Comment: Journey four comment, edited'), pre2.split('\n').slice(0, 4).join(' / '));
await page.locator('[data-editn]').first().click(); await page.click('[data-cancel]');
check('J4.2 Cancel leaves the note as it was', (await page.locator('[data-edit]').count()) === 0 && (await txt(page, '.grp')).includes('edited'), 'closed');
// J4.3 Copy all (the second note stays until after the copy)
await page.click('.np aside [data-copy]');
await page.waitForFunction(() => document.querySelector('.np aside [data-copy]').textContent.includes('Copied') || document.querySelector('.toast').textContent.startsWith('Copy failed'), null, { timeout: 5000 }).catch(() => {});
const btn = await txt(page, '.np aside [data-copy]');
const toast = await txt(page, '.toast');
let clip = null; try { clip = await page.evaluate(() => navigator.clipboard.readText()); } catch (e) { clip = null; }
const src = clip !== null && clip.length ? 'clipboard' : 'the text the page handed to the clipboard (window.LAST_COPY; WebKit headless cannot read it back)';
const copied = clip !== null && clip.length ? clip : await page.evaluate(() => window.LAST_COPY);
console.log('NOTE J4.3 text read from ' + src);
const lines = copied.split('\n');
check('J4.3 the button says "Copied 2"', btn.includes('Copied 2'), btn + ' / ' + toast);
check('J4.3 the head line holds the count and the version of the rules', lines[0] === `Design rules: my notes. 2 notes on 2 rules. Rules version ${version}.`, lines[0]);
check('J4.3 one block per note: rule, kind, old words, new words, reason', copied.includes(`## ${a} `) && copied.includes('Kind: Comment') && copied.includes('Comment: Journey four comment, edited') && copied.includes(`## ${b} `) && copied.includes('Kind: Update') && copied.includes('Old words: ' + oldWords) && copied.includes('New words: ' + neu) && copied.includes('Reason: Journey four reason') && copied.split('\n\n').length === 3, `${copied.split('\n\n').length} parts`);
check('J4.3 the copy equals the text shown to select', copied.trim() === (await page.locator('.np aside pre').innerText()).trim(), `${copied.length} characters`);
// J4.2 Remove
await page.locator('.grp').nth(1).locator('[data-del]').click();
check('J4.2 Remove drops the note and the text to copy at once', (await page.locator('.grp').count()) === 1 && !(await page.locator('.np aside pre').innerText()).includes('## ' + b) && (await txt(page, '.crumbs')).includes('1 on 1 rules'), await txt(page, '.crumbs'));
await page.locator('[data-del]').first().click();
check('J4.1 with no note left: "No note yet" and the button "Go to the rules"', (await txt(page, '.none')).startsWith('No note yet') && (await txt(page, '.none .btn')) === 'Go to the rules', await txt(page, '.none'));
// J4.4 back to the rules at a rule: first leave one note, then the link "Open the rule"
await page.click('.none .btn'); await page.waitForSelector('#root .app');
await addNote(page, 'COLOR-3', { text: 'Journey four back link' });
await page.click('.rail a[href="notes.html"]'); await page.waitForURL('**/notes.html'); await page.waitForSelector('.np');
await page.click('.grp .gh a');
await page.waitForURL('**/index.html#open=COLOR-3'); await page.waitForSelector('[data-item="COLOR-3"]');
await page.waitForTimeout(400);
const geo = await page.evaluate(() => { const l = document.querySelector('.list').getBoundingClientRect(), i = document.querySelector('[data-item="COLOR-3"]').getBoundingClientRect(); return { d: i.top - l.top, box: !!document.querySelector('[data-item="COLOR-3"] [data-box]') }; });
check('J4.4 "Open the rule" lands on the Rules screen with the rule at the top and its note box', geo.d >= -4 && geo.d < 120 && geo.box, `distance from list top ${Math.round(geo.d)}px, box ${geo.box}`);
await page.goBack(); await page.waitForSelector('.np');
await page.click('.crumbs a');
await page.waitForURL('**/index.html'); await page.waitForSelector('#root .app .list');
check('J4.4 "Rules" in the path goes to the Rules screen', (await txt(page, '.crumbs')).startsWith('Rules') && (await page.locator('.item').count()) === TOTAL, await txt(page, '.crumbs'));
await finish();
