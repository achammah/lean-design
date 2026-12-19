#!/usr/bin/env node
// Is the page readable at a glance? Three shares of what the window shows.
// Usage: node readable.mjs <page.html | http address> [--size 1586x945] [--click "<selector>"]
// small text (reported only): texts under 14px · strong text: texts of weight 500 or more · block fill: content height of repeated large blocks
// Env: LEAN_PLAYWRIGHT. Exit: 0 pass, 1 a limit is passed, 3 no browser or page.
import { pathToFileURL } from 'node:url'; import path from 'node:path';
const LIMITS = { strong: 60, fill: 50 }; // percent. Set on graded screens: the best level has 51% strong, the two worst views 81% strong, and their blocks 36% full
const a = process.argv.slice(2), get = k => { const i = a.indexOf(k); return i < 0 ? null : a.splice(i, 2)[1]; };
const [W, H] = (get('--size') || '1586x945').split('x').map(Number), click = get('--click'), page = a[0];
let b; try { const m = await import(process.env.LEAN_PLAYWRIGHT ? pathToFileURL(path.resolve(process.env.LEAN_PLAYWRIGHT)).href : 'playwright-core'); b = await (m.webkit || m.default.webkit).launch(); } catch (e) { console.error('no browser: ' + e.message); process.exit(3); }
const p = await b.newPage({ viewport: { width: W, height: H } });
try { await p.goto(/^https?:/.test(page) ? page : pathToFileURL(path.resolve(page)).href); await p.waitForTimeout(1600); if (click) { await p.click(click, { timeout: 5000 }); await p.waitForTimeout(500); } } catch (e) { console.error('page: ' + e.message); process.exit(3); }
const r = await p.evaluate(() => {
  const H = innerHeight, T = [], w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) { const t = n.nodeValue.trim(); if (!t || /^(SCRIPT|STYLE)$/.test(n.parentElement.tagName)) continue; const g = document.createRange(); g.selectNodeContents(n); const q = g.getBoundingClientRect(); if (q.width < 1 || q.top > H || q.bottom < 0) continue; const s = getComputedStyle(n.parentElement); T.push([parseFloat(s.fontSize), +s.fontWeight]); }
  // repeated large blocks: 6 or more siblings of one class, each over 80px high and painted or bordered or a button
  const by = {}; document.querySelectorAll('main *, .page *').forEach(e => { const q = e.getBoundingClientRect(); if (q.height < 80 || q.width < 60 || q.width > innerWidth * 0.4 || q.top > H || typeof e.className !== 'string' || !e.textContent.trim()) return; const k = e.tagName + '.' + e.className.split(/\s+/)[0]; (by[k] = by[k] || new Set()).add(e); });
  let worst = null; for (const k in by) { const s = [...by[k]]; if (s.length < 6) continue; const f = s.map(e => { const g = []; const tw = document.createTreeWalker(e, NodeFilter.SHOW_TEXT); let x; while ((x = tw.nextNode())) { if (!x.nodeValue.trim()) continue; const c = document.createRange(); c.selectNodeContents(x); for (const q of c.getClientRects()) g.push([q.top, q.bottom]); } g.sort((p, q) => p[0] - q[0]); let gap = 0, end = e.getBoundingClientRect().top; g.forEach(([t, b]) => { gap = Math.max(gap, t - end); end = Math.max(end, b); }); gap = Math.max(gap, e.getBoundingClientRect().bottom - end); return 1 - gap / e.getBoundingClientRect().height; }); const m = f.reduce((x, y) => x + y, 0) / f.length; if (!worst || m < worst.fill) worst = { what: k, count: s.length, fill: m }; }
  const pc = f => Math.round(100 * T.filter(f).length / T.length); return { texts: T.length, small: pc(t => t[0] < 14), strong: pc(t => t[1] >= 500), worst };
}); await b.close();
const fill = r.worst ? Math.round(r.worst.fill * 100) : null, out = [['small-text', null, r.small + '% of ' + r.texts + ' texts are under 14px'], ['strong-text', r.strong <= LIMITS.strong, r.strong + '% are medium or bolder (limit ' + LIMITS.strong + ')'], ['block-fill', fill === null || fill >= LIMITS.fill, fill === null ? 'no repeated large blocks' : r.worst.count + ' blocks like ' + r.worst.what + ' are ' + fill + '% full, outside their largest empty band (least ' + LIMITS.fill + ')']];
out.forEach(([k, ok, t]) => console.log(k.padEnd(14), ok === null ? 'info' : ok ? 'pass' : 'FAIL', ' ' + t)); process.exit(out.every(x => x[1] !== false) ? 0 : 1);
