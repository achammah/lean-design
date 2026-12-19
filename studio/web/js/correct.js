/* Correcting a reading: the person marks a fault on boxes of the picture, picks the rule it breaks with a weight, marks a listed change right or wrong,
   and types the score the design should get. It runs inside the reading page (stage.js) and only while the button "Correct" is pressed.
   Everything is saved at once for this person and this reading (server/corrections.py); nothing is written into the reading itself. */
import { $, $$, esc, num, api, toast } from './ui.js';
import { ruleBook } from './book.js';

const WTS = [['light', 'Light'], ['clear', 'Clear'], ['heavy', 'Heavy'], ['disqualifying', 'Disqualifying']], area = (b) => Math.max(0, b[2] - b[0]) * Math.max(0, b[3] - b[1]), SMALL = .12, clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const cost = (n) => '−' + num(n, 1), when = (day) => { const d = new Date(day + 'T12:00:00'); return isNaN(d) ? String(day) : d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', ...(d.getFullYear() === new Date().getFullYear() ? {} : { year: 'numeric' }) }); };

export function correct(S, D) {
  const at = /\/assessments\/([^/]+)\/picture\.jpg/.exec(D.pic || '');
  if (!at) return null; /* a library example is read only: it has no correcting state */
  const base = `/assessments/${at[1]}/corrections`, [W, H] = D.size, R = S.R;
  const parts = D.parts.filter((p) => p.box && area(p.box) > 0).map((p, i) => ({ key: 'p' + i, box: p.box, name: p.name }));
  let on = false, has = false, data = null, sel = [], extra = [], draft = fresh(), btn = null, book = null, seq = 0, ghost = null, lay = null, blk = null, token = 0;
  function fresh() { return { words: '', q: '', ticked: new Map(), price: new Map(), total: 0, proposed: [], why: new Map(), note: '' }; }
  const view = () => on || has;
  const items = () => [...parts, ...extra], isSel = (k) => sel.some((s) => s.key === k);
  const pxBoxes = () => sel.map((s) => s.box.map((v, i) => Math.round(v * (i % 2 ? H : W) * 10) / 10));

  /* ---------------------------------------------------------------- the server */
  async function load() { try { data = await api(base); } catch (e) { toast(e.message); data = null; } has = !!data && (data.faults.length > 0 || Object.keys(data.verdicts || {}).length > 0 || data.typed != null || !!data.why); R.classList.toggle('corrected', view()); shown(); S.lists(); draw(); }
  const wobble = async (call) => { try { return await call(); } catch (e) { toast(e.message); return null; } };

  /* ---------------------------------------------------------------- the big score and the two lines under it */
  function shown() {
    const b = $('.side.l .top h1 b', R), h = $('.side.l .top h1', R); if (!b) return;
    const s = view() && data ? Math.round(data.person) : D.score; b.textContent = s; h.setAttribute('aria-label', `${s} of 100`);
    if (!view() || !data) { if (blk) blk.remove(); blk = null; return; }
    const mode = on ? 'on' : 'off';
    if (blk && blk.dataset.mode !== mode) { blk.remove(); blk = null; }
    if (!blk) lines(mode);
    $('.t', blk).textContent = num(Math.round(data.tool)); tuning();
    const f = $('input[type=number]', blk), w = $('input[data-why]', blk);
    if (f) { if (document.activeElement !== f) f.value = data.typed == null ? '' : data.typed; if (document.activeElement !== w) w.value = data.why || ''; }
    else { const y = $('.y', blk); y.hidden = data.typed == null; $('span', y).textContent = data.typed == null ? '' : num(data.typed); const t = $('.why3t', blk); t.hidden = !data.why; t.textContent = data.why || ''; }
  }
  /* one line under the score: how many rules the person's corrections tune; it opens the list (rule, weight from and to, why) */
  function tuning() {
    let d = $('details.tune3', blk); const T = (data && data.tuned) || [];
    if (!T.length) { if (d) d.remove(); return; }
    const open = d ? d.open : false; if (d) d.remove();
    blk.insertAdjacentHTML('beforeend', `<details class="tune3"${open ? ' open' : ''}><summary>Your corrections tune ${T.length} ${T.length === 1 ? 'rule' : 'rules'}</summary><ul>${T.map((t) => `<li>${esc(((book && book.get(t.id)) || {}).title || t.id)}<b>${num(t.from)} to ${num(t.to)}</b><small>${esc(t.because)}</small></li>`).join('')}</ul></details>`);
  }
  function lines(mode) {
    blk = document.createElement('div'); blk.className = 'corr3'; blk.dataset.mode = mode;
    blk.innerHTML = '<p class="by3"><b>Tool</b><span class="t"></span></p>' + (mode === 'on' ? '<label class="by3"><b>Should be</b><input class="field" type="number" min="0" max="100" step="1" inputmode="decimal" aria-label="Should be"></label><label class="by3 w"><b>Why</b><input class="field why3" data-why maxlength="1000" autocomplete="off" aria-label="Why"></label>' : '<p class="by3 y"><b>Should be</b><span></span></p><p class="why3t"></p>');
    $('.side.l .top h1', R).insertAdjacentElement('afterend', blk); const f = $('input[type=number]', blk), w = $('input[data-why]', blk); if (!f) return;
    const keep = async () => { const r = await wobble(() => api(`${base}/score`, { method: 'PUT', json: { why: w.value } })); if (r) data.why = r.why; else if (data) w.value = data.why || ''; };
    w.addEventListener('change', keep); w.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); w.blur(); } });
    const save = async () => { const v = f.value.trim(); const r = await wobble(() => api(`${base}/score`, { method: 'PUT', json: { score: v === '' ? null : Number(v) } })); if (r) data.typed = r.typed; else if (data) f.value = data.typed == null ? '' : data.typed; };
    f.addEventListener('change', save); f.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); f.blur(); } });
  }

  /* ---------------------------------------------------------------- the boxes on the picture */
  function draw() {
    if (!lay) return; if (!on) { lay.innerHTML = ''; return; }
    const at = (b, cls, inner = '', extraAttr = '') => { const p = S.pt(b); return `<b class="${cls}" ${extraAttr} style="left:${(p[0] - 3).toFixed(1)}px;top:${(p[1] - 3).toFixed(1)}px;width:${(p[2] - p[0] + 6).toFixed(1)}px;height:${(p[3] - p[1] + 6).toFixed(1)}px">${inner}</b>`; };
    lay.innerHTML = items().map((x) => at(x.box, `cb3${x.key[0] === 'n' ? ' new' : ''}${isSel(x.key) ? ' on' : ''}`, '', `data-box="${x.key}" data-name="${esc(x.name || '')}"`)).join('') +
      (data ? data.faults.map((f, i) => f.boxes.map((b) => at([b[0] / W, b[1] / H, b[2] / W, b[3] / H], 'pin3 yours', `<em>${i + 1}</em>`)).join('')).join('') : '') + (ghost ? at(ghost, 'cb3 new on') : '');
  }

  /* a press selects the smallest part under it; a drag that starts outside every small part draws a new box */
  const where = (e) => { const r = S.port.getBoundingClientRect(), c = S.cam(), x = (e.clientX - r.left - c.x) / (W * c.k), y = (e.clientY - r.top - c.y) / (H * c.k); return [x, y]; };
  const inside = ([x, y], b) => x >= b[0] && x <= b[2] && y >= b[1] && y <= b[3];
  const under = (p) => items().filter((x) => inside(p, x.box)).sort((a, b) => area(a.box) - area(b.box))[0] || null;
  function down(e) {
    if (!on || e.button > 0 || e.target.closest('button,a,input')) return; const p = where(e); if (p[0] < 0 || p[0] > 1 || p[1] < 0 || p[1] > 1) return;
    e.stopPropagation(); const start = [e.clientX, e.clientY], first = under(p), canDraw = !(first && area(first.box) < SMALL), shift = e.shiftKey; let drag = false;
    const move = (m) => { if (!drag && Math.hypot(m.clientX - start[0], m.clientY - start[1]) < 5) return; drag = true; if (!canDraw) return; const q = where(m); ghost = [clamp(Math.min(p[0], q[0]), 0, 1), clamp(Math.min(p[1], q[1]), 0, 1), clamp(Math.max(p[0], q[0]), 0, 1), clamp(Math.max(p[1], q[1]), 0, 1)]; draw(); };
    const up = (m) => {
      removeEventListener('pointermove', move, true); removeEventListener('pointerup', up, true); const g = ghost; ghost = null;
      if (drag) { if (canDraw && g && (g[2] - g[0]) * W >= 8 && (g[3] - g[1]) * H >= 8) { const x = { key: 'n' + (++seq), box: g }; extra.push(x); choose(x, shift); } else draw(); return; }
      const hit = under(where(m)); if (hit) choose(hit, shift);
    };
    addEventListener('pointermove', move, true); addEventListener('pointerup', up, true);
  }
  function choose(x, add) { if (add) sel = isSel(x.key) ? sel.filter((s) => s.key !== x.key) : [...sel, x]; else sel = [x]; changed(); }
  function clear() { sel = []; changed(); }
  function changed() { draw(); if (sel.length) panel(); else unpanel(); }

  /* ---------------------------------------------------------------- the panel "Fault" */
  const shownPanel = () => !S.deep.hidden && !!$('.fault3', S.deep);
  function unpanel() { if (shownPanel()) { S.shut(); S.deep.innerHTML = ''; S.size(); } draft = fresh(); }
  function panel() {
    const open = shownPanel(); if (!open) { S.whole(); S.deep.hidden = false; S.deep.className = 'deep c corr'; R.classList.add('diving'); S.frame(); draft = fresh(); }
    S.deep.innerHTML = `<header><span class="crumb">Fault</span><span class="faint">${sel.length} ${sel.length === 1 ? 'box' : 'boxes'}</span></header><div class="scroll2 fault3">
      <label class="f3">What is wrong<input class="field" data-words maxlength="300" autocomplete="off" value="${esc(draft.words)}"></label>
      <label class="f3">Search rules<input class="field" type="search" data-q autocomplete="off" value="${esc(draft.q)}"></label>
      <ul class="rl3"></ul>
      <div class="fx3"><button class="pill main s" data-add disabled>Add fault</button><button class="pill s" data-cancel>Cancel</button></div>
      <a class="faint nr3" href="#/rules/new">New rule</a></div>`;
    rules(); if (!open) S.size(); ask();
  }
  async function ask() {
    const me = ++token, boxes = pxBoxes(); const r = await api(`${base}/propose`, { json: { boxes, words: draft.words } }).catch(() => null); if (me !== token || !r || !shownPanel()) return;
    const L = (r.rules || []).map((x) => (typeof x === 'string' ? { id: x, why: '' } : x)).filter((x) => x && book && book.has(x.id));
    draft.proposed = L.map((x) => x.id); draft.why = new Map(L.map((x) => [x.id, x.why || ''])); draft.note = r.note || ''; rules();
  }
  function found() {
    const words = draft.q.toLowerCase().split(/\s+/).filter(Boolean); if (!book) return [];
    const say = (r) => `${r.say || ''} ${r.title || ''}`.toLowerCase();
    return words.length ? [...book.values()].filter((r) => words.every((w) => say(r).includes(w))).slice(0, 8) : [];
  }
  function rules() {
    const ul = $('.rl3', S.deep); if (!ul) return; const ids = [...new Set([...draft.ticked.keys(), ...draft.proposed, ...found().map((r) => r.id)])], row = (id) => {
      const r = book.get(id) || { id, title: id }, t = draft.ticked.get(id), say = r.say || r.title || id;
      return `<li data-rule="${esc(id)}"><label class="rl"><input type="checkbox" ${t ? 'checked' : ''}><span>${esc(say)}${draft.proposed.includes(id) ? `<small class="pw3"><i>Proposed</i>${esc(draft.why.get(id) || '')}</small>` : ''}<small>${esc(id)}</small></span></label>${t ? `<div class="wt3" role="group" aria-label="Weight">${WTS.map(([k, n]) => `<button data-w="${k}" aria-pressed="${k === t}">${n}</button>`).join('')}<b class="cost">${draft.price.has(id) ? cost(draft.price.get(id)) : ''}</b></div>` : ''}</li>`;
    };
    ul.innerHTML = ids.map(row).join('') + (draft.note && !ids.length ? `<li class="faint">${esc(draft.note)}</li>` : ''); $('[data-add]', S.deep).disabled = !draft.ticked.size;
  }
  async function quote() {
    const me = ++token, L = [...draft.ticked].map(([id, weight]) => ({ id, weight })); if (!L.length) { draft.price = new Map(); draft.total = 0; return rules(); }
    const r = await wobble(() => api(`${base}/price`, { json: { rules: L } })); if (me !== token || !r || !shownPanel()) return; draft.price = new Map(r.rules.map((x) => [x.id, x.points])); draft.total = r.points; rules();
  }
  async function add() {
    const body = { boxes: pxBoxes(), words: draft.words.trim(), rules: [...draft.ticked].map(([id, weight]) => ({ id, weight })) }, r = await wobble(() => api(`${base}/faults`, { json: body })); if (!r) return;
    const used = new Set(sel.map((s) => s.key)); extra = extra.filter((x) => !used.has(x.key)); sel = []; draft = fresh(); await load(); unpanel(); toast('Fault added');
  }
  function cancel() { const used = new Set(sel.map((s) => s.key)); extra = extra.filter((x) => !used.has(x.key)); sel = []; changed(); }

  S.deep.addEventListener('input', (e) => { if (!on || !shownPanel()) return; if (e.target.matches('[data-words]')) draft.words = e.target.value; else if (e.target.matches('[data-q]')) { draft.q = e.target.value; rules(); } });
  S.deep.addEventListener('change', (e) => { if (!on || !e.target.matches('.rl3 input[type=checkbox]')) return; const id = e.target.closest('li').dataset.rule; if (e.target.checked) draft.ticked.set(id, 'clear'); else { draft.ticked.delete(id); draft.price.delete(id); } rules(); quote(); });
  S.deep.addEventListener('click', (e) => {
    if (!on || !shownPanel()) return; const b = e.target.closest('button'); if (!b) return;
    if (b.matches('[data-w]')) { draft.ticked.set(b.closest('li').dataset.rule, b.dataset.w); rules(); quote(); } else if (b.matches('[data-add]')) add(); else if (b.matches('[data-cancel]')) cancel();
  });

  /* ---------------------------------------------------------------- the two lists: "Yours" and the verdicts */
  function lists(left) {
    if (!view() || !data) return; const V = data.verdicts || {};
    $$('.row2[data-c]', left).filter((r) => !r.classList.contains('m') && !r.closest('.gone,.maybe2')).forEach((row) => { const v = V[row.dataset.c]; if (v === 'wrong') row.classList.add('is-wrong'); if (!on) return; row.classList.add('v3'); if (v === 'right') row.classList.add('is-right'); row.insertAdjacentHTML('beforeend', `<span class="vd3"><button data-v="right" aria-pressed="${v === 'right'}">Right</button><button data-v="wrong" aria-pressed="${v === 'wrong'}">Wrong</button></span>`); });
    if (!data.faults.length) return; const total = data.faults.reduce((s, f) => s + f.points, 0);
    const sec = `<section class="yours3"><h3>Yours<span>${data.faults.length}</span><b class="cost">${cost(total)}</b></h3>${data.faults.map((f, i) => `<div class="row2 y3${on ? '' : ' plain'}" data-fault="${esc(f.id)}"><i>${i + 1}</i><span>${esc(f.words || (f.rules[0] && f.rules[0].say) || 'Fault')}<small>${esc(when(f.day))}</small></span><b>${cost(f.points)}${f.disqualifying ? '<small>Disqualifying</small>' : ''}</b>${on ? '<button data-rm>Remove</button>' : ''}</div>`).join('')}</section>`;
    const first = $('section', left); if (first) first.insertAdjacentHTML('beforebegin', sec); else left.insertAdjacentHTML('beforeend', sec);
  }
  S.left.addEventListener('click', async (e) => {
    if (!on) return; const v = e.target.closest('.vd3 button'), rm = e.target.closest('[data-rm]'); if (!v && !rm) return; e.stopPropagation(); e.preventDefault();
    if (v) { const id = v.closest('.row2').dataset.c, next = data.verdicts[id] === v.dataset.v ? null : v.dataset.v; if (!await wobble(() => api(`${base}/verdicts/${encodeURIComponent(id)}`, { method: 'PUT', json: { verdict: next } }))) return; }
    else if (!await wobble(() => api(`${base}/faults/${encodeURIComponent(rm.closest('[data-fault]').dataset.fault)}`, { method: 'DELETE' }))) return;
    await load();
  }, true);

  /* ---------------------------------------------------------------- the state: the button, Escape */
  const key = (e) => { if (!on || e.key !== 'Escape' || e.metaKey || e.ctrlKey || e.altKey) return; e.stopPropagation(); e.preventDefault(); if (sel.length) { clear(); if (document.activeElement && document.activeElement.blur) document.activeElement.blur(); } else stop(); };
  async function start() {
    if (on) return; on = true; book ||= await ruleBook().catch(() => new Map()); S.whole(); R.classList.add('correcting', 'corrected'); await load(); if (btn) btn.textContent = 'Done';
  }
  function stop() {
    if (!on) return; on = false; sel = []; extra = []; ghost = null; unpanel(); R.classList.remove('correcting'); if (btn) btn.textContent = 'Correct'; load();
  }
  /* the button stands at the right end of the tabs of the left column */
  lay = document.createElement('div'); lay.className = 'corr3lay'; S.port.append(lay);
  btn = document.createElement('button'); btn.className = 'pill s corrbtn'; btn.textContent = 'Correct'; btn.title = 'Correct this reading'; const tabs = $('.side.l .by', R); if (tabs) tabs.append(btn);
  btn.addEventListener('click', (e) => { e.stopPropagation(); on ? stop() : start(); });
  load();
  S.view.addEventListener('pointerdown', down, true); document.addEventListener('keydown', key, true);
  return {
    get on() { return on; }, lists, mark: draw, start, stop,
    leave() { document.removeEventListener('keydown', key, true); },
  };
}
