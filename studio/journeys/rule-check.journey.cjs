// Change one figure of a rule and have the change checked against the other rules. Nothing is saved.
// The check is a proof over all rules: it can take minutes on a loaded machine.
const { openRule, check } = require('./lib.cjs');

module.exports = {
  title: 'A changed figure is checked against the other rules, and a clash names the rule it clashes with',
  allow: ['^POST /api/rules/check'],
  async run({ p, base }) {
    await openRule(p, base, 'targets', 'SPACE-6');
    const row = p.locator('.v0').filter({ hasText: /between two|apart/i }).first(), fig = row.locator('[data-fig]').first();
    const old = +(await fig.inputValue());
    check(old > 0, 'the space between two controls has no figure');
    check(await p.$eval('[data-check]', (b) => b.disabled), 'the check is offered before anything changed');
    await fig.fill(String(old + 2));
    await p.waitForFunction(() => !document.querySelector('[data-check]').disabled);
    await p.click('[data-check]');
    await p.waitForFunction(() => /Fits with|it fits|Clashes with|The check stops/.test(document.querySelector('form .state').textContent), null, { timeout: +(process.env.JOURNEY_PROOF_S || 900) * 1000 });
    const state = (await p.textContent('form .state')).trim();
    check(/Clashes with .*AFFORD-6/.test(state), 'a wider gap must clash with AFFORD-6, which holds the same figure; the page says: ' + state);
    const clash = (await p.textContent('.clash')).replace(/\s+/g, ' ').trim();
    check(/AFFORD-6/.test(clash) && /\d+ px/.test(clash), 'the clash card does not give the other rule and its figure: ' + clash.slice(0, 200));
  },
};
