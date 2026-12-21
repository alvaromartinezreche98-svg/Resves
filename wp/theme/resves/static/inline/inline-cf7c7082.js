/* v589 the contents list follows the section you are reading */
(() => {
  const links = [...document.querySelectorAll('[data-lg-toc]')]; if (!links.length || !('IntersectionObserver' in window)) return;
  const ol = links[0].closest('ol'), count = document.querySelector('[data-lg-count]');
  const set = (id) => {
    const k = links.findIndex((a) => a.getAttribute('href') === '#' + id); if (k < 0) return;
    links.forEach((a, i) => { a.classList.toggle('is-on', i === k); a.classList.toggle('is-done', i < k); if (i === k) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
    const c = (a) => a.offsetTop + a.offsetHeight / 2;   /* v599 the clay rail runs from the first number to the one you read */
    ol.style.setProperty('--fill', (c(links[k]) - c(links[0])) + 'px');
    if (count) count.textContent = String(k + 1).padStart(2, '0');
  };
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) set(e.target.id); }), { rootMargin: '-25% 0px -65% 0px' });
  links.forEach((a) => { const s = document.getElementById(a.getAttribute('href').slice(1)); if (s) io.observe(s); });
  set(links[0].getAttribute('href').slice(1));
})();
