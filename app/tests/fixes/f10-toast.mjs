// Every message shows in the top bar, wraps inside the free space, covers no control (both screens, 1024 and 1440).
import { start } from './lib.mjs';
const t = await start('f10-toast'); const { page: p, check } = t;
await t.open(p, 'index.html'); await p.evaluate(() => localStorage.clear()); await t.open(p, 'index.html'); await t.addNote(p, 'HIER-1', 'one');
const probe = () => p.evaluate(() => { const e = document.querySelector('.toast.on'), T = e.getBoundingClientRect(); const hits = [...document.querySelectorAll('button, a, input, summary')].filter((x) => { if (x.closest('.toast')) return false; const b = x.getBoundingClientRect(); const L = x.closest('.list'); if (L && b.top < L.getBoundingClientRect().top) return false; /* a control scrolled out of the list is clipped by it: the top bar stands over it, nobody sees it under the toast */ return b.width && b.left < T.right && b.right > T.left && b.top < T.bottom && b.bottom > T.top; }).map((x) => x.textContent.trim().slice(0, 16)); return { text: e.textContent, top: Math.round(T.top), bottom: Math.round(T.bottom), h: Math.round(T.height), hits }; });
for (const page of ['index.html', 'notes.html']) for (const w of [1024, 1440]) {
  await p.setViewportSize({ width: w, height: 900 }); await t.open(p, page);
  await p.evaluate(() => { const el = document.querySelector('.toast'); el.textContent = "Note NOT kept: storage is full. Copy all now."; el.classList.add('on'); });
  await p.waitForTimeout(300); const r = await probe();
  check(`${page} ${w}: long message in the top bar, 2 lines at most, no control covered`, r.hits.length === 0 && r.top >= 0 && r.bottom <= 52 && r.h < 52, r);
}
await p.setViewportSize({ width: 1440, height: 900 }); await t.open(p, 'index.html'); await t.addNote(p, 'HIER-2', 'two');
const a = await probe(); check('"Note added" is in the top bar', a.text === 'Note added' && a.bottom <= 52 && a.hits.length === 0, a);
await t.finish();
