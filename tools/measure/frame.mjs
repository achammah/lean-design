#!/usr/bin/env node
// Lean Design frame check. Opens a page in headless WebKit at each window size and checks its frame:
// the app fills the window, the menu stays in place, an overview does not scroll, nothing is cut, no card is mostly empty.
// Usage: node frame.mjs <page.html> [--kind overview|document] [--sizes 1280x720,1440x900,1920x1080]
// Env: LEAN_PLAYWRIGHT = module to import (default 'playwright-core').
// Exit: 0 all pass, 1 at least one check fails, 2 bad arguments, 3 browser or module missing / page error.
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

function fail(code, msg) { console.error('frame: ' + msg); process.exit(code); }
const argv = process.argv.slice(2);
const a = { kind: 'overview', sizes: '1280x720,1440x900,1920x1080' };
const rest = [];
for (let i = 0; i < argv.length; i++) {
  if (argv[i] === '--kind') a.kind = argv[++i];
  else if (argv[i] === '--sizes') a.sizes = argv[++i];
  else rest.push(argv[i]);
}
if (!rest[0] || !['overview', 'document'].includes(a.kind)) fail(2, 'usage: node frame.mjs <page.html> [--kind overview|document] [--sizes 1280x720,1440x900,1920x1080]');
const sizes = a.sizes.split(',').map(s => s.split('x').map(n => parseInt(n, 10)));
if (sizes.some(s => s.length !== 2 || !s.every(Number.isFinite))) fail(2, 'sizes must look like 1280x720,1440x900');
const pagePath = path.resolve(rest[0]);
if (!fs.existsSync(pagePath)) fail(2, 'page not found: ' + pagePath);

let engine;
try {
  const mod = await import(process.env.LEAN_PLAYWRIGHT ? pathToFileURL(path.resolve(process.env.LEAN_PLAYWRIGHT)).href : 'playwright-core');
  engine = mod.webkit || mod.default?.webkit;
  if (!engine) throw new Error('module has no webkit');
} catch (e) { fail(3, 'cannot load the browser module (' + e.message + '). Set LEAN_PLAYWRIGHT.'); }
let browser;
try { browser = await engine.launch({ headless: true }); } catch (e) { fail(3, 'cannot start WebKit: ' + e.message); }

// Runs inside the page. Returns the faults of one window size.
function probe(kind) {
  const W = innerWidth, H = innerHeight, out = [];
  const name = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.') : '');
  const shown = el => { const r = el.getBoundingClientRect(), s = getComputedStyle(el); return r.width > 1 && r.height > 1 && s.visibility !== 'hidden' && s.display !== 'none' && parseFloat(s.opacity) > 0.05; };
  const all = [...document.body.querySelectorAll('*')].filter(shown);
  const solid = el => { for (let e = el; e && e !== document.documentElement; e = e.parentElement) { const c = getComputedStyle(e).backgroundColor; if (c && c !== 'transparent' && !/, 0\)$/.test(c)) return c; if (getComputedStyle(e).backgroundImage !== 'none') return 'image'; } return 'page'; };
  // sideways scroll
  if (document.documentElement.scrollWidth > W + 1) out.push({ check: 'sideways-scroll', what: 'the page is ' + (document.documentElement.scrollWidth - W) + ' px wider than the window' });
  if (kind === 'overview') {
    // 1. the app fills the window
    const edge = [[3, H / 2, 'left'], [W - 4, H / 2, 'right'], [W / 2, 3, 'top'], [W / 2, H - 4, 'bottom']];
    const bare = edge.filter(([x, y]) => { const e = document.elementFromPoint(x, y); return !e || e === document.body || e === document.documentElement; }).map(e => e[2]);
    if (bare.length) out.push({ check: 'fills-window', what: 'the page ground shows at the ' + bare.join(', ') + ' edge: a frame stands around the app' });
    // 3. an overview does not scroll
    if (document.documentElement.scrollHeight > H + 1) out.push({ check: 'no-scroll', what: 'the page is ' + (document.documentElement.scrollHeight - H) + ' px taller than the window' });
    all.forEach(el => { const s = getComputedStyle(el); if (/(auto|scroll)/.test(s.overflowY) && el.scrollHeight > el.clientHeight + 4) out.push({ check: 'no-scroll', what: name(el) + ' scrolls by ' + (el.scrollHeight - el.clientHeight) + ' px' }); });
  }
  // 2. the menu stays in place and is set apart
  const menu = [...document.querySelectorAll('nav, aside, [role="navigation"]')].filter(shown).find(el => { const r = el.getBoundingClientRect(); return r.height >= H * 0.5 && r.width <= W * 0.35 && (r.left <= 4 || r.right >= W - 4); });
  if (menu) {
    const r = menu.getBoundingClientRect();
    if (Math.abs(r.height - H) > 2 || r.top > 1) out.push({ check: 'menu-in-place', what: name(menu) + ' is ' + Math.round(r.height) + ' px tall in a window of ' + H + ' px' });
    scrollTo(0, 300); const t = menu.getBoundingClientRect().top; scrollTo(0, 0);
    if (t < -1) out.push({ check: 'menu-in-place', what: name(menu) + ' moves away when the page scrolls' });
    const s = getComputedStyle(menu), onLeft = r.left <= 4, line = parseFloat(onLeft ? s.borderRightWidth : s.borderLeftWidth) > 0;
    const beside = document.elementFromPoint(onLeft ? r.right + 12 : r.left - 12, H / 2);
    if (!line && beside && solid(beside) === solid(menu) && s.boxShadow === 'none') out.push({ check: 'menu-set-apart', what: name(menu) + ' has no line and the same ground as the content beside it' });
  }
  // 4. nothing is cut; 5. no text spills its box
  const textRects = el => { const rs = []; const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode())) { if (!n.nodeValue.trim() || !shown(n.parentElement)) continue; const g = document.createRange(); g.selectNodeContents(n); for (const q of g.getClientRects()) if (q.width > 0.5 && q.height > 0.5) rs.push(q); } return rs; };
  all.forEach(el => {
    const s = getComputedStyle(el), r = el.getBoundingClientRect();
    const clipsY = /(hidden|clip)/.test(s.overflowY), clipsX = /(hidden|clip)/.test(s.overflowX);
    if (clipsY && el.scrollHeight > el.clientHeight + 4 && s.webkitLineClamp === 'none' && textRects(el).some(q => q.bottom > r.bottom + 2 && q.top < r.bottom + 400)) out.push({ check: 'nothing-cut', what: 'text is cut at the bottom of ' + name(el) });
    if (clipsX && /^(H[1-4]|BUTTON|TH|LABEL)$/.test(el.tagName) && el.scrollWidth > el.clientWidth + 1) out.push({ check: 'labels-whole', what: name(el) + ' is cut: "' + el.textContent.trim().slice(0, 40) + '"' });
    const own = [...el.childNodes].some(n => n.nodeType === 3 && n.nodeValue.trim());
    if (own && s.display !== 'inline' && !clipsY && !clipsX) { const g = document.createRange(); let b = -1e9, rt = -1e9; [...el.childNodes].filter(n => n.nodeType === 3 && n.nodeValue.trim()).forEach(n => { g.selectNodeContents(n); for (const q of g.getClientRects()) { b = Math.max(b, q.bottom); rt = Math.max(rt, q.right); } });
      const slack = Math.max(3, parseFloat(s.fontSize) * 0.3); // a tight line height lets glyph boxes pass their line box
      if (b > r.bottom + slack || rt > r.right + 3) out.push({ check: 'labels-whole', what: 'text spills out of ' + name(el) + ': "' + el.textContent.trim().slice(0, 40) + '"' }); }
  });
  // 5b. no two texts overlap
  const leaves = all.filter(el => [...el.childNodes].some(n => n.nodeType === 3 && n.nodeValue.trim())).map(el => { const g = document.createRange(); let box = null; [...el.childNodes].filter(n => n.nodeType === 3 && n.nodeValue.trim()).forEach(n => { g.selectNodeContents(n); for (const q of g.getClientRects()) { if (q.width < 1 || q.height < 1) continue; box = box ? { l: Math.min(box.l, q.left), t: Math.min(box.t, q.top), r: Math.max(box.r, q.right), b: Math.max(box.b, q.bottom) } : { l: q.left, t: q.top, r: q.right, b: q.bottom }; } }); return { el, box }; }).filter(x => x.box && x.box.b > 0 && x.box.t < H);
  const hit = new Set();
  for (let i = 0; i < leaves.length; i++) for (let j = i + 1; j < leaves.length; j++) { const a = leaves[i], b = leaves[j]; if (a.el.contains(b.el) || b.el.contains(a.el)) continue;
    const w = Math.min(a.box.r, b.box.r) - Math.max(a.box.l, b.box.l), h = Math.min(a.box.b, b.box.b) - Math.max(a.box.t, b.box.t);
    const slackA = parseFloat(getComputedStyle(a.el).fontSize) * 0.35, slackB = parseFloat(getComputedStyle(b.el).fontSize) * 0.35;
    if (w > 4 && h > Math.max(4, slackA, slackB) && !hit.has(a.el) && hit.size < 6) { hit.add(a.el); out.push({ check: 'no-overlap', what: '"' + a.el.textContent.trim().slice(0, 24) + '" overlaps "' + b.el.textContent.trim().slice(0, 24) + '"' }); } }
  // 5d. no control is covered by another element
  all.filter(el => /^(BUTTON|A|SELECT|INPUT|TEXTAREA)$/.test(el.tagName)).forEach(el => { const r = el.getBoundingClientRect();
    for (const [x, y] of [[r.left + r.width / 2, r.top + r.height / 2], [r.left + r.width / 2, r.bottom - 3]]) { if (x < 0 || y < 0 || x > W || y > H) return;
      const e = document.elementFromPoint(x, y);
      if (e && e !== el && !el.contains(e) && !e.contains(el)) { out.push({ check: 'nothing-cut', what: name(el) + ' is covered by ' + name(e) + ': "' + el.textContent.trim().slice(0, 30) + '"' }); return; } } });
  // 5e. no control sticks out of its card
  all.filter(el => /^(BUTTON|A|SELECT|INPUT|TEXTAREA)$/.test(el.tagName)).forEach(el => { const r = el.getBoundingClientRect();
    for (let c = el.parentElement; c && c !== document.body; c = c.parentElement) { const s = getComputedStyle(c);
      if (parseFloat(s.borderTopLeftRadius) < 12 || solid(c) === solid(c.parentElement)) continue;
      const q = c.getBoundingClientRect(); if (r.bottom > q.bottom - 3 || r.right > q.right - 3 || r.top < q.top + 3 || r.left < q.left + 3) out.push({ check: 'nothing-cut', what: name(el) + ' sticks out of ' + name(c) + ': "' + el.textContent.trim().slice(0, 30) + '"' });
      break; } });
  // 5c. lines: no word alone on a last line, no line that ends on a separator, no short bold phrase cut over two lines
  const inl = c => { const d = getComputedStyle(c).display; return /^inline/.test(d) || d === 'contents'; };
  const paras = all.filter(el => !/^(script|style|svg|path|option)$/i.test(el.tagName) && !inl(el) && [...el.children].every(inl) && [...el.childNodes].some(n => n.nodeType === 3 && n.nodeValue.trim()) && el.textContent.trim().split(/\s+/).length >= 4);
  let bad = 0;
  paras.forEach(el => { if (bad >= 6) return;
    const words = [], tw = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n;
    while ((n = tw.nextNode())) { const re = /\S+/g; let m; while ((m = re.exec(n.nodeValue))) { const g = document.createRange(); g.setStart(n, m.index); g.setEnd(n, m.index + m[0].length); const q = g.getClientRects()[0]; if (q && q.width > 0) words.push({ w: m[0], top: q.top, strong: n.parentElement.closest('strong, b') }); } }
    if (words.length < 4) return;
    let line = 0; words.forEach((x, i) => { if (i && Math.abs(x.top - words[i - 1].top) > 4) line++; x.line = line; });
    if (line === 0) return;
    const last = words.filter(x => x.line === line);
    if (last.length === 1 && words.length >= 5) { bad++; out.push({ check: 'lines-whole', what: name(el) + ' ends on one word alone: "' + last[0].w + '" (' + el.textContent.trim().slice(0, 40) + ')' }); }
    for (let k = 0; k < line; k++) { const end = words.filter(x => x.line === k).pop(); if (end && /^[·|/•]$/.test(end.w)) { bad++; out.push({ check: 'lines-whole', what: name(el) + ' has a line that ends on a separator: "' + el.textContent.trim().slice(0, 40) + '"' }); } }
    const seen = new Set(); words.forEach(x => { if (x.strong && el.contains(x.strong)) seen.add(x.strong); });
    seen.forEach(st => { const ws = words.filter(x => x.strong === st); if (ws.length <= 5 && new Set(ws.map(x => x.line)).size > 1) { bad++; out.push({ check: 'lines-whole', what: 'the bold phrase "' + st.textContent.trim() + '" is cut over two lines in ' + name(el) }); } });
  });
  // 6. no card is mostly empty at the bottom
  all.forEach(el => {
    const s = getComputedStyle(el), r = el.getBoundingClientRect();
    if (parseFloat(s.borderTopLeftRadius) < 12 || r.height < 200 || r.width * r.height < W * H * 0.04 || r.width > W * 0.98) return;
    if (solid(el) === solid(el.parentElement) && s.boxShadow === 'none' && parseFloat(s.borderTopWidth) === 0) return;
    if (el === menu || (menu && el.contains(menu)) || el.tagName === 'NAV' || (el.tagName === 'ASIDE' && el.querySelector('nav'))) return; // a menu is not a card: its room stays free
    if (el.childElementCount === 0 && !el.textContent.trim()) return; // a painted ground: its content is in the elements drawn over it
    const parts = textRects(el).map(q => [q.top, q.bottom]);
    el.querySelectorAll('img, svg, canvas, button, input, select, textarea, [data-mark]').forEach(m => { if (shown(m)) { const q = m.getBoundingClientRect(); parts.push([q.top, q.bottom]); } });
    let bottom = r.top; parts.forEach(q => { bottom = Math.max(bottom, q[1]); });
    const gap = r.bottom - parseFloat(s.paddingBottom) - bottom;
    if (gap > r.height * 0.3) out.push({ check: 'balance', what: name(el) + ' is empty over its last ' + Math.round(gap / r.height * 100) + '% (' + Math.round(gap) + ' px)' });
    // an empty band in the middle of a card: the largest gap between two pieces of content that follow each other
    parts.sort((x, y) => x[0] - y[0]); let reach = parts.length ? parts[0][1] : r.top, band = 0;
    parts.forEach(q => { if (q[0] - reach > band) band = q[0] - reach; reach = Math.max(reach, q[1]); });
    if (band > 96 && band > r.height * 0.2) out.push({ check: 'balance', what: name(el) + ' has an empty band of ' + Math.round(band) + ' px in its middle (' + Math.round(band / r.height * 100) + '% of its height)' });
  });
  return out;
}

const result = { page: pagePath, kind: a.kind, sizes: [] };
let bad = 0;
try {
  for (const [w, h] of sizes) {
    const page = await browser.newPage({ viewport: { width: w, height: h } });
    const errs = [];
    page.on('pageerror', e => errs.push(String(e)));
    await page.goto(pathToFileURL(pagePath).href);
    await page.waitForTimeout(1200);
    const faults = await page.evaluate(probe, a.kind);
    errs.forEach(e => faults.push({ check: 'page-error', what: e }));
    result.sizes.push({ window: w + 'x' + h, faults });
    bad += faults.length;
    await page.close();
  }
} catch (e) { await browser.close(); fail(3, 'page error: ' + e.message); }
await browser.close();
fs.writeFileSync(pagePath.replace(/\.html?$/i, '') + '.frame.json', JSON.stringify(result, null, 2));
const CHECKS = a.kind === 'overview' ? ['fills-window', 'no-scroll', 'menu-in-place', 'menu-set-apart', 'nothing-cut', 'labels-whole', 'no-overlap', 'lines-whole', 'balance', 'sideways-scroll', 'page-error'] : ['menu-in-place', 'menu-set-apart', 'nothing-cut', 'labels-whole', 'no-overlap', 'lines-whole', 'balance', 'sideways-scroll', 'page-error'];
console.log('frame check, kind: ' + a.kind);
for (const s of result.sizes) {
  console.log('\nwindow ' + s.window);
  for (const c of CHECKS) {
    const f = s.faults.filter(x => x.check === c);
    console.log('  ' + c.padEnd(16) + (f.length ? 'FAIL' : 'pass'));
    f.slice(0, 4).forEach(x => console.log('      - ' + x.what));
    if (f.length > 4) console.log('      - and ' + (f.length - 4) + ' more');
  }
}
console.log(bad ? '\nFAILED: ' + bad + ' fault(s)' : '\nall frame checks pass');
process.exit(bad ? 1 : 0);
