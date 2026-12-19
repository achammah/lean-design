// node journeys/run.cjs [name ...]   runs the journeys named, or all of them, in headless WebKit.
// The last lines give the counts ("3 passed", "1 failed"); the exit code is 1 when a journey fails.
const fs = require('fs'), path = require('path');
const { playwright, serve, page } = require('./lib.cjs');

(async () => {
  const all = fs.readdirSync(__dirname).filter((f) => f.endsWith('.journey.cjs')).map((f) => f.replace('.journey.cjs', '')).sort();
  const want = process.argv.slice(2), unknown = want.filter((n) => !all.includes(n));
  if (unknown.length) { console.log('No tests found for: ' + unknown.join(', ') + '. The journeys are: ' + all.join(', ')); process.exit(2); }
  const names = want.length ? want : all, shots = process.env.JOURNEY_SHOTS;
  const { webkit } = playwright(), server = await serve(), browser = await webkit.launch();
  let passed = 0; const failed = [];
  for (const name of names) {
    const j = require(path.join(__dirname, name + '.journey.cjs')), t0 = Date.now(), s = await page(browser, server.base, j.allow || []);
    try {
      await j.run({ p: s.p, base: server.base });
      if (s.blocked.length) throw new Error('a write outside the allow list was stopped: ' + s.blocked.join('; '));
      if (s.errors.length) throw new Error('the page threw: ' + s.errors.join('; '));
      if (shots) { fs.mkdirSync(shots, { recursive: true }); await s.p.screenshot({ path: path.join(shots, name + '.pass.png') }).catch(() => {}); }
      passed++; console.log('ok    ' + name + ' (' + Math.round((Date.now() - t0) / 1000) + ' s): ' + j.title);
    } catch (e) {
      failed.push(name); console.log('FAIL  ' + name + ' (' + Math.round((Date.now() - t0) / 1000) + ' s): ' + String(e.message || e).split('\n')[0].slice(0, 400) + ' | at ' + (await s.p.evaluate(() => location.hash).catch(() => '?')));
      if (shots) { fs.mkdirSync(shots, { recursive: true }); await s.p.screenshot({ path: path.join(shots, name + '.png') }).catch(() => {}); }
    }
    await s.close();
  }
  await browser.close(); await server.stop();
  if (passed) console.log(passed + ' passed');
  if (failed.length) console.log(failed.length + ' failed: ' + failed.join(', '));
  process.exit(failed.length ? 1 : 0);
})().catch((e) => { console.log('The journeys could not run: ' + String(e.message || e).slice(0, 600)); process.exit(2); });
