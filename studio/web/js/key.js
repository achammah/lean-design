/* Each person's own key for the decision model: entered here, tried, kept by the server, never shown again. */
import { $, el, api, toast } from './ui.js';
export const keyState = () => api('/key').catch(() => null);
/* resolves true when a key was saved or removed, false when the dialog was closed */
export function keyDialog(state, why) {
  return new Promise((done) => {
    const own = state && state.own, d = el(`<dialog class="ask key9"><h2>${own ? 'Your Gemini key' : 'Use your own Gemini key'}</h2>${why ? '<p class="soft">This studio holds no key yet</p>' : ''}<form novalidate><label class="f2"><span>API key</span><input class="field" type="password" name="key" autocomplete="off" spellcheck="false" placeholder="${own ? 'A new key replaces it' : 'Paste the key'}" required></label><p class="say9 faint" role="status">Kept on the server, used for your readings only</p><div class="go9">${own ? '<button type="button" class="pill" data-off>Remove</button>' : '<a class="pill" href="https://aistudio.google.com/apikey" target="_blank" rel="noopener">Get a key</a>'}<span></span><button type="button" class="pill" data-no>Cancel</button><button class="pill main">Save</button></div></form></dialog>`), f = $('form', d), say = $('.say9', d), save = $('.main', d); let out = false;
    const end = (v) => { out = v; d.close(); }; document.body.append(d); d.onclose = () => { f.key.value = ''; d.remove(); done(out); }; $('[data-no]', d).onclick = () => end(false);
    if (own) $('[data-off]', d).onclick = async () => { try { await api('/key', { method: 'DELETE' }); toast('Your key is removed'); end(true); } catch (e) { say.textContent = e.message; say.className = 'say9 cost'; } };
    f.onsubmit = async (e) => { e.preventDefault(); const key = f.key.value.trim(); if (!key) return f.key.focus(); save.disabled = true; say.className = 'say9'; say.textContent = 'Trying the key'; try { await api('/key', { method: 'PUT', json: { key } }); toast('Your key works and is saved'); end(true); } catch (x) { say.textContent = x.message; say.className = 'say9 cost'; save.disabled = false; f.key.select(); } };
    d.showModal(); f.key.focus();
  });
}
