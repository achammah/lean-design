// Find a rule by its words, open it, read its conditions.
const { openRule, check } = require('./lib.cjs');

module.exports = {
  title: 'A person finds a rule by its words and reads its conditions as named figures',
  async run({ p, base }) {
    const all = await openRule(p, base, 'targets', 'SPACE-6');
    check(all > 100, 'the list of rules shows ' + all + ' rules');
    const rows = await p.$$eval('.v0', (L) => L.map((l) => ({ name: ((l.querySelector('b') || {}).textContent || '').trim(), fig: (l.querySelector('[data-fig]') || {}).value || '', drawn: !!l.querySelector('svg'), op: (l.querySelector('select') || {}).value || '' })));
    check(rows.length >= 5, 'the rule shows ' + rows.length + ' conditions');
    const coded = rows.filter((r) => r.name.length < 4 || /^[a-z]+[A-Z][A-Za-z]+$/.test(r.name));
    check(!coded.length, 'a condition shows a code name in place of words: ' + coded.map((r) => r.name).join(', '));
    check(rows.every((r) => r.drawn), 'a condition has no drawing of its kind');
    const gap = rows.find((r) => /between two|apart/i.test(r.name));
    check(gap && +gap.fig > 0, 'no condition gives the space between two controls: ' + rows.map((r) => r.name).join(' | '));
    check((await p.textContent('.head0 .lab0')).includes('SPACE-6'), 'the page does not name the rule');
    const add = await p.$eval('[data-more]', (b) => { const r = b.getBoundingClientRect(); return { seen: r.width > 0 && r.top >= 0 && r.bottom <= innerHeight, words: b.textContent.trim() }; });
    check(add.seen, 'the button that adds a condition ("' + add.words + '") is out of view when the rule opens');
  },
};
