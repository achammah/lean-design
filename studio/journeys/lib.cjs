// Shared parts of the journeys: the browser, the server of a run, the write guard and the checks.
// A journey enters by the first page and follows the click path of a person; it never types an address of an inner page.
const fs = require('fs'), os = require('os'), path = require('path'), net = require('net'), http = require('http');
const { spawn } = require('child_process');

const STUDIO = path.resolve(__dirname, '..');

// playwright-core with its WebKit. Set PLAYWRIGHT_CORE to its folder when it is not installed beside the studio.
function playwright() {
  for (const name of [process.env.PLAYWRIGHT_CORE, 'playwright-core', 'playwright'].filter(Boolean)) {
    try { return require(name); } catch (e) { /* the next name */ }
  }
  throw new Error('Cannot find module playwright-core: install it, or set PLAYWRIGHT_CORE to its folder');
}

function freePort() {
  return new Promise((ok, no) => { const s = net.createServer(); s.on('error', no); s.listen(0, '127.0.0.1', () => { const p = s.address().port; s.close(() => ok(p)); }); });
}

function get(url, ms = 4000) {
  return new Promise((ok) => { const r = http.get(url, { timeout: ms }, (res) => { let d = ''; res.on('data', (c) => { d += c; }); res.on('end', () => ok({ status: res.statusCode, body: d })); }); r.on('error', () => ok(null)); r.on('timeout', () => { r.destroy(); ok(null); }); });
}

// The server of a run: its own port and its own empty data folder, demo results in place of paid model calls.
// STUDIO_URL names a running server instead; the write guard below still holds there.
async function serve() {
  if (process.env.STUDIO_URL) return { base: process.env.STUDIO_URL.replace(/\/$/, ''), stop: async () => {} };
  const port = await freePort(), home = fs.mkdtempSync(path.join(os.tmpdir(), 'studio-journeys-'));
  const venv = path.join(STUDIO, '.venv', 'bin', 'python');
  const py = process.env.STUDIO_PYTHON || (fs.existsSync(venv) ? venv : 'python3');
  // the example library is local data that the repository does not ship: linked in, read only, when it is there
  const lib = path.join(STUDIO, 'data', 'examples');
  fs.mkdirSync(path.join(home, 'data'), { recursive: true });
  if (fs.existsSync(lib)) fs.symlinkSync(lib, path.join(home, 'data', 'examples'));
  const log = fs.openSync(path.join(home, 'server.log'), 'w');
  const child = spawn(py, ['-m', 'server'], { cwd: STUDIO, stdio: ['ignore', log, log], env: { ...process.env, PORT: String(port), PORT_STRICT: '1', STUDIO_HOME: home, LEAN_ENGINE: process.env.LEAN_ENGINE || 'fake' } });
  const base = 'http://127.0.0.1:' + port, t0 = Date.now(), limit = +(process.env.STUDIO_START_S || 240) * 1000;
  let up = false, gone = false; child.on('exit', () => { gone = true; });
  while (!up && !gone && Date.now() - t0 < limit) { const r = await get(base + '/api/health'); up = !!(r && r.status === 200); if (!up) await new Promise((ok) => setTimeout(ok, 1000)); }
  const stop = async () => { if (!gone) child.kill('SIGTERM'); await new Promise((ok) => setTimeout(ok, 500)); fs.rmSync(home, { recursive: true, force: true }); };
  if (!up) { const tail = fs.readFileSync(path.join(home, 'server.log'), 'utf8').slice(-600); await stop(); throw new Error('the server did not answer on ' + base + ' within ' + limit / 1000 + ' s: ' + tail); }
  return { base, stop };
}

function check(ok, what) { if (!ok) throw new Error(what); }

// One page for one journey. Every request that writes and is not on the journey's allow list is stopped and recorded.
async function page(browser, base, allow = []) {
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } }), p = await ctx.newPage();
  const errors = [], blocked = [];
  p.on('pageerror', (e) => errors.push(String(e).slice(0, 200)));
  await p.route('**/*', (route) => {
    const r = route.request(), u = r.url().replace(base, '');
    if (r.method() === 'GET' || r.method() === 'HEAD' || allow.some((a) => new RegExp(a).test(r.method() + ' ' + u))) return route.continue();
    blocked.push(r.method() + ' ' + u.slice(0, 80)); return route.abort();
  });
  p.setDefaultTimeout(+(process.env.JOURNEY_STEP_S || 120) * 1000);
  return { p, errors, blocked, close: () => ctx.close() };
}

// The first page, then the entry of the top menu with this name: the way a person reaches a screen.
async function enter(p, base, menu) {
  await p.goto(base + '/', { waitUntil: 'load' });
  if (!menu) return;
  const link = p.locator('a[data-at]').filter({ hasText: new RegExp('^\\s*' + menu + '\\s*$', 'i') }).first();
  await link.waitFor({ state: 'visible' }); await link.click();
}

// From the first page to one rule, the way a person does it: the menu, the search field, the rule's card.
async function openRule(p, base, words, id) {
  await enter(p, base, 'Rules');
  await p.waitForSelector('.wall a.rule3');
  const all = await p.$$eval('.wall a.rule3', (L) => L.length);
  await p.fill('input[type=search]', words);
  await p.waitForFunction((n) => { const L = document.querySelectorAll('.wall a.rule3'); return L.length > 0 && L.length < n; }, all);
  await p.click('.wall a.rule3[href="#/rules/' + id + '"]');
  await p.waitForSelector('.v0 [data-fig]');
  await p.waitForFunction(() => !document.querySelector('.filling'));
  return all;
}

module.exports = { STUDIO, playwright, serve, page, enter, openRule, check, get };
