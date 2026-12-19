/* The places and how one moves between them. */
import { $, $$, api, stream, toast, acts, ic, el, esc, LOGO, Locked, still } from './ui.js';
import { loadScenes } from './scene.js';
import { home } from './home.js';
import { assess } from './assess.js';
import { rulesWall, rulePlate } from './rules.js';
import { ruleWriter } from './write.js';
import { ruleEditor } from './editor.js';
import { layoutsWall, composer } from './layouts.js';
import { connect } from './connect.js';
import { docs } from './docs.js';
import { tune } from './tune.js';
import { ruleBook } from './book.js';
import { keyDialog, keyState } from './key.js';

const HOLD = `<div class="hold3" aria-label="Loading">${'<i></i>'.repeat(8)}</div>`, main = $('#main'), file = $('#file'); let here = null, busy = null, after = null; $('.logo').innerHTML = LOGO;
const titles = { home: 'Assess', rules: 'Rules', layouts: 'Layouts', connect: 'Connect', docs: 'Docs', desk: 'Assess' , tune: 'Tune'};
function place(page) { document.body.dataset.page = page; document.title = `${titles[page] || 'Lean Design'} · Lean Design`; $$('.bar nav a').forEach((a) => (a.dataset.at === (page === 'desk' ? 'home' : page) ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'))); }
const swap = (fn) => (document.startViewTransition && !matchMedia('(prefers-reduced-motion: reduce)').matches ? document.startViewTransition(fn).updateCallbackDone : fn());

async function route() {
  const [, a = '', b = '', c = ''] = location.hash.split('/'); if (busy && a === 'a' && b === busy) return; busy = null;
  const leave = () => { if (here && here.leave) here.leave(); here = null; main.className = ''; acts(''); };
  try {
    if (a === 'a') { const A = await api('/assessments/' + encodeURIComponent(b)); await loadScenes(); await swap(() => { leave(); place('desk'); here = assess(main, `/api/assessments/${A.id}/picture.jpg`, A.size); return here.show(A); }); }
    else if (a === 'x') { const A = await api('/examples/' + encodeURIComponent(b)); await loadScenes(); await swap(() => { leave(); place('desk'); here = assess(main, `/api/examples/${encodeURIComponent(b)}.jpg`, A.size, true); return here.show(A); }); }
    else if (a === 'rules') { if (document.body.dataset.page !== 'rules') { leave(); place('rules'); main.innerHTML = HOLD; } await loadScenes(); if (b) { leave(); place('rules'); /* the rule page is the conditions page; the form with finite cases (editor.js) joins it when its routes and its look are ready */ here = b === 'new' ? await ruleWriter(main) : await rulePlate(main, decodeURIComponent(b)); } else { leave(); place('rules'); here = await rulesWall(main); } }
    else if (a === 'layouts') { if (document.body.dataset.page !== 'layouts') { leave(); place('layouts'); main.innerHTML = HOLD; } else { leave(); place('layouts'); } here = b === 'new' ? await composer(main, c) : await layoutsWall(main, b, c); }
    else if (a === 'docs') { if (document.body.dataset.page !== 'docs') { leave(); place('docs'); } here = await docs(main, b || 'start', c); }
    else if (a === 'connect') { leave(); place('connect'); here = await connect(main); }
    else if (a === 'tune') { leave(); place('tune'); here = await tune(main); }
    else { const L = (await api('/assessments?limit=24')).assessments; await swap(() => { leave(); place('home'); here = home(main, L, pick); site(main); }); loadScenes(); ruleBook().catch(() => {}); }
  } catch (e) { leave(); if (e instanceof Locked) return gate(); place('home'); main.innerHTML = `<div class="gate"><h1>${esc(e.message)}</h1><a class="pill main" href="#/">Back to the start</a></div>`; }
}
/* the server is locked with a token */
function gate() { main.innerHTML = '<form class="gate"><h1>Enter the access token</h1><input class="field" type="password" name="t" autocomplete="current-password" aria-label="Access token" required><button class="pill main">Open</button></form>'; $('input', main).focus(); $('form', main).onsubmit = async (e) => { e.preventDefault(); try { await api('/session', { json: { token: e.target.t.value } }); route(); } catch (x) { toast(x instanceof Locked ? 'That token is not accepted' : x.message); } }; }

/* a picture comes in: by the button, by a drop anywhere, or pasted */
function pick(follow) { after = follow || null; file.value = ''; file.click(); }
file.onchange = () => file.files[0] && take(file.files[0], after);
async function take(f, follow, spot) {
  if (!/^image\/(png|jpe?g|webp)$/.test(f.type)) return toast('Use a PNG, a JPEG or a WebP picture'); const url = URL.createObjectURL(f), im = new Image(); im.src = url; try { await im.decode(); } catch { return toast('That picture does not open'); }
  if (here && here.leave) here.leave(); busy = 'now'; depart(); place('desk'); const k = Math.min(1, 2000 / Math.max(im.naturalWidth, im.naturalHeight)), size = [Math.round(im.naturalWidth * k), Math.round(im.naturalHeight * k)], off = new AbortController(); let gone = false;
  const D = here = assess(main, url, size), live = D.reading(spot || { x: innerWidth / 2, y: innerHeight / 2 }, () => { gone = true; off.abort(); busy = null; if (location.hash === '#/' || !location.hash) route(); else location.hash = '#/'; }); document.title = 'Reading · Lean Design'; ruleBook().then((b) => live.rules(b)).catch(() => {}); const body = new FormData(); body.append('file', f);
  try { const end = await stream(`/assess?stream=1${follow ? '&after=' + encodeURIComponent(follow) : ''}`, { body, signal: off.signal }, (e) => here === D && live.on(e)); if (!end || !end.done) throw new Error((end && end.error) || 'The connection to the engine closed.'); const A = end.done; if (here !== D) return toast(`${A.screen ? A.screen.name : 'Your screen'}: ${Math.round(A.score)} of 100`, '#/a/' + A.id); await Promise.all([live.end(A), loadScenes()]); if (here !== D) return; busy = A.id; history.pushState(null, '', '#/a/' + A.id); await swap(() => D.show(A)); } catch (e) { if (gone || here !== D) return; busy = null; if (e instanceof Locked) return gate(); live.fail(e.message, () => take(f, follow)); if (e.need === 'key' && await keyDialog(await keyState(), true)) take(f, follow); }
}
/* the address of a site comes in on the first page: its picture is taken on the server, then the reading is the usual one */
function site(root) {
  const place_ = $('.place', root); if (!place_) return;
  const form = el(`<form class="site" novalidate><div class="siteRow"><input class="field" name="a" type="text" placeholder="yoursite.com" aria-label="Site address" autocomplete="url" inputmode="url" autocapitalize="off" spellcheck="false"><button class="pill main">Score it</button></div><p class="siteSay" role="status" aria-live="polite"></p></form>`);
  place_.append(form);
  form.onsubmit = (e) => { e.preventDefault(); const v = form.a.value.trim(); if (!v || form.classList.contains('busy')) return; takeSite(v, form); };
}
/* From the press on "Score it": a browser window takes the centre, the steps of the server move a thin bar, the picture glides once inside the window, then the reading opens. */
const STEPS4 = ['Finding the site', 'Loading the page', 'Scrolling to its end', 'Taking the picture'], tick = (ms) => new Promise((ok) => setTimeout(ok, ms));
function fetchWindow(hero, address) {
  const blocks = [[62, 9], [100, 4], [96, 4], [88, 4], [100, 22], [70, 4], [92, 4], [54, 4]].map(([w, h], i) => `<i style="--w:${w}%;--h:${h}%;--d:${(i * 0.32).toFixed(2)}s"></i>`).join('');
  const w = el(`<div class="fetch" role="status" aria-label="Opening the site"><div class="fwin"><div class="fbar"><i></i><i></i><i></i><span class="faddr">${esc(address)}</span></div><div class="fbody"><div class="fpage">${blocks}</div></div></div><p class="fline">${STEPS4[0]}</p><div class="ftrack"><b></b></div><button type="button" class="pill fcancel">Cancel</button></div>`);
  hero.append(w); hero.classList.add('fetching'); return w;
}
async function takeSite(address, form) {
  const hero = (form && form.closest('.hero7')) || $('.hero7', main), off = new AbortController(); let D = null, live = null, gone = false, win = null, ready = false, held = [], bar = 0;
  const say = (t) => { const p = form && form.isConnected && $('.siteSay', form); if (p) p.textContent = t || ''; };
  const onkey = (e) => { if (e.key === 'Escape' && win) stop(); };
  const back = () => { if (win) { win.remove(); win = null; } if (hero && hero.isConnected) hero.classList.remove('fetching'); if (form && form.isConnected) { form.classList.remove('busy'); $('button', form).disabled = false; } document.removeEventListener('keydown', onkey); };
  const stop = () => { if (gone) return; gone = true; queue = []; clearTimeout(timer); off.abort(); back(); say(''); if (form && form.isConnected) form.a.focus(); };
  if (form && hero) { form.classList.add('busy'); $('button', form).disabled = true; say(''); win = fetchWindow(hero, address); document.addEventListener('keydown', onkey); $('.fcancel', win).onclick = stop; }
  /* each step stays in view at least 450 ms, so that a fast site still shows them in order; the bar never moves back */
  let queue = [], timer = 0;
  const apply = ([n, text]) => { if (!win || n <= bar) return; bar = n; $('.fline', win).textContent = text; $('.ftrack b', win).style.width = (n / STEPS4.length * 100) + '%'; };
  const pump = () => { if (timer || !queue.length) return; apply(queue.shift()); timer = setTimeout(() => { timer = 0; pump(); }, 450); };
  const step = (n, text) => { queue.push([n, text]); pump(); };
  const begin = (p) => {
    const url = URL.createObjectURL(new Blob([Uint8Array.from(atob(p.jpeg), (c) => c.charCodeAt(0))], { type: 'image/jpeg' }));
    if (here && here.leave) here.leave(); busy = 'now'; depart(); place('desk'); document.removeEventListener('keydown', onkey);
    D = here = assess(main, url, p.size); live = D.reading({ x: innerWidth / 2, y: innerHeight / 2 }, () => { gone = true; off.abort(); busy = null; if (location.hash === '#/' || !location.hash) route(); else location.hash = '#/'; }); document.title = 'Reading · Lean Design'; ruleBook().then((b) => live.rules(b)).catch(() => {});
    ready = true; held.forEach((e) => here === D && live.on(e)); held = [];
  };
  /* the picture shows inside the window and glides once from its top to its end */
  const glide = async (p) => {
    if (!win) return begin(p);
    const body = $('.fbody', win), img = new Image(); img.className = 'fshot'; img.alt = ''; img.src = 'data:image/jpeg;base64,' + p.jpeg;
    try { await img.decode(); } catch { /* shown as it is */ }
    if (gone) return; body.append(img); $('.fpage', win).style.opacity = 0; step(STEPS4.length, STEPS4[3]);
    const far = img.getBoundingClientRect().height - body.getBoundingClientRect().height;
    if (!still.matches && far > 4) { const a = img.animate([{ transform: 'translateY(0)' }, { transform: `translateY(${-far}px)` }], { duration: 2000, easing: 'cubic-bezier(.45,0,.55,1)', fill: 'forwards' }); try { await a.finished; } catch { /* stopped */ } } else await tick(still.matches ? 400 : 200);
    if (gone) return; begin(p);
  };
  let shown = null;
  try {
    const end = await stream('/assess/site?stream=1', { json: { address }, signal: off.signal }, (e) => {
      if (gone) return;
      if (e.step) step(e.step.n, e.step.text);
      else if (e.picture) shown = glide(e.picture);
      else if (ready && D && here === D) live.on(e); else held.push(e);
    });
    if (gone) return;
    if (!end || !end.done) throw new Error((end && end.error) || 'The connection to the engine closed.');
    await shown; if (gone) return;
    const A = end.done; if (here !== D) return toast(`${A.screen ? A.screen.name : 'Your site'}: ${Math.round(A.score)} of 100`, '#/a/' + A.id);
    await Promise.all([live.end(A), loadScenes()]); if (here !== D) return; busy = A.id; history.pushState(null, '', '#/a/' + A.id); await swap(() => D.show(A));
  } catch (e) {
    if (gone) return; if (e instanceof Locked) { back(); return gate(); }
    if (D && here === D) { busy = null; live.fail(e.message, () => takeSite(address, null)); if (e.need === 'key' && await keyDialog(await keyState(), true)) takeSite(address, null); return; }
    back(); if (form && form.isConnected) say(e.message); else toast(e.message);
    if (e.need === 'key' && await keyDialog(await keyState(), true)) takeSite(address, form);
  }
}
/* what was on the screen goes back into the dark while the picture comes forward */
function depart() { const old = main.firstElementChild; if (!old || matchMedia('(prefers-reduced-motion: reduce)').matches) return; const w = el('<div class="leaving" inert aria-hidden="true"></div>'); w.append(old); document.body.append(w); w.animate([{ opacity: 1, transform: 'none' }, { opacity: 0, transform: 'scale(1.08)' }], { duration: 520, easing: 'cubic-bezier(.4,0,.6,1)', fill: 'forwards' }).onfinish = () => w.remove(); }
let depth = 0; const pics = (e) => [...(e.dataTransfer ? e.dataTransfer.types : [])].includes('Files');
addEventListener('dragenter', (e) => { if (!pics(e) || (here && here.take)) return; e.preventDefault(); depth++; document.body.classList.add('over'); }); addEventListener('dragover', (e) => pics(e) && e.preventDefault()); addEventListener('dragleave', (e) => { if (pics(e) && --depth <= 0) { depth = 0; document.body.classList.remove('over'); } });
addEventListener('drop', (e) => { if (!pics(e)) return; e.preventDefault(); depth = 0; document.body.classList.remove('over'); const f = e.dataTransfer.files[0]; if (f) here && here.take ? here.take(f) : take(f, null, { x: e.clientX, y: e.clientY }); });
/* a reading in view is never replaced by a paste alone: the pasted picture asks first */
function askRead(f) { if (document.querySelector('dialog.ask[open]')) return; const url = URL.createObjectURL(f), d = el(`<dialog class="ask"><h2>Read the pasted picture?</h2><div class="askp"><img src="${url}" alt=""><p><b>Pasted picture</b><span class="soft">New reading</span></p></div><form method="dialog"><button class="pill" value="no">Not now</button><button class="pill main" value="yes" autofocus>Read it</button></form></dialog>`); document.body.append(d); d.onclose = () => { const yes = d.returnValue === 'yes'; d.remove(); URL.revokeObjectURL(url); if (yes) take(f); }; d.showModal(); }
addEventListener('paste', (e) => { const f = [...(e.clipboardData ? e.clipboardData.files : [])][0]; if (f) { e.preventDefault(); here && here.take ? here.take(f) : document.body.dataset.page === 'desk' ? askRead(f) : take(f); } });
document.addEventListener('pick', (e) => pick(e.detail && e.detail.after));
document.addEventListener('remove', async (e) => { const A = e.detail, d = el(`<dialog class="ask"><h2>Delete this assessment?</h2><div class="askp"><img src="/api/assessments/${A.id}/small.jpg" alt=""><p><b>${esc(A.screen ? A.screen.name : 'Screen')}</b><span class="soft">${esc(A.at)}</span></p></div><form method="dialog"><button class="pill" value="no">Keep</button><button class="pill main" value="yes">Delete</button></form></dialog>`); document.body.append(d); d.onclose = async () => { const yes = d.returnValue === 'yes'; d.remove(); if (!yes) return; try { await api('/assessments/' + A.id, { method: 'DELETE' }); toast('Deleted'); location.hash = '#/'; } catch (x) { toast(x.message); } }; d.showModal(); });
addEventListener('hashchange', route); route();
