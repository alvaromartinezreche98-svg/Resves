/* Resvés Cowork — site chrome. Loads after design-system/components.js. */
(() => {
  const header = document.querySelector('[data-header]');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');

  /* Header: hairline + soft shadow once the page moves */
  /* Over the cinematic hero the header stays transparent until the video
     starts to close (6% of the pin), or, without the pin, until the hero
     has scrolled under it. Every other page: solid from the start. */
  const cineEl = document.querySelector('[data-cine]');
  const solidNow = () => {
    if (!cineEl) return true;
    if (cineEl.classList.contains('is-pinned')) return header.classList.contains('is-solid'); /* set by the cine render */
    return scrollY > cineEl.querySelector('.cine__media').offsetHeight - header.offsetHeight;
  };
  const onScroll = () => {
    header.classList.toggle('is-scrolled', scrollY > 8);
    header.classList.toggle('is-solid', solidNow());
  };
  onScroll(); addEventListener('scroll', onScroll, { passive: true });

  /* One yellow per view: the header's Book a visit is outline while a
     page CTA (hero, closing band) is on screen, yellow otherwise. */
  const cta = header.querySelector('.site-header__cta');
  const pageCtas = [...document.querySelectorAll('[data-page-cta]')];
  const seen = new Set();
  const setCta = () => {
    /* a CTA inside the faded-out hero does not count */
    const quiet = [...seen].some((el) => !el.closest('.is-gone'));
    cta.classList.toggle('btn--primary', !quiet);
    cta.classList.toggle('btn--outline', quiet);
  };
  addEventListener('ctas:update', setCta);
  if (pageCtas.length) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => (e.isIntersecting ? seen.add(e.target) : seen.delete(e.target)));
      setCta();
    }, { rootMargin: `-${header.offsetHeight}px 0px 0px 0px` });
    pageCtas.forEach((el) => io.observe(el));
  }

  /* Mobile drawer */
  const drawer = document.getElementById('menu');
  const openBtn = document.querySelector('[aria-controls="menu"]');
  const close = (instant) => {
    if (!drawer.open) return;
    const done = () => { drawer.classList.remove('is-closing'); drawer.close(); openBtn.setAttribute('aria-expanded', 'false'); };
    if (instant || reduce.matches) { done(); return; }
    drawer.classList.add('is-closing');
    drawer.addEventListener('animationend', done, { once: true });
  };
  openBtn.addEventListener('click', () => {
    drawer.showModal();
    openBtn.setAttribute('aria-expanded', 'true');
  });
  drawer.addEventListener('cancel', (e) => { e.preventDefault(); close(); });
  drawer.addEventListener('click', (e) => { if (e.target === drawer) close(); });
  drawer.querySelectorAll('[data-close]').forEach((b) => b.addEventListener('click', () => close()));
  drawer.querySelectorAll('a[href^="/"], a[href^="#"]').forEach((a) => a.addEventListener('click', () => close(true)));
  /* Book a visit from the drawer: close it first, then the modal opens */
  drawer.querySelectorAll('[data-open-dialog]').forEach((b) => b.addEventListener('click', () => close(true), { capture: true }));
  addEventListener('resize', () => { if (innerWidth >= 1024) close(true); });
})();

/* ---------- Cinematic hero → statement ----------
   Poster first; the video plays only when a real file exists (ACF) or in
   ?video=preview. With motion allowed, the stage pins for one screen and
   the media closes into the statement's first slot. */
(() => {
  const cine = document.querySelector('[data-cine]');
  if (!cine) return;
  const stage = cine.querySelector('.cine__stage');
  const media = cine.querySelector('.cine__media');
  const hero = cine.querySelector('.cine__hero');
  const slot = cine.querySelector('[data-cine-slot]');
  const video = cine.querySelector('video');
  const toggle = cine.querySelector('.cine__toggle');
  const headerEl = document.querySelector('[data-header]');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const preview = new URLSearchParams(location.search).get('video') === 'preview';
  const conn = navigator.connection || {};
  /* Hero copy rises after the intro, or straight away without it */
  const ready = () => requestAnimationFrame(() => cine.classList.add('is-ready'));
  if (document.documentElement.classList.contains('is-preloading')) addEventListener('preloader:done', ready, { once: true });
  else ready();

  /* --- scroll-driven shrink --- */
  if (!reduce) {
    cine.classList.add('is-pinned');
    let box = null, ticking = false;
    /* Split the statement into words (keeping <em> and slots) so each can
       enter on its own; the main slot is where the media lands, so it is
       not part of the sequence. */
    const seq = [];
    const split = (node) => {
      [...node.childNodes].forEach((n) => {
        if (n.nodeType === 3) {
          const frag = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach((t) => {
            if (!t) return;
            if (/^\s+$/.test(t)) { frag.append(t); return; }
            const w = document.createElement('span');
            w.className = 'w'; w.textContent = t;
            frag.append(w); seq.push(w);
          });
          n.replaceWith(frag);
        } else if (n.nodeType === 1 && n.classList.contains('visually-hidden')) {
          /* screen-reader prefix: not animated */
        } else if (n.nodeType === 1 && n.classList.contains('slot')) {
          if (!n.classList.contains('slot--main')) seq.push(n);
        } else if (n.nodeType === 1) split(n);
      });
    };
    split(cine.querySelector('.statement'));
    const ease = (t) => 1 - Math.pow(1 - t, 3);          /* ease-out cubic, no bounce */
    const clamp = (v) => Math.min(1, Math.max(0, v));
    const measure = () => {
      const s = stage.getBoundingClientRect(), r = slot.getBoundingClientRect();
      box = { t: r.top - s.top, l: r.left - s.left, r: s.right - r.right, b: s.bottom - r.bottom };
    };
    const render = () => {
      ticking = false;
      if (!box) measure();
      const range = cine.offsetHeight - stage.offsetHeight;
      const p = clamp(-cine.getBoundingClientRect().top / range);
      const shrink = ease(clamp((p - 0.12) / 0.78));
      const st = stage.style;
      st.setProperty('--ct', `${box.t * shrink}px`);
      st.setProperty('--cl', `${box.l * shrink}px`);
      st.setProperty('--cr', `${box.r * shrink}px`);
      st.setProperty('--cb', `${box.b * shrink}px`);
      st.setProperty('--crad', `${10 * shrink}px`);
      st.setProperty('--ov', String(1 - clamp(p / 0.6)));
      /* Header turns solid (p > 0.04) before the frame starts closing
         (p > 0.12), so page colour never shows under a transparent bar. */
      headerEl.classList.toggle('is-solid', p > 0.04);
      const heroO = 1 - clamp(p / 0.3);
      st.setProperty('--hero-o', String(heroO));
      st.setProperty('--hero-y', `${-40 * (1 - heroO)}px`);
      if (hero.classList.contains('is-gone') !== (heroO === 0)) {
        hero.classList.toggle('is-gone', heroO === 0);
        dispatchEvent(new Event('ctas:update'));
      }
      /* words and slots: 0.30 → 0.92 of the pin, each over 0.14, in order */
      const n = seq.length, from = 0.3, span = 0.48, each = 0.14;
      seq.forEach((el, i) => {
        const e = ease(clamp((p - (from + (i / Math.max(1, n - 1)) * span)) / each));
        el.style.setProperty('--e', e.toFixed(3));
      });
    };
    const onScroll = () => { if (!ticking) { ticking = true; requestAnimationFrame(render); } };
    addEventListener('scroll', onScroll, { passive: true });
    addEventListener('resize', () => { box = null; onScroll(); });
    render();
    dispatchEvent(new Event('scroll'));
  }

  /* --- video: only with a real file or in preview --- */
  const src = video.dataset.srcWebm || video.dataset.srcMp4 || (preview ? video.dataset.previewSrc : '');
  if (preview) document.querySelectorAll('.frame[data-preview-src=""]').forEach((f) => { f.dataset.previewSrc = video.dataset.previewSrc; });
  if (!src || reduce || conn.saveData || /(^|-)2g$/.test(conn.effectiveType || '')) return;
  let userPaused = false;
  video.src = src;
  video.preload = 'auto';
  const t = parseFloat(video.dataset.previewStart || '0');
  if (preview && t) video.addEventListener('loadedmetadata', () => { video.currentTime = t; }, { once: true });
  video.addEventListener('playing', () => { cine.classList.add('has-video'); toggle.hidden = false; }, { once: true });
  video.play().catch(() => {});
  const label = toggle.querySelector('.visually-hidden');
  toggle.addEventListener('click', () => {
    userPaused = !video.paused;
    if (video.paused) video.play(); else video.pause();
    toggle.setAttribute('aria-pressed', String(userPaused));
    label.textContent = userPaused ? 'Play background video' : 'Pause background video';
  });
  new IntersectionObserver(([e]) => { if (userPaused) return; e.isIntersecting ? video.play().catch(() => {}) : video.pause(); }).observe(cine);
  document.addEventListener('visibilitychange', () => { if (!userPaused && !document.hidden) video.play().catch(() => {}); });
})();

/* ---------- Scroll stagger: siblings that reveal together, 70ms apart ---------- */
(() => {
  const groups = new Map();
  document.querySelectorAll('.reveal').forEach((el) => {
    if (el.style.getPropertyValue('--i')) return;
    const p = el.parentElement;
    const n = groups.get(p) || 0;
    el.style.setProperty('--i', String(n));
    groups.set(p, n + 1);
  });
})();

/* ---------- Preloader → hero reveal ---------- */
(() => {
  const root = document.documentElement;
  const pre = document.querySelector('.preloader');
  if (!pre || !root.classList.contains('is-preloading')) return;
  const frame = pre.querySelector('.preloader__frame');
  const ring = pre.querySelector('.preloader__ring');
  const img = frame.querySelector('img');
  const EASE = 'cubic-bezier(0.76, 0, 0.24, 1)';
  scrollTo(0, 0);

  /* The arch: centred, low in the viewport, 4:5 */
  const arch = () => {
    const vw = innerWidth, vh = innerHeight;
    const w = Math.min(vw * (vw < 600 ? 0.62 : 0.3), 400);
    const h = Math.min(w * 1.25, vh * 0.5);
    const l = (vw - w) / 2, b = vh * 0.08, t = vh - b - h;
    return { t, r: vw - l - w, b, l, w, h, R: w / 2 };
  };
  const clipOf = (a) => `inset(${a.t}px ${a.r}px ${a.b}px ${a.l}px round ${a.R}px ${a.R}px 12px 12px)`;
  const place = () => {
    const a = arch();
    frame.style.setProperty('--clip-start', clipOf(a));
    Object.assign(ring.style, { left: `${a.l - 7}px`, top: `${a.t - 7}px`, width: `${a.w + 14}px`, height: `${a.h + 14}px` });
    return a;
  };
  let a = place();
  addEventListener('resize', () => { if (!pre.classList.contains('is-leaving')) a = place(); });

  const finish = () => {
    root.classList.remove('is-preloading');
    try { sessionStorage.setItem('resves-intro', '1'); } catch (e) {}
    if ('scrollRestoration' in history) history.scrollRestoration = 'auto';
    pre.remove();
  };

  const run = () => {
    pre.classList.add('is-in');                                   /* letters: ~0–880ms */
    setTimeout(() => {
      pre.classList.add('is-leaving');                            /* word + ring out */
      const anim = frame.animate(
        [{ clipPath: clipOf(a) }, { clipPath: 'inset(0px 0px 0px 0px round 0px 0px 0px 0px)' }],
        { duration: 900, easing: EASE, fill: 'forwards' }
      );
      anim.onfinish = () => {
        pre.classList.add('is-open');                             /* paper ground gone */
        dispatchEvent(new Event('preloader:done'));               /* hero copy rises */
        root.classList.remove('is-preloading');                   /* scroll unlocked now */
        pre.classList.add('is-done');                             /* frame crossfades to hero */
        setTimeout(finish, 420);
      };
    }, 880);
  };
  /* Start when the photo can paint (max 400ms wait), never later */
  const go = (() => { let done = false; return () => { if (!done) { done = true; requestAnimationFrame(run); } }; })();
  (img.decode ? img.decode() : Promise.resolve()).then(go, go);
  setTimeout(go, 400);
})();
