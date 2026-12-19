/* Teams in the account window and the page #/join/<token>. A team shares its rules and layouts: the person picks the space they work in
   ("Personal" or a team), makes a team, copies an invite link for a member, removes a member or leaves.
   This file adds its own section to the window of a signed-in person (js/account.js is not changed): it listens to the document event `account`
   and to the window when it opens. The address #/join/<token> opens a window over the page that asks once to join. */
import { $, el, esc, api, toast, copy } from './ui.js';

let me = null, pending = null, names = {}, seen = false, live = null;

function label() {  // the account button shows the team's name while a team is active
  const s = $('#account span'); if (!s || !me) return;
  const t = names.active ? names.teams.find((x) => x.id === names.active) : null;
  if (t) { s.textContent = t.name; const b = $('#account'); b.title = `${t.name}, ${me.email}`; b.setAttribute('aria-label', t.name); }
}

async function teams() {
  try { names = await api('/teams'); } catch { names = { teams: [], active: null }; }
  label(); return names;
}

const who = (m, you) => esc(m.name || 'Member') + (m.user_id === you ? ' (you)' : '');

async function paint(box) {
  live = box;
  const list = await teams(), team = list.active ? list.teams.find((t) => t.id === list.active) : null;
  let one = null;
  if (team) { try { one = await api('/teams/' + encodeURIComponent(team.id)); } catch { one = null; } }
  const owner = !!one && one.role === 'owner';
  box.innerHTML = `<h3>Teams</h3><p class="soft tm-lead">A team shares its rules and layouts. Pick where you work.</p>
<label class="f2"><span>Working in</span><select class="field" name="space" aria-label="Working in"><option value="">Personal</option>${list.teams.map((t) => `<option value="${esc(t.id)}"${t.id === list.active ? ' selected' : ''}>${esc(t.name)}</option>`).join('')}</select></label>
${list.lost ? `<p class="say9 cost" role="status">${esc(list.lost)}</p>` : ''}
${one ? `<ul class="tm-members" aria-label="Members of ${esc(one.name)}">${one.members.map((m) => `<li><span>${who(m, one.you)}</span><em>${esc(m.role)}</em>${owner && m.role !== 'owner' ? `<button type="button" class="pill s" data-rm="${esc(m.user_id)}" aria-label="Remove ${esc(m.name || 'member')}">Remove</button>` : ''}</li>`).join('')}</ul>
${owner ? `<div class="tm-row"><button type="button" class="pill" data-invite>Invite link</button><button type="button" class="pill s" data-del>Delete team</button></div>
<ul class="tm-links">${(one.invites || []).map((i) => `<li><input class="field" readonly value="${esc(i.link)}" aria-label="Invite link"><button type="button" class="pill s" data-copy="${esc(i.link)}">Copy</button><button type="button" class="pill s" data-end="${esc(i.token)}" aria-label="Stop this link">Stop</button><span class="faint">until ${esc(i.ends)}</span></li>`).join('')}</ul>`
  : `<div class="tm-row"><button type="button" class="pill s" data-leave>Leave</button></div>`}` : ''}
<form class="tm-new" novalidate><input class="field" name="name" maxlength="80" placeholder="Team name" aria-label="New team name" autocomplete="off"><button class="pill">New team</button></form>
<p class="say9 faint tm-say" role="status"></p>`;
  const say = (t, bad) => { const s = $('.tm-say', box); s.textContent = t; s.className = 'say9 tm-say ' + (bad ? 'cost' : 'faint'); };
  const act = async (fn, ok) => { try { await fn(); if (ok) toast(ok); await paint(box); } catch (x) { say(x.message, true); } };
  const reroute = () => dispatchEvent(new HashChangeEvent('hashchange'));  // the page in view reads again, in the new space
  $('select', box).onchange = (e) => act(async () => { await api('/teams/active', { method: 'PUT', json: { id: e.target.value || null } }); reroute(); });
  $('.tm-new', box).onsubmit = (e) => {
    e.preventDefault(); const name = e.target.name.value.trim(); if (!name) return say('Give the team a name.', true);
    act(async () => { const r = await api('/teams', { json: { name } }); await api('/teams/active', { method: 'PUT', json: { id: r.team.id } }); reroute(); }, 'Team made. You work in it now.');
  };
  box.querySelectorAll('[data-copy]').forEach((b) => { b.onclick = async () => { await copy(b.dataset.copy); say('Link copied. Give it to the member yourself.'); }; });
  box.querySelectorAll('[data-end]').forEach((b) => { b.onclick = () => act(() => api(`/teams/${team.id}/invites/${encodeURIComponent(b.dataset.end)}`, { method: 'DELETE' })); });
  box.querySelectorAll('[data-rm]').forEach((b) => { b.onclick = () => act(() => api(`/teams/${team.id}/members/${encodeURIComponent(b.dataset.rm)}`, { method: 'DELETE' }), 'Removed'); });
  const inv = $('[data-invite]', box);
  if (inv) inv.onclick = () => act(async () => { const r = await api(`/teams/${team.id}/invites`, { method: 'POST' }); try { await copy(r.link); } catch { /* the link is on the page */ } }, 'Invite link made and copied');
  const leave = $('[data-leave]', box);
  if (leave) leave.onclick = () => act(async () => { await api(`/teams/${team.id}/members/${encodeURIComponent(one.you)}`, { method: 'DELETE' }); reroute(); }, 'You left the team');
  const del = $('[data-del]', box);
  if (del) del.onclick = () => {
    if (!del.dataset.sure) { del.dataset.sure = '1'; del.textContent = 'Press again to delete'; say(`This deletes ${one.name} and everything it shares.`, true); return; }
    act(async () => { await api(`/teams/${team.id}`, { method: 'DELETE' }); reroute(); }, 'Team deleted');
  };
}

function fill(d) {
  if (!me || $('.tm9', d)) return;
  const box = el('<section class="tm9" aria-label="Teams"><h3>Teams</h3><p class="soft">Loading</p></section>');
  d.insertBefore(box, $('form', d));
  paint(box).catch((x) => { box.innerHTML = `<h3>Teams</h3><p class="soft">${esc(x.message)}</p>`; });
}

new MutationObserver((list) => {
  for (const m of list) for (const n of m.addedNodes) {
    if (n.nodeType === 1 && n.matches && n.matches('dialog.ask[aria-label="Account"]:not(.acct9)')) fill(n);
  }
}).observe(document.body, { childList: true });

// ---- #/join/<token>: one button; not signed in, the sign-in window comes first
function join() {
  const m = /^#\/join\/([A-Za-z0-9_-]{8,128})$/.exec(location.hash);
  if (!m) return;
  pending = m[1];
  if (seen) go();  // before the first answer of the account button, the `account` event below goes on
}

function go() { if (me) ask(); else if (pending) document.dispatchEvent(new CustomEvent('signin-needed', { detail: 'Sign in to join the team you were invited to.' })); }

function ask() {
  if (!pending || !me || document.querySelector('dialog.tm-join')) return;
  const token = pending;
  const d = el(`<dialog class="ask key9 tm-join" aria-label="Join a team"><h2>Join a team</h2><p class="soft">You were invited to a team. Joining shares its rules and layouts with you.</p><form method="dialog"><button class="pill" value="no">Not now</button><button class="pill main" value="yes">Join this team</button></form></dialog>`);
  d.onclose = async () => {
    const yes = d.returnValue === 'yes'; d.remove(); pending = null; history.replaceState(null, '', '#/');
    if (!yes) return;
    try {
      const r = await api('/teams/join', { json: { token } });
      await api('/teams/active', { method: 'PUT', json: { id: r.team.id } });
      await teams(); toast(`You joined ${r.team.name}. You work in it now.`);
      if (live && live.isConnected) paint(live);  // a window opened meanwhile shows the new space
      dispatchEvent(new HashChangeEvent('hashchange'));
    } catch (x) { toast(x.message); }
  };
  document.body.append(d); d.showModal();
}

document.addEventListener('account', (e) => { me = e.detail; seen = true; if (me) teams().then(() => ask()); else { names = { teams: [], active: null }; go(); } });
addEventListener('hashchange', join);
join();
