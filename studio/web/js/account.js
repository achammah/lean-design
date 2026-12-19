/* The account button in the top bar and its window. The server holds the session; this page never sees a token. */
import { $, el, esc, api, toast } from './ui.js';

let me = null, on = false, btn = null;
export const account = () => me;
const USER = '<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>';

function paint() {
  if (!btn) return;
  btn.hidden = !on;
  const word = me ? me.name || me.email : 'Sign in';
  btn.innerHTML = `${USER}<span>${esc(word)}</span>`;
  btn.title = me ? `${word}, ${me.email}` : word; btn.setAttribute('aria-label', word);
  document.dispatchEvent(new CustomEvent('account', { detail: me }));
}

async function load() {
  try { const r = await api('/account'); me = r.account; on = !!(r.enabled || r.account); } catch { me = null; on = false; }
  paint();
}

function windowFor(why) {
  if (!why && document.querySelector('dialog.ask[open]')) return;
  if (document.querySelector('dialog.acct9[open]')) return;
  let create = false;
  const d = el(`<dialog class="ask key9 acct9" aria-label="Account"><h2>Account</h2>${why ? `<p class="soft">${esc(why)}</p>` : ''}<div class="tabs0" role="tablist"><button type="button" role="tab" aria-selected="true" data-t="in">Sign in</button><button type="button" role="tab" aria-selected="false" data-t="up">Create account</button></div><form novalidate><label class="f2" data-up hidden><span>Name</span><input class="field" name="name" autocomplete="name" maxlength="80"></label><label class="f2"><span>Email</span><input class="field" type="email" name="email" autocomplete="email" required></label><label class="f2"><span>Password</span><input class="field" type="password" name="password" autocomplete="current-password" required></label><p class="say9 faint" role="status"></p><div class="go9"><span></span><button type="button" class="pill" data-no>Cancel</button><button class="pill main">Sign in</button></div></form></dialog>`);
  const f = $('form', d), say = $('.say9', d), go = $('.main', d), up = $('[data-up]', d);
  const mode = (c) => { create = c; $$t(d).forEach((t) => t.setAttribute('aria-selected', String((t.dataset.t === 'up') === c))); up.hidden = !c; go.textContent = c ? 'Create account' : 'Sign in'; f.password.autocomplete = c ? 'new-password' : 'current-password'; say.textContent = ''; say.className = 'say9 faint'; };
  const $$t = (r) => [...r.querySelectorAll('[role=tab]')];
  $$t(d).forEach((t) => { t.onclick = () => mode(t.dataset.t === 'up'); });
  $('[data-no]', d).onclick = () => d.close();
  d.onclose = () => { f.password.value = ''; d.remove(); };
  f.onsubmit = async (e) => {
    e.preventDefault(); go.disabled = true; say.className = 'say9'; say.textContent = '';
    const body = { email: f.email.value.trim(), password: f.password.value };
    if (create) body.name = f.name.value.trim();
    try { const r = await api(create ? '/account/sign-up' : '/account/sign-in', { json: body }); me = r.account; on = true; paint(); d.close(); toast(`Signed in as ${me.name || me.email}`); }
    catch (x) { say.textContent = x.message; say.className = 'say9 cost'; go.disabled = false; }
  };
  document.body.append(d); d.showModal(); (f.email).focus();
}

function out() {
  if (document.querySelector('dialog.ask[open]')) return;
  const d = el(`<dialog class="ask key9" aria-label="Account"><h2>${esc(me.name || me.email)}</h2><p class="soft">${esc(me.email)}</p><form method="dialog"><button class="pill" value="no">Cancel</button><button class="pill main" value="yes">Sign out</button></form></dialog>`);
  d.onclose = async () => { const yes = d.returnValue === 'yes'; d.remove(); if (!yes) return; try { await api('/account/sign-out', { method: 'POST' }); me = null; paint(); toast('Signed out'); } catch (x) { toast(x.message); } };
  document.body.append(d); d.showModal();
}

document.addEventListener('signin-needed', (e) => { if (!me && on) windowFor(e.detail); });

function start() {
  btn = el('<button type="button" class="pill s acct" id="account" hidden>Sign in</button>');
  const bar = $('header.bar'), repo = $('.repo', bar);
  bar.insertBefore(btn, repo || null);
  btn.onclick = () => (me ? out() : windowFor());
  load();
}
start();
