/* Resvés Cowork — component behaviour (v3). No dependencies.
   Everything works without JS: <details> opens, links jump, <dialog>
   falls back to the /contact/ page link, forms submit natively. */
(() => {
  const root = document.documentElement;
  root.classList.add('js');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const ease = 'cubic-bezier(0.25, 1, 0.35, 1)';

  /* ---------- Scroll reveal ---------- */
  const revealIO = new IntersectionObserver((entries) => {
    entries.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('is-in'); revealIO.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.12 });
  document.querySelectorAll('.reveal').forEach((el) => revealIO.observe(el));

  /* ---------- Accordion: smooth height on <details> ---------- */
  document.querySelectorAll('.faq__item').forEach((item) => {
    const summary = item.querySelector('summary');
    const panel = item.querySelector('.faq__a');
    let anim = null;
    summary.addEventListener('click', (ev) => {
      if (reduce.matches) return;           // native toggle, no motion
      ev.preventDefault();
      const opening = !item.open;
      const start = panel.offsetHeight;
      if (opening) item.open = true;
      const end = opening ? panel.scrollHeight : 0;
      if (anim) anim.cancel();
      panel.style.overflow = 'hidden';
      anim = panel.animate(
        [{ height: `${opening ? 0 : start}px`, opacity: opening ? 0 : 1 },
         { height: `${end}px`, opacity: opening ? 1 : 0 }],
        { duration: opening ? 380 : 300, easing: ease, fill: 'both' }
      );
      anim.onfinish = () => {
        if (!opening) item.open = false;
        anim.cancel(); anim = null;
        panel.style.overflow = '';
      };
    });
  });

  /* ---------- Anchor nav: scroll spy + sliding indicator ---------- */
  document.querySelectorAll('.anchor-nav').forEach((nav) => {
    const list = nav.querySelector('.anchor-nav__list');
    const bar = nav.querySelector('.anchor-nav__bar');
    const links = [...nav.querySelectorAll('.anchor-nav__link')];
    const scope = nav.closest('[data-scroll-root]') || null;
    const targets = links.map((a) => (scope || document).querySelector(a.getAttribute('href'))).filter(Boolean);
    const setActive = (link) => {
      links.forEach((a) => a.removeAttribute('aria-current'));
      if (!link) { bar.style.setProperty('--bar-w', '0px'); return; }
      link.setAttribute('aria-current', 'true');
      bar.style.setProperty('--bar-x', `${link.offsetLeft}px`);
      bar.style.setProperty('--bar-w', `${link.offsetWidth}px`);
      const l = link.parentElement;
      if (l.offsetLeft < list.scrollLeft || l.offsetLeft + l.offsetWidth > list.scrollLeft + list.clientWidth) {
        list.scrollTo({ left: l.offsetLeft - 12, behavior: reduce.matches ? 'auto' : 'smooth' });
      }
    };
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => {
        if (e.isIntersecting) setActive(links.find((a) => a.getAttribute('href') === `#${e.target.id}`));
      });
    }, { root: scope, rootMargin: '-30% 0px -60% 0px' });
    targets.forEach((t) => io.observe(t));
    addEventListener('resize', () => setActive(nav.querySelector('[aria-current="true"]')));
  });

  /* ---------- Pinned mobile quote bar ----------
     Shows after the element marked [data-bar-start] scrolls away, hides
     while [data-bar-stop] (the quote form) is on screen. Adds
     body.quote-bar-visible so the WhatsApp button rises above it. */
  const bar = document.querySelector('.quote-bar:not(.quote-bar--inline)');
  if (bar) {
    const start = document.querySelector('[data-bar-start]');
    const stop = document.querySelector('[data-bar-stop]');
    let past = false, atForm = false;
    const measure = () => document.body.style.setProperty('--quote-bar-actual', `${bar.offsetHeight}px`);
    const sync = () => {
      const show = past && !atForm;
      if (show) measure();
      bar.classList.toggle('is-visible', show);
      document.body.classList.toggle('quote-bar-visible', show);
    };
    addEventListener('resize', measure);
    if (start) new IntersectionObserver(([e]) => { past = !e.isIntersecting && e.boundingClientRect.top < 0; sync(); }).observe(start);
    if (stop) new IntersectionObserver(([e]) => { atForm = e.isIntersecting; sync(); }, { threshold: 0.15 }).observe(stop);
  }

  /* ---------- Modal (Book a visit) ---------- */
  const closeDialog = (dlg) => {
    if (!dlg.open || dlg.classList.contains('is-closing')) return;
    if (reduce.matches) { dlg.close(); return; }
    dlg.classList.add('is-closing');
    dlg.addEventListener('animationend', () => { dlg.classList.remove('is-closing'); dlg.close(); }, { once: true });
  };
  document.querySelectorAll('[data-open-dialog]').forEach((btn) => {
    btn.addEventListener('click', (ev) => {
      const dlg = document.getElementById(btn.dataset.openDialog);
      if (!dlg || typeof dlg.showModal !== 'function') return;   // falls back to href
      ev.preventDefault();
      const plan = btn.dataset.plan;
      const select = dlg.querySelector('select[name="service"]');
      if (plan && select) select.value = plan;
      dlg.showModal();
      const first = dlg.querySelector('input:not([type="hidden"]), select, textarea');
      if (first) first.focus();
    });
  });
  document.querySelectorAll('dialog.modal').forEach((dlg) => {
    dlg.addEventListener('cancel', (ev) => { ev.preventDefault(); closeDialog(dlg); });
    dlg.addEventListener('click', (ev) => { if (ev.target === dlg) closeDialog(dlg); });
    dlg.querySelectorAll('[data-close]').forEach((b) => b.addEventListener('click', () => closeDialog(dlg)));
  });

  /* ---------- Forms: native pickers, inline validation ---------- */
  const today = new Date(Date.now() - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 10);
  document.querySelectorAll('input[type="date"][data-min-today]').forEach((i) => { i.min = today; });

  document.querySelectorAll('form[data-validate]').forEach((form) => {
    const fieldOf = (input) => input.closest('.field, .check');
    const check = (input) => {
      const wrap = fieldOf(input);
      if (!wrap) return true;
      const ok = input.checkValidity();
      wrap.classList.toggle('is-invalid', !ok);
      input.setAttribute('aria-invalid', String(!ok));
      return ok;
    };
    form.addEventListener('submit', (ev) => {
      const inputs = [...form.querySelectorAll('input, select, textarea')].filter((i) => i.willValidate);
      const bad = inputs.filter((i) => !check(i));
      ev.preventDefault();                       // design system: never really sends
      if (bad.length) { bad[0].focus(); return; }
      const status = form.querySelector('.form__status');
      if (status) { status.hidden = false; status.focus(); }
    });
    form.addEventListener('input', (ev) => { if (fieldOf(ev.target)?.classList.contains('is-invalid')) check(ev.target); });
    form.addEventListener('change', (ev) => { if (fieldOf(ev.target)?.classList.contains('is-invalid')) check(ev.target); });
  });
})();

/* ---------- Media frames: micro-video preview on hover ----------
   <figure class="frame" data-preview-src="clip.mp4" data-preview-start="0">
   Loads nothing until the first hover; fine pointers only; skipped with
   reduced motion or Save-Data. Empty src = a plain still frame. */
(() => {
  const ok = matchMedia('(hover: hover) and (pointer: fine)').matches
    && !matchMedia('(prefers-reduced-motion: reduce)').matches
    && !(navigator.connection && navigator.connection.saveData);
  if (!ok) return;
  document.querySelectorAll('.frame[data-preview-src]').forEach((frame) => {
    let video = null;
    const target = frame.closest('a, article, .po, .space') || frame;
    const start = () => {
      const src = frame.dataset.previewSrc;
      if (!src) return;
      if (!video) {
        video = document.createElement('video');
        Object.assign(video, { muted: true, playsInline: true, loop: true, preload: 'metadata' });
        video.setAttribute('aria-hidden', 'true');
        video.src = src;
        const t = parseFloat(frame.dataset.previewStart || '0');
        if (t) video.addEventListener('loadedmetadata', () => { video.currentTime = t; }, { once: true });
        frame.appendChild(video);
      }
      video.play().then(() => frame.classList.add('is-previewing')).catch(() => {});
    };
    const stop = () => { frame.classList.remove('is-previewing'); if (video) setTimeout(() => video.pause(), 380); };
    frame.addEventListener('pointerenter', start);
    frame.addEventListener('pointerleave', stop);
  });
})();
