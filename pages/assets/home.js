/* Homepage only. About = the saved Location "stair" (docs/design-ideas/location-stair-v1), standalone:
   the section is three screens tall and its stage sticks; scrolling into each third steps the photos
   (next below-right → centre frame → previous above-left → out), one paragraph per step.
   Phones, short screens and reduced motion keep the stacked layout (no .is-live). */
(() => {
  const st = document.querySelector('[data-st]');
  if (!st) return;
  const stage = st.querySelector('.st__stage');
  const pics = [...st.querySelectorAll('[data-st-pic]')];
  const panels = [...st.querySelectorAll('[data-st-panel]')];
  const count = st.querySelector('[data-st-count]');
  const header = document.querySelector('.lp-header');
  const mq = matchMedia('(min-width: 900px) and (min-height: 600px)');
  const rm = matchMedia('(prefers-reduced-motion: reduce)');
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const inOut = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  let live = false, T = 0, from = 0, to = 0, start = 0, raf = 0;

  const rects = () => {
    const W = stage.clientWidth, H = stage.clientHeight, head = header ? header.offsetHeight : 72;
    const top = head + 24, bottom = 48;
    const tw = W * 0.095, th = tw * 1.25, fw = W * 0.34;
    const frame = { x: (W - fw) / 2, y: top, w: fw, h: H - top - bottom, r: 22, o: 1 };
    const sg = parseFloat(getComputedStyle(document.documentElement).fontSize) * 2;
    const next = { x: frame.x + fw + sg, y: H - bottom - th, w: tw, h: th, r: 14, o: 1 };
    const prev = { x: frame.x - tw - sg, y: top, w: tw, h: th, r: 14, o: 1 };
    return { frame, next, prev, far: { ...next, x: next.x + W * 0.1, y: next.y + H * 0.12, o: 0 }, gone: { ...prev, x: prev.x - W * 0.08, y: prev.y - H * 0.18, o: 0 } };
  };
  const mix = (A, B, t) => ({ x: lerp(A.x, B.x, t), y: lerp(A.y, B.y, t), w: lerp(A.w, B.w, t), h: lerp(A.h, B.h, t), r: lerp(A.r, B.r, t), o: lerp(A.o, B.o, t) });

  const render = () => {
    if (!live) return;
    const R = rects();
    pics.forEach((el, k) => {
      const r = k - T;
      const q = r >= 1 ? mix(R.next, R.far, clamp(r - 1)) : r >= 0 ? mix(R.frame, R.next, r) : r >= -1 ? mix(R.frame, R.prev, -r) : mix(R.prev, R.gone, clamp(-r - 1));
      Object.assign(el.style, { left: `${q.x}px`, top: `${q.y}px`, width: `${q.w}px`, height: `${q.h}px` });
      el.style.setProperty('--pr', `${q.r}px`);
      el.style.setProperty('--ps', (1 + Math.min(1, Math.abs(r)) * 0.08).toFixed(3));
      el.style.setProperty('--po', q.o.toFixed(3));
    });
    panels.forEach((el, k) => {
      const b = clamp(1 - Math.abs(T - k) * 1.6);
      el.style.setProperty('--b', b.toFixed(3));
      el.classList.toggle('is-current', b > 0.5);
      el.setAttribute('aria-hidden', b > 0.5 ? 'false' : 'true');
    });
    if (count) count.textContent = String(Math.round(T) + 1).padStart(2, '0');
  };
  const tick = (now) => {
    const t = clamp((now - start) / 1100);
    T = lerp(from, to, inOut(t));
    render();
    raf = t < 1 ? requestAnimationFrame(tick) : 0;
  };
  const go = (target) => {
    if (target === to) return;
    from = T; to = target; start = performance.now();
    if (!raf) raf = requestAnimationFrame(tick);
  };
  const onScroll = () => {
    if (!live) return;
    const range = st.offsetHeight - innerHeight;
    const p = clamp(-st.getBoundingClientRect().top / Math.max(1, range));
    go(Math.min(pics.length - 1, Math.floor(p * pics.length * 0.999)));
  };
  const setMode = () => {
    const want = mq.matches && !rm.matches;
    if (want === live) { render(); return; }
    live = want;
    st.classList.toggle('is-live', live);
    if (!live) {
      cancelAnimationFrame(raf); raf = 0;
      pics.forEach((el) => { el.removeAttribute('style'); });
      panels.forEach((el) => { el.removeAttribute('style'); el.classList.remove('is-current'); el.removeAttribute('aria-hidden'); });
      return;
    }
    onScroll(); T = from = to; render();
  };
  let rz = 0;
  addEventListener('resize', () => { cancelAnimationFrame(rz); rz = requestAnimationFrame(setMode); });
  addEventListener('scroll', onScroll, { passive: true });
  mq.addEventListener('change', setMode); rm.addEventListener('change', setMode);
  setMode();
})();

/* Community & connection (home): the picture opens from a framed card to the full width as the section
   pins; a light deep-green veil comes in and the line rises. Driven by the page scroll (the site's own
   smooth scroll; no ScrollTrigger on this site). Reduced motion / no JS: the static full-width version. */
(() => {
  const cx = document.querySelector('[data-cx]');
  if (!cx) return;
  const rm = matchMedia('(prefers-reduced-motion: reduce)');
  const clamp = (v) => Math.min(1, Math.max(0, v));
  const ease = (t) => 1 - Math.pow(1 - t, 3);
  const inOut = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  let live = false, raf = 0, last = '';
  const render = () => {
    raf = 0;
    if (!live) return;
    const r = cx.getBoundingClientRect();
    const range = Math.max(1, r.height - innerHeight);
    const p = -r.top / range;                                         /* < 0 while the section arrives */
    const g = inOut(clamp(p / 0.55));                                 /* framed → full width over the first half */
    const z = 1.12 - 0.12 * ease(clamp((p + 0.25) / 0.8));            /* the photo settles as it opens */
    const v = clamp((p - 0.28) / 0.34);                               /* veil over the middle */
    const c = clamp((p - 0.46) / 0.36);                               /* copy rises once the picture is (almost) full */
    const key = `${g.toFixed(3)}|${z.toFixed(4)}|${v.toFixed(3)}|${c.toFixed(3)}`;
    if (key === last) return; last = key;
    cx.style.setProperty('--cx-g', g.toFixed(4));
    cx.style.setProperty('--cx-z', z.toFixed(4));
    cx.style.setProperty('--cx-v', v.toFixed(3));
    cx.style.setProperty('--cx-c', c.toFixed(3));
    cx.classList.toggle('is-copy', g > 0.96);   /* v569: the copy plays in on its own once the picture is full */
  };
  const queue = () => { if (!raf) raf = requestAnimationFrame(render); };
  const setMode = () => {
    const want = !rm.matches;
    if (want !== live) {
      live = want; cx.classList.toggle('is-live', live);
      if (!live) ['--cx-g', '--cx-z', '--cx-v', '--cx-c'].forEach((k) => cx.style.removeProperty(k));
      last = '';
    }
    queue();
  };
  /* only work while the section is near the screen */
  let near = false;
  new IntersectionObserver(([e]) => { near = e.isIntersecting; if (near) queue(); }, { rootMargin: '50% 0px 50% 0px' }).observe(cx);
  addEventListener('scroll', () => { if (near) queue(); }, { passive: true });
  addEventListener('resize', queue);
  rm.addEventListener('change', setMode);
  setMode();
})();

/* Clients & partners: hidden until the client confirms the logos (content map, Q29); ?logos=1 shows it in preview */
(() => {
  const lg = document.querySelector('#partners[data-pending]');
  if (lg && /[?&]logos=1\b/.test(location.search)) lg.hidden = false;
})();

/* v644 Community as a second hero: the film loads when the section comes near, plays only while on screen,
   pauses on request (WCAG 2.2.2). Reduced motion: the poster only, no control. */
(() => {
  const s = document.querySelector('[data-cv]'); if (!s) return;
  const v = s.querySelector('video'), btn = s.querySelector('[data-cv-toggle]'), lbl = btn && btn.querySelector('.visually-hidden');
  const hd = document.querySelector('.lp-header');
  /* the header reads white over the film (its bar fades out), as over the hero */
  const film = () => { if (!hd) return; const r = s.getBoundingClientRect(), h = hd.offsetHeight; hd.classList.toggle('is-film', r.top <= h * 0.5 && r.bottom >= h); };
  addEventListener('scroll', film, { passive: true }); addEventListener('resize', film); film();
  new IntersectionObserver(film, { threshold: [0, 0.01, 0.5, 0.99, 1] }).observe(s);
  const rm = matchMedia('(prefers-reduced-motion: reduce)');
  if (rm.matches || !('IntersectionObserver' in window)) { s.classList.add('is-still'); return; }
  const en = document.documentElement.lang !== 'pt-PT' && !document.documentElement.lang.startsWith('pt');
  let held = false, seen = false;
  const play = () => { if (!held && seen) { const p = v.play(); if (p && p.catch) p.catch(() => {}); } };
  new IntersectionObserver(([e]) => {
    if (e.isIntersecting && !v.getAttribute('src')) { v.src = matchMedia('(max-width: 767px)').matches ? v.dataset.srcSm : v.dataset.src; v.preload = 'auto'; }
  }, { rootMargin: '100% 0px' }).observe(s);
  new IntersectionObserver(([e]) => { seen = e.isIntersecting; seen ? play() : v.pause(); }, { threshold: 0.15 }).observe(s);
  if (btn) btn.addEventListener('click', () => {
    held = !held; btn.setAttribute('aria-pressed', String(held));
    if (lbl) lbl.textContent = held ? (en ? 'Play the video' : 'Reproduzir o vídeo') : (en ? 'Pause the video' : 'Pausar o vídeo');
    held ? v.pause() : play();
  });
})();
