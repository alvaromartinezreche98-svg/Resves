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
