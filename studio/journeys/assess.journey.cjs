// From a picture to its assessment: choose a picture on the first page, wait for the result, open one change.
// The server of a run gives demo results, so no model is paid; the steps of the page are the real ones.
const fs = require('fs'), os = require('os'), path = require('path');
const { enter, check } = require('./lib.cjs');

module.exports = {
  title: 'A chosen picture is assessed, its changes are listed, and one change opens with its details',
  allow: ['^POST /api/assess'],
  async run({ p, base }) {
    await enter(p, base, 'Rules');
    await p.waitForSelector('.wall a.rule3');
    const shot = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'journey-shot-')), 'screen.png');
    await p.screenshot({ path: shot });
    await enter(p, base);
    await p.waitForSelector('#pick');
    const [chooser] = await Promise.all([p.waitForEvent('filechooser'), p.click('#pick')]);
    await chooser.setFiles(shot);
    await p.waitForFunction(() => /^#\/a\//.test(location.hash), null, { timeout: 300000 });
    await p.waitForSelector('.row2[data-c] button[data-open]', { timeout: 300000 });
    const rows = await p.$$eval('.row2[data-c]:not(.m)', (L) => L.length);
    check(rows > 0, 'the assessment lists no change');
    await p.hover('.row2[data-c]:not(.m) button[data-open]');
    await p.waitForFunction(() => document.querySelector('.stage2').classList.contains('lit2'));
    const hover = await p.evaluate(() => ({ lines: document.querySelectorAll('.flow path').length, blur: +getComputedStyle(document.querySelector('.soft2')).opacity }));
    check(hover.lines === 0 && hover.blur === 0, 'pointing at a change draws a line across the picture or blurs the screen (lines ' + hover.lines + ', blur ' + hover.blur + ')');
    const title = (await p.textContent('.row2[data-c]:not(.m) button[data-open] span')).trim();
    await p.click('.row2[data-c]:not(.m) button[data-open]');
    await p.waitForSelector('.deep');
    const deep = (await p.textContent('.deep')).replace(/\s+/g, ' ');
    check(deep.includes(title.slice(0, 20)), 'the opened panel does not show the change "' + title + '"');
    check(/[A-Z]+-\d+/.test(deep), 'the opened change names no rule');
    await p.waitForSelector('.proof li');
    const tie = await p.evaluate(() => ({ pins: [...document.querySelectorAll('.frames .pin3 em')].map((e) => e.textContent), rows: [...document.querySelectorAll('.proof li i')].map((e) => e.textContent), lines: document.querySelectorAll('.flow path').length, dark: +getComputedStyle(document.querySelector('.soft2')).opacity }));
    check(tie.pins.length > 0 && tie.pins.join() === tie.rows.join(), 'the numbers on the picture (' + tie.pins.join(' ') + ') are not the numbers of the list under it (' + tie.rows.join(' ') + ')');
    check(tie.lines === 0, 'a line crosses the picture while a change is open');
    check(tie.dark === 0, 'the rest of the screen is blurred while a change is open');
    fs.rmSync(path.dirname(shot), { recursive: true, force: true });
  },
};
