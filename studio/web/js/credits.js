/* Credits in the account window: the balance and the three packs, itemised. Buying goes to Stripe's page; coming back with paid=<session> confirms it.
   This file adds its own section to the window of a signed-in person (js/account.js is not changed): it listens to the document event `account`
   and to the window when it opens. */
import { $, el, esc, api, toast } from './ui.js';

let me = null;
const usd = (micro) => (micro / 1e6).toFixed(2);

function section(d, data) {
  const box = $('.cred9', d); if (!box) return;
  const off = !data.payments;
  box.innerHTML = `<h3>Credits</h3><p class="cred-bal"><b>${usd(data.balance)} USD</b><span class="soft"> on your account</span></p>
<p class="soft cred-note">${esc(data.no_fee)}</p>
<ul class="cred-packs">${data.packs.map((p) => `<li><button type="button" class="pill" data-pack="${p.pack}"${off ? ' disabled' : ''}>${p.pack} USD</button><span>Credits ${esc(p.credits_usd)}, Stripe's fee ${esc(p.fee_usd)}, total ${esc(p.total_usd)}</span></li>`).join('')}</ul>
${off ? `<p class="soft cred-off">${esc(data.notice)}</p>` : ''}<p class="say9 faint cred-say" role="status"></p>`;
  box.querySelectorAll('[data-pack]').forEach((b) => {
    b.onclick = async () => {
      const say = $('.cred-say', box); b.disabled = true; say.className = 'say9 faint cred-say'; say.textContent = 'Opening the payment page';
      try { const r = await api('/credits/checkout', { json: { pack: Number(b.dataset.pack) } }); location.href = r.url; }
      catch (x) { say.textContent = x.message; say.className = 'say9 cost cred-say'; b.disabled = false; }
    };
  });
}

async function fill(d) {
  if (!me || $('.cred9', d)) return;
  const box = el('<section class="cred9" aria-label="Credits"><h3>Credits</h3><p class="soft">Loading</p></section>');
  const form = $('form', d); d.insertBefore(box, form);
  try { section(d, await api('/credits')); } catch (x) { box.innerHTML = `<h3>Credits</h3><p class="soft">${esc(x.message)}</p>`; }
}

new MutationObserver((list) => {
  for (const m of list) for (const n of m.addedNodes) {
    if (n.nodeType === 1 && n.matches && n.matches('dialog.ask[aria-label="Account"]:not(.acct9)')) fill(n);
  }
}).observe(document.body, { childList: true });

async function back() {
  const m = /^#\/credits\?paid=(cs_[A-Za-z0-9_]+)/.exec(location.hash);
  if (!m || !me) return;
  history.replaceState(null, '', '#/');
  try {
    const r = await api('/credits/confirm', { json: { session: m[1] } });
    toast(r.added ? `Credits added. Your balance is ${usd(r.balance)} USD` : `Your balance is ${usd(r.balance)} USD`);
  } catch (x) { toast(x.message); }
  const b = document.getElementById('account'); if (b) b.click();
}

document.addEventListener('account', (e) => { me = e.detail; back(); });
addEventListener('hashchange', back);
