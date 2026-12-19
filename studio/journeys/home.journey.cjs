// The first page: what a person meets before anything is assessed. It must hold with an empty data folder too.
const { enter, check } = require('./lib.cjs');

module.exports = {
  title: 'The first page offers a picture to assess, the menu and the logo',
  async run({ p, base }) {
    await enter(p, base);
    await p.waitForSelector('#pick');
    check(/Drop a screen/.test(await p.getAttribute('.home h1', 'aria-label')), 'the first page has no heading');
    const menu = await p.$$eval('a[data-at]', (L) => L.map((a) => a.textContent.trim()));
    for (const m of ['Assess', 'Rules', 'Layouts', 'Connect', 'Docs']) check(menu.includes(m), 'the menu lacks "' + m + '": ' + menu.join(', '));
    const logo = await p.$eval('a.logo', (a) => { const s = a.querySelector('svg, img'); return s ? s.getBoundingClientRect().width : 0; });
    check(logo > 12, 'the logo is not drawn (width ' + logo + ')');
    check(!(await p.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1)), 'the first page scrolls sideways');
  },
};
