/* the page names fold into one menu button under 720 wide: a press opens the list, a press on a name or outside, or Escape, closes it */
const bar = document.querySelector('header.bar'), btn = document.getElementById('menu');
if (bar && btn) {
  const set = (open) => { bar.classList.toggle('open', open); btn.setAttribute('aria-expanded', String(open)); };
  btn.addEventListener('click', (e) => { e.stopPropagation(); set(!bar.classList.contains('open')); });
  document.addEventListener('click', (e) => { if (bar.classList.contains('open') && (e.target.closest('#places a') || !e.target.closest('#places'))) set(false); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && bar.classList.contains('open')) { set(false); btn.focus(); } });
  addEventListener('hashchange', () => set(false));
  addEventListener('resize', () => { if (innerWidth >= 720) set(false); });
}
