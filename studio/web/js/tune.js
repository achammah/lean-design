/* Tune: two designs of one set stand in the dark room; the one in question is lit. A pick is saved for this person,
   and from 30 picks on the site fits this person's weights. Contract: docs/TUNE.md. Elements and their jobs: the study of the leading products (kept outside the public copy). */
import { $, $$, esc, num, api, toast, el, phone } from './ui.js';

const START = 30, SETTLED = 200;
const KIND = { fault: 'Fault', strength: 'Strength' };

/* until the site's own sets answer, the page shows the look on the library's screens and saves nothing */
async function library() {
  const items = (await api('/examples/walk')).items || [], group = (key) => { const by = {}; items.forEach((x) => { (by[key(x) || 'Library'] ||= []).push(x); }); return Object.entries(by).filter(([, v]) => v.length >= 2); };
  let groups = group((x) => x.screen); if (!groups.length) groups = group((x) => x.source); if (!groups.length) groups = group(() => 'Library');
  if (!groups.length) throw new Error('The library holds fewer than two screens.');
  const all = groups.flatMap(([, v]) => v);
  let n = 0;
  return {
    next() { const [k, v] = groups[n++ % groups.length], i = Math.floor(Math.random() * v.length); let j = Math.floor(Math.random() * (v.length - 1)); if (j >= i) j++; return { pair: [v[i], v[j]].map((x) => ({ id: x.id, w: x.size[0], h: x.size[1], pic: x.pic, score: x.score })), set: { id: k, name: k }, repeat: false }; },
    count: all.length,
  };
}

export async function tune(main) {
  let sets = [], set = 'any', S = null, P = null, busy = false, shown = 0, demo = null, picks0 = 0;
  try { sets = await api('/tune/sets'); if (!sets.length) throw new Error('no sets'); } catch { try { demo = await library(); } catch { demo = null; } }
  if (!sets.length && !demo) { main.innerHTML = '<div class="gate"><h1>No sets yet</h1><a class="pill main" href="#/">Back to the start</a></div>'; return {}; }

  main.innerHTML = `<section class="tune${demo ? ' tdemo' : ''}">
    <div class="tduel" role="group" aria-label="Two designs"><button class="tside" data-i="0" aria-label="Left design"><img alt=""><b class="tsc"></b></button><button class="tside" data-i="1" aria-label="Right design"><img alt=""><b class="tsc"></b></button></div>
    <footer class="tunder"><button class="pill tsetb" data-sets></button><p class="tsaid" aria-live="polite"></p>
      <p class="tkeys"><kbd>←</kbd><kbd>→</kbd><span>Pick</span><kbd>↓</kbd><span>Skip</span><kbd>Z</kbd><span>Undo</span><kbd>F</kbd><span>Full size</span>${demo ? '' : '<kbd>R</kbd><span>Order</span><kbd>W</kbd><span>Weights</span>'}</p></footer>
    <aside class="ttaste" aria-label="Your taste"><h1>Tune</h1>${demo ? '<p class="tnote">Preview · nothing is saved</p>' : ''}
      <p class="tlead"></p><p class="tcount"><b></b><span></span></p><div class="tmeter" aria-hidden="true"><i></i></div>
      <label class="tuse" hidden><input type="checkbox"><span>My taste on my screens</span></label><p class="twhy" hidden></p><dl class="tagree"></dl>
      <h2 class="tmh tsh" hidden>My screens<em>before → mine</em></h2><ol class="tscr"></ol>
      <h2 class="tmh tmo" hidden>Counts more for me<em>× the tool’s weight</em></h2><ol class="tmoved tmu"></ol><h2 class="tmh tml" hidden>Counts less for me</h2><ol class="tmoved tmd"></ol>
      <p class="tfoot"></p><section class="ttun" aria-label="Tunings" hidden><h2 class="tmh">Tunings</h2><ul class="ttl"></ul></section><div class="tbase"><button class="treset" hidden>Reset my tuning</button><button class="pill s tweights" hidden>Weights</button></div></aside>
    <dialog class="tdlg"></dialog></section>`;
  const root = $('.tune', main), duel = $('.tduel', root), sides = $$('.tside', root), said = $('.tsaid', root), dlg = $('.tdlg', root);
  /* each tile takes the shape of its design, as large as its half of the stage allows */
  const fit = () => {
    if (!P || !P.pair || duel.hidden || phone.matches) { sides.forEach((b) => { b.style.width = b.style.height = ''; }); return; }
    const cs = getComputedStyle(sides[0]), pad = parseFloat(cs.paddingLeft) + parseFloat(cs.paddingRight), cw = (duel.clientWidth - (parseFloat(getComputedStyle(duel).columnGap) || 0)) / 2, ch = duel.clientHeight;
    sides.forEach((b, i) => { const im = $('img', b), q = P.pair[i], ar = q.w && q.h ? q.w / q.h : im.naturalWidth ? im.naturalWidth / im.naturalHeight : 1.5, w = Math.max(120, Math.min(cw - pad, (ch - pad) * ar)); b.style.width = Math.round(w + pad) + 'px'; b.style.height = Math.round(w / ar + pad) + 'px'; });
  };

  let pollT = 0, WK = '', WL = null, wasOn = false, told = false, waitT = 0;
  /* what counts more and less for this person: each fault's weight as a multiple of the tool's own, named by the rule's plain sentence */
  const weighed = () => {
    const F = (WL || []).filter((x) => x.kind !== 'strength' && x.mine != null && x.default > 0).map((x) => ({ name: x.say || x.name || x.rule, r: x.mine / x.default }));
    const up = F.filter((x) => x.r >= 1.15).sort((a, b) => b.r - a.r).slice(0, 4), dn = F.filter((x) => x.r <= .87).sort((a, b) => a.r - b.r).slice(0, 4);
    const B = S && S.bounds && S.bounds.weight, edge = (x) => B && x.r >= B[1] - 1e-6 ? ', the most' : B && x.r <= B[0] + 1e-6 ? ', the least' : '';  /* the multiples the fit can give, as the fit states them */
    const row = (x, c) => `<li class="${c}"><span>${esc(x.name)}</span><i><s style="width:${Math.min(100, 25 * x.r)}%"></s></i><b>×${num(x.r, x.r < 10 ? 1 : 0)}${edge(x)}</b></li>`;
    $('.tmu', root).innerHTML = up.map((x) => row(x, 'tup')).join(''); $('.tmd', root).innerHTML = dn.map((x) => row(x, 'tdn')).join('');
    $('.tmo', root).hidden = !up.length; $('.tml', root).hidden = !dn.length;
  };
  const state = () => {
    const picks = S ? (S.counted ?? S.picks) : picks0, early = picks < START, A = S && S.agreement, H = S && S.house;
    const no = !!S && !early && S.usable === false, live = !!S && !early && S.usable === true, on = live && !!S.use;
    $('.tlead', root).textContent = demo ? 'Pick the design you like more.' : early ? `Pick the design you like more. From ${START} picks the site starts to learn your taste.` : no && picks >= 150 ? 'The tool’s rules do not explain these picks. Your screens keep the tool’s score.' : no ? 'Keep picking. The site tries again every 10 picks.' : !live ? `The site is learning your taste.${S && S.next_fit ? ` Next try at ${num(S.next_fit)} picks.` : ''}` : on ? 'Your taste is on. Your screens are scored your way.' : 'Your taste is off. Your screens show the tool’s score.';
    $('.tcount b', root).textContent = num(picks); $('.tcount span', root).textContent = early ? `of ${num(START)} picks` : 'picks';
    $('.tmeter i', root).style.width = Math.min(100, 100 * picks / START) + '%'; root.classList.toggle('ttuned', !early);
    const U = $('.tuse', root); U.hidden = !live; if (S) $('input', U).checked = !!S.use;
    const Y = $('.twhy', root); Y.hidden = !no; Y.innerHTML = no ? `<b>Not applied yet</b>${esc(S.why || '')}` : '';
    $('.tagree', root).innerHTML = live && A && A.mine != null ? `<dt>Predicts my picks</dt><dd><b>${num(100 * A.mine)}</b> of 100<span>the tool alone ${num(100 * A.house)}</span>${(A.picks ?? S.fitted_on) != null ? `<small>of picks it had not seen</small><small>from ${tpicks(A.picks ?? S.fitted_on)}</small>` : '<small>of picks it had not seen</small>'}${S.refit_for ? `<em>Updating to ${num(S.refit_for)}</em>` : ''}</dd>` : '';
    clearTimeout(pollT); if (S && S.refit_for && !demo) pollT = setTimeout(async () => { if (!root.isConnected) return; try { S = await api('/tune/state'); state(); } catch { /* the next pick asks again */ } }, 2000);
    const R = live ? (S.screens || []) : [];
    $('.tsh', root).hidden = !R.length;
    $('.tscr', root).innerHTML = R.map((x) => `<li><a href="#/a/${esc(x.id)}"><img src="${esc(x.pic || '/api/assessments/' + encodeURIComponent(x.id) + '/small.jpg')}" alt=""><span>${esc(x.name || 'Screen')}</span><b>${x.score_mine == null ? num(x.score_tool) : `<small>${num(x.score_tool)} →</small> ${num(x.score_mine)}`}</b></a></li>`).join('');
    const key = live ? `${S.fit ? S.fit.text : ''}|${S.fitted_on ?? ''}` : '';
    if (!live) { WK = ''; WL = null; weighed(); } else if (key !== WK) { WK = key; api('/tune/weights').then((L) => { if (WK === key) { WL = L; weighed(); } }).catch(() => {}); }
    if (on && !wasOn && told) toast('Your taste is on'); wasOn = on; told = true;
    $('.tfoot', root).textContent = H && H.picks ? `Starting weights from ${num(H.picks)} picks of the studio` : '';
    $('.treset', root).hidden = !!demo || !S || !(S.picks > 0); $('.treset', root).textContent = on ? 'Reset my tuning' : 'Set my picks aside'; $('.tweights', root).hidden = !!demo;
  };
  const show = (p) => {
    P = p; busy = false; root.classList.remove('tpicked');
    if (!p || !p.pair) { $('.tduel', root).hidden = true; said.textContent = 'Every pair of this set is done'; return; }
    $('.tduel', root).hidden = false; said.textContent = p.repeat ? 'Seen before' : (S ? S.picks : picks0) === 0 ? 'Your pick · the better design' : '';
    sides.forEach((b, i) => { b.className = 'tside'; const im = $('img', b); im.onload = fit; im.src = p.pair[i].pic; $('.tsc', b).textContent = ''; }); fit();
    $('.tsetb', root).textContent = p.set ? p.set.name : 'Any set'; shown = performance.now();
  };
  const next = async () => show(demo ? demo.next() : await api(`/tune/next?set=${encodeURIComponent(set)}`));
  const pick = async (i) => {
    if (busy || !P || !P.pair) return; busy = true;
    const [a, b] = P.pair, w = i == null ? null : P.pair[i].id;
    if (i != null) { sides[i].classList.add('twon'); sides[1 - i].classList.add('tlost'); root.classList.add('tpicked'); }
    let R = null;
    try {
      if (demo) { picks0 += i == null ? 0 : 1; if (i != null && a.score != null && b.score != null) R = { a: a.score, b: b.score, tool_prefers: a.score === b.score ? null : a.score > b.score ? a.id : b.id }; }
      else { const r = await api('/tune/pick', { json: { a: a.id, b: b.id, winner: w, ms: Math.round(performance.now() - shown) } }); S = r.state; R = r.reveal; }
    } catch (e) { toast(e.message); busy = false; sides.forEach((s) => (s.className = 'tside')); return; }
    if (i != null && R) { $('.tsc', sides[0]).textContent = R.a == null ? '' : num(R.a); $('.tsc', sides[1]).textContent = R.b == null ? '' : num(R.b); said.textContent = R.tool_prefers == null ? '' : R.tool_prefers === w ? 'The tool agrees' : 'The tool prefers the other'; }
    state(); waitT = setTimeout(() => { waitT = 0; next().catch((e) => { toast(e.message); busy = false; }); }, i == null ? 0 : R ? 700 : 300);
  };
  const undo = async () => { if (busy || demo) return; busy = true; try { S = (await api('/tune/undo', { json: {} })).state; state(); await next(); } catch (e) { toast(e.message); busy = false; } };
  const full = (i) => { if (!P || !P.pair) return; dlg.className = 'tdlg big'; dlg.innerHTML = `<img src="${esc(P.pair[i].pic)}" alt="">`; dlg.showModal(); };
  const chooser = () => { dlg.className = 'tdlg list'; dlg.innerHTML = `<h2>Sets</h2><ul><li><button data-set="any"><span>Any set</span></button></li>${sets.map((s) => `<li><button data-set="${esc(s.id)}"${s.id === set ? ' aria-current="true"' : ''}><span>${esc(s.name)}</span><em>${num(s.picks || 0)} picks · ${num(s.count)} designs</em></button></li>`).join('')}</ul>`; dlg.showModal(); };
  const order = async () => {
    if (demo || !P || !P.set) return; const r = await api(`/tune/ranking?set=${encodeURIComponent(P.set.id)}`);
    dlg.className = 'tdlg list rank'; dlg.innerHTML = `<h2>${esc(P.set.name)}${r.steady == null ? '' : `<em>Steady ${num(r.steady, 2)}</em>`}</h2><ol>${r.designs.map((d, k) => `<li><i>${k + 1}</i><img src="/api/tune/pic/${encodeURIComponent(d.id)}" alt="" loading="lazy"><b>${num(d.rating)}</b><em>${num(d.wins)} of ${num(d.games)}</em></li>`).join('')}</ol>`; dlg.showModal();
  };
  const weights = async () => {
    if (demo) return; const L = await api('/tune/weights');
    dlg.className = 'tdlg list wts'; dlg.innerHTML = `<h2>Weights<em>per fault and strength</em></h2><dl class="tleg"><div><dt>Tool</dt><dd>built in</dd></div><div><dt>House</dt><dd>from the studio’s picks</dd></div><div><dt>Mine</dt><dd>from my picks</dd></div>${S && S.self && S.self.repeats ? `<div><dt>Same pick twice</dt><dd>${num(S.self.same)} of ${num(S.self.repeats)} pairs</dd></div>` : ''}</dl><ol><li class="twh"><span></span><em>Tool</em><em>House</em><em>Mine</em></li>${L.map((x) => `<li class="${x.kind === 'strength' ? 'tgain' : ''}"><span>${esc(x.name || x.rule)}${x.kind === 'strength' ? '<i>Strength</i>' : ''}</span><em>${num(x.default, 1)}</em><em>${num(x.house, 1)}</em><b>${x.mine == null ? '·' : num(x.mine, 1) + (x.kind !== 'strength' && x.default > 0 ? ` · ×${num(x.mine / x.default, x.mine / x.default < 10 ? 1 : 0)}` : '')}</b></li>`).join('')}</ol>`; dlg.showModal();
  };
  /* reset altogether: one window asks once; the picks are set aside under a time stamp and the starting weights score again */
  const ask = () => {
    const H = S && S.house;
    dlg.className = 'tdlg list ask'; dlg.innerHTML = `<h2>${S && S.use && S.usable ? 'Reset my tuning' : 'Set my picks aside'}</h2><dl><div><dt>Picks set aside</dt><dd>${num(S ? S.picks : 0)}</dd></div><div><dt>Weights after</dt><dd>${H && H.picks ? 'Starting weights of the studio' : 'The tool’s weights'}</dd></div><div><dt>My screens after</dt><dd>${H && H.picks ? 'Scored on the starting weights' : 'The tool’s score'}</dd></div></dl><div class="tacts"><button class="pill" data-no>Cancel</button><button class="pill main" data-reset>Reset</button></div>`; dlg.showModal();
  };
  /* the earlier tunings of this person, newest first: a press on a name renames it, "Use" asks once and makes it the current one */
  let TL = [];
  const when = (at) => { const d = new Date(String(at || '').replace(' ', 'T')); return isNaN(d) ? String(at || 'Earlier') : d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short' }) + ' ' + d.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' }); };
  const tname = (t) => t.name || when(t.at), tpicks = (n) => `${num(n)} ${n === 1 ? 'pick' : 'picks'}`;
  const tlist = () => {
    const L = TL.filter((t) => t.id !== 'current'); $('.ttun', root).hidden = !!demo || !L.length;
    $('.ttl', root).innerHTML = L.map((t) => `<li><div><button class="tnm" data-nm="${esc(t.id)}" title="Name">${esc(tname(t))}</button><small>${tpicks(t.picks)}${t.agreement && t.agreement.mine != null ? ` · ${num(100 * t.agreement.mine)} of 100` : ''}</small></div>${t.usable === true ? `<button class="pill" data-tid="${esc(t.id)}" title="Use this tuning" aria-label="Use this tuning">Use</button>` : '<span class="tnu">not used</span>'}</li>`).join('');
  };
  const tload = async () => { if (demo) return; try { TL = await api('/tune/tunings'); } catch { TL = []; } tlist(); };
  const rename = (b) => {
    const t = TL.find((x) => x.id === b.dataset.nm); if (!t) return;
    const f = el(`<input class="tnf" maxlength="40" aria-label="Name" value="${esc(t.name || '')}" placeholder="${esc(when(t.at))}">`); let done = false;
    const end = async (save) => { if (done) return; done = true; if (save) { try { Object.assign(t, await api(`/tune/tunings/${encodeURIComponent(t.id)}`, { method: 'PUT', json: { name: f.value.trim() } })); } catch (x) { toast(x.message); } } tlist(); };
    f.onkeydown = (e) => { if (e.key === 'Enter') { e.preventDefault(); end(true); } else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); end(false); } }; f.onblur = () => end(false);
    b.replaceWith(f); f.focus(); f.select();
  };
  const askUse = (id) => {
    const t = TL.find((x) => x.id === id); if (!t) return; const n = S ? S.picks : 0;
    dlg.className = 'tdlg list ask'; dlg.innerHTML = `<h2>Use a tuning</h2><dl><div><dt>Tuning</dt><dd>${esc(tname(t))}</dd></div><div><dt>Picks</dt><dd>${num(t.picks)}</dd></div><div><dt>Current picks</dt><dd>${num(n)}</dd></div><div><dt>Set aside</dt><dd>${n > 0 ? 'Kept in the list' : 'Nothing'}</dd></div></dl><div class="tacts"><button class="pill" data-no>Cancel</button><button class="pill main" data-go="${esc(id)}">Use</button></div>`; dlg.showModal();
  };
  const useIt = async (id) => {
    if (busy || demo) return; busy = true;
    try { S = (await api(`/tune/tunings/${encodeURIComponent(id)}/use`, { json: {} })).state; dlg.close(); wasOn = false; state(); await tload(); await next(); toast('Tuning in use'); } catch (e) { toast(e.message); busy = false; }
  };
  const reset = async () => {
    if (busy || demo) return; busy = true;
    try { S = (await api('/tune/reset', { json: {} })).state; dlg.close(); wasOn = false; state(); await tload(); sets = await api('/tune/sets').catch(() => sets); await next(); toast('Tuning reset · your picks are set aside'); } catch (e) { toast(e.message); busy = false; }
  };
  root.onclick = (e) => {
    const s = e.target.closest('.tside'), b = e.target.closest('button');
    if (s) pick(+s.dataset.i); else if (b && 'sets' in b.dataset) { if (!demo) chooser(); }
    else if (b && b.classList.contains('treset')) ask(); else if (b && b.classList.contains('tweights')) weights().catch((x) => toast(x.message)); else if (b && 'no' in b.dataset) dlg.close(); else if (b && 'reset' in b.dataset) reset();
    else if (b && b.dataset.nm) rename(b); else if (b && b.dataset.tid) askUse(b.dataset.tid); else if (b && b.dataset.go) useIt(b.dataset.go);
    else if (b && b.dataset.ex) { dlg.className = 'tdlg big'; dlg.innerHTML = `<img src="${esc(b.dataset.ex)}" alt="">`; dlg.showModal(); }
    else if (b && b.dataset.set) { set = b.dataset.set; dlg.close(); next().catch((x) => toast(x.message)); }
    else if (e.target === dlg || e.target.closest('.tdlg.big')) dlg.close();
  };
  $('.tuse input', root).onchange = async (e) => { try { S = (await api('/tune/use', { method: 'PUT', json: { on: e.target.checked } })).state || S; state(); } catch (x) { toast(x.message); } };
  let over = 0; sides.forEach((b, i) => b.addEventListener('pointerenter', () => { over = i; }));
  const key = (e) => {
    if (e.metaKey || e.ctrlKey || e.altKey || /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) return;
    if (dlg.open) { if (/^(Escape|f|F|r|R|w|W)$/.test(e.key)) { e.preventDefault(); dlg.close(); } return; }
    if (waitT && /^(ArrowLeft|ArrowRight|ArrowDown|1|2|3| |Enter)$/.test(e.key)) { clearTimeout(waitT); waitT = 0; next().catch((x) => { toast(x.message); busy = false; }); e.preventDefault(); return; }
    const k = e.key; if (k === 'ArrowLeft' || k === '1') pick(0); else if (k === 'ArrowRight' || k === '2') pick(1); else if (k === 'ArrowDown' || k === '3') pick(null);
    else if (k === 'z' || k === 'Z') undo(); else if (k === 'f' || k === 'F') full(over); else if (k === 'r' || k === 'R') order().catch((x) => toast(x.message)); else if (k === 'w' || k === 'W') weights().catch((x) => toast(x.message)); else return; e.preventDefault();
  };
  addEventListener('keydown', key); const ro = new ResizeObserver(fit); ro.observe(duel);
  if (!demo) S = await api('/tune/state').catch(() => null);
  state(); await tload(); await next().catch((e) => toast(e.message));
  return { leave() { removeEventListener('keydown', key); ro.disconnect(); } };
}
