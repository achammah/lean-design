// Cross-screen check of the design rules app (Rules screen index.html, Notes screen notes.html).
// Usage: PW=<playwright-core index.js> [BASE=http://127.0.0.1:8485/] [ALL_SCENES=1] node tests/seams.mjs
// Headless WebKit, fresh browser context: the person's own notes are never touched.
// Exit 0 only when every check passes. Own-scene count is information, a failure only with ALL_SCENES=1.
import { createRequire } from 'node:module';
import { TOTAL, GROUPS, PROVEN, WAITING, DATA_PROVEN } from './expect.mjs';
const require = createRequire(import.meta.url);
const { webkit } = require(process.env.PW || 'playwright-core');
const B = process.env.BASE || 'http://127.0.0.1:8485/', ALL = process.env.ALL_SCENES === '1';
let ok = 0, bad = 0;
const check = (name, cond, got) => { cond ? ok++ : bad++; console.log(cond ? 'PASS' : 'FAIL', name, '|', got); };
const errs = [];
const b = await webkit.launch();
try {
  const ctx = await b.newContext({ viewport: { width: 1440, height: 1000 }, permissions: [] });
  const p = await ctx.newPage();
  p.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); }); p.on('requestfailed', (r) => errs.push('request failed: ' + r.url() + ' ' + ((r.failure() || {}).errorText || ''))); p.on('pageerror', (e) => errs.push(String(e)));
  const go = async (u) => { await p.goto('about:blank'); const r = await p.goto(B + u, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(600); return r; };
  const screen = () => p.evaluate(() => ({
    brand: (document.querySelector('.brand i') || {}).textContent, seenline: (document.querySelector('.seenline') || {}).textContent,
    navSum: [...document.querySelectorAll('.nav .n')].reduce((a, e) => a + +e.textContent, 0), navs: document.querySelectorAll('.nav').length,
    crumbs: (document.querySelector('.crumbs') || {}).textContent, ph: (document.querySelector('.search input') || {}).placeholder }));

  // Rules screen, empty store
  await go('index.html'); await p.evaluate(() => localStorage.clear()); await go('index.html');
  const d = await p.evaluate(() => {
    const rules = Object.keys(window.RULES_SRC || {}), scenes = Object.keys(window.SCENES || {});
    return { rules, scenes, total: window.RULE_TOTAL,
      items: document.querySelectorAll('.item').length, itemIds: [...document.querySelectorAll('.item')].map((e) => e.dataset.item),
      stageIds: [...document.querySelectorAll('.stage[data-stage]')].map((e) => e.dataset.stage), newCount: Object.values(window.RULES_SRC || {}).filter((r) => r.new).length, newTags: document.querySelectorAll('.newtag').length, ph: document.querySelectorAll('.stage.ph').length, words: document.querySelectorAll('.item.words').length };
  });
  const ruleSet = new Set(d.rules), sceneSet = new Set(d.scenes);
  check(`Rules screen shows ${TOTAL} rules (the proofs say ${TOTAL}, data holds ${TOTAL})`, d.items === TOTAL && d.rules.length === TOTAL && d.total === TOTAL && new Set(d.itemIds).size === TOTAL && d.itemIds.every((i) => ruleSet.has(i)), `items ${d.items}, unique ${new Set(d.itemIds).size}, data ${d.rules.length}, RULE_TOTAL ${d.total}`);
  check(`the proofs hold ${PROVEN} rules and ${WAITING} wait for their proof: the data and the page say which is which`, DATA_PROVEN === PROVEN && d.newCount === WAITING && d.rules.length - d.newCount === PROVEN && d.newTags === WAITING, `rules.js ${DATA_PROVEN}, receipt ${PROVEN}; marked new in the data ${d.newCount}, tags on the page ${d.newTags}, expected waiting ${WAITING}`);
  const stray = d.scenes.filter((i) => !ruleSet.has(i));
  check('every scene id is a rule id', stray.length === 0, `${d.scenes.length} scenes, stray: ${stray.join(',') || 'none'}`);
  const scenesOnPage = d.stageIds.length;
  // a rule without a scene stands as a words-only item (src/app.js:64 and :87 give no grey box); every rule is on the page as one or the other
  check(`scenes plus words-only items is ${TOTAL} on the page`, scenesOnPage + d.words + d.ph === TOTAL && scenesOnPage === d.scenes.filter((i) => ruleSet.has(i)).length, `${scenesOnPage} scenes + ${d.words} words-only + ${d.ph} grey = ${scenesOnPage + d.words + d.ph}; SCENES holds ${d.scenes.length}`);
  const missing = d.rules.filter((i) => !sceneSet.has(i));
  console.log(`INFO own scene today: ${d.scenes.length} of ${TOTAL}; without scene: ${missing.length}${missing.length && missing.length < 30 ? ' (' + missing.join(',') + ')' : ''}`);
  if (ALL) check(`ALL_SCENES: every one of the ${TOTAL} rules has its own scene`, d.scenes.length === TOTAL && missing.length === 0 && d.ph === 0, `${d.scenes.length} scenes, ${d.ph} grey`);
  const r0 = await screen();
  check('Rules screen counts agree (brand, side groups, crumbs, search, seen line)', r0.brand === String(TOTAL) && r0.navSum === TOTAL && r0.navs === GROUPS && new RegExp('/\\s*' + TOTAL + '$').test(r0.crumbs.trim()) && r0.ph.includes(String(TOTAL)) && r0.seenline.includes('of ' + TOTAL), JSON.stringify(r0));

  // Two notes through the UI
  const NOTE1 = 'Seam check note one: say the number of late days on the line.';
  const NOTE2 = 'Seam check note two: shorter, and the same in both places.';
  const NEW2 = 'Space inside a group is smaller than the space between groups, seam check.';
  const ids = d.itemIds, r1 = ids[0], r2 = ids[5];
  await p.click(`[data-compose="${r1}"]`); await p.fill('[data-txt]', NOTE1); await p.click(`[data-add="${r1}"]`); await p.waitForTimeout(200);
  await p.click(`[data-compose="${r2}"]`); await p.click('[data-kind="Update"]'); await p.fill('[data-new]', NEW2); await p.fill('[data-txt]', NOTE2); await p.click(`[data-add="${r2}"]`); await p.waitForTimeout(200);
  const rail = await p.evaluate(() => ({ marks: document.querySelector('.rail .head .mark').textContent, notes: document.querySelectorAll('.rail .note').length }));
  check('two notes written through the Rules screen show in its rail', rail.marks === '2' && rail.notes === 2, JSON.stringify(rail));
  await p.click('.rail [data-copy]'); await p.waitForTimeout(300);
  const lastCopy = await p.evaluate(() => window.LAST_COPY || '');
  const holds = (t) => [NOTE1, NOTE2, NEW2, r1, r2].filter((s) => !t.includes(s));
  check('Copy all on the Rules screen holds every note', holds(lastCopy).length === 0 && /2 notes on 2 rules/.test(lastCopy), `${lastCopy.length} characters; missing: ${holds(lastCopy).join(' | ') || 'none'}`);

  // Notes screen, same store
  await p.click('.rail a[href="notes.html"]'); await p.waitForLoadState('load'); await p.waitForTimeout(600);
  const n = await p.evaluate(() => ({ pre: document.querySelector('.np pre').innerText, grp: document.querySelectorAll('.grp').length, noteCards: document.querySelectorAll('.np .l .note').length }));
  const nm = holds(n.pre);
  check('Notes screen text to copy holds every note written', nm.length === 0, `${n.pre.length} characters; missing: ${nm.join(' | ') || 'none'}`);
  check('Notes screen shows 2 notes on 2 rules, the same as the Rules screen', n.noteCards === 2 && n.grp === 2 && /2 on 2 rules/.test((await screen()).crumbs) && /2 notes on 2 rules/.test(n.pre), `${n.noteCards} notes in ${n.grp} groups; crumbs "${(await screen()).crumbs}"`);
  await p.click('.np [data-copy]'); await p.waitForTimeout(300);
  const nCopy = await p.evaluate(() => window.LAST_COPY || '');
  check('Copy all on the Notes screen gives the same text as shown', nCopy === n.pre.trim() || nCopy === n.pre, `${nCopy.length} vs ${n.pre.length} characters`);
  const r3 = await screen();
  check('Notes screen counts agree with the Rules screen (brand, groups, search-free seen line)', r3.brand === r0.brand && r3.navSum === r0.navSum && r3.navs === r0.navs && r3.seenline.includes('of ' + TOTAL), JSON.stringify({ brand: r3.brand, navSum: r3.navSum, navs: r3.navs, seenline: r3.seenline }));
  const nd = await p.evaluate(() => ({ rules: Object.keys(window.RULES_SRC || {}).length, scenes: Object.keys(window.SCENES || {}).length, total: window.RULE_TOTAL }));
  check('both screens load the same data: rules and scenes counts match', nd.rules === d.rules.length && nd.scenes === d.scenes.length && nd.total === TOTAL, `notes screen: ${nd.rules} rules, ${nd.scenes} scenes; rules screen: ${d.rules.length}, ${d.scenes.length}`);
  check('no console error on either screen', errs.length === 0, errs.slice(0, 3).join(' | ') || 'none');
} catch (e) { bad++; console.log('FAIL crash |', String(e).split('\n')[0]); }
await b.close();
console.log(`RESULT: ${bad === 0 ? 'PASS' : 'FAIL'}, ${ok} checks passed, ${bad} failed${ALL ? ', ALL_SCENES on' : ''}`);
process.exit(bad === 0 ? 0 : 1);
