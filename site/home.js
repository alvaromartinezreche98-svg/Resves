/* Resvés — homepage interactions. Plain JS, no dependencies.
   Everything works without it except the drag cursor and the modals'
   open buttons (which fall back to doing nothing harmful). */
(() => {
  const root = document.documentElement;
  root.classList.add('js');
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

  /* Header: shadow once the page has scrolled */
  const header = document.querySelector('[data-header]');
  const onScroll = () => header?.classList.toggle('is-scrolled', window.scrollY > 8);
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  /* Hero video: pause button, respects reduced motion, stops off-screen */
  const heroVideo = document.querySelector('[data-hero-video]');
  const toggle = document.querySelector('[data-video-toggle]');
  const toggleLabel = document.querySelector('[data-video-toggle-label]');
  if (heroVideo && toggle) {
    let userPaused = false;
    const setPaused = (paused) => {
      toggle.setAttribute('aria-pressed', String(paused));
      toggleLabel.textContent = paused ? 'Play video' : 'Pause video';
    };
    const play = () => heroVideo.play().then(() => setPaused(false)).catch(() => setPaused(true));
    if (reduceMotion.matches) { heroVideo.removeAttribute('autoplay'); heroVideo.pause(); setPaused(true); userPaused = true; }
    toggle.addEventListener('click', () => {
      if (heroVideo.paused) { userPaused = false; play(); }
      else { userPaused = true; heroVideo.pause(); setPaused(true); }
    });
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(([entry]) => {
        if (userPaused) return;
        if (entry.isIntersecting) play(); else heroVideo.pause();
      }, { threshold: 0.1 }).observe(heroVideo);
    }
  }

  /* Mobile menu */
  const menuBtn = document.querySelector('[data-menu]');
  const nav = document.getElementById('site-nav');
  menuBtn?.addEventListener('click', () => {
    const open = menuBtn.getAttribute('aria-expanded') !== 'true';
    menuBtn.setAttribute('aria-expanded', String(open));
    menuBtn.textContent = open ? 'Close' : 'Menu';
    nav.classList.toggle('is-open', open);
  });
  nav?.addEventListener('click', (e) => {
    if (e.target.closest('a') && nav.classList.contains('is-open')) menuBtn.click();
  });

  /* Gallery: drag to scroll, with a cursor badge on fine pointers */
  const track = document.querySelector('[data-drag]');
  const badge = document.querySelector('[data-drag-cursor]');
  if (track) {
    let down = false, startX = 0, startScroll = 0, moved = 0;
    track.addEventListener('pointerdown', (e) => {
      if (e.pointerType !== 'mouse') return; // touch scrolls natively
      down = true; moved = 0; startX = e.clientX; startScroll = track.scrollLeft;
      track.classList.add('is-dragging');
      track.setPointerCapture(e.pointerId);
    });
    track.addEventListener('pointermove', (e) => {
      if (badge && e.pointerType === 'mouse') {
        badge.style.left = `${e.clientX}px`;
        badge.style.top = `${e.clientY}px`;
      }
      if (!down) return;
      const dx = e.clientX - startX;
      moved = Math.max(moved, Math.abs(dx));
      track.scrollLeft = startScroll - dx;
    });
    const end = () => { down = false; track.classList.remove('is-dragging'); };
    track.addEventListener('pointerup', end);
    track.addEventListener('pointercancel', end);
    track.addEventListener('click', (e) => { if (moved > 5) e.preventDefault(); }, true);
    track.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') badge?.classList.add('is-on'); });
    track.addEventListener('pointerleave', () => badge?.classList.remove('is-on'));
    // Keyboard: arrow keys move one photo at a time
    track.addEventListener('keydown', (e) => {
      if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
      e.preventDefault();
      track.scrollBy({ left: (e.key === 'ArrowRight' ? 1 : -1) * track.clientWidth * 0.6, behavior: reduceMotion.matches ? 'auto' : 'smooth' });
    });
  }

  /* Tabs (The space) */
  document.querySelectorAll('[data-tabs]').forEach((wrap) => {
    const tabs = [...wrap.querySelectorAll('[role="tab"]')];
    const select = (tab, focus) => {
      tabs.forEach((t) => {
        const on = t === tab;
        t.setAttribute('aria-selected', String(on));
        t.tabIndex = on ? 0 : -1;
        document.getElementById(t.getAttribute('aria-controls')).hidden = !on;
      });
      if (focus) tab.focus();
    };
    tabs.forEach((tab, i) => {
      tab.addEventListener('click', () => select(tab));
      tab.addEventListener('keydown', (e) => {
        const step = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key];
        if (e.key === 'Home') { e.preventDefault(); select(tabs[0], true); }
        else if (e.key === 'End') { e.preventDefault(); select(tabs[tabs.length - 1], true); }
        else if (step) { e.preventDefault(); select(tabs[(i + step + tabs.length) % tabs.length], true); }
      });
    });
  });

  /* Dialogs: Book a visit and the film */
  const visit = document.getElementById('visit-dialog');
  const video = document.getElementById('video-dialog');
  const openDialog = (dlg) => { if (dlg && !dlg.open) dlg.showModal(); };
  document.querySelectorAll('[data-open-visit]').forEach((b) => b.addEventListener('click', () => openDialog(visit)));
  document.querySelectorAll('[data-open-video]').forEach((b) => b.addEventListener('click', () => {
    openDialog(video);
    video.querySelector('video')?.play().catch(() => {});
  }));
  [visit, video].forEach((dlg) => {
    if (!dlg) return;
    dlg.querySelectorAll('[data-close]').forEach((b) => b.addEventListener('click', () => dlg.close()));
    dlg.addEventListener('click', (e) => { if (e.target === dlg) dlg.close(); }); // backdrop
    dlg.addEventListener('close', () => dlg.querySelector('video')?.pause());
  });

  // Preview only: the form does not send anywhere yet. It checks the two
  // required fields and shows the confirmation state.
  const form = document.querySelector('[data-visit-form]');
  form?.addEventListener('submit', (e) => {
    e.preventDefault();
    let ok = true;
    form.querySelectorAll('[required]').forEach((input) => {
      const field = input.closest('.field');
      const valid = input.checkValidity() && input.value.trim() !== '';
      field.classList.toggle('field--error', !valid);
      field.querySelector('.field__error')?.remove();
      if (!valid) {
        ok = false;
        const msg = document.createElement('span');
        msg.className = 'field__error';
        msg.id = `${input.id}-err`;
        msg.textContent = input.type === 'email' ? 'Add an email we can reply to, like name@company.com.' : 'Add your name so we know who to expect.';
        input.setAttribute('aria-describedby', msg.id);
        field.append(msg);
      }
    });
    if (!ok) { form.querySelector('.field--error input')?.focus(); return; }
    document.querySelector('[data-visit-form-wrap]').hidden = true;
    document.querySelector('[data-visit-done]').hidden = false;
  });

  /* End stage (visit + footer): parallax background, rising glass panel */
  const end = document.querySelector('[data-end]');
  if (end) {
    const bg = end.querySelector('[data-end-bg]');
    const panel = end.querySelector('[data-end-panel]');
    const cta = end.querySelector('[data-end-cta]');
    const endVideo = end.querySelector('[data-end-video]');
    const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
    let ticking = false;
    const update = () => {
      ticking = false;
      const vh = window.innerHeight;
      const r = end.getBoundingClientRect();
      if (r.bottom < 0 || r.top > vh) return;
      const pr = panel.getBoundingClientRect();
      const inVal = clamp((vh - pr.top) / (pr.height * 0.75), 0, 1);
      end.style.setProperty('--end-in', inVal.toFixed(3));
    };
    if (!reduceMotion.matches) {
      update();
      window.addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
      window.addEventListener('resize', update);
      if (cta && cta.getBoundingClientRect().top > window.innerHeight && 'IntersectionObserver' in window) {
        cta.classList.add('is-waiting');
        const ctaIo = new IntersectionObserver(([entry]) => {
          if (entry.isIntersecting) { cta.classList.remove('is-waiting'); ctaIo.disconnect(); }
        }, { rootMargin: '0px 0px -15% 0px' });
        ctaIo.observe(cta);
      }
    }
    // The background film plays only while the stage is on screen. It starts
    // 24 s in so it does not repeat the hero's opening shots.
    if (endVideo && !reduceMotion.matches && 'IntersectionObserver' in window) {
      endVideo.addEventListener('loadedmetadata', () => {
        if (endVideo.currentTime < 1 && endVideo.duration > 30) endVideo.currentTime = 24;
      }, { once: true });
      new IntersectionObserver(([entry]) => {
        if (entry.isIntersecting) endVideo.play().catch(() => {});
        else endVideo.pause();
      }, { threshold: 0.05 }).observe(end);
    }
  }

  /* Scroll reveal: only elements below the fold start hidden */
  if (!reduceMotion.matches && 'IntersectionObserver' in window) {
    const items = [...document.querySelectorAll('.reveal')];
    const io = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) { entry.target.classList.remove('is-waiting'); io.unobserve(entry.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px' });
    items.forEach((el) => {
      if (el.getBoundingClientRect().top > window.innerHeight) { el.classList.add('is-waiting'); io.observe(el); }
    });
  }
})();
