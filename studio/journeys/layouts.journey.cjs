// The library of layouts: its levels, one layout opened, and the form for a new one (nothing is sent).
const { enter, check } = require('./lib.cjs');

module.exports = {
  title: 'A person browses the layouts by level and reaches the form for a new layout',
  allow: ['^POST /api/layout/draw'],   // the form draws the typed line as a preview; it stores nothing
  async run({ p, base }) {
    await enter(p, base, 'Layouts');
    await p.waitForSelector('button[data-lv]');
    const levels = await p.$$eval('button[data-lv]', (L) => L.map((b) => b.textContent.trim()));
    check(levels.length === 5 && levels.every((l) => /\d/.test(l)), 'the five levels do not show with their counts: ' + levels.join(' | '));
    await p.click('button[data-lv="organism"]');
    await p.waitForFunction(() => /#\/layouts\/organism/.test(location.hash) || document.querySelector('button[data-lv="organism"][aria-pressed="true"]'));
    await p.waitForFunction(() => document.querySelectorAll('button.draw3[data-t]').length > 5).catch(() => {});
    const shown = await p.$$eval('button.draw3[data-t]', (L) => L.length);
    check(shown > 5, 'the level of organisms shows ' + shown + ' layouts');
    await p.click('a[href="#/layouts/new"]');
    await p.waitForSelector('textarea[name="name"]');
    check(await p.$('[data-pic]'), 'the form for a new layout offers no reading from a picture');
  },
};
