#!/usr/bin/env node
// Lean Design page measurer. Opens a page in headless WebKit and writes <page>.measures.json.
// Usage: node measure.mjs <page.html> [--width 1280] [--config <page>.design.json]
// Env: LEAN_PLAYWRIGHT = module to import (default 'playwright-core').
// Exit: 0 all pass, 1 at least one check fails, 3 browser or module missing / page error.
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const DEFAULTS = {
  scale: [4, 8, 12, 16, 24, 32, 48, 64],
  limits: { sizes: 6, weights: 3, families: 2, leftEdges: 2, lineLength: 80, tapTarget: 24,
            contrastSmall: 4.5, contrastLarge: 3, largeTextPx: 24 },
  effects: { gradients: 'report', shadows: 'report', blur: 'report' }, // 'off' makes the check fail when used
};

function parseArgs(argv) {
  const a = { width: 1280 };
  const rest = [];
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === '--width') a.width = parseInt(argv[++i], 10);
    else if (argv[i] === '--config') a.config = argv[++i];
    else rest.push(argv[i]);
  }
  a.page = rest[0];
  return a;
}

function fail(code, msg) { console.error('measure: ' + msg); process.exit(code); }

const args = parseArgs(process.argv.slice(2));
if (!args.page || !Number.isFinite(args.width)) fail(2, 'usage: node measure.mjs <page.html> [--width 1280] [--config <page>.design.json]');
const pagePath = path.resolve(args.page);
if (!fs.existsSync(pagePath)) fail(2, 'page not found: ' + pagePath);
const base = pagePath.replace(/\.html?$/i, '');
const cfgPath = args.config ? path.resolve(args.config) : base + '.design.json';
let userCfg = {};
if (fs.existsSync(cfgPath)) {
  try { userCfg = JSON.parse(fs.readFileSync(cfgPath, 'utf8')); } catch (e) { fail(2, 'config is not valid JSON: ' + cfgPath + ' (' + e.message + ')'); }
} else if (args.config) fail(2, 'config not found: ' + cfgPath);
const cfg = {
  scale: userCfg.scale || DEFAULTS.scale,
  limits: { ...DEFAULTS.limits, ...(userCfg.limits || {}) },
  effects: { ...DEFAULTS.effects, ...(userCfg.effects || {}) },
};

let chromiumLike;
try {
  const spec = process.env.LEAN_PLAYWRIGHT || 'playwright-core';
  const mod = await import(spec.startsWith('/') ? pathToFileURL(spec).href : spec);
  chromiumLike = (mod.webkit || mod.default?.webkit);
  if (!chromiumLike) throw new Error('module has no webkit');
} catch (e) { fail(3, 'cannot load playwright-core (set LEAN_PLAYWRIGHT): ' + e.message); }

let browser;
try { browser = await chromiumLike.launch({ headless: true }); }
catch (e) { fail(3, 'cannot start WebKit: ' + String(e.message).split('\n')[0]); }

let raw;
try {
  const page = await browser.newPage({ viewport: { width: args.width, height: 900 } });
  await page.goto(pathToFileURL(pagePath).href, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts && document.fonts.ready);
  raw = await page.evaluate(collect);
} catch (e) { await browser.close(); fail(3, 'page error: ' + String(e.message).split('\n')[0]); }
await browser.close();

// ---------- runs inside the page ----------
function collect() {
  const out = { gaps: [], paddings: [], text: [], fills: [], edges: [], lines: [], taps: [], emoji: [], titles: [], gradients: [], shadows: [], blurs: [], elements: 0 };
  const EMOJI = /\p{Emoji_Presentation}|\p{Extended_Pictographic}️/u;
  const cs = (el) => getComputedStyle(el);
  const sel = (el) => {
    const one = (e) => {
      let s = e.tagName.toLowerCase();
      if (e.id) return s + '#' + e.id;
      const c = [...e.classList].slice(0, 2).join('.');
      if (c) s += '.' + c;
      else if (e.parentElement) { const sib = [...e.parentElement.children].filter(x => x.tagName === e.tagName); if (sib.length > 1) s += ':nth-of-type(' + (sib.indexOf(e) + 1) + ')'; }
      return s;
    };
    return (el.parentElement && el.parentElement !== document.body && el.parentElement !== document.documentElement ? one(el.parentElement) + ' > ' : '') + one(el);
  };
  const visible = (el) => {
    const s = cs(el);
    if (s.display === 'none' || s.visibility === 'hidden' || parseFloat(s.opacity) === 0) return false;
    const r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0;
  };
  const parseCol = (str) => {
    let m = str.match(/rgba?\(([^)]+)\)/);
    if (m) { const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; }
    m = str.match(/color\(srgb ([^)]+)\)/);
    if (m) { const p = m[1].split(/[ \/]+/).filter(Boolean).map(Number); return [p[0] * 255, p[1] * 255, p[2] * 255, p.length > 3 ? p[3] : 1]; }
    return null;
  };
  const hex = (c) => '#' + c.slice(0, 3).map(v => Math.round(v).toString(16).padStart(2, '0')).join('').toUpperCase() + (c[3] < 1 ? ' @' + (Math.round(c[3] * 100) / 100) : '');
  const over = (fg, bg) => { const a = fg[3]; return [fg[0] * a + bg[0] * (1 - a), fg[1] * a + bg[1] * (1 - a), fg[2] * a + bg[2] * (1 - a), 1]; };
  const lum = (c) => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  // effective background: stack of ancestor fills; unknown when a gradient/image sits in between
  const backdrop = (el) => {
    const layers = []; let unknown = false;
    for (let e = el; e && e.nodeType === 1; e = e.parentElement) {
      const s = cs(e);
      if (s.backgroundImage && s.backgroundImage !== 'none' && !(s.webkitBackgroundClip === 'text' || s.backgroundClip === 'text')) unknown = true;
      const c = parseCol(s.backgroundColor);
      if (c && c[3] > 0) { layers.push(c); if (c[3] >= 1) break; }
    }
    let bg = [255, 255, 255, 1];
    for (let i = layers.length - 1; i >= 0; i--) bg = over(layers[i], bg);
    return { bg, unknown };
  };
  const all = [...document.body.querySelectorAll('*')].filter(e => !['SCRIPT', 'STYLE', 'LINK', 'META', 'TITLE', 'HEAD'].includes(e.tagName) && !e.closest('svg') || e.tagName === 'svg');
  const vis = all.filter(visible);
  out.elements = vis.length;
  const isBlockish = (s) => !/^inline(?!-block|-flex|-grid)/.test(s.display) && s.display !== 'contents';
  const inFlow = (s) => s.position !== 'absolute' && s.position !== 'fixed';

  for (const el of vis) {
    const s = cs(el); const r = el.getBoundingClientRect(); const id = sel(el);
    // padding, margins, gaps
    for (const side of ['Top', 'Right', 'Bottom', 'Left']) { const v = parseFloat(s['padding' + side]); if (v > 0) out.paddings.push({ kind: 'padding-' + side.toLowerCase(), value: Math.round(v * 100) / 100, el: id }); }
    if (isBlockish(s) && inFlow(s)) for (const side of ['Top', 'Bottom']) { const v = parseFloat(s['margin' + side]); if (v > 0) out.paddings.push({ kind: 'margin-' + side.toLowerCase(), value: Math.round(v * 100) / 100, el: id }); }
    if (/flex|grid/.test(s.display)) {
      for (const k of ['rowGap', 'columnGap']) { const v = parseFloat(s[k]); if (v > 0) out.paddings.push({ kind: k === 'rowGap' ? 'row-gap' : 'column-gap', value: Math.round(v * 100) / 100, el: id }); }
    }
    // sibling gaps and left edges inside vertical stacks
    const stack = s.display === 'block' || s.display === 'flow-root' || s.display === 'list-item' || (s.display === 'flex' && s.flexDirection.startsWith('column'));
    if (stack) {
      const kids = [...el.children].filter(k => visible(k) && inFlow(cs(k)) && isBlockish(cs(k)));
      for (let i = 1; i < kids.length; i++) {
        const a = kids[i - 1].getBoundingClientRect(), b = kids[i].getBoundingClientRect();
        const overlapX = Math.min(a.right, b.right) - Math.max(a.left, b.left) > 0;
        const g = b.top - a.bottom;
        if (overlapX && g >= -0.5) out.gaps.push({ value: Math.round(Math.max(g, 0)), el: sel(kids[i]), prev: sel(kids[i - 1]) });
      }
      if (kids.length > 1) {
        const lefts = {};
        for (const k of kids) { const l = Math.round(k.getBoundingClientRect().left); (lefts[l] = lefts[l] || []).push(sel(k)); }
        out.edges.push({ container: id, count: Object.keys(lefts).length, lefts: Object.keys(lefts).map(Number), elements: Object.values(lefts).flat() });
      }
    }
    // fills, effects
    const bgc = parseCol(s.backgroundColor);
    if (bgc && bgc[3] > 0) out.fills.push({ color: hex(bgc), el: id });
    if (s.backgroundImage && s.backgroundImage.includes('gradient')) out.gradients.push({ el: id, clip: (s.webkitBackgroundClip || s.backgroundClip) === 'text' });
    if (s.boxShadow && s.boxShadow !== 'none') out.shadows.push({ el: id, value: s.boxShadow });
    if (s.textShadow && s.textShadow !== 'none') out.shadows.push({ el: id, value: 'text ' + s.textShadow });
    const bf = s.backdropFilter || s.webkitBackdropFilter;
    if (bf && bf !== 'none') out.blurs.push({ el: id, value: bf });
    if (s.filter && s.filter.includes('blur')) out.blurs.push({ el: id, value: s.filter });
    // tap targets
    const tag = el.tagName;
    if (tag === 'BUTTON' || tag === 'SELECT' || tag === 'TEXTAREA' || (tag === 'INPUT' && el.type !== 'hidden') || el.getAttribute('role') === 'button' || (tag === 'A' && el.hasAttribute('href'))) {
      const inlineLink = tag === 'A' && s.display === 'inline' && el.parentElement && [...el.parentElement.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 0);
      out.taps.push({ el: id, w: Math.round(r.width * 10) / 10, h: Math.round(r.height * 10) / 10, inline: !!inlineLink });
    }
    // direct text
    const own = [...el.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim().length > 0);
    if (own.length) {
      const text = own.map(n => n.textContent).join('').replace(/\s+/g, ' ').trim();
      const fam = s.fontFamily.split(',')[0].trim().replace(/^["']|["']$/g, '');
      let col = parseCol(s.color);
      const clip = (s.webkitBackgroundClip || s.backgroundClip) === 'text' && s.backgroundImage.includes('gradient');
      const b = backdrop(el);
      const fg = col ? over(col, b.bg) : null;
      out.text.push({ el: id, size: parseFloat(s.fontSize), weight: parseInt(s.fontWeight, 10), family: fam, italic: s.fontStyle === 'italic' || s.fontStyle === 'oblique',
        color: clip ? 'gradient' : (col ? hex(col) : s.color), contrast: (fg && !b.unknown && !clip && col[3] > 0) ? Math.round(ratio(fg, b.bg) * 100) / 100 : null,
        skipped: clip ? 'gradient text' : (b.unknown ? 'background is a gradient or image' : null), chars: text.length, bgHex: hex(b.bg) });
      if (EMOJI.test(text)) out.emoji.push({ el: id, heading: /^H[1-6]$/.test(tag) || !!el.closest('h1,h2,h3,h4,h5,h6'), sample: [...text].filter(c => EMOJI.test(c)).join('') });
      // line length
      const blockText = (/^(P|LI|BLOCKQUOTE|DD|FIGCAPTION)$/.test(tag) || text.length >= 40) && isBlockish(s);
      if (blockText) {
        const perLine = {}; let n = 0;
        for (const tn of own) {
          const t = tn.textContent;
          for (let i = 0; i < t.length && n < 5000; i++, n++) {
            if (/\s/.test(t[i])) continue;
            const rg = document.createRange(); rg.setStart(tn, i); rg.setEnd(tn, i + 1);
            const rc = rg.getClientRects()[0]; if (!rc) continue;
            const k = Math.round(rc.top / 4); perLine[k] = (perLine[k] || 0) + 1;
          }
        }
        // count spaces roughly: chars per line = glyphs + inner spaces, estimated by text.length share
        const lines = Object.keys(perLine).length; const glyphs = Object.values(perLine).reduce((a, b) => a + b, 0);
        const ratioSp = glyphs ? text.length / [...text.replace(/\s/g, '')].length : 1;
        out.lines.push({ el: id, lines, maxChars: Math.round(Math.max(0, ...Object.values(perLine)) * ratioSp), totalChars: text.length });
      }
    }
    // titles
    if (/^H[1-3]$/.test(tag)) {
      const parts = [el, ...el.querySelectorAll('*')].filter(e => visible(e) || e === el).map(e => {
        const st = cs(e); const has = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
        if (!has) return null;
        const c = parseCol(st.color); const clip = (st.webkitBackgroundClip || st.backgroundClip) === 'text' && st.backgroundImage.includes('gradient');
        return { color: clip ? 'gradient' : hex(c), italic: st.fontStyle === 'italic' || st.fontStyle === 'oblique', el: sel(e) };
      }).filter(Boolean);
      out.titles.push({ el: id, text: el.textContent.trim().slice(0, 40), colors: [...new Set(parts.map(p => p.color))], styles: [...new Set(parts.map(p => p.italic ? 'italic' : 'upright'))], parts });
    }
  }
  return out;
}

// ---------- checks (run in node) ----------
const L = cfg.limits;
const uniq = (a) => [...new Set(a)];
const checks = [];
const add = (id, what, values, pass, failed = [], extra = {}) => checks.push({ id, what, values, pass, failed: uniq(failed), ...extra });

const spaceVals = [
  ...raw.gaps.map(g => ({ kind: 'gap', value: g.value, el: g.el })),
  ...raw.paddings,
];
const offScale = spaceVals.filter(v => v.value !== 0 && !cfg.scale.includes(v.value));
add('spacing', 'vertical gaps between sibling blocks, paddings, vertical margins and flex/grid gaps against the scale ' + cfg.scale.join(','),
  { scale: cfg.scale, gaps: uniq(raw.gaps.map(g => g.value)).sort((a, b) => a - b), paddings: uniq(raw.paddings.map(p => p.value)).sort((a, b) => a - b),
    offScale: uniq(offScale.map(v => v.value)).sort((a, b) => a - b), measured: spaceVals.length },
  offScale.length === 0, offScale.map(v => v.el + ' ' + v.kind + ' ' + v.value));

const sizes = uniq(raw.text.map(t => t.size)).sort((a, b) => a - b);
add('type-sizes', 'distinct font sizes (limit ' + L.sizes + ')', { count: sizes.length, limit: L.sizes, values: sizes }, sizes.length <= L.sizes, sizes.length > L.sizes ? ['page'] : []);
const weights = uniq(raw.text.map(t => t.weight)).sort((a, b) => a - b);
add('type-weights', 'distinct font weights (limit ' + L.weights + ')', { count: weights.length, limit: L.weights, values: weights }, weights.length <= L.weights, weights.length > L.weights ? ['page'] : []);
const fams = uniq(raw.text.map(t => t.family));
add('type-families', 'distinct font families (limit ' + L.families + ')', { count: fams.length, limit: L.families, values: fams }, fams.length <= L.families, fams.length > L.families ? ['page'] : []);

const tcols = uniq(raw.text.map(t => t.color));
add('text-colours', 'distinct text colours (report)', { count: tcols.length, values: tcols }, true);
const fcols = uniq(raw.fills.map(f => f.color));
add('fill-colours', 'distinct fill colours (report)', { count: fcols.length, values: fcols }, true);

const badC = raw.text.filter(t => t.contrast !== null && t.contrast < (t.size >= L.largeTextPx ? L.contrastLarge : L.contrastSmall));
const measC = raw.text.filter(t => t.contrast !== null);
add('contrast', 'WCAG contrast of each text against its background (under ' + L.contrastSmall + ' for text under ' + L.largeTextPx + 'px, under ' + L.contrastLarge + ' for larger)',
  { measured: measC.length, skipped: raw.text.filter(t => t.skipped).length, lowest: measC.length ? Math.min(...measC.map(t => t.contrast)) : null,
    worst: badC.map(t => ({ el: t.el, ratio: t.contrast, size: t.size, color: t.color, background: t.bgHex })) },
  badC.length === 0, badC.map(t => t.el + ' ' + t.contrast));

const badE = raw.edges.filter(e => e.count > L.leftEdges);
add('left-edges', 'distinct left edges inside each container (limit ' + L.leftEdges + ')',
  { limit: L.leftEdges, perContainer: raw.edges.map(e => ({ container: e.container, count: e.count })) },
  badE.length === 0, badE.map(e => e.container + ' ' + e.count));

const badL = raw.lines.filter(l => l.maxChars > L.lineLength);
add('line-length', 'characters per line in paragraphs (limit ' + L.lineLength + ')',
  { limit: L.lineLength, longest: raw.lines.length ? Math.max(...raw.lines.map(l => l.maxChars)) : 0, measured: raw.lines.length },
  badL.length === 0, badL.map(l => l.el + ' ' + l.maxChars));

const taps = raw.taps.filter(t => !t.inline);
const badT = taps.filter(t => t.w < L.tapTarget || t.h < L.tapTarget);
add('tap-targets', 'buttons and links under ' + L.tapTarget + 'x' + L.tapTarget + ' px (inline links in running text exempt)',
  { measured: taps.length, smallest: taps.length ? Math.min(...taps.map(t => Math.min(t.w, t.h))) : null, small: badT.map(t => ({ el: t.el, w: t.w, h: t.h })) },
  badT.length === 0, badT.map(t => t.el + ' ' + t.w + 'x' + t.h));

add('emoji', 'emoji in visible text (icons and headings)', { count: raw.emoji.length, inHeadings: raw.emoji.filter(e => e.heading).length, found: raw.emoji.map(e => ({ el: e.el, sample: e.sample })) },
  raw.emoji.length === 0, raw.emoji.map(e => e.el + ' ' + e.sample));

const badTi = raw.titles.filter(t => t.colors.length > 1 || t.styles.length > 1);
add('title-style', 'titles h1 to h3 with more than one colour, or italic mixed with upright',
  { titles: raw.titles.map(t => ({ el: t.el, text: t.text, colors: t.colors, styles: t.styles })) },
  badTi.length === 0, badTi.map(t => t.el + ' colours=' + t.colors.length + ' styles=' + t.styles.join('+')));

for (const [id, key, what] of [['gradients', 'gradients', 'gradients in use'], ['shadows', 'shadows', 'box-shadow or text-shadow in use'], ['blur', 'blurs', 'backdrop blur or blur filter in use']]) {
  const list = raw[key]; const off = cfg.effects[id] === 'off';
  add(id, what + (off ? ' (config: off, fails when used)' : ' (report)'), { count: list.length, setting: off ? 'off' : 'report', found: list.map(x => ({ el: x.el, value: x.value })) }, !(off && list.length > 0), off ? list.map(x => x.el) : []);
}

const result = { page: path.basename(pagePath), width: args.width, config: fs.existsSync(cfgPath) ? path.basename(cfgPath) : null, measuredAt: new Date().toISOString(),
  elements: raw.elements, summary: { checks: checks.length, failed: checks.filter(c => !c.pass).map(c => c.id) }, checks };
fs.writeFileSync(base + '.measures.json', JSON.stringify(result, null, 2) + '\n');

// ---------- table ----------
const pad = (s, n) => String(s).padEnd(n);
console.log(pad('check', 14) + pad('result', 7) + 'measured');
for (const c of checks) {
  const v = c.values; let m;
  switch (c.id) {
    case 'spacing': m = 'gaps ' + v.gaps.join('/') + ' | padding ' + v.paddings.join('/') + (v.offScale.length ? ' | off scale ' + v.offScale.join('/') : ''); break;
    case 'type-sizes': case 'type-weights': case 'type-families': m = v.count + ' of max ' + v.limit + ' (' + v.values.join(', ') + ')'; break;
    case 'text-colours': case 'fill-colours': m = v.count + ' distinct'; break;
    case 'contrast': m = 'lowest ' + v.lowest + ', ' + v.worst.length + ' under, ' + v.skipped + ' skipped'; break;
    case 'left-edges': m = 'max ' + Math.max(0, ...v.perContainer.map(x => x.count)) + ' per container (limit ' + v.limit + ')'; break;
    case 'line-length': m = 'longest ' + v.longest + ' (limit ' + v.limit + ')'; break;
    case 'tap-targets': m = v.measured + ' targets, smallest ' + v.smallest; break;
    case 'emoji': m = v.count + ' found (' + v.inHeadings + ' in headings)'; break;
    case 'title-style': m = v.titles.map(t => t.el + ' ' + t.colors.length + ' colour(s)').join('; ') || 'no titles'; break;
    default: m = v.count + ' used, setting ' + v.setting;
  }
  console.log(pad(c.id, 14) + pad(c.pass ? 'pass' : 'FAIL', 7) + m);
  if (!c.pass) for (const f of c.failed.slice(0, 6)) console.log(pad('', 21) + '- ' + f);
}
console.log(result.summary.failed.length ? 'FAILED: ' + result.summary.failed.join(', ') : 'all checks pass');
console.log('wrote ' + base + '.measures.json');
process.exit(result.summary.failed.length ? 1 : 0);
