/* Resvés Cowork — component behaviour (v3). No dependencies.
   Everything works without JS: <details> opens, links jump, <dialog>
   falls back to the /contact/ page link, forms submit natively. */
(() => {
  const root = document.documentElement;
  root.classList.add('js');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const ease = 'cubic-bezier(0.19, 1, 0.22, 1)';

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
    const foot = document.querySelector('footer');   /* v288: and while the footer is on screen (it has its own calls) */
    let past = false, atForm = false, atFoot = false;
    const measure = () => document.body.style.setProperty('--quote-bar-actual', `${bar.offsetHeight}px`);
    const sync = () => {
      const show = past && !atForm && !atFoot;
      if (show) measure();
      bar.classList.toggle('is-visible', show);
      document.body.classList.toggle('quote-bar-visible', show);
    };
    addEventListener('resize', measure);
    if (start) new IntersectionObserver(([e]) => { past = !e.isIntersecting && e.boundingClientRect.top < 0; sync(); }).observe(start);
    if (stop) new IntersectionObserver(([e]) => { atForm = e.isIntersecting; sync(); }, { threshold: 0.15 }).observe(stop);
    if (foot) new IntersectionObserver(([e]) => { atFoot = e.isIntersecting; sync(); }).observe(foot);
  }

  /* ---------- Modal (Book a visit) ---------- */
  /* v848: the page behind an open dialog holds still (phones scrolled it under the sheet); its scroll place comes back */
  let lockY = 0;
  const lockPage = (on) => {
    const b = document.body, h = document.documentElement;
    if (on) { if (h.classList.contains('dlg-lock')) return; lockY = scrollY; h.classList.add('dlg-lock'); Object.assign(b.style, { position: 'fixed', top: `${-lockY}px`, left: '0', right: '0', width: '100%' }); }
    else { if (!h.classList.contains('dlg-lock')) return; h.classList.remove('dlg-lock'); ['position', 'top', 'left', 'right', 'width'].forEach((k) => b.style.removeProperty(k)); scrollTo(0, lockY); }
  };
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
      lockPage(true);
      dlg.showModal();
      /* v848: on touch screens the first field is not focused on open — the keyboard jumped up and threw the sheet
         around; focus goes to the dialog's close button instead (still inside the dialog for screen readers) */
      const touch = matchMedia('(hover: none), (max-width: 767px)').matches;
      const first = touch ? (dlg.querySelector('[data-close]') || dlg) : dlg.querySelector('input:not([type="hidden"]), select, textarea');
      if (first) first.focus({ preventScroll: true });
    });
  });
  document.querySelectorAll('dialog.modal').forEach((dlg) => {
    dlg.addEventListener('close', () => lockPage(false));
    dlg.addEventListener('cancel', (ev) => { ev.preventDefault(); closeDialog(dlg); });
    dlg.addEventListener('click', (ev) => { if (ev.target === dlg) closeDialog(dlg); });
    dlg.querySelectorAll('[data-close]').forEach((b) => b.addEventListener('click', () => closeDialog(dlg)));
  });

  /* ---------- Forms: native pickers, inline validation ---------- */
  const today = new Date(Date.now() - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 10);
  document.querySelectorAll('input[type="date"][data-min-today]').forEach((i) => { i.min = today; });

  /* v325: the Contact page's visit form takes the plan from ?plan= (the plan buttons elsewhere pass coworking,
     dedicated-desk, private-office, meeting-event) and ticks the matching "What are you looking for?" pill. */
  const planQ = new URLSearchParams(location.search).get('plan');
  if (planQ) {
    const alias = { coworking: 'hot-desk', 'meeting-event': 'meeting-room' };
    document.querySelectorAll('[data-visit-form] select[name="need"]').forEach((sel) => { const v = alias[planQ] || planQ; if ([...sel.options].some((o) => o.value === v)) sel.value = v; });   /* v650: a dropdown now */
  }

  /* ---------- Date picker: replaces the native calendar (unstyleable) on input[type=date].
     The visible field becomes a text box (typing blocked) showing the date in words; a hidden input carries the
     ISO value under the original name; the visible box keeps "required", so the form's check works as before.
     Calendar: month header + prev/next, weekday row (Monday first), day buttons; past days disabled;
     keyboard: arrows (day/week), PageUp/PageDown (month), Home/End (week), Enter, Esc. Without JS the
     native date field stays. ---------- */
  const pad = (n) => String(n).padStart(2, '0');
  const iso = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
  const parse = (v) => { const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(v || ''); return m ? new Date(+m[1], +m[2] - 1, +m[3]) : null; };
  document.querySelectorAll('input[type="date"]').forEach((input) => {
    const lang = /^en(-|$)/i.test(document.documentElement.lang || 'en') ? 'en-GB' : document.documentElement.lang;   /* British English on the EN page */
    const pt = lang.startsWith('pt');
    const fmtLong = new Intl.DateTimeFormat(lang, { weekday: 'short', day: 'numeric', month: 'long', year: 'numeric' });
    const fmtMonth = new Intl.DateTimeFormat(lang, { month: 'long', year: 'numeric' });
    const fmtDay = new Intl.DateTimeFormat(lang, { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });
    const wd = [...Array(7)].map((_, i) => new Intl.DateTimeFormat(lang, { weekday: 'narrow' }).format(new Date(2024, 0, 1 + i)));   /* 1 Jan 2024 = Monday */
    const min = input.dataset.minToday !== undefined ? parse(today) : null;
    const wk = input.dataset.weekdays !== undefined;   /* v325: visits run Monday to Friday — weekends disabled */
    const shut = (d) => (min && d < min) || (wk && d.getDay() % 6 === 0);
    const hidden = document.createElement('input');
    hidden.type = 'hidden'; hidden.name = input.name; input.removeAttribute('name');
    input.type = 'text'; input.inputMode = 'none'; input.autocomplete = 'off'; input.classList.add('dp__field');   /* not readOnly: read-only fields skip the required check */
    input.placeholder = pt ? 'Escolha uma data' : 'Choose a date';
    input.setAttribute('aria-haspopup', 'dialog'); input.setAttribute('aria-expanded', 'false');
    input.after(hidden);
    const wrap = input.closest('.field'); wrap.classList.add('dp');
    const icon = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    icon.setAttribute('class', 'dp__icon'); icon.setAttribute('viewBox', '0 0 24 24'); icon.setAttribute('aria-hidden', 'true');
    icon.innerHTML = '<rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/><path d="M3.5 9.5h17M8 3v4M16 3v4"/><circle cx="12" cy="14.5" r="1.4" fill="currentColor" stroke="none"/>';
    const box = document.createElement('span'); box.className = 'dp__box'; input.before(box); box.append(input, icon);   /* icon centred on the input, whatever follows it */
    const pop = document.createElement('div');
    pop.className = 'dp__pop'; pop.hidden = true; pop.setAttribute('role', 'dialog'); pop.setAttribute('aria-modal', 'false');
    pop.setAttribute('aria-label', pt ? 'Escolher data' : 'Choose a date');
    pop.innerHTML = `<div class="dp__head"><button type="button" class="dp__nav" data-dp="-1" aria-label="${pt ? 'Mês anterior' : 'Previous month'}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></button>
      <p class="dp__month" aria-live="polite"></p>
      <button type="button" class="dp__nav" data-dp="1" aria-label="${pt ? 'Mês seguinte' : 'Next month'}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></button></div>
      <div class="dp__week" aria-hidden="true">${wd.map((d) => `<span>${d}</span>`).join('')}</div><div class="dp__grid"></div>`;
    wrap.append(pop);
    const grid = pop.querySelector('.dp__grid'), monthEl = pop.querySelector('.dp__month');
    let view = new Date(), focusD = null;
    const set = (d) => {
      hidden.value = iso(d); input.value = fmtLong.format(d);
      input.dispatchEvent(new Event('input', { bubbles: true })); input.dispatchEvent(new Event('change', { bubbles: true }));
    };
    const render = () => {
      const y = view.getFullYear(), m = view.getMonth();
      const mt = fmtMonth.format(view); monthEl.textContent = mt.charAt(0).toUpperCase() + mt.slice(1);   /* "Dezembro de 2026", not "De" */
      const first = new Date(y, m, 1), lead = (first.getDay() + 6) % 7, days = new Date(y, m + 1, 0).getDate();
      const sel = parse(hidden.value), tdy = parse(today);
      let html = '';
      for (let i = 0; i < lead; i++) html += '<span class="dp__pad"></span>';
      for (let d = 1; d <= days; d++) {
        const date = new Date(y, m, d), k = iso(date), off = shut(date);
        const cls = ['dp__day', sel && k === iso(sel) ? 'is-sel' : '', tdy && k === iso(tdy) ? 'is-today' : ''].join(' ').trim();
        html += `<button type="button" class="${cls}" data-d="${k}" tabindex="-1" aria-label="${fmtDay.format(date)}"${sel && k === iso(sel) ? ' aria-pressed="true"' : ''}${off ? ' disabled' : ''}>${d}</button>`;
      }
      grid.innerHTML = html;
      const prev = pop.querySelector('[data-dp="-1"]');
      prev.disabled = !!(min && (y < min.getFullYear() || (y === min.getFullYear() && m <= min.getMonth())));
    };
    const focusDay = (d) => {
      if (min && d < min) d = new Date(min);
      if (wk) {   /* step over weekends in the direction of travel; at the min edge, go forward instead */
        const walk = (from, st) => { let x = from; for (let n = 0; n < 7 && shut(x); n++) x = new Date(x.getFullYear(), x.getMonth(), x.getDate() + st); return x; };
        const t = walk(d, focusD && d < focusD ? -1 : 1); d = shut(t) ? walk(d, 1) : t;
      }
      if (d.getMonth() !== view.getMonth() || d.getFullYear() !== view.getFullYear()) { view = new Date(d.getFullYear(), d.getMonth(), 1); render(); }
      focusD = d;
      grid.querySelectorAll('.dp__day').forEach((b) => { b.tabIndex = b.dataset.d === iso(d) ? 0 : -1; });
      grid.querySelector(`[data-d="${iso(d)}"]`)?.focus();
    };
    const open = () => {
      if (!pop.hidden) return;
      const sel = parse(hidden.value) || (min ? new Date(min) : new Date());
      view = new Date(sel.getFullYear(), sel.getMonth(), 1); render();
      pop.hidden = false; input.setAttribute('aria-expanded', 'true');
      requestAnimationFrame(() => { pop.classList.add('is-open'); focusDay(sel); });
      document.addEventListener('pointerdown', outside, true);
    };
    const close = (back = true) => {
      if (pop.hidden) return;
      pop.classList.remove('is-open'); pop.hidden = true; input.setAttribute('aria-expanded', 'false');
      document.removeEventListener('pointerdown', outside, true);
      if (back) input.focus();
    };
    const outside = (e) => { if (!wrap.contains(e.target)) close(false); };
    input.addEventListener('click', open);
    input.addEventListener('keydown', (e) => {
      if (['Enter', ' ', 'ArrowDown'].includes(e.key)) { e.preventDefault(); open(); }
      else if (e.key !== 'Tab' && !e.metaKey && !e.ctrlKey) e.preventDefault();   /* the calendar is the only way in */
    });
    input.addEventListener('paste', (e) => e.preventDefault());
    pop.addEventListener('click', (e) => {
      const nav = e.target.closest('[data-dp]');
      if (nav && !nav.disabled) { view = new Date(view.getFullYear(), view.getMonth() + +nav.dataset.dp, 1); render(); return; }
      const day = e.target.closest('.dp__day');
      if (day && !day.disabled) { set(parse(day.dataset.d)); close(); }
    });
    pop.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); close(); return; }
      if (!e.target.classList.contains('dp__day') || !focusD) return;
      const step = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -7, ArrowDown: 7 }[e.key];
      const d = new Date(focusD);
      if (step) d.setDate(d.getDate() + step);
      else if (e.key === 'PageUp') d.setMonth(d.getMonth() - 1);
      else if (e.key === 'PageDown') d.setMonth(d.getMonth() + 1);
      else if (e.key === 'Home') d.setDate(d.getDate() - (d.getDay() + 6) % 7);
      else if (e.key === 'End') d.setDate(d.getDate() + (6 - (d.getDay() + 6) % 7));
      else return;
      e.preventDefault(); focusDay(d);
    });
  });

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
      ev.preventDefault();                       // preview: never really sends (no data-endpoint)
      if (bad.length) { bad[0].focus(); return; }
      const status = form.querySelector('.form__status');
      const done = () => { if (status) { status.hidden = false; status.focus(); } };
      const url = form.dataset.endpoint;          // v770 set at launch (content/integrations.json → form_endpoint)
      if (!url) { done(); return; }
      if (form.getAttribute('aria-busy') === 'true') return;
      const btn = form.querySelector('[type="submit"]');
      let err = form.querySelector('.form__error');
      if (err) err.hidden = true;
      form.setAttribute('aria-busy', 'true');
      if (btn) btn.disabled = true;
      const val = (n) => (form.elements[n] && form.elements[n].value) || '';
      fetch(url, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' }, credentials: 'same-origin' })
        .then((r) => r.json().then((d) => ({ ok: r.ok, d })))
        .then(({ ok, d }) => {
          if (!ok || !d || !d.ok) throw new Error((d && d.message) || 'send failed');
          form.dispatchEvent(new CustomEvent('resves:lead', { bubbles: true, detail: { service: val('service'), plan: val('need'), office: val('office'), team_size: val('team_size') } }));
          const go = d.redirect || form.dataset.thanks;
          if (go) location.assign(go); else { form.reset(); done(); }
        })
        .catch(() => {
          if (!err) {
            err = document.createElement('p');
            err.className = 'form__error';
            err.setAttribute('role', 'alert');
            (btn ? btn.parentNode : form).insertAdjacentElement(btn ? 'afterend' : 'beforeend', err);
          }
          err.textContent = form.dataset.errorText || 'Sorry, your message did not send. Please try again, or write to us on WhatsApp.';
          err.hidden = false;   // role=alert announces it; focus stays where it was
        })
        .finally(() => { form.removeAttribute('aria-busy'); if (btn) btn.disabled = false; });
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
