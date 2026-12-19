/* Share the score of a site on X. It mounts itself: it watches the address (#/a/<id>) and the tabs row of the reading page, asks the server
   whether the reading came from a site address, and puts a quiet button "Share" beside "Correct". A press opens a window with the card,
   the ready post (at most 240 characters) and three buttons: Post on X, Copy link, Save picture. Nothing is sent to X from here: the
   button opens the X address in a new tab. */
import { toast } from './ui.js';

const MAX = 240;
const can = new Map();   // id -> the answer of GET /api/assessments/<id>/share, or a promise of it
let pending = false;

const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const idNow = () => (location.hash.match(/^#\/a\/([A-Za-z0-9_-]+)/) || [])[1] || null;

async function ask(id) {
  if (!can.has(id)) {
    can.set(id, fetch(`/api/assessments/${encodeURIComponent(id)}/share`).then((r) => (r.ok ? r.json() : { can: false })).catch(() => ({ can: false })));
  }
  return can.get(id);
}

async function tick() {
  pending = false;
  const id = idNow(), tabs = document.querySelector('.side.l .by'), old = document.querySelector('.sharebtn');
  if (old && (!id || old.dataset.id !== id || !tabs || old.parentNode !== tabs)) old.remove();
  if (!id || !tabs || tabs.querySelector('.sharebtn')) return;
  const a = await ask(id);
  if (!a.can || idNow() !== id || tabs.querySelector('.sharebtn') || !tabs.isConnected) return;
  const b = document.createElement('button');
  b.className = 'pill s sharebtn'; b.dataset.id = id; b.textContent = 'Share'; b.type = 'button';
  const corr = tabs.querySelector('.corrbtn');
  corr ? tabs.insertBefore(b, corr) : tabs.append(b);
  b.addEventListener('click', (e) => { e.stopPropagation(); open(id, b); });
}

function schedule() { if (!pending) { pending = true; requestAnimationFrame(tick); } }

async function open(id, btn) {
  btn.disabled = true;
  let s;
  try {
    const r = await fetch(`/api/assessments/${encodeURIComponent(id)}/share`, { method: 'POST' });
    s = await r.json();
    if (!r.ok) throw new Error(s.error || 'The share did not start. Try again.');
  } catch (x) {
    btn.disabled = false;
    return toast(x.message);
  }
  btn.disabled = false;
  can.set(id, { can: true, slug: s.slug });
  const d = document.createElement('dialog');
  d.className = 'ask shareask';
  d.innerHTML = `<h2>Share</h2>
    <img class="sharecard" src="${esc(s.card)}" width="1200" height="630" alt="The score card">
    <textarea class="field sharepost" rows="3" maxlength="${MAX}" aria-label="Post">${esc(s.post)}</textarea>
    <input class="field sharelink" type="text" readonly hidden aria-label="Link" value="${esc(s.link)}">
    <div class="shareacts">
      <a class="pill main sharego" target="_blank" rel="noopener noreferrer">Post on X</a>
      <button class="pill sharecopy" type="button">Copy link</button>
      <a class="pill sharesave" download="lean-design-score.png" href="${esc(s.card)}">Save picture</a>
    </div>
    <form method="dialog"><button class="pill" value="close">Close</button></form>`;
  document.body.append(d);
  const post = d.querySelector('.sharepost'), go = d.querySelector('.sharego'), link = d.querySelector('.sharelink'), copy = d.querySelector('.sharecopy');
  const href = () => `https://x.com/intent/post?text=${encodeURIComponent(post.value.slice(0, MAX))}&url=${encodeURIComponent(s.link)}`;
  const sync = () => { go.href = href(); };
  post.addEventListener('input', sync); sync();
  copy.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(s.link); copy.textContent = 'Copied'; setTimeout(() => { copy.textContent = 'Copy link'; }, 2000); }
    catch { link.hidden = false; link.focus(); link.select(); copy.textContent = 'Copy it'; }  // no clipboard here: the link shows selected
  });
  d.addEventListener('close', () => d.remove());
  d.showModal();
}

new MutationObserver(schedule).observe(document.body, { childList: true, subtree: true });
addEventListener('hashchange', schedule);
schedule();
