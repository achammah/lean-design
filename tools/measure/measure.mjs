#!/usr/bin/env node
// Lean Design page measurer. Opens a page in headless WebKit and writes <page>.measures.json.
// Usage: node measure.mjs <page.html> [--width 1280] [--config <page>.design.json]
// Env: LEAN_PLAYWRIGHT = module to import (default 'playwright-core'). LEAN_PAGE_BASE = address that serves the page's folder, for a page that needs its server.
// Exit: 0 all pass, 1 at least one check fails, 3 browser or module missing / page error.
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const DEFAULTS = {
  scale: [4, 8, 12, 16, 24, 32, 48, 64],
  limits: { sizes: 6, weights: 3, families: 2, leftEdges: 2, lineLength: 80, tapTarget: 24,
            contrastSmall: 4.5, contrastLarge: 3, largeTextPx: 24,
            hues: 4, hueMerge: 20, hueChroma: 0.05,          // COLOR-3: chromatic hues per screen, merge angle, chroma under which a colour is a grey
            midTone: [60, 85], fillChroma: 0.1,              // COLOR-6: OKLCH lightness band (percent) of a saturated fill that holds no text
            gradientSurfaces: 1,                             // CRAFT-5: gradient fills, rings and coloured glows per screen, a repeated one counted once
            proportionTolerance: 3 },                        // DATA-4 (e): percent a mark's size per unit may stray from its chart's median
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
// a page of a one-page app: measure.mjs app.html#/place
const [pageFile, pageHash] = args.page.split(/#(.*)/s);
const pagePath = path.resolve(pageFile);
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
  pictures: userCfg.pictures || [], // CSS selectors of drawn examples inside the page (a picture of an interface): left out, and their number is printed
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
  await page.goto((process.env.LEAN_PAGE_BASE ? process.env.LEAN_PAGE_BASE.replace(/\/?$/, '/') + path.basename(pagePath) : pathToFileURL(pagePath).href) + (pageHash ? '#' + pageHash : ''), { waitUntil: 'load' });
  // a page is read at rest: wait for a possible redirect, the fonts and the entry motion
  await page.waitForTimeout(800); await page.evaluate(async () => { await document.fonts.ready; for (let i = 0; i < 20 && document.getAnimations().some(x => x.playState === 'running' && x.effect?.getTiming().iterations !== Infinity); i++) await new Promise(r => setTimeout(r, 150)); });
  await page.evaluate(() => document.fonts && document.fonts.ready);
  raw = await page.evaluate(collect, cfg.pictures.join(', '));
} catch (e) { await browser.close(); fail(3, 'page error: ' + String(e.message).split('\n')[0]); }
await browser.close();

// ---------- runs inside the page ----------
function collect(pictures) {
  const out = { gaps: [], paddings: [], text: [], fills: [], edges: [], lines: [], taps: [], emoji: [], titles: [], gradients: [], shadows: [], blurs: [], elements: 0,
    colours: [], glows: [], initials: [], marks: [] };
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
    // any other colour form (oklch, oklab, lab, color-mix): the browser paints one pixel and we read it
    if (/^(oklch|oklab|lab|lch|hsl|hwb|color)\(/.test(str.trim())) { const k = (window.__px = window.__px || Object.assign(document.createElement('canvas'), { width: 1, height: 1 }).getContext('2d', { willReadFrequently: true })); k.clearRect(0, 0, 1, 1); k.fillStyle = str.trim(); k.fillRect(0, 0, 1, 1); const d = k.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; }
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
  const all = [...document.body.querySelectorAll('*')].filter(e => !['SCRIPT', 'STYLE', 'LINK', 'META', 'TITLE', 'HEAD'].includes(e.tagName) && !e.closest('svg') || e.tagName === 'svg').filter(e => !(pictures && e.parentElement.closest(pictures)));
  const vis = all.filter(visible); out.pictures = pictures ? document.querySelectorAll(pictures).length : 0;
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
      if (el.tagName === 'svg') continue; const kids = [...el.children].filter(k => visible(k) && inFlow(cs(k)) && isBlockish(cs(k)));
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
    if (bgc && bgc[3] > 0) {
      out.fills.push({ color: hex(bgc), el: id });
      const under = el.parentElement ? backdrop(el.parentElement).bg : [255, 255, 255, 1];
      out.colours.push({ kind: 'fill', rgb: over(bgc, under).slice(0, 3), el: id });
    }
    // an effect nobody can see (opacity 0 on the element or an ancestor) is not on the screen
    const seen = (() => { let o = 1; for (let x = el; x && x !== document.documentElement; x = x.parentElement) { const q = getComputedStyle(x); o *= parseFloat(q.opacity); if (q.visibility === 'hidden') return false; } return o > 0.05; })();
    if (seen && s.backgroundImage && s.backgroundImage.includes('gradient')) out.gradients.push({ el: id, value: s.backgroundImage, clip: (s.webkitBackgroundClip || s.backgroundClip) === 'text' });
    if (s.boxShadow && s.boxShadow !== 'none') {
      out.shadows.push({ el: id, value: s.boxShadow });
      // a glow: a shadow layer with a blur of 8px or more in a colour that is not grey
      for (const layer of s.boxShadow.split(/,(?![^(]*\))/)) {
        const c = parseCol(layer); const nums = (layer.replace(/(rgba?|color)\([^)]*\)/g, '').match(/-?[\d.]+px/g) || []).map(parseFloat);
        if (c && c[3] > 0.15 && !/inset/.test(layer) && nums.length >= 3 && nums[2] >= 8) out.glows.push({ el: id, value: layer.trim(), rgb: c.slice(0, 3) });
      }
    }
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
      if (col && col[3] > 0 && !clip) out.colours.push({ kind: 'text', rgb: over(col, b.bg).slice(0, 3), el: id });
      out.text[out.text.length - 1].fillRgb = b.unknown ? null : b.bg.slice(0, 3);
      // a disc of initials: one to three capitals alone in a round box with a fill
      const bgOwn = parseCol(s.backgroundColor);
      if (/^\p{Lu}{1,3}$/u.test(text) && bgOwn && bgOwn[3] > 0 && Math.abs(r.width - r.height) <= 2 && r.width <= 64 && parseFloat(s.borderTopLeftRadius) >= r.width * 0.4) {
        out.initials.push({ el: id, text, node: el });
      }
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
  // initials discs: does the row or card around the disc name the person in text?
  const discs = out.initials.map(d => d.node);
  out.initials = out.initials.map(d => {
    const box = d.node.closest('li, tr, [role="listitem"], [role="row"]') || d.node.parentElement;
    let other = '';
    const walk = document.createTreeWalker(box, NodeFilter.SHOW_TEXT);
    for (let n = walk.nextNode(); n; n = walk.nextNode()) {
      if (discs.some(x => x.contains(n))) continue;
      if (n.parentElement && visible(n.parentElement)) other += n.textContent;
    }
    return { el: d.el, text: d.text, alone: !/\p{L}{2,}/u.test(other) };
  });
  // colours of svg shapes (chart marks)
  for (const sh of document.body.querySelectorAll('svg rect, svg circle, svg ellipse, svg path, svg line, svg polyline, svg polygon, svg text')) {
    const st = cs(sh); const r = sh.getBoundingClientRect();
    if (st.display === 'none' || st.visibility === 'hidden' || (r.width === 0 && r.height === 0)) continue;
    for (const k of ['fill', 'stroke']) { const c = parseCol(st[k]); if (c && c[3] > 0.15) out.colours.push({ kind: 'svg-' + k, rgb: c.slice(0, 3), el: sel(sh) }); }
  }
  // marks of data that name their value: data-value on the mark, grouped by the nearest data-chart (or the parent)
  for (const m of document.body.querySelectorAll('[data-value]')) {
    if (!visible(m)) continue;
    const chart = m.parentElement.closest('[data-chart]') || m.parentElement;
    const axis = (chart.getAttribute('data-axis') || 'x') === 'y' ? 'height' : 'width';
    const r = m.getBoundingClientRect();
    out.marks.push({ chart: sel(chart), el: sel(m), value: parseFloat(m.getAttribute('data-value')), size: Math.round(r[axis] * 100) / 100, axis });
  }
  // page grounds: html, body and any in-flow block that covers at least a third of the viewport width and 200px of height
  out.grounds = [];
  const vw = window.innerWidth;
  for (const el of [document.documentElement, document.body, ...vis]) {
    const s = cs(el); const c = parseCol(s.backgroundColor);
    if (!c || c[3] < 0.5) continue;
    const r = el.getBoundingClientRect();
    if (el !== document.documentElement && el !== document.body && (r.width < vw / 3 || r.height < 200)) continue;
    out.grounds.push({ el: el === document.documentElement ? 'html' : el === document.body ? 'body' : sel(el), color: hex(c), rgb: c.slice(0, 3) });
  }
  out.rootPx = parseFloat(getComputedStyle(document.documentElement).fontSize);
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
// a page that grows with the window sets its root size (html { font-size: clamp(...) }): its steps are the scale times root / 16
const rootK = (raw.rootPx || 16) / 16;
const offScale = spaceVals.filter(v => v.value !== 0 && !cfg.scale.some(q => Math.abs(q - v.value) < .05 || Math.abs(q * rootK - v.value) <= .6));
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

// cream ground: a light, warm, faintly tinted fill (hue 15 to 75, saturation 4 to 70 percent, lightness 82 percent or more)
const hsl = ([r, g, b]) => { r /= 255; g /= 255; b /= 255; const mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2; let h = 0, s = 0;
  if (mx !== mn) { const d = mx - mn; s = l > 0.5 ? d / (2 - mx - mn) : d / (mx + mn); h = mx === r ? ((g - b) / d + (g < b ? 6 : 0)) : mx === g ? (b - r) / d + 2 : (r - g) / d + 4; h *= 60; }
  return [Math.round(h), Math.round(s * 100), Math.round(l * 100)]; };
const cream = (raw.grounds || []).map(g => ({ ...g, hsl: hsl(g.rgb) })).filter(g => g.hsl[2] >= 82 && g.hsl[0] >= 15 && g.hsl[0] <= 75 && g.hsl[1] >= 4 && g.hsl[1] <= 70);
add('cream-ground', 'page grounds and large panels in a cream, beige, sand or warm paper tint (only the person\'s quoted words allow one, COLOR-10)',
  { measured: (raw.grounds || []).length, found: cream.map(g => ({ el: g.el, color: g.color, hsl: g.hsl })) },
  cream.length === 0, cream.map(g => g.el + ' ' + g.color + ' hsl(' + g.hsl.join(',') + ')'));

// OKLCH of an sRGB colour: [lightness 0..1, chroma, hue degrees]
const oklch = ([r, g, b]) => {
  const lin = v => { v /= 255; return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
  const R = lin(r), G = lin(g), B = lin(b);
  const l = Math.cbrt(0.4122214708 * R + 0.5363325363 * G + 0.0514459929 * B);
  const m = Math.cbrt(0.2119034982 * R + 0.6806335226 * G + 0.1073688791 * B);
  const s = Math.cbrt(0.0883024619 * R + 0.2817188376 * G + 0.6299787005 * B);
  const L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s;
  const A = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s;
  const Bb = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s;
  return [L, Math.hypot(A, Bb), (Math.atan2(Bb, A) * 180 / Math.PI + 360) % 360];
};
const toHex = (c) => '#' + c.map(v => Math.round(v).toString(16).padStart(2, '0')).join('').toUpperCase();

// hues: chromatic colours of fills, text and svg marks; greys apart; one hue at other lightness counts once
const chroma = raw.colours.map(c => ({ ...c, lch: oklch(c.rgb) })).filter(c => c.lch[1] >= L.hueChroma);
const sortedH = [...chroma].sort((a, b) => a.lch[2] - b.lch[2]);
const groups = [];
for (const c of sortedH) {
  const g = groups[groups.length - 1];
  if (g && c.lch[2] - g.last <= L.hueMerge) { g.items.push(c); g.last = c.lch[2]; } else groups.push({ first: c.lch[2], last: c.lch[2], items: [c] });
}
if (groups.length > 1 && groups[0].first + 360 - groups[groups.length - 1].last <= L.hueMerge) { const w = groups.pop(); groups[0].items.push(...w.items); groups[0].first = w.first; }
const hueList = groups.map(g => ({ hue: Math.round(g.items[0].lch[2]), colours: uniq(g.items.map(i => toHex(i.rgb))).slice(0, 6), uses: g.items.length, sample: uniq(g.items.map(i => i.el)).slice(0, 3) }));
add('hues', 'distinct chromatic hues across fills, text and chart marks; greys and one hue at other lightness count once, hues within ' + L.hueMerge + ' degrees are one (limit ' + L.hues + ', COLOR-3)',
  { count: groups.length, limit: L.hues, merge: L.hueMerge, hues: hueList }, groups.length <= L.hues,
  groups.length > L.hues ? hueList.map(h => 'hue ' + h.hue + ' ' + h.colours.join('/') + ' (' + h.sample[0] + ')') : []);

// filled labels: text on a saturated fill in the mid-tone band
const midTone = raw.text.filter(t => t.fillRgb).map(t => ({ ...t, lch: oklch(t.fillRgb) }))
  .filter(t => t.lch[1] >= L.fillChroma && t.lch[0] * 100 >= L.midTone[0] && t.lch[0] * 100 <= L.midTone[1]);
add('filled-labels', 'text on a saturated fill in the mid-tone band, OKLCH lightness ' + L.midTone[0] + ' to ' + L.midTone[1] + ' percent (COLOR-6): the fill is the ink or a deep accent',
  { measured: raw.text.filter(t => t.fillRgb).length, found: midTone.map(t => ({ el: t.el, fill: t.bgHex, lightness: Math.round(t.lch[0] * 100), chroma: Math.round(t.lch[1] * 1000) / 1000 })) },
  midTone.length === 0, midTone.map(t => t.el + ' on ' + t.bgHex + ' L' + Math.round(t.lch[0] * 100)));

// gradient surfaces: each distinct gradient or coloured glow counts once
const glows = raw.glows.filter(g => oklch(g.rgb)[1] >= L.hueChroma);
const surf = {};
for (const g of raw.gradients) (surf['gradient ' + g.value] = surf['gradient ' + g.value] || []).push(g.el);
for (const g of glows) (surf['glow ' + g.value] = surf['glow ' + g.value] || []).push(g.el);
const surfList = Object.entries(surf).map(([k, els]) => ({ kind: k.split(' ')[0], value: k.slice(k.indexOf(' ') + 1).slice(0, 80), elements: els.length, first: els[0] }));
add('gradient-surfaces', 'gradient fills, gradient rings and coloured glows on the screen, a repeated one counted once (limit ' + L.gradientSurfaces + ', CRAFT-5)',
  { count: surfList.length, limit: L.gradientSurfaces, found: surfList }, surfList.length <= L.gradientSurfaces,
  surfList.length > L.gradientSurfaces ? surfList.map(x => x.first + ' ' + x.kind) : []);

// initials alone: a disc of initials with no name in text in its row or card
const alone = raw.initials.filter(i => i.alone);
add('initials', 'discs of initials with no name in text beside them (TABLE-1)', { count: raw.initials.length, alone: alone.map(i => ({ el: i.el, text: i.text })) },
  alone.length === 0, alone.map(i => i.el + ' ' + i.text));

// proportion: in each chart, size per unit of value is the same for every mark
const charts = {};
for (const m of raw.marks) if (Number.isFinite(m.value) && m.value > 0) (charts[m.chart] = charts[m.chart] || []).push(m);
const off = []; let checked = 0;
for (const [chart, ms] of Object.entries(charts)) {
  if (ms.length < 2) continue; checked++;
  const per = ms.map(m => m.size / m.value).sort((a, b) => a - b); const med = per[Math.floor(per.length / 2)];
  for (const m of ms) { const exp = med * m.value; if (Math.abs(m.size - exp) > Math.max(1, exp * L.proportionTolerance / 100)) off.push({ chart, el: m.el, value: m.value, size: m.size, expected: Math.round(exp * 10) / 10, axis: m.axis }); }
}
add('proportion', 'marks with data-value: each ' + 'length proportional to its value within ' + L.proportionTolerance + ' percent of its chart (DATA-4); not applicable when the page names no values',
  { charts: checked, marks: raw.marks.length, off }, off.length === 0, off.map(o => o.el + ' value ' + o.value + ' is ' + o.size + 'px, expected ' + o.expected));

for (const [id, key, what] of [['gradients', 'gradients', 'gradients in use'], ['shadows', 'shadows', 'box-shadow or text-shadow in use'], ['blur', 'blurs', 'backdrop blur or blur filter in use']]) {
  const list = raw[key]; const off = cfg.effects[id] === 'off';
  add(id, what + (off ? ' (config: off, fails when used)' : ' (report)'), { count: list.length, setting: off ? 'off' : 'report', found: list.map(x => ({ el: x.el, value: x.value })) }, !(off && list.length > 0), off ? list.map(x => x.el) : []);
}

const result = { page: path.basename(pagePath), width: args.width, config: fs.existsSync(cfgPath) ? path.basename(cfgPath) : null, measuredAt: new Date().toISOString(),
  elements: raw.elements, summary: { checks: checks.length, failed: checks.filter(c => !c.pass).map(c => c.id) }, checks };
fs.writeFileSync(base + '.measures.json', JSON.stringify(result, null, 2) + '\n');

// ---------- table ----------
const pad = (s, n) => String(s).padEnd(n);
console.log(pad('check', 18) + pad('result', 7) + 'measured');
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
    case 'cream-ground': m = v.found.length ? v.found.map(f => f.el + ' ' + f.color).join('; ') : v.measured + ' grounds, none warm'; break;
    case 'hues': m = v.count + ' of max ' + v.limit + ' (' + v.hues.map(h => h.hue + '°').join(', ') + ')'; break;
    case 'filled-labels': m = v.found.length + ' text(s) on a mid-tone fill, ' + v.measured + ' measured'; break;
    case 'gradient-surfaces': m = v.count + ' of max ' + v.limit; break;
    case 'initials': m = v.count + ' disc(s), ' + v.alone.length + ' without a name'; break;
    case 'proportion': m = v.charts ? v.charts + ' chart(s), ' + v.off.length + ' mark(s) off' : 'no marks name a value'; break;
    case 'title-style': m = v.titles.map(t => t.el + ' ' + t.colors.length + ' colour(s)').join('; ') || 'no titles'; break;
    default: m = v.count + ' used, setting ' + v.setting;
  }
  console.log(pad(c.id, 18) + pad(c.pass ? 'pass' : 'FAIL', 7) + m);
  if (!c.pass) for (const f of c.failed.slice(0, 6)) console.log(pad('', 25) + '- ' + f);
}
console.log(result.summary.failed.length ? 'FAILED: ' + result.summary.failed.join(', ') : 'all checks pass');
if (raw.pictures) console.log('left out: the inside of ' + raw.pictures + ' drawn examples (' + cfg.pictures.join(', ') + ')');
console.log('wrote ' + base + '.measures.json');
process.exit(result.summary.failed.length ? 1 : 0);
