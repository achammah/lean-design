/* A rule at work: the same small scene once wrong, once right. The scenes live in app/scenes and are served at /scenes. */
import { $, $$, ic, still } from './ui.js';
let ready = null;
export function loadScenes() { return ready ||= fetch('/scenes/index.json').then((r) => (r.ok ? r.json() : [])).then((L) => Promise.all(L.map((n) => new Promise((ok) => { const c = document.createElement('link'); c.rel = 'stylesheet'; c.href = `/scenes/${n}.css`; document.head.append(c); const s = document.createElement('script'); s.src = `/scenes/${n}.js`; s.onload = s.onerror = ok; document.head.append(s); })))).catch(() => []); }
export const hasScene = (id) => !!(window.SCENES || {})[id];
export function scene(id, big) { const s = (window.SCENES || {})[id]; return s ? `<div class="lit ${big ? 'big' : ''} is-wrong" data-scene="${id}" style="--period:${s.period}ms"><div class="scene" inert>${s.html}</div><button class="said" data-flip aria-label="Show the other state"><span class="w">${ic('x')}Wrong</span><span class="r">${ic('check')}Right</span></button></div>` : ''; }
const set = (e, right) => { e.classList.toggle('is-right', right); e.classList.toggle('is-wrong', !right); };
export function armScenes(root) { $$('[data-scene]', root).forEach((e) => { if (e.dataset.armed) return; e.dataset.armed = 1; let t = 0, hold = false; const s = window.SCENES[e.dataset.scene], turn = () => { if (!e.isConnected) return clearInterval(t); if (!hold && !document.hidden) set(e, e.classList.contains('is-wrong')); }; if (!still.matches) { setTimeout(() => e.isConnected && set(e, true), 1100); t = setInterval(turn, Math.max(2600, s.period)); } $('[data-flip]', e).onclick = (ev) => { ev.stopPropagation(); hold = true; set(e, e.classList.contains('is-wrong')); }; }); }
export { set as setScene };
