// Write a new rule in plain words: the page names each figure it understood by the variable it matches.
// This step calls the reading model once for the sentence (a few cents at most).
const { enter, check } = require('./lib.cjs');

module.exports = {
  title: 'A new rule typed in plain words is read back with its figure tied to a known variable',
  allow: ['^POST /api/rules/draft'],
  async run({ p, base }) {
    await enter(p, base, 'Rules');
    await p.waitForSelector('.wall a.rule3');
    await p.click('a[href="#/rules/new"]');
    await p.waitForSelector('textarea[name="rule"]');
    check((await p.textContent('.lims9')).trim().length > 20, 'the empty page gives no line on how to write a rule');
    await p.click('textarea[name="rule"]');
    await p.keyboard.type('Two buttons side by side stand at least 6 px apart', { delay: 15 });
    await p.waitForFunction(() => document.querySelectorAll('.lims9 span').length > 0, null, { timeout: 180000 });
    const first = await p.$$eval('.lims9 span small', (L) => L.map((x) => x.textContent.trim()));
    check(!first.some((s) => /^a new measure$/.test(s)) || first.some((s) => /as in|measures the/.test(s)), 'the page calls the figure "a new measure" before the reading has answered');
    await p.waitForFunction(() => [...document.querySelectorAll('.lims9 span small')].some((x) => /as in [A-Z]+-\d+|measures the|^a new measure$/.test(x.textContent.trim())), null, { timeout: 180000 });
    const said = await p.$$eval('.lims9 span', (L) => L.map((x) => x.textContent.replace(/\s+/g, ' ').trim()));
    check(said.some((s) => /6 px/.test(s) && /as in (SPACE-6|AFFORD-6)/.test(s)), 'the figure "6 px" is not tied to the known space between two controls (SPACE-6 or AFFORD-6): ' + said.join(' | '));
    await p.waitForFunction(() => /fits|clash|meet/i.test((document.querySelector('.go3 .state, .state') || {}).textContent || ''), null, { timeout: 240000 }).catch(() => {});
  },
};
