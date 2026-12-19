/* The block "Attested" under the list of changes: the rules checked, the rule set with its proof, the engine and the taste behind the score.
   Its figures come from GET /api/assessments/{id}/attest. A line whose figure the tool does not hold is not drawn. */
import { api, esc, num } from './ui.js';

const day = (d) => { const t = new Date(d + 'T12:00:00Z'); return isNaN(t) ? esc(d) : t.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' }); };
const share = (v) => `${num(100 * v)}%`;

export function attested(pic, onload) {
  /* the id: from the address of the picture; on a reading that has just been made the picture is still the local one, and the page's own address (#/a/<id>) is already set */
  const id = ((String(pic || '').match(/\/assessments\/([^/?#]+)\//) || [])[1]) || ((location.hash.match(/^#\/a\/([^/?#]+)/) || [])[1]) || '';
  let A = null, failed = false;
  if (id) api(`/assessments/${encodeURIComponent(id)}/attest`).then((d) => { A = d; onload && onload(); }, () => { failed = true; });
  const line = (name, body, href) => `<${href ? `a href="${href}"` : 'div'} class="ln" data-line="${esc(name)}"><span>${esc(name)}</span><em>${body}</em></${href ? 'a' : 'div'}>`;
  const html = () => {
    if (!A || failed) return '';
    const L = [], c = A.checked, r = A.rule_set, e = A.engine, t = A.taste;
    if (c) L.push(line('Rules checked', `<b>${num(c.judged)}</b> judged ${[['kept', 'kept'], ['broken', 'broken'], ['partly', 'partly'], ['unsure', 'to check'], ['not_visible', 'not visible here']].filter(([k]) => c[k] != null).map(([k, w]) => `<i data-k="${k}"><b>${num(c[k])}</b> ${w}</i>`).join(' ')}`));
    if (r) L.push(line('Rule set', `<b>${num(r.count)}</b> rules${r.proved ? ` <i>proved by Lean${r.day ? ' on ' + day(r.day) : ''}</i>` : ''}${r.lean ? ` <i>Lean ${esc(r.lean)}</i>` : ''}`, '#/rules'));
    if (e) L.push(line('Engine', `<b>${esc(e.version)}</b>`));
    if (t) L.push(line('Taste', `${t.whose === 'yours' ? 'Yours' : 'Studio'}, from <b>${num(t.picks)}</b> ${t.picks === 1 ? 'pick' : 'picks'}${t.predicts != null ? ` <i>predicts <b>${share(t.predicts)}</b> of unseen picks</i>` : ''}`, '#/tune'));
    return L.length ? `<h3>Attested</h3>${L.join('')}${A.page_cut ? `<p class="cut">${esc(A.page_cut)}</p>` : ''}` : '';
  };
  return { id, html, paint(slot) { if (slot) { const h = html(); slot.innerHTML = h; slot.hidden = !h; } } };
}
