// Add a condition from the list of variables, and call a variable while typing the rule's words.
const { openRule, check } = require('./lib.cjs');

module.exports = {
  title: 'A person picks a variable from the searchable list, and the typing list offers variables by their words',
  async run({ p, base }) {
    await openRule(p, base, 'targets', 'SPACE-6');
    const before = await p.$$eval('.v0', (L) => L.length);
    await p.click('[data-more]');
    await p.waitForSelector('dialog.shelf0[open] .tile0');
    const tiles = await p.$$eval('.shelf0 .tile0', (L) => L.length);
    await p.fill('.shelf0 .find0 input', 'section');
    await p.waitForFunction((n) => { const L = document.querySelectorAll('.shelf0 .tile0'); return L.length > 0 && L.length < n; }, tiles);
    const name = (await p.textContent('.shelf0 .tile0:not(.in) b')).trim();
    await p.click('.shelf0 .tile0:not(.in)');
    await p.waitForFunction((n) => document.querySelectorAll('.v0').length === n + 1, before);
    const names = await p.$$eval('.v0 b', (L) => L.map((b) => b.textContent.trim()));
    check(names.includes(name), 'the picked variable "' + name + '" is not among the conditions: ' + names.join(' | '));
    if (await p.$('dialog.shelf0[open]')) await p.keyboard.press('Escape');
    await p.click('details.words0 summary');
    await p.evaluate(() => { const f = document.querySelector('[data-k="rule"]'); f.focus(); const r = document.createRange(); r.selectNodeContents(f); r.collapse(false); const s = getSelection(); s.removeAllRanges(); s.addRange(r); });
    await p.keyboard.type(' The gap', { delay: 30 });
    await p.waitForSelector('.sug0 [data-i]');
    const offers = await p.$$eval('.sug0 [data-i] b', (L) => L.map((b) => b.textContent.trim()));
    check(offers.some((o) => /gap|space/i.test(o)), 'typing "gap" offers no variable about a gap: ' + offers.slice(0, 6).join(' | '));
    await p.keyboard.press('Escape');
  },
};
