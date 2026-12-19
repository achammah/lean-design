#!/usr/bin/env node
// How much competes on the screen? Counts in the first window: texts, painted boxes, hues, and how far the largest text stands above the usual one.
// Usage: node clutter.mjs <page.html | http address> [--size 1500x895]
// Env: LEAN_PLAYWRIGHT. Reports only: no limit is set.
import { pathToFileURL } from 'node:url'; import path from 'node:path';
const a = process.argv.slice(2), get = k => { const i = a.indexOf(k); return i < 0 ? null : a.splice(i, 2)[1]; };
const [W, H] = (get('--size') || '1500x895').split('x').map(Number), page = a[0];
let b; try { const m = await import(process.env.LEAN_PLAYWRIGHT ? pathToFileURL(path.resolve(process.env.LEAN_PLAYWRIGHT)).href : 'playwright-core'); b = await (m.webkit || m.default.webkit).launch(); } catch (e) { console.error('no browser: ' + e.message); process.exit(3); }
const p = await b.newPage({ viewport: { width: W, height: H } });
try { await p.goto(/^https?:/.test(page) ? page : pathToFileURL(path.resolve(page)).href); await p.waitForTimeout(1600); } catch (e) { console.error('page: ' + e.message); process.exit(3); }
const r = await p.evaluate(() => {
  const cx = Object.assign(document.createElement('canvas'), { width: 1, height: 1 }).getContext('2d', { willReadFrequently: true });
  const px = s => { cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = s; cx.fillRect(0, 0, 1, 1); return cx.getImageData(0, 0, 1, 1).data; };
  const hue = d => { const [r, g, b2] = [d[0] / 255, d[1] / 255, d[2] / 255], mx = Math.max(r, g, b2), mn = Math.min(r, g, b2), c = mx - mn; if (c < 0.10 || d[3] < 40) return null; let h = mx === r ? ((g - b2) / c) % 6 : mx === g ? (b2 - r) / c + 2 : (r - g) / c + 4; return Math.round(((h * 60) + 360) % 360 / 30) % 12 * 30; };
  const inWin = q => q.width > 1 && q.height > 1 && q.top < innerHeight && q.bottom > 0 && q.left < innerWidth && q.right > 0;
  const sizes = [], words = [], hues = {}; let texts = 0, boxes = 0, pressable = 0; const add = h => { if (h !== null) hues[h] = (hues[h] || 0) + 1; };
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) { const t = n.nodeValue.trim(); if (!t || /^(SCRIPT|STYLE)$/.test(n.parentElement.tagName)) continue; const g = document.createRange(); g.selectNodeContents(n); const q = g.getBoundingClientRect(); if (!inWin(q)) continue; const s = getComputedStyle(n.parentElement); if (+s.opacity === 0) continue; texts++; words.push(...t.split(/\s+/)); sizes.push(parseFloat(s.fontSize)); add(hue(px(s.color))); }
  document.querySelectorAll('body *').forEach(e => { const q = e.getBoundingClientRect(); if (!inWin(q) || q.width > innerWidth * 0.9) return; const s = getComputedStyle(e); if (s.visibility === 'hidden' || +s.opacity === 0) return; const d = px(s.backgroundColor), parent = e.parentElement ? px(getComputedStyle(e.parentElement).backgroundColor) : d; const paint = (d[3] > 20 && [0, 1, 2].some(i => Math.abs(d[i] - parent[i]) > 3)) || s.backgroundImage.includes('gradient') || (parseFloat(s.borderTopWidth) > 0 && parseFloat(s.borderLeftWidth) > 0 && px(s.borderTopColor)[3] > 20); if (paint && q.height > 5) { boxes++; add(hue(d)); } if (/^(BUTTON|A|INPUT)$/.test(e.tagName)) pressable++; });
  sizes.sort((x, y) => x - y); const med = sizes[Math.floor(sizes.length / 2)], mx = sizes[sizes.length - 1];
  return { texts, words: words.length, boxes, pressable, hues: Object.entries(hues).filter(x => x[1] >= 3).map(x => x[0] + '°×' + x[1]).join(' '), largest: mx, usual: med, step: Math.round(mx / med * 10) / 10 };
}); await b.close();
console.log(JSON.stringify(r));
