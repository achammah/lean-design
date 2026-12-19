/* "Your designs": a small panel on the Tune page. A signed-in person adds their own pictures; each is read once (one reading) and kept in their account.
   With 2 or more designs Tune gets the set "Your designs". Tune itself is not changed: this script waits for the Tune page, adds its panel,
   and after an upload or a removal sends the event the page already listens to (hashchange), so Tune lists its sets again. Contract: docs/TUNE.md. */
import { esc, toast } from './ui.js';

const MAX_MB = 5;
let busy = false;

async function ask(path, opt) {
  let r; try { r = await fetch('/api' + path, opt); } catch { throw new Error('The server does not answer. Try again.'); }
  let j = {}; try { j = await r.json(); } catch { /* an answer with no body */ }
  if (!r.ok) throw new Error(j.error || 'Something failed. Try again.');
  return j;
}

const redo = () => dispatchEvent(new HashChangeEvent('hashchange'));  // Tune lists its sets again

function paint(box, L, note) {
  const list = L.designs || [];
  if (L.signed_in === false) { box.innerHTML = `<h2 class="tmh">Your designs</h2><p class="tdnote">${esc(L.message || 'Sign in to add your own designs.')}</p>`; return; }
  box.innerHTML = `<h2 class="tmh">Your designs<em>${list.length} of ${L.max || 24}</em></h2>
    <p class="tdnote">${esc(note || (list.length < 2 ? 'Add 2 designs to tune on them.' : 'Your designs are a set of their own in Tune.'))} Each design costs one reading.</p>
    <ul class="tdl">${list.map((d) => `<li><img src="${esc(d.pic)}" alt="" loading="lazy"><span>${esc(d.name)}</span><button class="tdrm" data-rm="${esc(d.id)}" aria-label="Remove ${esc(d.name)}">Remove</button></li>`).join('')}</ul>
    <button class="pill tdadd"${list.length >= (L.max || 24) ? ' disabled' : ''}>Add a design</button><input class="tdfile" type="file" accept="image/png,image/jpeg,image/webp" multiple hidden>`;
}

async function load(box, note) {
  try { paint(box, await ask('/tune/designs'), note); } catch (e) { box.innerHTML = `<h2 class="tmh">Your designs</h2><p class="tdnote">${esc(e.message)}</p>`; }
}

async function add(box, files) {
  if (busy) return; busy = true; let n = 0;
  const btn = box.querySelector('.tdadd'); if (btn) { btn.disabled = true; btn.textContent = 'Reading…'; }
  try {
    for (const f of files) {
      if (f.size > MAX_MB * 1e6) { toast(`${f.name} is larger than ${MAX_MB} MB. Save it smaller.`); continue; }
      const fd = new FormData(); fd.append('file', f);
      await ask('/tune/designs', { method: 'POST', body: fd }); n++;
    }
  } catch (e) { toast(e.message); }
  busy = false;
  await load(box);
  if (n) { toast(n === 1 ? 'Design added' : `${n} designs added`); redo(); }
}

async function remove(box, id) {
  if (busy) return; busy = true;
  try { await ask('/tune/designs/' + encodeURIComponent(id), { method: 'DELETE' }); } catch (e) { toast(e.message); }
  busy = false; await load(box); redo();
}

function mount(aside) {
  if (aside.querySelector('.town')) return;
  const box = document.createElement('section'); box.className = 'town'; box.setAttribute('aria-label', 'Your designs');
  const at = aside.querySelector('.treset'); aside.insertBefore(box, at || null);
  box.addEventListener('click', (e) => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.classList.contains('tdadd')) box.querySelector('.tdfile').click(); else if (b.dataset.rm) remove(box, b.dataset.rm);
  });
  box.addEventListener('change', (e) => { if (e.target.classList.contains('tdfile')) { const fs = [...e.target.files]; e.target.value = ''; if (fs.length) add(box, fs); } });
  box.addEventListener('dragover', (e) => { e.preventDefault(); box.classList.add('tdover'); });
  box.addEventListener('dragleave', () => box.classList.remove('tdover'));
  box.addEventListener('drop', (e) => { e.preventDefault(); e.stopPropagation(); box.classList.remove('tdover'); const fs = [...(e.dataTransfer?.files || [])].filter((f) => /^image\//.test(f.type)); if (fs.length) add(box, fs); });
  load(box);
}

const look = () => { const a = document.querySelector('.tune:not(.tdemo) .ttaste'); if (a) mount(a); };
new MutationObserver(look).observe(document.body, { childList: true, subtree: true });
look();
