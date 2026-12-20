/* Offices landing v2: the hero film (office clips one after another, pause / play; still image with reduced motion
   or data saver). Everything else on the page is static. */
(() => {
  const v = document.querySelector('[data-lv-film]'); if (!v) return;
  const btn = document.querySelector('[data-lv-film-btn]');
  const label = btn && btn.querySelector('.visually-hidden');
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches || (navigator.connection && navigator.connection.saveData);
  if (still) { if (btn) btn.hidden = true; return; }
  const list = (innerWidth < 760 && v.dataset.clipsSm ? v.dataset.clipsSm : v.dataset.clips).split(/\s+/).filter(Boolean);
  let i = 0;
  const load = () => { v.src = list[i]; v.play().catch(() => {}); };
  v.addEventListener('ended', () => { i = (i + 1) % list.length; load(); });
  const set = (paused) => {
    if (!btn) return;
    btn.setAttribute('aria-pressed', String(paused));
    if (label) label.textContent = paused ? btn.dataset.play : btn.dataset.pause;
  };
  if (btn) btn.addEventListener('click', () => { if (v.paused) { v.play().catch(() => {}); set(false); } else { v.pause(); set(true); } });
  /* start once the hero is on screen; pause when it scrolls away (saves battery, no motion off-screen) */
  let started = false;
  new IntersectionObserver(([e]) => {
    if (e.isIntersecting) { if (!started) { started = true; load(); } else if (btn && btn.getAttribute('aria-pressed') !== 'true') v.play().catch(() => {}); }
    else if (started) v.pause();
  }, { threshold: 0.2 }).observe(v);
})();
