/* Phones: scrolling shows / hides the browser bar, which fires "resize" with only the height changed. The page's
   measuring passes (section gaps, rails, spacing) re-ran on each one and moved the sections up and down while you
   scroll (user, 2026-12-23). On touch screens a height-only resize is swallowed here, before any other listener;
   a width change (rotation, split view) still goes through. */
(() => {
  if (!matchMedia('(pointer: coarse)').matches) return;
  let w = innerWidth;
  addEventListener('resize', (e) => { if (Math.abs(innerWidth - w) < 2) { e.stopImmediatePropagation(); return; } w = innerWidth; }, true);
})();

/* ---------- v283 CSS variable router (speed) ----------
   The scroll scenes write their progress as CSS variables on big wrappers (the pinned stage, body…). In Chrome every
   such write re-styles the whole subtree with its ~400 inherited design tokens: 25–70ms per write, several per frame.
   This layer keeps the same API but writes a variable only on the elements whose rules read it (found once from the
   stylesheet: the right-most part of each selector that uses var(--x), matched inside the wrapper), so a write costs
   well under a millisecond. Small elements, unknown variables and over-broad matches fall back to the normal write.
   Reads (getPropertyValue / removeProperty) see the routed value. */
(() => {
  const CSD = CSSStyleDeclaration.prototype, HE = HTMLElement.prototype;
  const sd = Object.getOwnPropertyDescriptor(HE, 'style');
  if (!sd || !sd.get || !window.WeakMap) return;
  const owner = new WeakMap();
  Object.defineProperty(HE, 'style', { configurable: true, enumerable: sd.enumerable, set: sd.set, get() { const s = sd.get.call(this); owner.set(s, this); return s; } });
  let uses = null;   /* --var → [relaxed selector, …] */
  const splitTop = (t) => { const out = []; let d = 0, q = '', cur = ''; for (const ch of t) { if (q) { if (ch === q) q = ''; } else if (ch === '"' || ch === "'") q = ch; else if (ch === '(' || ch === '[') d++; else if (ch === ')' || ch === ']') d--; else if (ch === ',' && !d) { out.push(cur); cur = ''; continue; } cur += ch; } out.push(cur); return out; };
  const PSEUDO = /::?[\w-]+(\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\))?/g;
  const relax = (sel) => {
    /* the right-most compound without pseudo-classes / pseudo-elements: a superset of the real consumers.
       :is(…)/:where(…) as the whole compound → each of its items, relaxed; "x > *" → children of x */
    const C = [], K = []; let d = 0, q = '', cur = '', comb = '';
    for (const ch of sel.trim()) {
      if (q) { cur += ch; if (ch === q) q = ''; continue; }
      if (ch === '"' || ch === "'") { q = ch; cur += ch; continue; }
      if (ch === '(' || ch === '[') d++; else if (ch === ')' || ch === ']') d--;
      if (!d && (ch === ' ' || ch === '>' || ch === '+' || ch === '~')) { if (cur) { C.push(cur); cur = ''; comb = ''; } if (ch !== ' ') comb = ch; else if (!comb) comb = ' '; K[C.length - 1] = comb; continue; }
      cur += ch;
    }
    if (cur) C.push(cur);
    if (!C.length) return null;
    const last = C[C.length - 1], clean = (c) => c.replace(PSEUDO, '').trim();
    const lc = clean(last);
    if (lc && lc !== '*') return lc;
    const m = last.match(/^\*?:(?:is|where)\(((?:[^()]|\((?:[^()]|\([^()]*\))*\))*)\)(?:::?[\w-]+)*$/);
    if (m) { const items = splitTop(m[1]).map((x) => relax(x)); return items.every(Boolean) ? items.join(',') : null; }
    if (C.length > 1 && (K[C.length - 2] === '>' || K[C.length - 2] === ' ')) { const pc = clean(C[C.length - 2]); if (pc && pc !== '*' && !pc.includes(',')) return `${pc} ${K[C.length - 2] === '>' ? '> ' : ''}*`; }
    return null;
  };;
  const scan = () => {
    if (window.RESVES_VR) { uses = new Map(Object.entries(window.RESVES_VR)); uses.partial = true; return; }   /* precomputed at build (tools/optimize.mjs) */
    uses = new Map();
    const walk = (rules) => { for (const r of rules) {
      if (r.cssRules && !r.selectorText) { try { walk(r.cssRules); } catch (e) {} continue; }
      if (!r.style || !r.selectorText) continue;
      const txt = r.style.cssText; if (txt.indexOf('var(--') < 0) continue;
      const names = new Set(); txt.replace(/var\(\s*(--[\w-]+)/g, (m, n) => names.add(n));
      for (const sel of splitTop(r.selectorText)) { const rx = relax(sel); for (const n of names) { if (!uses.has(n)) uses.set(n, []); uses.get(n).push(rx); } }
    } };
    for (const sh of document.styleSheets) { try { walk(sh.cssRules); } catch (e) {} }
  };
  const cache = new WeakMap();   /* element → { n: descendant count when built, map: var → targets | null } */
  const targets = (el, name) => {
    let c = cache.get(el); const n = el.getElementsByTagName('*').length;
    if (!c || c.n !== n) { c = { n, map: new Map() }; cache.set(el, c); }
    if (c.map.has(name)) return c.map.get(name);
    if (!uses) scan();
    const list = uses.get(name); let t = null;
    if (list && !list.includes(null)) {
      try { const sel = [...new Set(list)].join(','); t = [...el.querySelectorAll(sel)]; if (el.matches(sel)) t.unshift(el); } catch (e) { t = null; }
      if (t && t.length > 60) t = null;
    } else if (!list) t = uses.partial ? null : [];   /* not in the build table (a name made at run time) → normal write; scanned and unread → nowhere */
    c.map.set(name, t); return t;
  };
  const shadow = new WeakMap();
  const set0 = CSD.setProperty, get0 = CSD.getPropertyValue, rm0 = CSD.removeProperty;
  const routed = (s, name) => { if (name.charCodeAt(0) !== 45 || name.charCodeAt(1) !== 45) return null; const el = owner.get(s); if (!el || el.getElementsByTagName('*').length < 40) return null; return el; };
  CSD.setProperty = function (name, value, pr) {
    const el = routed(this, name); if (!el) return set0.call(this, name, value, pr);
    const t = targets(el, name); if (!t) return set0.call(this, name, value, pr);
    let m = shadow.get(el); if (!m) shadow.set(el, (m = new Map()));
    const v = value == null ? '' : String(value); if (m.get(name) === v) return; m.set(name, v);
    if (get0.call(this, name)) rm0.call(this, name);
    for (const x of t) { if (x === el) set0.call(this, name, v, pr); else sd.get.call(x).setProperty(name, v, pr); }
  };
  CSD.getPropertyValue = function (name) { const el = routed(this, name); const m = el && shadow.get(el); return m && m.has(name) ? m.get(name) : get0.call(this, name); };
  CSD.removeProperty = function (name) {
    const el = routed(this, name); const m = el && shadow.get(el);
    if (!m || !m.has(name)) return rm0.call(this, name);
    const old = m.get(name); m.delete(name); const t = targets(el, name) || [];
    for (const x of t) { if (x === el) rm0.call(this, name); else { const xs = sd.get.call(x); if (get0.call(xs, name) === old) rm0.call(xs, name); } }
    return old;
  };
})();

/* Resvés Cowork — Private offices landing. Loads after design-system/components.js. */
(() => {
  const root = document.documentElement;
  const header = document.querySelector('[data-lp-header]');
  const cta = header.querySelector('.lp-header__cta');
  /* Frosted header only where it is needed: once a frame (on scroll) sample a row of points under the
     stuck header; if real content sits there (text, controls, media, a filled card), .is-veiled fades the
     frost in; over plain page ground it stays fully transparent. */
  {
    const CONTENT = /^(IMG|VIDEO|PICTURE|SVG|CANVAS|IFRAME|BUTTON|A|P|H[1-6]|LI|SPAN|B|EM|STRONG|SMALL|LABEL|INPUT|TEXTAREA|SELECT|FIGURE|BLOCKQUOTE|ADDRESS|MARK|USE|PATH|RECT|CIRCLE|G|I)$/i;
    const filled = (el) => { const c = getComputedStyle(el).backgroundColor; return c && !/rgba?\([^)]*,\s*0\)$|transparent/.test(c); };
    const under = (el) => !header.contains(el) && el !== document.documentElement && el !== document.body &&
      (CONTENT.test(el.tagName) || (el.tagName === 'DIV' || el.tagName === 'ARTICLE' || el.tagName === 'FORM') && filled(el) && !el.matches('section, main, footer, [data-wi], .wi__stage, .wi__track')) && !el.closest('.ox__objs, .cx.is-live .cx__media');   /* v160: the community photo, once full-bleed, reads like the hero: no bar */   /* v101: the stage photos read like the hero: no bar */
    let raf = 0;
    const veil = () => {
      raf = 0;
      if (!header.classList.contains('is-stuck')) { header.classList.remove('is-veiled'); return; }
      /* 2026-12-24 (review): the point sampling missed text and photos under the bar (they showed through the
         logo and the links) → once stuck, the header is always frosted */
      if (!root.classList.contains('hdr-sample')) { header.classList.add('is-veiled'); return; }
      const h = header.offsetHeight, w = innerWidth, ys = [h * 0.5, h - 3];
      let hit = false;
      for (const y of ys) { for (let i = 1; i < 6 && !hit; i++) { hit = document.elementsFromPoint(w * i / 6, y).some(under); } if (hit) break; }
      header.classList.toggle('is-veiled', hit);
    };
    /* v115: hit-testing is costly — at most every 120 ms while scrolling (and once when it stops), not every frame */
    let last = 0, tail = 0;
    const queue = () => {   /* 2026-12-18: at most every 250 ms, never during a step glide (it showed in the scroll profile) */
      const now = performance.now();
      clearTimeout(tail); tail = setTimeout(() => { if (!raf) raf = requestAnimationFrame(veil); }, 160);
      if (window.__rvGlide || now - last < 250 || raf) return;
      last = now; raf = requestAnimationFrame(veil);
    };
    addEventListener('scroll', queue, { passive: true }); addEventListener('resize', queue);
    new MutationObserver(queue).observe(header, { attributes: true, attributeFilter: ['class'] });
  }
  /* ?motion=1 forces the motion on for testing on machines with OS animations off */
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches && !/[?&]motion=1/.test(location.search);

  /* Header: transparent over the hero, a paper bar once the page moves.
     FLIP morph: measure, switch layout, then animate every piece from its
     old box to its new one (logo scales, links glide in a short stagger). */
  const morphEls = () => [header.querySelector('.site-logo'), ...header.querySelectorAll('.lp-nav a'), header.querySelector('.lp-header__end')];
  /* Motion tokens come from tokens.css (--m-*), so CSS and JS share one language */
  const tok = getComputedStyle(document.documentElement);
  const ms = (name, fb) => { const v = tok.getPropertyValue(name).trim(); return v ? parseFloat(v) * (v.endsWith('ms') ? 1 : 1000) : fb; };
  const M = {
    ease: tok.getPropertyValue('--m-ease').trim() || 'cubic-bezier(0.19, 1, 0.22, 1)',
    io: tok.getPropertyValue('--m-ease-io').trim() || 'cubic-bezier(0.77, 0, 0.175, 1)',
    swap: ms('--m-swap', 700), image: ms('--m-image', 1300), stagger: ms('--m-stagger', 80),
  };
  const EASE = M.ease;
  let stuck = null;
  const setStuck = (v) => {
    if (header.classList.contains('lp-header--static')) v = true;   /* v592: pages without a hero (legal, thank-you, 404) keep the solid bar */
    if (v === stuck) return;
    const first = stuck === null; stuck = v;
    if (first || reduce) { header.classList.toggle('is-stuck', v); return; }
    const els = morphEls();
    els.forEach((el) => el.getAnimations().forEach((an) => an.finish()));
    const before = els.map((el) => el.getBoundingClientRect());
    header.classList.toggle('is-stuck', v);
    els.forEach((el, i) => {
      const a = before[i], b = el.getBoundingClientRect();
      if (!b.width || !b.height) return;
      const dx = a.left - b.left, dy = a.top - b.top;
      const scale = el.classList.contains('site-logo') ? a.height / b.height : 1;
      if (Math.abs(dx) < 0.5 && Math.abs(dy) < 0.5 && scale === 1) return;
      el.animate(
        [{ transformOrigin: '0 0', transform: `translate(${dx}px, ${dy}px) scale(${scale})` },
         { transformOrigin: '0 0', transform: 'none' }],
        { duration: M.swap, easing: EASE, delay: el.closest('.lp-nav') ? (i - 1) * (M.stagger / 2) : 0, fill: 'backwards' }
      );
    });
  };
  const lightHero = document.body.matches('.ip--features, .ip--contact, .ip--about, .ip--memberships');   /* v328: a paper hero — the header is the paper bar from the start */
  const onScroll = () => setStuck(lightHero || scrollY > 80);
  onScroll(); addEventListener('scroll', onScroll, { passive: true });

  /* One yellow per view: the header's Get a quote stays outline while a
     page CTA or the quote form is on screen (a faded-out hero does not count). */
  const seen = new Set();
  const setCta = () => {
    /* CTAs waiting inside the pinned hero only count once the hero has given way */
    const quiet = [...seen].some((el) => !el.closest('.is-gone') && !el.closest('.sf-hero.is-pinned:not(.is-past)') && !el.closest('.wi.is-pinned:not(.is-po-on) .po2'));
    void quiet;   /* v109 (on request): the header's Get a quote is always the solid yellow call, whatever is on screen */
    cta.classList.add('btn--primary'); cta.classList.remove('btn--outline');
  };
  addEventListener('ctas:update', setCta);
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => (e.isIntersecting ? seen.add(e.target) : seen.delete(e.target)));
    setCta();
  }, { rootMargin: `-${header.offsetHeight}px 0px 0px 0px` });
  document.querySelectorAll('[data-page-cta], #quote').forEach((el) => io.observe(el));

  /* Header links: mark the section on screen */
  const links = [...header.querySelectorAll('.lp-nav a')];
  const spy = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (!e.isIntersecting) return;
      const id = e.target.id || e.target.querySelector('[id]')?.id;
      links.forEach((a) => (a.getAttribute('href') === `#${id}` ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current')));
    });
  }, { rootMargin: '-35% 0px -60% 0px' });
  /* the three header links all point into the What's included stage: renderWi marks them */

  /* "Request a quote" on an office card: carry the office into the form */
  const fields = [...document.querySelectorAll('[data-office-field]')];   /* the page form and the quote pop-up */
  document.querySelectorAll('[data-office]').forEach((a) => a.addEventListener('click', () => { fields.forEach((f) => { f.value = a.dataset.office; }); }));

  /* Siblings that reveal together, 70ms apart */
  document.querySelectorAll('.reveal').forEach((el) => {
    if (el.style.getPropertyValue('--i')) return;
    const sibs = [...el.parentElement.children].filter((c) => c.classList.contains('reveal'));
    if (sibs.length > 1) el.style.setProperty('--i', sibs.indexOf(el));
  });

  const ease = (t) => 1 - Math.pow(1 - t, 3);
  const clamp = (v) => Math.min(1, Math.max(0, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const tall = matchMedia('(min-width: 900px) and (min-height: 640px)');
  const narrow = matchMedia('(max-width: 899px)');

  /* ---------- 01 → 02 · Hero: entrance; on scroll the title splits and fades,
     then the picture (slides keep running) shrinks into the small frame at
     the start of the introduction statement, whose copy rises in. ---------- */
  const hero = document.querySelector('[data-sf-hero]');
  if (!hero) return;
  const heroReady = () => requestAnimationFrame(() => requestAnimationFrame(() => hero.classList.add('is-ready')));
  if (document.documentElement.classList.contains('is-preloading')) addEventListener('preloader:done', heroReady, { once: true });
  else heroReady();
  const hStage = hero.querySelector('.sf-hero__stage');
  const hMedia = hero.querySelector('[data-hero-media]');
  const hSlot = hero.querySelector('[data-oc-slot]');
  const hAnchor = hero.querySelector('.sf-hero__anchor');
  const next = hero.querySelector('.sf-next');
  let hTarget = null, litN = -1;
  /* split the intro paragraph into words once */
  const words = [];
  hero.querySelectorAll('[data-words]').forEach((el) => {
    const parts = el.textContent.split(/(\s+)/);
    el.textContent = '';
    parts.forEach((t) => { if (/^\s+$/.test(t) || !t) { el.append(t); return; } const w = document.createElement('span'); w.className = 'wd'; w.style.setProperty('--wi', words.length); w.textContent = t; el.append(w); words.push(w); });
  });
  const measureHero = () => {
    const s = hStage.getBoundingClientRect();
    hStage.style.setProperty('--s1', '1');
    const t = hSlot.getBoundingClientRect();
    hTarget = { x: t.left - s.left, y: t.top - s.top, w: t.width, h: t.height, W: s.width, H: s.height };
  };
  const placeHeroAnchor = () => {
    hAnchor.style.top = hero.classList.contains('is-pinned') ? `${hero.offsetHeight - innerHeight}px` : `${next.offsetTop}px`;
  };
  const clearMedia = () => { hMedia.style.left = hMedia.style.top = hMedia.style.width = hMedia.style.height = ''; };
  let heroDoneAt = -1;
  const hdDome = hero && hero.hasAttribute('data-hero-static') ? hero.querySelector('[data-hd]') : null;
  const hdBg = hdDome && hdDome.querySelector('.hd__dome');   /* v121: the dome is the page ground itself — same tone, no edge where it ends */
  const unOrbHost = hero && hero.querySelector('[data-un-orb]') ? hero.querySelector('.sf-next.un') : null;
  const renderHero = () => {
    if (!hero.classList.contains('is-pinned')) return;
    if (!hTarget) measureHero();
    const p = clamp(-hero.getBoundingClientRect().top / (hero.offsetHeight - hStage.offsetHeight));
    if (p >= 1 && heroDoneAt === 1) return;                              /* v115: far past the hero, its scene is settled — no writes, no restyles */
    heroDoneAt = p;
    const st = hStage.style;
    const past = p > 0.3;
    if (past !== hero.classList.contains('is-past')) { hero.classList.toggle('is-past', past); dispatchEvent(new Event('ctas:update')); }
    const c = ease(clamp(p / 0.3));                                      /* title splits and fades */
    st.setProperty('--split', (c * innerWidth * 0.06).toFixed(1));
    st.setProperty('--copy-o', (1 - c).toFixed(3));
    st.setProperty('--foot-o', (1 - clamp(p / 0.2)).toFixed(3));
    const m = ease(clamp((p - 0.08) / 0.62));                            /* picture shrinks 8% → 70% */
    hMedia.style.left = `${lerp(0, hTarget.x, m)}px`;
    hMedia.style.top = `${lerp(0, hTarget.y, m)}px`;
    hMedia.style.width = `${lerp(hTarget.W, hTarget.w, m)}px`;
    hMedia.style.height = `${lerp(hTarget.H, hTarget.h, m)}px`;
    const phone = narrow.matches && innerWidth < 768;   /* v170: on phones every picture has 25px corners — the film lands as a rounded rectangle */
    st.setProperty('--mr', `${lerp(0, 28, ease(clamp(m * 3)))}px`);
    st.setProperty('--mrt', `${lerp(0, phone ? 25 : hTarget.w / 2, ease(m)).toFixed(1)}px`);   /* top rounds into an arch, like the preloader */
    st.setProperty('--shade-o', (1 - clamp((m - 0.5) / 0.4)).toFixed(3));
    [0.4, 0.5, 0.56, 0.62].forEach((s0, i) => st.setProperty(`--s${i + 1}`, ease(clamp((p - s0) / 0.2)).toFixed(3)));
    /* v257 the desk-and-chair drawing starts once section 02's copy has settled (once) */
    if (unOrbHost) unOrbHost.classList.toggle('is-drawn', p > 0.42);   /* v271: drawn as the section's copy arrives; undrawn if we go back up */
    /* the intro plays its entrance (title word by word from the left, then the photo, then its line) once it arrives */
    if (p > 0.42 && !next.classList.contains('is-on')) next.classList.add('is-on');
    else if (p < 0.3 && next.classList.contains('is-on')) next.classList.remove('is-on');
    /* the paragraph on the right lights up word by word (ref: uptown) */
    const lit = Math.round(clamp((p - 0.66) / 0.3) * words.length);
    if (lit !== litN) { litN = lit; words.forEach((w, i) => w.classList.toggle('is-lit', i < lit)); }
  };
  /* Static mode: the introduction fades up as it arrives */
  const revealIO = new IntersectionObserver((entries) => entries.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('is-in'); revealIO.unobserve(e.target); } }), { rootMargin: '0px 0px -10% 0px' });
  next.querySelectorAll('.sf-reveal').forEach((el) => revealIO.observe(el));
  const unIO = new IntersectionObserver(([e]) => { if (e.isIntersecting && hero.classList.contains('is-set') && !hero.classList.contains('is-pinned')) {   /* 2026-12-20: only once the layout is decided (it fired before the pin and flashed the intro text in the hero) */ next.classList.add('is-on'); unIO.disconnect(); } }, { rootMargin: '0px 0px -12% 0px' });
  const unTitle = next.querySelector('.un__title'); if (unTitle) unIO.observe(unTitle);

  /* ---------- Page tone (ref: samandnatt.com) ----------
     One background for the whole page, coloured by the scroll position:
     every section has its own tone, each a step deeper than the last
     (cream → linen → sand → blue → deepest blue at the footer). A tone
     holds while its section is read and blends into the next only over
     the last half screen before that section arrives. body[data-tone]
     still says light / dark for the header's text colour. */
  const toned = [...document.querySelectorAll('[data-tone]')].filter((el) => el !== document.body);
  const wi = document.querySelector('[data-wi]');
  /* tones come from the design tokens (tokens.css): page, the deeper step, footer navy */
  const tokenHex = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  /* every top-level section names its ground in data-tone (paper · linen · sage · dark); the
     scroll tone walks those grounds in page order, on every page */
  const TONE_TOKEN = { paper: '--color-bg', light: '--color-bg-light', soft: '--color-bg-soft', linen: '--color-bg-alt', sage: '--color-bg-sage', moss: '--color-bg-moss', dark: '--color-scrim', deep: '--color-surface-darkest' };   /* deep: the offices Community band (v104) */
  const rgbOf = (tok) => { const hex = tokenHex(tok); return [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)); };
  const OFFICES = [   /* the offices landing: grounds change inside its pinned stage, so they are listed by id */
    /* in page order (2026-12-16: offices first; the offices ground is the lightest cream so the sage Team Space
       card stands out — it fades in and out with the scroll instead of a hard-edged band) */
    ['.sf-hero', 'paper'], ['#offices', 'paper'], ['#included', 'linen'], ['#community', 'sage'], ['#location', 'paper'],
    ['#faq', 'paper'], ['#quote', 'linen'], ['.fe', 'deep'],
  ];
  const TONES = wi
    ? OFFICES.map(([q, t]) => [document.querySelector(q), rgbOf(TONE_TOKEN[t])]).filter(([el]) => el)
    : [...document.querySelectorAll('main > [data-tone], main > section > [data-tone].wi, footer[data-tone]')]
      .filter((el, i, all) => !all.some((o) => o !== el && o.contains(el)))
      .map((el) => [el, rgbOf(el.matches('.fe--clean, .tm--dark:not(.tm--light), .mb--dark, .qm') ? '--color-surface-darkest' : (TONE_TOKEN[el.dataset.tone] || '--color-bg'))]);   /* v117: the clean footer's deep green on every page */
  if (!TONES.length) TONES.push([document.body, rgbOf('--color-bg')]);
  const top = (el) => el.getBoundingClientRect().top + scrollY;
  let lastTone = '';
  const renderTone = () => {
    const line = scrollY + innerHeight * 0.55, blend = innerHeight * 0.5;
    let col = TONES[0][1];
    for (let i = 0; i < TONES.length; i++) {
      const next = TONES[i + 1];
      if (!next) { col = TONES[i][1]; break; }
      const nTop = top(next[0]);
      const isFoot = next[0].matches('footer, .fe') && (!next[0].matches('.fe--clean') || !!next[0].querySelector('.fe__photo')) && innerWidth > 767;   /* v872 phones: the final call is a card — the ground turns green as it comes in */   /* v134: a footer that opens on a photo turns the ground only as the photo reaches the header (hidden behind it: no green band above the photo) */   /* v111: the clean footer's ground fades in like Community's */
      const lateFoot = !isFoot && !(wi && wi.contains(next[0])) && !(wi && next[0].matches('.fe--clean'));   /* v121/v127: outside the offices' pinned stage every ground turns as the seam crosses the screen's upper part (60% → 30%), so the section above never sits on the next one's colour */
      /* the navy footer: the tone (header bar + page ground) turns only as the footer reaches the header */
      const at = isFoot ? scrollY + header.offsetHeight : lateFoot ? scrollY + innerHeight * 0.25 : line;   /* v158: the whole page ground turns as the seam travels from 85% to 25% of the screen (ref era-residence.com) */
      if (at < nTop) {
        const bl = isFoot ? header.offsetHeight : lateFoot ? innerHeight * 0.6 : blend;
        const t = smooth(clamp((at - (nTop - bl)) / bl));
        col = TONES[i][1].map((c, k) => Math.round(c + (next[1][k] - c) * t));
        break;
      }
    }
    const v = `rgb(${col[0]} ${col[1]} ${col[2]})`;   // check-tokens: allow — a blend of two token colours
    /* 2026-12-18: the ground is rewritten only when it moved by 2+ levels (or lands on a section's tone) — each write
       repaints the page and the frosted header */
    if (v !== lastTone && (window.__rvToneStep || (window.__rvToneStep = (() => { let prev = null; return (col, tones) => { const exact = tones.some((r) => r[1][0] === col[0] && r[1][1] === col[1] && r[1][2] === col[2]); if (prev && !exact && Math.max(Math.abs(col[0] - prev[0]), Math.abs(col[1] - prev[1]), Math.abs(col[2] - prev[2])) < 2) return false; prev = col.slice(); return true; }; })()))(col, TONES)) { lastTone = v; document.body.style.backgroundColor = v; header.style.setProperty('--tone', v); if (hdBg) hdBg.style.backgroundColor = v; }   /* v115: never an inherited custom property on <body> (it made every element restyle on every scroll frame) */
    /* the header takes the tone of the section actually under it (so its text flips exactly when the
       dark footer reaches it, never over a light section) */
    const lineV = header.offsetHeight;   /* the same line the ground turns on: text and bar flip together */
    let tone = 'paper';
    /* v202 the footer: the header turns green on the same frame as the page ground (a photo footer: when it reaches the header) */
    const footLine = (el) => (!el.matches('.fe--clean') || el.querySelector('.fe__photo') ? lineV : wi ? innerHeight * 0.55 : innerHeight * 0.45);
    for (const el of toned) { if (el.getBoundingClientRect().top <= (el.matches('footer, .fe') ? footLine(el) : wi ? innerHeight * 0.8 : el.matches('.fe--clean') && !el.querySelector('.fe__photo') ? innerHeight * 0.45 : lineV)) tone = el.dataset.tone; }   /* elsewhere the contact section keeps its own ground above the footer: the header turns as the footer reaches it */   /* v111/v115: the dark bands count once the page ground has half turned (the tone line), so the header's text follows the ground */
    if (hdDome && hdDome.getBoundingClientRect().top > lineV + 4) tone = 'dark';   /* v116: over the homepage film (until the dome reaches the header) the header is the hero's */
    /* v173: What's included is no longer full-bleed photos — the header keeps the page's tone there */   /* v107: over What's included's full-bleed photos the header is the hero's (light, yellow call) */
    /* v210: no header override over the community picture (it stays a box) */
    if (document.body.dataset.tone !== tone) document.body.dataset.tone = tone;
  };

  /* ---------- 03 · What's included: centred statement, then one group per scroll step ---------- */
  const wiStage = wi && wi.querySelector('.wi__stage');
  const wiSlides = wi ? [...wi.querySelectorAll('[data-wi-slide]')] : [];
  const wiDots = wi ? [...wi.querySelectorAll('.wi__dots i')] : [];
  const wiZoom = wi && wi.querySelector('.wi__zoom');
  const wiLast = wi && wi.querySelector('[data-wi-last]');
  /* the statement does not leave: label, title and lead travel left into the box (then hand over to the box's copy) */
  const wiMove = wi ? [['.wi__intro > .label', '.wi__lbox .label'], ['#included-title', '.wi__lbox-title'], ['.wi__intro .wi__lead', '.wi__lbox-lead']]
    .map(([a, b]) => [wi.querySelector(a), wi.querySelector(b)]).filter(([a, b]) => a && b) : [];
  const wiText = wi && wi.querySelector('.wi__intro .wi__text');
  /* 02 → 03 carry: the intro's small photo → between the title lines → the left box */
  const carry = wi && wi.querySelector('[data-wi-carry]');
  const slotIn = wi && wi.querySelector('[data-wi-slot] i');
  const thumb = document.querySelector('[data-carry-src]');
  const thumbImg = thumb && thumb.querySelector('img');
  let carryR = null, carryOn = false, wiFlyer = null;
  /* the photo's resting width = the title's last line ("Ready when you are.") */
  const sizeSlot = () => { const hb = wi && wi.querySelector('#included-title .wi__half--b > *'); if (hb) wi.style.setProperty('--slot-w', `${Math.round(hb.getBoundingClientRect().width)}px`); };
  sizeSlot(); addEventListener('resize', () => requestAnimationFrame(sizeSlot)); addEventListener('load', sizeSlot);
  if (document.fonts) document.fonts.ready.then(sizeSlot);
  if (carry && thumbImg && slotIn) {
    const ci = carry.querySelector('img');
    ci.srcset = thumbImg.getAttribute('srcset') || ''; ci.sizes = '(min-width: 900px) 36vw, 100vw'; ci.src = thumbImg.getAttribute('src');
  }
  let moveD = null;
  const measureMove = () => {
    const st = wiStage.style, bx = st.getPropertyValue('--bx');
    st.setProperty('--bx', '1');                                       /* the box where it rests */
    wiMove.forEach(([a, b]) => { a.style.translate = ''; b.style.translate = ''; });
    if (wiText) wiText.style.translate = '';
    const wg = wi.style.getPropertyValue('--wg');
    wi.style.setProperty('--wg', '1');                                 /* the title with the lines parted */
    moveD = wiMove.map(([a, b]) => { const A = a.getBoundingClientRect(), B = b.getBoundingClientRect(); return { x: B.left - A.left, y: B.top - A.top }; });
    if (carry && slotIn) {
      const s = wiStage.getBoundingClientRect();
      const rel = (r, rad) => ({ x: r.left - s.left, y: r.top - s.top, w: r.width, h: r.height, r: rad });
      wi.classList.add('is-carrying');                                 /* the box where it rests, unshifted */
      carryR = { slot: rel(slotIn.getBoundingClientRect(), 14), box: rel(wi.querySelector('.wi__lbox').getBoundingClientRect(), 22) };
      wi.classList.toggle('is-carrying', carryOn);
    }
    wi.style.setProperty('--wg', wg);
    st.setProperty('--bx', bx);
  };
  if (wi) {
    /* the intro plays once its title is well on screen (not while the section is still arriving) */
    const wIO = new IntersectionObserver(([e]) => { if (e.isIntersecting) { wi.classList.add('is-in'); setTimeout(() => wi.classList.add('is-settled'), M.image + M.stagger * 14); wIO.disconnect(); } }, { rootMargin: '0px 0px -12% 0px' });
    wIO.observe(wi.querySelector('.wi__title'));
    const sIO = new IntersectionObserver((entries) => entries.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('is-in'); sIO.unobserve(e.target); } }), { rootMargin: '0px 0px -12% 0px' });
    wiSlides.forEach((el) => sIO.observe(el));
  }
  const smooth = (t) => t * t * (3 - 2 * t);
  const og = wi && wi.querySelector('[data-og]');
  const ogPanels = og ? [...og.querySelectorAll('[data-og-panel]')] : [];
  const ogFirst = og && og.querySelector('[data-og-first]');
  const ogCount = og && og.querySelector('[data-og-count]');
  const anchors = wi ? Object.fromEntries([...wi.querySelectorAll('[data-anchor]')].map((a) => [a.dataset.anchor, a])) : {};
  const po = wi && wi.querySelector('.po2');
  const poSlot = wi && wi.querySelector('[data-po-slot]');
  const poGrid = po && po.querySelector('.po2__grid');
  const poCards = poGrid ? [...poGrid.querySelectorAll('.po2__col')] : [];
  /* Scroll map of the pinned stage (share of the pinned range):
     4 → 36%  the four groups slide in
     38 → 47% the last photo shrinks into the frame before the pricing title
     47 → 55% pricing holds
     55 → 63% that photo grows into the Location centre frame
     66 → 96% location, three slides, one per step */
  /* stage = 730svh (Location is one screen now): the same scroll px as before for s/a/b, then a short hold */
  /* op: after the photo has become a line between "right" and "space", the line opens (words part) */
  /* stage 810svh (was 730): the same scroll px for every scene before Location (all ×730/810),
     the extra 80svh is Location's own: c0 → c1 the four 'find us' cards stack one over another */
  const SEG = Object.fromEntries(Object.entries({ s0: 0.057, s1: 0.514, a0: 0.543, a1: 0.671, op: 0.07, b0: 0.786, b1: 0.9, o0: 0.94, o1: 0.99 })
    .map(([k, v]) => [k, v * 730 / 810]));
  SEG.c0 = SEG.b1 + 0.02; SEG.c1 = 0.975;
  /* v198: the pricing hold gets 180svh more (stage 730 → 910svh), in which the four office cards slide one per
     step. Everything before keeps its scroll px; everything after moves down by the inserted length. */
  /* v284: Location is the last screen of the scene — no hold after it lands (the four points no longer step), so the
     stage is 620svh (range 520) and the next scroll leaves the scene; every earlier scene keeps its scroll px */
  { const R0 = 630, R1 = 520, E = 0, H = SEG.a1 + SEG.op;   /* v246: the cards no longer slide — the extra 180svh hold is gone */
    for (const k of ['s0', 's1', 'a0', 'a1', 'b0', 'b1', 'o0', 'o1', 'c0', 'c1']) SEG[k] = (SEG[k] * R0 + (SEG[k] > H + 1e-6 ? E : 0)) / R1;
    SEG.op = SEG.op * R0 / R1; SEG.p0 = SEG.a1 + SEG.op + 0.01; SEG.p1 = SEG.p0 + Math.max(E, 1) / R1; }
  /* v698: What's included no longer holds for screens after its boxes are in — its span (s0 → s1) keeps 28% of its
     scroll, every later scene moves up by the cut, and the stage is shorter by it (CSS 620 → 433svh) */
  { const S0 = SEG.s0, S1 = SEG.s1, c = (S1 - S0) * 0.72, f = (k) => (k <= S0 ? k : k <= S1 ? S0 + (k - S0) * 0.28 : k - c) / (1 - c);
    for (const k of ['s0', 's1', 'a0', 'a1', 'b0', 'b1', 'o0', 'o1', 'c0', 'c1', 'p0', 'p1']) SEG[k] = f(SEG[k]);
    SEG.op = SEG.op / (1 - c); }
  /* v712: with offices + Location moved out, the stage holds What's included only (433 → 260svh): the same scroll px */
  if (wi && !wi.querySelector('.po2')) { const f = (433 - 100) / (260 - 100); for (const k of Object.keys(SEG)) SEG[k] *= f; }
  window.resvesSEG = SEG;   /* v262: the travelling circle reads the scene's scroll map */
  const steps = (t, n) => {                                             /* rests on each step */
    const x = clamp(t) * n, i = Math.min(Math.floor(x), n - 1);
    return Math.min(n, i + smooth(clamp((x - i - 0.15) / 0.7)));
  };
  const placeAnchor = () => {
    if (!wi) return;
    const pinned = wi.classList.contains('is-pinned'), range = wi.offsetHeight - innerHeight;
    if (anchors.offices) anchors.offices.style.top = pinned ? `${(SEG.a1 + SEG.op + 0.01) * range}px` : `${po.offsetTop}px`;
    if (anchors.location) anchors.location.style.top = pinned ? `${(SEG.b1 + 0.01) * range}px` : `${og.offsetTop}px`;
  };
  /* ---------- Location stair: prev (above-left) · frame (centre) · next (below-right) ----------
     Each photo k sits at r = k − step: r 0 = the frame, r 1 = next thumb,
     r −1 = previous thumb, beyond that it slides out and fades. A step is a
     1.1 s tween, so the photos move one stair at a time (ref: stillform). */
  const ogPics = og ? [...og.querySelectorAll('[data-og-pic]')] : [];
  const ogMap = og && og.querySelector('[data-og-map]');
  const ogCards = og ? [...og.querySelectorAll('[data-og-card]')] : [];
  let ogIO = null;   /* v281: stacked layout (phones): draw the Location icons when the list is on screen */
  /* v287: the Location text column enters in order — label, title, lead, label, text, small text, then the list (its
     icons draw one by one). One switch (.og-go on the panel) drives it, from the scene (desktop) or on sight (phones);
     the line-rise titles/texts take their turn through --lr-d (v261 follows .og-go for them). */
  const ogOne = og && og.querySelector('.og__one');
  const ogKids = ogOne ? [...ogOne.querySelectorAll('.og__side > *')] : [];
  ogKids.forEach((el, i) => { el.style.setProperty('--og-i', i); if (el.hasAttribute('data-lr') || el.matches('h2, p')) el.style.setProperty('--lr-d', `${i * 110}ms`); });
  let ogGo = null, ogT = 0;
  const ogSet = (go) => {
    if (!ogOne || go === ogGo) return; ogGo = go;
    ogOne.classList.toggle('og-go', go);
    const list = ogCards.length ? ogCards[0].parentElement : null; clearTimeout(ogT);
    if (list) { if (go) ogT = setTimeout(() => list.classList.add('is-drawn'), Math.min(220, Math.max(0, ogKids.indexOf(list)) * 50));   /* v667: the list no longer waits for the whole column */ else list.classList.remove('is-drawn'); }
  };
  const ogWhere = og && og.querySelector('[data-og-where]');
  let ogMapRect = null;
  let stairT = 0, stairFrom = 0, stairTo = 0, stairStart = 0, stairM = 0, stairRaf = 0;
  const inOut = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);   /* = --m-ease-io family */
  /* Location (one screen, after section 02): a tall arched frame on the centre line,
     a small photo bottom-left under the title column; the third photo stays out. */
  const ogTitle = document.querySelector('#location-title');
  let ogFitW = 0;
  const stairRects = () => {
    const W = wiStage.clientWidth, H = wiStage.clientHeight, head = header.offsetHeight;
    const inner = header.querySelector('.container') || header;
    const gut = Math.max(16, inner.getBoundingClientRect().left + (parseFloat(getComputedStyle(inner).paddingLeft) || 0));
    const top = head + 24, bottom = 48;
    /* three equal columns on the page column (on request): copy · map · arched photo, one gap between them */
    const gap = Math.max(24, W * 0.022), colH = H - top - bottom;
    const colW = (W - gut * 2 - gap * 2) / 3;
    const col = (k) => gut + k * (colW + gap);
    const frame = { x: col(2), y: top, w: colW, h: colH, r: colW / 2, o: 1 };
    /* the map (a 2:3 drawing, markers in % of it) fills the middle column as far as the height allows */
    const whereH = ogWhere ? ogWhere.offsetHeight : 0;
    /* v240: a little larger (it may use most of the two gaps; its soft edges sit under nothing) and exactly centred
       on the page and in the room under the header; its faded foot may pass behind the 'find us' cards */
    const mw = Math.max(160, Math.min(colW + gap * 1.6, colH * 2 / 3)), mh = mw * 1.5;
    ogMapRect = { x: (W - mw) / 2, y: top + Math.max(0, (colH - mh) / 2), w: mw, h: mh };
    wiStage.style.setProperty('--og-list-max', `${Math.round(colW)}px`);
    if (ogWhere) Object.assign(ogWhere.style, { left: `${col(1)}px`, width: `${colW}px`, top: `${H - bottom - whereH}px` });
    wiStage.style.setProperty('--og-tr', `${Math.round(col(0) + colW)}px`);   /* the copy column ends where the first third ends */
    if (ogTitle && Math.round(colW) !== ogFitW) {                       /* the heading fits its third (any language) */
      ogFitW = Math.round(colW); ogTitle.style.fontSize = '';
      const fs = parseFloat(getComputedStyle(ogTitle).fontSize);
      const wide = Math.max(...[...ogTitle.querySelectorAll('span, em, small')].map((e) => e.getBoundingClientRect().width));
      if (wide > colW) ogTitle.style.fontSize = `${(fs * colW / wide * 0.98).toFixed(1)}px`;
    }
    const tw = Math.min(W * 0.15, 260), thh = tw * 0.66;
    const next = { x: gut, y: H - bottom - thh, w: tw, h: thh, r: 14, o: 0 };   /* the small photo is not shown */
    const prev = { ...next, o: 0 };
    return {
      frame, next, prev,
      far: { ...next, y: next.y + 40, o: 0 },
      gone: { ...prev, o: 0 },
    };
  };
  const mix = (A, B, t) => ({ x: lerp(A.x, B.x, t), y: lerp(A.y, B.y, t), w: lerp(A.w, B.w, t), h: lerp(A.h, B.h, t), r: lerp(A.r, B.r, t), o: lerp(A.o, B.o, t) });
  let ogEnterOn = false, ogEnterFrom = 0, ogEnterT0 = 0, ogEnterRaf = 0;
  const ogEnterTick = (now) => { const k = clamp((now - ogEnterT0) / 1400); stairM = lerp(ogEnterFrom, 1, 1 - Math.pow(1 - k, 3)); renderStair(); ogEnterRaf = k < 1 ? requestAnimationFrame(ogEnterTick) : 0; };
  const renderStair = () => {
    if (!og || !wi.classList.contains('is-pinned')) return;
    const R = stairRects();
    ogPics.forEach((el, k) => {
      const r = k - stairT;
      let q;
      if (r >= 1) q = mix(R.next, R.far, clamp(r - 1));
      else if (r >= 0) q = mix(R.frame, R.next, r);
      else if (r >= -1) q = mix(R.frame, R.prev, -r);
      else q = mix(R.prev, R.gone, clamp(-r - 1));
      Object.assign(el.style, { left: `${q.x}px`, top: `${q.y}px`, width: `${q.w}px`, height: `${q.h}px` });
      el.style.setProperty('--pr', `${q.r}px`);
      el.style.setProperty('--ps', (1 + Math.min(1, Math.abs(r)) * 0.08).toFixed(3));
      el.style.setProperty('--po', (q.o * clamp((stairM - 0.3) / 0.5)).toFixed(3));   /* v703 */
    });
    if (ogMap && ogMapRect) {                                           /* the map rises in just after the copy starts */
      const q = ogMapRect, v = smooth(clamp((stairM - 0.55) / 0.45));
      Object.assign(ogMap.style, { left: `${q.x}px`, top: `${q.y}px`, width: `${q.w}px`, height: `${q.h}px` });
      ogMap.style.setProperty('--mp', v.toFixed(3));
      if (ogWhere) ogWhere.style.setProperty('--mp', v.toFixed(3));
    }
    ogPanels.forEach((el, k) => {
      const b = k === 0 ? Math.min(clamp((stairM - 0.45) / 0.55), clamp(1 - stairT * 1.6)) : clamp(1 - Math.abs(stairT - k) * 1.6);
      el.style.setProperty('--b', b.toFixed(3));
      el.classList.toggle('is-current', b > 0.5);
    });
    if (ogCount) ogCount.textContent = String(Math.round(stairT) + 1).padStart(2, '0');
  };
  const stairTick = (now) => {
    const t = clamp((now - stairStart) / Math.max(1, M.image * 0.9));      /* one stair ≈ 1.2 s */
    stairT = lerp(stairFrom, stairTo, inOut(t));
    renderStair();
    stairRaf = t < 1 ? requestAnimationFrame(stairTick) : 0;
  };
  const stairGo = (target) => {
    if (target === stairTo) return;
    if (reduce) { stairT = stairTo = target; return; }
    stairFrom = stairT; stairTo = target; stairStart = performance.now();
    if (!stairRaf) stairRaf = requestAnimationFrame(stairTick);
  };

  /* Location → Community: the Location photo on screen shrinks into the small frame at the start
     of the Community title while the page leaves the stage (scroll-driven, reversible) */
  const tmSlot = document.querySelector('[data-tm-slot]');
  const tmSlotImg = tmSlot && tmSlot.querySelector('img');
  let flyer = null, flyK = -1, hiddenPic = null;
  const flyRadius = (el) => parseFloat(getComputedStyle(el).borderTopLeftRadius) || 0;
  const renderFly = () => {
    if (!tmSlot || !ogPics.length) return;
    const pinned = wi.classList.contains('is-pinned');
    const k = Math.max(0, Math.min(ogPics.length - 1, Math.round(stairT)));
    const pic = ogPics[k], img = pic.querySelector('img');
    if (k !== flyK && img && tmSlotImg) { flyK = k; tmSlotImg.srcset = img.getAttribute('srcset') || ''; tmSlotImg.src = img.getAttribute('src'); }
    const vh = innerHeight, wb = wi.getBoundingClientRect().bottom;
    /* first 65%: the photo flies and narrows into a thin line between "own" and "space";
       then the line opens while the two words part (--tg on the slot: its width, 0 → 1) */
    const st0 = tmSlot.getBoundingClientRect().top;                    /* driven by the title itself: done while it is on screen */
    const t = pinned ? clamp((vh * 1.2 - st0) / (vh * 1.0)) : 1;   /* v307: over a whole screen of scroll (was 0.42) — calm, not a jump */
    const g = pinned && !reduce ? inOut(clamp((t - 0.65) / 0.35)) : 1;
    tmSlot.style.setProperty('--tg', g.toFixed(3));
    const flying = false;   /* v703: no flight out of Location (on request) */
    tmSlot.style.setProperty('--slot-o', '1');
    if (hiddenPic && (hiddenPic !== pic || !flying)) { hiddenPic.style.visibility = ''; hiddenPic = null; }
    if (!flying) { if (flyer) flyer.style.display = 'none'; return; }
    if (!flyer) {
      flyer = document.createElement('div'); flyer.className = 'tm-flyer'; flyer.setAttribute('aria-hidden', 'true');
      flyer.append(Object.assign(document.createElement('img'), { alt: '' })); document.body.append(flyer);
    }
    const fi = flyer.firstChild;
    if (fi.getAttribute('src') !== img.getAttribute('src')) { fi.srcset = img.getAttribute('srcset') || ''; fi.src = img.getAttribute('src'); }
    const A = pic.getBoundingClientRect(), B = tmSlot.getBoundingClientRect(), e0 = clamp(t / 0.65), e = e0 * e0 * (3 - 2 * e0);   /* smoothstep: a softer middle than the cubic */
    const Ln = { left: B.left + B.width / 2 - 1.5, top: B.top, width: 3, height: B.height };
    const q = t < 0.65
      ? { left: lerp(A.left, Ln.left, e), top: lerp(A.top, Ln.top, e), width: lerp(A.width, Ln.width, e), height: lerp(A.height, Ln.height, e), r: lerp(flyRadius(pic), 2, e) }
      : { left: Math.min(B.left, Ln.left), top: B.top, width: Math.max(3, B.width), height: B.height, r: lerp(2, flyRadius(tmSlot) || 8, g) };
    Object.assign(flyer.style, {
      display: 'block', left: `${q.left}px`, top: `${q.top}px`, width: `${q.width}px`, height: `${q.height}px`, borderRadius: `${q.r}px`,
    });
    pic.style.visibility = 'hidden'; hiddenPic = pic;
  };
  const setCarrying = (v) => { if (v !== carryOn) { carryOn = v; wi.classList.toggle('is-carrying', v); } };
  const renderCarry = (pos) => {
    if (!carry || !thumbImg || !slotIn) return;
    const pinned = wi.classList.contains('is-pinned');
    const H = innerHeight, wt = wi.getBoundingClientRect().top;
    /* a: the flight, while the section rises (its top 90% → 0 of the screen); the lines part from a quarter in and are open before it lands */
    const a = pinned ? clamp((H * 0.9 - wt) / (H * 0.9)) : 0;
    const k = pinned ? ease(clamp(pos / 0.8)) : 0;                     /* b: same path and pace as the title into the box */
    /* first 60%: it travels and flattens into a thin strip on the line between the two title lines;
       last 40%: it grows back to full height while the lines part around it */
    const gw = inOut(clamp((a - 0.6) / 0.4));
    wi.style.setProperty('--wg', pinned ? gw.toFixed(3) : '');
    const flying = a > 0 && a < 1;
    thumb.classList.toggle('is-carried', a > 0);
    if (!flying && wiFlyer) wiFlyer.style.display = 'none';
    if (flying) {
      if (!wiFlyer) {
        wiFlyer = document.createElement('div'); wiFlyer.className = 'wi-flyer'; wiFlyer.setAttribute('aria-hidden', 'true');
        const fi = document.createElement('img'); fi.alt = ''; fi.srcset = thumbImg.getAttribute('srcset') || ''; fi.sizes = '20vw'; fi.src = thumbImg.getAttribute('src');
        wiFlyer.append(fi); wi.before(wiFlyer);   /* painted after the hero, under the section's title: it slips in behind the words */
      }
      const A = thumb.getBoundingClientRect(), B = slotIn.getBoundingClientRect(), e = inOut(clamp(a / 0.6));
      const cy = B.top + B.height / 2, line = 3;
      const h = a < 0.6 ? lerp(A.height, line, e) : Math.max(line, B.height * gw);
      const y = a < 0.6 ? lerp(A.top, cy - line / 2, e) : cy - h / 2;
      Object.assign(wiFlyer.style, { display: 'block', left: `${lerp(A.left, B.left, e)}px`, top: `${y}px`, width: `${lerp(A.width, B.width, e)}px`, height: `${h}px`, borderRadius: `${Math.min(14, h / 2)}px` });
    }
    const resting = pinned && a >= 1 && k < 1;
    carry.classList.toggle('is-on', resting);
    setCarrying(resting);
    if (!resting) return;
    if (!carryR) { moveD = null; measureMove(); }
    const S = carryR.slot, B = carryR.box;
    Object.assign(carry.style, { left: `${lerp(S.x, B.x, k)}px`, top: `${lerp(S.y, B.y, k)}px`, width: `${lerp(S.w, B.w, k)}px`, height: `${lerp(S.h, B.h, k)}px` });
    carry.style.setProperty('--cr', `${lerp(S.r, B.r, k).toFixed(1)}px`);
    carry.style.setProperty('--cf', smooth(clamp((k - 0.1) / 0.45)).toFixed(3));   /* the photo gives way to the box's ground before its copy arrives */
  };
  const renderWi = () => {
    if (!wi) return;
    /* leaving: the light stage dissolves while the page turns blue (same window as the tone blend) */
    const exitT = smooth(clamp((innerHeight * 1.05 - wi.getBoundingClientRect().bottom) / (innerHeight * 0.5)));
    /* v67: no exit fade — the next section is light now, fading the stage only left a ghost of Location */
    wiStage.style.setProperty('--wi-exit', exitT.toFixed(3));        /* v94: the scene's floating copy (Location cards) leaves with it */
    renderFly();
    if (!wi.classList.contains('is-pinned')) { renderCarry(0); return; }
    const p = clamp(-wi.getBoundingClientRect().top / (wi.offsetHeight - wiStage.offsetHeight));
    const st = wiStage.style;
    const n = wiSlides.length - 1;                                      /* 4 */
    const pos = steps((p - SEG.s0) / (SEG.s1 - SEG.s0), n);
    st.setProperty('--pos', pos.toFixed(4));
    st.setProperty('--ia', (1 - clamp(pos * 2.4)).toFixed(3));
    wi.classList.toggle('is-intro-gone', pos * 2.4 >= 1);
    /* --a: the group's text (in the right box); --w: its photo wiping up over the previous one */
    /* v193: the statement stays put in its own box, so group 01 is on from the start; the scroll walks 01 → 03 */
    const gp = 1 + steps((p - SEG.s0) / (SEG.s1 - SEG.s0), n - 1);
    if (window.resvesOx) window.resvesOx(gp);                          /* the photos follow the groups (v193: 01 from the start) */
    wiSlides.forEach((el, k) => {
      if (!k) return;
      el.style.setProperty('--a', clamp(1 - Math.abs(gp - k)).toFixed(3));
      el.style.setProperty('--w', clamp(gp - (k - 1)).toFixed(3));
      el.style.setProperty('--o', clamp(gp - k).toFixed(3));                 /* --o: how far the next photo has come in over this one */
      el.classList.toggle('is-current', Math.round(gp) === k);
    });
    st.setProperty('--bx', ease(clamp((pos - 0.35) / 0.55)).toFixed(3));        /* the two boxes arrive with group 1 */
    renderCarry(pos);
    if (wiMove.length) {
      if (!moveD) measureMove();
      /* both copies travel the same path (statement → box); they cross-fade on the way, so the text
         re-sets itself from centred to the box's left column while it moves */
      const k = ease(clamp(pos / 0.8)), sw = smooth(clamp((k - 0.42) / 0.16));   /* a short hand-over: the two copies never read on top of each other */
      wiMove.forEach(([el, box], i) => {
        el.style.translate = `${(moveD[i].x * k).toFixed(1)}px ${(moveD[i].y * k).toFixed(1)}px`;
        el.style.setProperty('--mo', (1 - sw).toFixed(3));
        box.style.translate = `${(-moveD[i].x * (1 - k)).toFixed(1)}px ${(-moveD[i].y * (1 - k)).toFixed(1)}px`;
      });
      st.setProperty('--lbc', sw.toFixed(3));
      if (wiText) { wiText.style.translate = `${(moveD[0].x * k * 0.6).toFixed(1)}px 0px`; wiText.style.setProperty('--mo', (1 - clamp(k / 0.35)).toFixed(3)); }
    }
    const on = Math.round(pos) - 1;
    wiDots.forEach((d, k) => d.classList.toggle('is-on', k === on));
    renderStair();                                                     /* places the frame the last photo flies to */
    /* last photo → pricing title frame (A) → Location centre frame (B) */
    const mA = ease(clamp((p - SEG.a0) / (SEG.a1 - SEG.a0)));
    const mB = ease(clamp((p - SEG.b0) / (SEG.b1 - SEG.b0)));
    const mO = inOut(clamp((p - SEG.a1) / SEG.op));                    /* the line opens, "right" and "space" part */
    st.setProperty('--pg', mO.toFixed(3));
    const m = mB;                                                      /* Location's own entrance */
    st.setProperty('--dots-o', pos > 0.4 && mA === 0 ? '1' : '0');
    const travOn = document.documentElement.classList.contains('trav-ready');   /* v270: no photo flight into the pricing title — its slot opens by itself */
    if (false) {   /* v703: no photo flight into the Location frame (on request) — Location plays its own entrance */
      const s = wiStage.getBoundingClientRect();
      const box = (el) => { const r = el.getBoundingClientRect(); return { x: r.left - s.left, y: r.top - s.top, w: r.width, h: r.height }; };
      /* v264: with the left photo gone (travelling circle), the photo grows out of the centre where the circle closed */
      const L = document.documentElement.classList.contains('trav-ready') ? { x: s.width / 2 - 20, y: s.height / 2 - 20, w: 40, h: 40 } : box(wiLast), S = box(poSlot), F = box(ogFirst);
      const Ln = { x: S.x + S.w / 2 - 1.5, y: S.y, w: 3, h: S.h };   /* a thin upright line where the photo will open */
      const q = mB > 0
        ? { x: lerp(S.x, F.x, mB), y: lerp(S.y, F.y, mB), w: lerp(S.w, F.w, mB), h: lerp(S.h, F.h, mB), r: lerp(10, 22, mB) }
        : mO > 0
          ? { x: Math.min(S.x, Ln.x), y: S.y, w: Math.max(3, S.w), h: S.h, r: lerp(2, 10, mO) }   /* the slot widens with the gap: the photo opens in it */
          : { x: lerp(L.x, Ln.x, mA), y: lerp(L.y, Ln.y, mA), w: lerp(L.w, Ln.w, mA), h: lerp(L.h, Ln.h, mA), r: lerp(22, 2, mA) };
      Object.assign(wiZoom.style, { left: `${q.x}px`, top: `${q.y}px`, width: `${q.w}px`, height: `${q.h}px` });
      st.setProperty('--zr', `${q.r}px`);
      st.setProperty('--zrt', `${mB > 0 ? lerp(10, F.w / 2, mB) : q.r}px`);   /* the top rounds into the Location arch */
      wiZoom.classList.add('is-on');
    } else wiZoom.classList.remove('is-on');
    wi.classList.toggle('is-zooming', mA > 0);
    st.setProperty('--last-o', (1 - clamp(mA * 2.5)).toFixed(3));
    st.setProperty('--track-o', (1 - clamp(mA * 1.5)).toFixed(3));
    /* pricing fades in around the frame, then gives way to Location */
    const poO = (travOn ? clamp(mA / 0.45) : clamp((mA - 0.35) / 0.65)) * (1 - clamp(mB * 2.2));   /* v270: with no photo flight the pricing rises at once */
    st.setProperty('--po-o', poO.toFixed(3));
    wi.classList.toggle('is-po', poO > 0);
    /* v198 the office cards: one card per scroll step, the current one in front (like the reviews) */
    if (poCards.length && poGrid) {
      const n = poCards.length, pc = steps((p - SEG.p0) / (SEG.p1 - SEG.p0), n - 1);
      const gap = parseFloat(getComputedStyle(poGrid).columnGap) || 0, gw = poGrid.clientWidth;
      const base = gw * 0.39, cw = base + gap;                           /* a resting card (flex-basis 39%) */
      if (poGrid.dataset.w !== String(gw)) {                             /* v207 the current card widens so its description is one line */
        poGrid.dataset.w = String(gw);
        const c0 = poCards[0], cs = getComputedStyle(c0), pad = parseFloat(cs.paddingLeft) + parseFloat(cs.paddingRight), cg = parseFloat(cs.columnGap) || 0;
        const ph = (base - pad - cg) * 0.85 / 1.85;
        poGrid.style.setProperty('--po-ph', `${ph.toFixed(1)}px`);
        poCards.forEach((el) => {
          const d = el.querySelector('.po2__desc'); if (!d) return;
          const keep = d.style.cssText; d.style.cssText = 'white-space:nowrap;width:max-content;max-width:none';
          const dw = d.getBoundingClientRect().width; d.style.cssText = keep;
          el.style.setProperty('--po-on', `${Math.max(base, Math.ceil(ph + cg + pad + dw + 4)).toFixed(0)}px`);
        });
      }
      const cur = Math.round(pc);
      const onW = base;   /* v208: the current card grows by scale, not width */
      const maxX = Math.max(0, (n - 1) * cw + onW - gw);
      poGrid.style.setProperty('--po-x', `${(-Math.min(Math.max(0, pc) * cw, maxX)).toFixed(1)}px`);
      poCards.forEach((el, k) => el.classList.toggle('is-current', k === cur));
    }
    if ((poO > 0.5) !== wi.classList.contains('is-po-on')) { wi.classList.toggle('is-po-on', poO > 0.5); dispatchEvent(new Event('ctas:update')); }
    wi.classList.toggle('is-og', mB > 0);
    wi.classList.toggle('is-landed', mB >= 1);
    /* location slides: scroll picks the step, the step itself plays as a short animation */
    const nOg = ogPanels.length - 1;
    const raw = clamp((p - SEG.o0) / (SEG.o1 - SEG.o0)) * nOg;
    stairGo(Math.min(nOg, Math.floor(raw + 0.5)));
    st.setProperty('--og-o', clamp((m - 0.4) / 0.6).toFixed(3));
    /* v703: once Location arrives, its parts play in on their own clock (photo, map, copy, points) */
    if (m > 0.3 && !ogEnterOn) { ogEnterOn = true; ogEnterFrom = stairM; ogEnterT0 = performance.now(); cancelAnimationFrame(ogEnterRaf); ogEnterRaf = requestAnimationFrame(ogEnterTick); og && og.classList.add('og-in'); }
    else if (m < 0.1 && ogEnterOn) { ogEnterOn = false; cancelAnimationFrame(ogEnterRaf); ogEnterRaf = 0; stairM = 0; og && og.classList.remove('og-in'); }
    renderStair();
    /* v281: the four Location points sit stacked (no carousel); their line icons draw one after another once the
       Location panel is on screen, and rewind when it leaves */
    if (wi.classList.contains("is-pinned")) ogSet(mB > 0.3);   /* v703: with Location's own entrance */   /* v667: the copy and the four points start while Location settles (was > 0.96) */   /* v287: once Location has landed (phones: the observer) */
    /* header link: the offices part of the stage belongs to "Private offices" */
    { /* header link: which part of the stage is on screen, nothing once it has gone */
      const r = wi.getBoundingClientRect();
      const inView = r.top < innerHeight * 0.6 && r.bottom > innerHeight * 0.5;
      const want = !inView ? '' : p >= SEG.b0 ? '#location' : p >= SEG.a0 ? '#offices' : '#included';
      links.forEach((l) => (l.getAttribute('href') === want ? l.setAttribute('aria-current', 'true') : l.removeAttribute('aria-current')));
    }
  };

  let ticking = false;
  const render = () => { ticking = false; renderHero(); renderWi(); renderTone(); };   /* v107: the tone reads the stage's classes of this frame */
  const onScrollAll = () => { if (!ticking) { ticking = true; requestAnimationFrame(render); } };
  const setModes = () => {
    const pin = !reduce && tall.matches && !hero.hasAttribute('data-hero-static');   /* v116: the homepage's film stays put under the dome */
    /* v164: on phones / tablets the hero pins too, so its film still folds into the intro's arch; the later scenes stay stacked */
    const pinHero = !reduce && !hero.hasAttribute('data-hero-static') && (tall.matches || narrow.matches);
    hero.classList.toggle('is-pinned', pinHero);
    hero.classList.add('is-set');   /* 2026-12-20: the layout is decided — the intro may show (it hid until now, see landing.css) */
    if (!pinHero) { clearMedia(); hStage.removeAttribute('style'); next.classList.add('is-on'); }
    const pinWi = pin;     /* v712: What's included pins again; offices + Location sit after it as plain sections (tools/po_flow.py) */
    if (!pinWi) {
      /* the pinned scenes write inline geometry; the stacked layout must not inherit any of it */
      [ogMap, ogWhere, wiZoom, carry].forEach((el) => el && el.removeAttribute('style'));
      ogCards.forEach((el) => { el.style.transform = el.style.opacity = ''; });
      if (ogKids.length && !ogIO) {   /* phones: the panel and its sides are display: contents — watch the parts themselves */
        const seen = new Set();
        ogIO = new IntersectionObserver((es) => { es.forEach((e) => (e.isIntersecting ? seen.add(e.target) : seen.delete(e.target))); if (!wi.classList.contains('is-pinned')) ogSet(seen.size > 0); }, { threshold: 0 });
        ogKids.forEach((k) => ogIO.observe(k));
      }
      ogPics.forEach((el) => el.removeAttribute('style'));
      wiMove.forEach(([a, b]) => { a.style.translate = b.style.translate = ''; a.style.removeProperty('--mo'); });
      if (wiText) { wiText.style.translate = ''; wiText.style.removeProperty('--mo'); }
      wiSlides.forEach((el) => { ['--a', '--w', '--o'].forEach((v) => el.style.removeProperty(v)); el.classList.remove('is-current'); });
      if (poGrid) { poGrid.style.removeProperty('--po-x'); delete poGrid.dataset.w; } poCards.forEach((el) => el.classList.remove('is-current'));
      if (wiStage) wiStage.removeAttribute('style');
      if (wi) { wi.style.removeProperty('--wg'); wi.classList.remove('is-carrying', 'is-po', 'is-po-on', 'is-og', 'is-landed', 'is-zooming', 'is-intro-gone'); }
      [wiFlyer, flyer].forEach((el) => el && (el.style.display = 'none'));
      if (thumb) thumb.classList.remove('is-carried');
      if (hiddenPic) { hiddenPic.style.visibility = ''; hiddenPic = null; }
      if (tmSlot) { tmSlot.style.removeProperty('--slot-o'); tmSlot.style.removeProperty('--tg'); }
    }
    moveD = null; carryR = null; ogMapRect = null;
    if (wi) wi.classList.toggle('is-pinned', pinWi);
    placeAnchor(); placeHeroAnchor();
    hTarget = null; render();
  };
  setModes();
  tall.addEventListener('change', setModes); narrow.addEventListener('change', setModes);
  addEventListener('scroll', onScrollAll, { passive: true });
  let resizeRaf = 0;
  addEventListener('resize', () => { if (resizeRaf) return; resizeRaf = requestAnimationFrame(() => { resizeRaf = 0; hTarget = null; moveD = null; carryR = null; placeAnchor(); placeHeroAnchor(); render(); }); });
  addEventListener('load', () => { hTarget = null; placeAnchor(); placeHeroAnchor(); onScrollAll(); });

  /* ---------- 05 · Reviews carousel: current card in front, the others at the sides.
     Advances every 7 s (the line under the card fills); pauses on hover / focus;
     no autoplay with reduced motion. ---------- */
  const tm = document.querySelector('[data-tm]');
  if (tm) {
    const cards = [...tm.querySelectorAll('[data-tc]')];
    const count = tm.querySelector('[data-tm-count]');
    const n = cards.length;
    let cur = 0, t0 = performance.now(), held = 0, hold = false, seen = false;
    /* v247: from 900px all three reviews sit side by side — no slide, no auto-advance, none hidden */
    const allOn = () => matchMedia('(min-width: 900px)').matches && !!tm.closest('.tm--light');
    const place = () => cards.forEach((c, k) => {
      let d = ((k - cur) % n + n) % n; if (d > n / 2) d -= n;
      c.dataset.pos = String(d);
      c.setAttribute('aria-hidden', String(d !== 0 && !allOn()));
      c.style.setProperty('--tp', '0');
    }) || shift();
    /* v99 floating carousel (offices): the track slides so the current card leads, without running past the last one */
    const track = tm.querySelector('.tm__track');
    const floating = !!tm.closest('.tm--dark');
    const shift = () => {
      if (!floating) return;
      const per = allOn() ? n : matchMedia('(min-width: 900px)').matches ? 2.35 : 1;
      track.style.setProperty('--tm-shift', String(Math.max(0, Math.min(cur, n - per))));
    };
    const go = (k) => { cur = (k + n) % n; place(); count.textContent = String(cur + 1).padStart(2, '0'); t0 = performance.now(); held = 0; };
    place();
    tm.querySelector('[data-tm-prev]').addEventListener('click', () => go(cur - 1));
    tm.querySelector('[data-tm-next]').addEventListener('click', () => go(cur + 1));
    tm.addEventListener('keydown', (e) => { if (e.key === 'ArrowRight') go(cur + 1); if (e.key === 'ArrowLeft') go(cur - 1); });
    const pause = (on) => { const now = performance.now(); if (on && !hold) held += now - t0; if (!on && hold) t0 = now; hold = on; };
    tm.addEventListener('pointerenter', () => pause(true)); tm.addEventListener('pointerleave', () => pause(false));
    tm.addEventListener('focusin', () => pause(true)); tm.addEventListener('focusout', () => pause(false));
    /* the progress loop runs only while the carousel is on screen (it ran every frame for the whole visit) */
    let raf = 0;
    const loop = (now) => {
      raf = 0;
      if (!seen || document.hidden) return;
      if (!hold && !allOn()) {
        const prog = Math.min(1, (held + now - t0) / 7000);
        cards[cur].style.setProperty('--tp', prog.toFixed(4));
        if (prog >= 1) go(cur + 1);
      }
      raf = requestAnimationFrame(loop);
    };
    const run = () => { if (!reduce && !raf && seen && !document.hidden) raf = requestAnimationFrame(loop); };
    new IntersectionObserver(([e]) => { seen = e.isIntersecting; if (seen) { t0 = performance.now() - held; run(); } }, { threshold: 0.3 }).observe(floating ? track : tm);
    if (floating) {
      cards.forEach((c, k) => c.addEventListener('click', () => { if (k !== cur) go(k); }));      /* a peeking card comes forward */
      let x0 = null;                                                                               /* swipe */
      track.addEventListener('pointerdown', (e) => { x0 = e.clientX; });
      track.addEventListener('pointerup', (e) => { if (x0 === null) return; const dx = e.clientX - x0; x0 = null; if (Math.abs(dx) > 40) go(cur + (dx < 0 ? 1 : -1)); });
      track.addEventListener('pointercancel', () => { x0 = null; });
      addEventListener('resize', shift);
    }
    document.addEventListener('visibilitychange', () => { if (!document.hidden) { t0 = performance.now() - held; run(); } });
  }
  /* Back to top */
  /* (v618: handled once, site-wide, at the end of this file) */

  /* ---------- Hero slideshow: photo · clip · photo · clip ----------
     Crossfade with a slow settle (CSS). The next clip is seeked to its
     first frame one slide ahead, so it never flashes black or a stray
     frame; if it is still not ready when its turn comes, the current
     slide simply holds a little longer. Pause stops timer and clip
     (WCAG 2.2.2). Clips load after the page; skipped on Save-Data / 2G. */
  const conn = navigator.connection || {};
  const lowData = conn.saveData || /(^|-)2g$/.test(conn.effectiveType || '');
  let slides = [...hero.querySelectorAll('[data-hs]')];
  const bars = [...hero.querySelectorAll('[data-hs-bar]')];
  if (lowData) {
    slides.forEach((s, k) => { if (s.querySelector('video')) { s.remove(); bars[k] && bars[k].remove(); } });
    slides = slides.filter((s) => s.isConnected);
  }
  const barsLive = bars.filter((b) => b.isConnected);
  const toggle = hero.querySelector('[data-hs-toggle]');
  const label = toggle.querySelector('.visually-hidden');
  const vidOf = (s) => s.querySelector('video');
  const srcOf = (v) => v.getAttribute('src') || v.currentSrc || '';   /* v831: the opening clip may carry <source>s (its src attribute stays empty) */
  const hasSrc = (v) => !!(v.getAttribute('src') || v.currentSrc || v.querySelector('source'));
  const startOf = (v) => parseFloat(v.dataset.start || '0');
  const ready = (v) => !v || (hasSrc(v) && v.readyState >= 3 && Math.abs(v.currentTime - startOf(v)) < 0.35);
  const cue = (s) => {                                       /* first frame on screen, paused */
    const v = vidOf(s); if (!v || !hasSrc(v)) return;
    v.pause();
    if (Math.abs(v.currentTime - startOf(v)) > 0.05) v.currentTime = startOf(v);
  };
  /* a clip never runs past its own cut (data-len, source seconds): it loops back to its start */
  const keepInCut = (v) => v.addEventListener('timeupdate', () => {
    const len = parseFloat(v.dataset.len || '0');
    if (len && v.currentTime > startOf(v) + len) v.currentTime = startOf(v);
  }) || v.addEventListener('ended', () => {                /* v112: a file that ends before its cut loops too, so the clip that */
    v.currentTime = startOf(v); v.play().catch(() => {});   /* travelled into the intro arch keeps playing (it never froze) */
  });
  const loadOne = (s) => {
    const v = vidOf(s); if (!v || v.dataset.ld) return;
    v.dataset.ld = '1';
    /* phones get the 640-wide cut (≈ a third of the bytes); larger screens the 1280 one. v831: the opening clip may
       already be loading — stage.py gives it <source>s, so the browser picks and fetches its cut while reading the page */
    if (!v.getAttribute('src') && !v.querySelector('source')) v.src = (innerWidth < 760 && v.dataset.srcSm) || v.dataset.srcMp4 || v.dataset.tempSrc;
    v.preload = 'auto';
    const rate = parseFloat(v.dataset.rate || '1');
    v.defaultPlaybackRate = rate; v.playbackRate = rate;
    if (v.readyState >= 1) v.currentTime = startOf(v);
    else v.addEventListener('loadedmetadata', () => { v.currentTime = startOf(v); }, { once: true });
    v.addEventListener('error', () => { s.dataset.broken = '1'; }, { once: true });
    keepInCut(v);
  };
  /* clips load one ahead of the one playing (all four at once cost ~4 MB before anyone scrolled) */
  const loadClips = () => { const n = slides[1]; if (n) loadOne(n); };
  /* the opening slide is a clip: it loads first, straight away (the preloader waits for it) */
  const first = slides[0], fv = vidOf(first);
  if (fv) loadOne(first);
  /* v831 phones: the next clip waits until the opening one is playing (they shared a slow connection) */
  if (innerWidth < 760 && fv) { const nx = () => setTimeout(loadClips, 300); if (!fv.paused && fv.currentTime > 0) nx(); else { fv.addEventListener('playing', nx, { once: true }); setTimeout(loadClips, 9000); } }
  else if (document.readyState === 'complete') setTimeout(loadClips, 300); else addEventListener('load', () => setTimeout(loadClips, 300), { once: true });
  let idx = 0, t0 = performance.now(), done = 0, paused = false, visible = true, frozen = false, started = !fv, wasRun = false;
  /* the slideshow starts with the opening clip: when the preloader sets it playing, or once it can play */
  const begin = () => {
    if (started) return;
    started = true;
    const v = vidOf(first) || fv;
    if (v && hasSrc(v) && !paused) { v.playbackRate = parseFloat(v.dataset.rate || '1'); v.play().catch(() => {}); }
  };
  if (fv) {
    if (root.classList.contains('is-preloading')) addEventListener('preloader:play', begin, { once: true });
    else {
      const poll = () => { if (started) return; if (ready(fv) || first.dataset.broken) begin(); else requestAnimationFrame(poll); };
      requestAnimationFrame(poll);
      setTimeout(begin, 6000);
    }
  }
  const dur = () => parseFloat(slides[idx].dataset.duration || '4') * 1000;
  const nextIndex = (k) => {
    let n = k % slides.length, guard = 0;
    while (slides[n].dataset.broken && guard++ < slides.length) n = (n + 1) % slides.length;
    return n;
  };
  const go = (next) => {
    const prev = slides[idx];
    slides.forEach((s) => s.classList.remove('is-prev'));
    prev.classList.remove('is-on'); prev.classList.add('is-prev');
    const pv = vidOf(prev);
    if (pv) setTimeout(() => { if (!prev.classList.contains('is-on')) cue(prev); }, M.image + 200);   /* rewind once hidden */
    idx = next;
    const cur = slides[idx], v = vidOf(cur);
    if (v) v.style.animation = v.style.transform = '';
    if (v && hasSrc(v)) { v.playbackRate = parseFloat(v.dataset.rate || '1'); v.play().catch(() => {}); }
    cur.classList.add('is-on');
    loadOne(slides[nextIndex(idx + 1)]);                     /* fetch the next clip now… */
    cue(slides[nextIndex(idx + 1)]);                         /* get the one after ready now */
    t0 = performance.now(); done = 0;
  };
  const paint = (prog) => barsLive.forEach((b, k) => b.style.setProperty('--p', k < idx ? '1' : k === idx ? prog.toFixed(4) : '0'));
  const tick = (now) => {
    const run = started && !paused && visible && !frozen && !root.classList.contains('is-preloading');
    if (run !== wasRun) { if (run) t0 = now; else done += now - t0; wasRun = run; }
    if (run) {
      const prog = Math.min(1, (done + now - t0) / dur());
      paint(prog);
      if (prog >= 1) {
        const n = nextIndex(idx + 1);
        if (ready(vidOf(slides[n])) || now - t0 > dur() + 2500) go(n);       /* hold up to 2.5 s for a slow clip */
        else cue(slides[n]);
      }
    }
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
  const hold = (on) => {                                                   /* pause / resume the clip (the timer follows tick) */
    const v = vidOf(slides[idx]);
    if (v && hasSrc(v)) { if (on) v.pause(); else v.play().catch(() => {}); }
  };
  /* Scrolling away from the top keeps the slide that is on screen: that picture or clip
     is the one that travels into the frame beside the intro title (a clip keeps playing).
     Pinned layout: the hero media itself shrinks into the frame. Static layout: the
     frame takes a copy of the current slide. */
  const slot = hero.querySelector('[data-oc-slot]');
  const syncSlot = () => {
    if (!slot || hero.classList.contains('is-pinned')) return;
    const cur = slides[idx], v = vidOf(cur), im = cur.querySelector('img');
    const sImg = slot.querySelector('img');
    let sVid = slot.querySelector('video');
    if (v && hasSrc(v) && !cur.dataset.broken) {
      if (!sVid) {
        sVid = document.createElement('video');
        sVid.muted = true; sVid.playsInline = true; sVid.loop = false; sVid.preload = 'auto';
        sVid.setAttribute('muted', ''); sVid.setAttribute('playsinline', ''); sVid.setAttribute('aria-hidden', 'true'); sVid.tabIndex = -1;
        keepInCut(sVid); slot.append(sVid);
      }
      sVid.dataset.start = v.dataset.start || '0'; sVid.dataset.len = v.dataset.len || '';
      if (v.poster) sVid.poster = v.poster;
      const t = v.currentTime, rate = parseFloat(v.dataset.rate || '1');
      const run = () => { sVid.currentTime = t; sVid.defaultPlaybackRate = rate; sVid.playbackRate = rate; sVid.play().catch(() => {}); };
      if (sVid.getAttribute('src') !== srcOf(v)) { sVid.src = srcOf(v); sVid.addEventListener('loadedmetadata', run, { once: true }); } else run();
      sVid.style.display = ''; if (sImg) sImg.style.display = 'none';
    } else if (im && sImg) {
      if (sVid) { sVid.pause(); sVid.style.display = 'none'; }
      sImg.style.display = '';
      if (sImg.getAttribute('src') !== im.getAttribute('src')) { sImg.srcset = im.getAttribute('srcset') || ''; sImg.src = im.getAttribute('src'); }
    }
  };
  addEventListener('scroll', () => {
    const on = scrollY > 2;
    if (on !== frozen) { frozen = on; if (on) syncSlot(); }
  }, { passive: true });

  toggle.addEventListener('click', () => {
    paused = !paused; hold(paused); hero.classList.toggle('is-paused', paused);   /* v123: the slow zoom stops with the film */
    toggle.setAttribute('aria-pressed', String(paused));
    const pt = document.documentElement.lang.startsWith('pt');
    label.textContent = paused ? (pt ? 'Retomar o vídeo' : 'Play the video') : (pt ? 'Pausar o vídeo' : 'Pause the video');
  });
  new IntersectionObserver(([e]) => {
    const was = visible; visible = e.isIntersecting;
    if (!paused && was !== visible) hold(!visible);
  }).observe(hero);
  /* v201 the film always runs while the hero is on screen: back from another tab, or a clip that stopped on its own */
  const keepOn = () => { if (!paused && visible && !document.hidden && started) { const v = vidOf(slides[idx]); if (v && hasSrc(v) && v.paused) v.play().catch(() => {}); } };
  document.addEventListener('visibilitychange', keepOn);
  setInterval(keepOn, 1500);
})();

/* ---------- Community + FAQ: play their entrance once on screen ---------- */
(() => {
  const els = document.querySelectorAll('.tm, .fq');
  if (!('IntersectionObserver' in window)) { els.forEach((el) => el.classList.add('is-in')); return; }
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } }), { threshold: 0.25 });
  els.forEach((el) => io.observe(el));
})();

/* ---------- Quote section: plays its entrance once it is on screen ---------- */
(() => {
  const qm = document.querySelector('.qm');
  if (!qm || !('IntersectionObserver' in window)) { if (qm) qm.classList.add('is-in'); return; }
  const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { qm.classList.add('is-in'); io.disconnect(); } }, { threshold: 0.3 });
  io.observe(qm);
})();
/* ---------- WhatsApp button: not over the hero; it arrives once the visitor is past the hero's first screen
   (section two on) and leaves again when they scroll back to the top ---------- */
(() => {
  const fab = document.querySelector('.fab-wa');
  if (!fab) return;
  let raf = 0;
  /* v286: it steps away once the footer's own WhatsApp link is on screen (no second WhatsApp button there) */
  const own = document.querySelector('footer .fe__wa');
  /* v320: watched by an observer — reading its position on every scroll frame forced a whole-page restyle (60–90 ms
     hitches near the end of the page) */
  let inFoot = false;
  if (own && 'IntersectionObserver' in window) new IntersectionObserver(([e]) => { inFoot = e.isIntersecting || e.boundingClientRect.top < 0; check(); }).observe(own);
  let shown = null;
  const check = () => { raf = 0; const v = scrollY > innerHeight * 0.7 && !inFoot; if (v !== shown) { shown = v; fab.classList.toggle('is-shown', v); } };   /* 2026-12-18: writes only on a change */
  addEventListener('scroll', () => { if (!raf) raf = requestAnimationFrame(check); }, { passive: true });
  addEventListener('resize', check); check();
})();

/* ---------- Footer film: loads when the footer comes near, plays only while it is on screen;
   reduced motion or Data Saver keep its first frame (the poster) ---------- */
(() => {
  const v = document.querySelector('[data-fe-video]');
  if (!v || !('IntersectionObserver' in window)) return;
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches && !/[?&]motion=1/.test(location.search);
  if (still || (navigator.connection && navigator.connection.saveData)) return;
  v.muted = true; v.defaultPlaybackRate = v.playbackRate = 0.85;
  new IntersectionObserver(([e]) => {
    if (e.isIntersecting) {
      if (!v.getAttribute('src')) { v.src = (innerWidth < 760 && v.dataset.srcSm) || v.dataset.src; v.playbackRate = 0.85; }
      v.play().catch(() => {});
    } else if (!v.paused) v.pause();
  }, { rootMargin: '200px 0px' }).observe(v.closest('.fe') || v);
})();

/* ---------- Footer: plays its entrance once it is on screen ---------- */
(() => {
  const ft = document.querySelector('.fe');
  if (!ft || !('IntersectionObserver' in window)) { if (ft) ft.classList.add('is-in'); return; }
  const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { ft.classList.add('is-in'); io.disconnect(); } }, { threshold: 0.25 });
  io.observe(ft);
})();

/* ---------- Section titles: the yellow block behind each key word wipes in when it is seen ---------- */
(() => {
  const marks = document.querySelectorAll('.tw-mark');
  if (!marks.length) return;
  if (!('IntersectionObserver' in window)) { marks.forEach((m) => m.classList.add('is-lit')); return; }
  const io = new IntersectionObserver((es) => es.forEach((e) => {
    if (!e.isIntersecting) return;
    const el = e.target, r = el.getBoundingClientRect();
    if (r.width === 0 || getComputedStyle(el.closest('[class]')).visibility === 'hidden') return;
    el.classList.add('is-lit'); io.unobserve(el);
  }), { rootMargin: '0px 0px -12% 0px' });
  marks.forEach((m) => io.observe(m));
})();

/* ---------- Preloader → hero reveal (v84) ----------
   Paper ground. A coffee cup and an office chair rise, each making one slow 3D turn,
   and morph into the two E's of the logo (RES / VÉS); R, S, V, S rise from under
   their row and the accent drops in. Under the finished mark the arch, holding the
   hero's own first frame, grows from the bottom edge; once the clip can play, the
   mark lifts away and the arch opens to the full screen: the hero itself (same
   <video>, lent for the intro: one download, no jump). GSAP + MorphSVG are loaded
   by the <head> script only when the intro plays (once per session, never with
   reduced motion); if they do not arrive in time, the logo simply shows and the
   arch opens as before. */
(() => {
  const root = document.documentElement;
  const pre = document.querySelector('.preloader');
  if (!pre || !root.classList.contains('is-preloading')) return;
  const frame = pre.querySelector('.preloader__frame');
  const ring = pre.querySelector('.preloader__ring');
  const mark = pre.querySelector('.preloader__mark');
  const slide = document.querySelector('[data-sf-hero] [data-hs].is-on');
  const v = slide && slide.querySelector('video');
  const img = slide && !v && slide.querySelector('img');
  const media = v || (img && img.cloneNode());
  const still = frame.querySelector('.preloader__still');   /* a whole office in the arch until the clip takes over */
  scrollTo(0, 0);

  /* The arch: centred, standing on the bottom edge */
  const arch = () => {
    const vw = innerWidth, vh = innerHeight;
    const w = Math.min(vw * (vw < 600 ? 0.62 : 0.3), 400);
    const h = Math.min(w * 1.25, vh * 0.52);
    const l = (vw - w) / 2;
    return { vh, l, r: vw - l - w, w, h, R: w / 2 };
  };
  const clip = (a, hh) => `inset(${(a.vh - hh).toFixed(1)}px ${a.r.toFixed(1)}px 0px ${a.l.toFixed(1)}px round ${a.R.toFixed(1)}px ${a.R.toFixed(1)}px 0px 0px)`;
  const FULL = 'inset(0px 0px 0px 0px round 0px 0px 0px 0px)';
  let a = arch(), opening = false, risen = false;
  const RING = 10;                                                    /* the frame: 10px off the arch, concentric with its round top */
  const placeRing = () => {
    Object.assign(ring.style, { left: `${a.l - RING}px`, top: `${a.vh - a.h - RING}px`, width: `${a.w + RING * 2}px`, height: `${a.h + RING}px` });
    if (mark) mark.style.setProperty('--pl-space', `${Math.round(a.vh - a.h - RING)}px`);   /* the mark centres in the room above the frame */
  };
  const archRect = () => ({ left: `${a.l}px`, top: `${a.vh - a.h}px`, width: `${a.w}px`, height: `${a.h}px` });
  const placeStill = () => {};                                        /* the still fills the screen; the arch's clip shows it (no layout animation) */
  placeRing(); placeStill();
  ring.style.transform = `translateY(${a.h + RING}px)`;                 /* starts below the edge with the arch */
  frame.style.clipPath = clip(a, 0);
  if (media) { media.classList.add('preloader__media'); frame.prepend(media); }
  addEventListener('resize', () => {
    if (opening) return;
    a = arch(); placeRing(); placeStill();
    if (risen) { frame.style.clipPath = clip(a, a.h); ring.style.transform = 'none'; }
  });

  const startOf = () => parseFloat((v && v.dataset.start) || '0');
  const ready = () => !v || (slide && slide.dataset.broken) || (v.readyState >= 3 && Math.abs(v.currentTime - startOf()) < 0.35);
  const FAST = innerWidth < 900;                                       /* v311: phones/tablets — the intro is quicker and never waits long */
  const whenReady = (fn) => {                                         /* the clip must be able to play (cap 5 s; phones 0.6 s — the poster covers) */
    const t0 = performance.now(), cap = FAST ? 300 : 600;   /* 2026-12-22: never more than 0.6 s waiting for the clip (was 1.5 s; user: go in as soon as it's loaded) */
    const wait = (now) => { if (ready() || now - t0 >= cap) fn(); else requestAnimationFrame(wait); };
    requestAnimationFrame(wait);
  };

  /* hand-over: identical end state whichever engine ran the intro */
  const finish = () => {
    if (v) {                                                          /* back to its slide in the same task: it keeps playing */
      v.classList.remove('preloader__media');
      v.style.animation = 'none'; v.style.transform = 'none';         /* no settle-zoom jump on hand-over */
      slide.prepend(v);
    }
    pre.classList.add('is-open');
    root.classList.remove('is-preloading');                           /* scroll unlocked now */
    try { localStorage.setItem('resves-intro', '1'); sessionStorage.setItem('resves-intro-s', '1'); } catch (e) {}
    if ('scrollRestoration' in history) history.scrollRestoration = 'auto';
    dispatchEvent(new Event('preloader:done'));                       /* hero copy rises */
    const shade = document.querySelector('.sf-hero__shade');
    if (shade) shade.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 900, easing: 'ease-out' });
    pre.remove();
  };
  const play = () => {
    if (v && !slide.dataset.broken) { v.playbackRate = parseFloat(v.dataset.rate || '1'); v.play().catch(() => {}); }
    dispatchEvent(new Event('preloader:play'));                       /* the slideshow's clock starts with the clip */
  };

  /* ---- GSAP: the full intro ---- */
  const runGsap = (g) => {
    g.registerPlugin(window.MorphSVGPlugin);
    const objs = [...mark.querySelectorAll('.pl-obj')];
    const shapes = objs.map((o) => o.querySelector('[data-pl-obj]'));
    const letters = [...mark.querySelectorAll('.pl-l')];
    const accent = mark.querySelector('.pl-accent');
    const tok = getComputedStyle(root);
    const ink = tok.getPropertyValue('--color-text').trim() || 'currentColor';
    const sun = tok.getPropertyValue('--color-accent').trim() || ink;
    const lift = () => innerHeight * 0.62;

    g.set(letters, { y: 190 });                                       /* below each row's line (SVG units) */
    g.set(accent, { opacity: 0, y: -16 });
    const green = tok.getPropertyValue('--color-primary').trim() || ink;
    g.set(shapes[0], { fill: sun });                                  /* the cup in the brand yellow … */
    if (shapes[1]) g.set(shapes[1], { fill: green });                 /* … the chair in deep green (sage in the dark theme) */
    const spread = () => Math.min(mark.offsetWidth * 0.62, innerWidth * 0.26);       /* side by side in flight, never on top of each other */
    objs.forEach((o, i) => g.set(o, { x: i ? spread() : -spread(), y: lift(), scale: 1.6, rotationY: i ? 320 : -320, rotationX: 28, transformPerspective: 760, transformOrigin: '50% 62%' }));
    mark.classList.add('is-set');

    const tl = g.timeline({ defaults: { ease: 'expo.out' } });
    tl.timeScale(FAST ? 2.1 : 2.0);   /* 2026-12-22: intro ~1.25 s (was ~1.85 s) */   /* 2026-12-20 (user: the intro is back on the homepage): desktop ~25% shorter too */                                        /* v311: phones: the same intro, ~30% shorter */
    /* lead: the two objects rise and turn once, the chair a beat behind the cup */
    objs.forEach((o, i) => tl.to(o, { y: 0, rotationY: 0, rotationX: 0, duration: 1.15 }, i * 0.14)
      .to(o, { x: 0, duration: 0.95, ease: 'power3.inOut' }, 0.3 + i * 0.14)          /* they meet at their letters as they land */
      .to(o, { scale: 1, duration: 0.75, ease: 'power3.inOut' }, 0.5 + i * 0.14));   /* objects arrive large and settle to letter size as they morph */
    /* … and become their letters as the turn settles (ink replaces sun on the way) */
    const realE = [...mark.querySelectorAll('.pl-e')];
    shapes.forEach((s, i) => {
      const t = 0.65 + i * 0.14;
      tl.to(s, { morphSVG: { shape: s.dataset.to, map: 'complexity' }, fill: ink, duration: 0.6, ease: 'power2.inOut' }, t)
        .to(realE[i], { opacity: 1, duration: 0.28, ease: 'power1.out' }, t + 0.3)       /* the logo's own letter resolves the morph … */
        .to(objs[i], { opacity: 0, duration: 0.22, ease: 'power1.in' }, t + 0.38);       /* … exactly where the object lands */
    });
    /* support: R, S, V, S from under their row; gaps shrink (a wave, not a metronome) */
    [1.0, 1.06, 1.14, 1.18].forEach((t, i) => tl.to(letters[i], { y: 0, duration: 0.7 }, t));
    /* decoration: the accent settles with the last letter */
    tl.to(accent, { opacity: 1, y: 0, duration: 0.4, ease: 'expo.out' }, 1.42);
    /* the arch, holding the hero's first frame, grows under the finished mark */
    /* clip-path is written by hand from a 0→1 progress (the browser shortens equal insets, which GSAP cannot tween) */
    const grow = { k: 0 };
    tl.to(grow, { k: 1, duration: 1.0, ease: 'expo.out', onUpdate: () => { frame.style.clipPath = clip(a, a.h * grow.k); } }, 1.35);
    tl.fromTo(ring, { y: a.h + RING, opacity: 0 }, { y: 0, opacity: 1, duration: 1.05, ease: 'expo.out', onComplete: () => { risen = true; } }, 1.43);   /* the frame follows the arch a beat later */

    tl.eventCallback('onComplete', () => setTimeout(() => whenReady(() => {      /* a short hold: the finished mark reads before it leaves */
      opening = true;
      a = arch();
      play();
      const opened = { k: 0 };
      const openClip = (k) => { const q = 1 - k, R = (a.R * q).toFixed(1);
        return `inset(${((a.vh - a.h) * q).toFixed(1)}px ${(a.r * q).toFixed(1)}px 0px ${(a.l * q).toFixed(1)}px round ${R}px ${R}px 0px 0px)`; };
      const out = g.timeline({ defaults: { ease: 'power4.inOut', duration: 1.0 }, onComplete: finish });
      out.timeScale(FAST ? 1.9 : 1.8);
      out.to(mark, { y: -22, opacity: 0, duration: 0.6, ease: 'power2.inOut' }, 0)      /* the mark lifts away as the arch opens: one move */
        .to(ring, { opacity: 0, duration: 0.3, ease: 'power1.out' }, 0)
        .to(opened, { k: 1, onUpdate: () => { frame.style.clipPath = openClip(opened.k); } }, 0);
      if (still) {
        if (v) out.to(still, { opacity: 0, duration: 0.6, ease: 'none' }, 0);           /* the photo hands over to the clip */
      }
    }), 0));   /* 2026-12-22: no hold once the mark is finished */
  };

  /* ---- without GSAP (blocked or slow): the logo shows whole, the arch rises and opens (CSS-free WAAPI) ---- */
  const runPlain = () => {
    mark.querySelectorAll('.pl-obj').forEach((o) => { o.style.display = 'none'; });
    mark.querySelectorAll('.pl-e').forEach((e) => { e.style.opacity = '1'; });
    mark.classList.add('is-set');
    const EASE = 'cubic-bezier(0.77, 0, 0.175, 1)', RISE = 'cubic-bezier(0.19, 1, 0.22, 1)';
    frame.animate([{ clipPath: clip(a, 0) }, { clipPath: clip(a, a.h) }], { duration: 900, easing: RISE, fill: 'forwards' });
    ring.animate([{ transform: `translateY(${a.h + RING}px)` }, { transform: 'none' }], { duration: 900, easing: RISE, fill: 'forwards' });
    setTimeout(() => whenReady(() => {
      opening = true; a = arch(); play(); risen = true;
      frame.getAnimations().forEach((x) => x.cancel());
      mark.animate([{ opacity: 1 }, { opacity: 0, transform: 'translateY(-28px)' }], { duration: 500, easing: EASE, fill: 'forwards' });
      ring.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 250, fill: 'forwards' });
      if (still && v) still.animate([{ opacity: 1 }, { opacity: 0, offset: 0.6 }, { opacity: 0 }], { duration: 1000, easing: EASE, fill: 'forwards' });
      frame.animate([{ clipPath: clip(a, a.h) }, { clipPath: FULL }], { duration: 1000, easing: EASE, fill: 'forwards' }).onfinish = finish;
    }), FAST ? 350 : 500);
  };

  /* GSAP arrives from the <head> loader; wait for it a little (cap 1.6 s), never longer */
  const t0 = performance.now();
  const start = () => {
    if (window.gsap && window.MorphSVGPlugin) runGsap(window.gsap);
    else if (performance.now() - t0 > (FAST ? 500 : 900)) runPlain();
    else setTimeout(start, 40);
  };
  requestAnimationFrame(() => requestAnimationFrame(start));
})();

/* ---------- Smooth scroll (ref: stillform.homes) ----------
   Mouse wheel and touchpad ease toward their target instead of jumping;
   the page still scrolls natively underneath (window.scrollTo), so sticky
   pins, observers and anchors keep working. Off for touch screens,
   reduced motion, zoom gestures, open dialogs, the intro, and anything
   that scrolls on its own (textareas, the nav row on phones). */
(() => {
  const root = document.documentElement;
  if (root.classList.contains('no-motion')) return;   /* client review copy: native scrolling (2026-12-16) */
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || matchMedia('(pointer: coarse)').matches) return;   /* touch screens keep native momentum */
  root.classList.add('has-smooth');
  const LERP = 0.07, WHEEL = 0.85;                          /* v635: the same glide as hunterpark's Lenis (lerp .07, wheel ×.85) */
  let target = scrollY, current = scrollY, running = false, ours = false;
  /* 2026-12-18: the page height is cached (reading scrollHeight right after scrollTo forced a layout every frame) */
  let maxY = document.documentElement.scrollHeight - innerHeight;
  const remax = () => { maxY = document.documentElement.scrollHeight - innerHeight; };
  addEventListener('load', remax); addEventListener('resize', remax);
  if ('ResizeObserver' in window) new ResizeObserver(remax).observe(document.body);
  const max = () => maxY;
  const clamp = (v) => Math.max(0, Math.min(max(), v));
  let lastT = 0;
  const step = (now) => {
    if (window.__rvGlide) { running = false; lastT = 0; target = current = scrollY; return; }   /* 2026-12-17: a step glide owns the page */
    target = clamp(target);                                                /* the page may have changed height */
    /* v115: time-based easing — the glide keeps its pace when a frame is slow (frame-based easing crawled, it felt stuck) */
    const dt = lastT ? Math.min(64, now - lastT) : 16.7; lastT = now;
    current += (target - current) * (1 - Math.exp(-60 * LERP * dt / 1000));   /* Lenis' frame-rate independent damp */
    if (Math.abs(target - current) < 0.5) current = target;
    ours = true; scrollTo(0, current);
    if (current !== target) requestAnimationFrame(step); else { running = false; lastT = 0; }
  };
  const run = () => { if (!running) { running = true; lastT = 0; requestAnimationFrame(step); } };
  window.resvesScrollTo = (y) => { if (!running) current = scrollY; target = clamp(y); run(); };
  const ownScroll = (el) => {
    for (let n = el; n && n !== document.body; n = n.parentElement) {
      /* v443: a textarea / select only keeps the wheel when it can actually scroll (an empty message box used to
         hand the wheel back to the browser mid-glide, and the two fought: the page stuck over the form) */
      if (n.matches && n.matches('iframe, dialog, [data-native-scroll]')) return true;
      if (n.matches && n.matches('textarea, select') && n.scrollHeight > n.clientHeight + 1) return true;
      const s = getComputedStyle(n);
      if (/(auto|scroll)/.test(s.overflowY) && n.scrollHeight > n.clientHeight + 1) return true;
    }
    return false;
  };
  addEventListener('wheel', (e) => {
    if (e.ctrlKey || e.defaultPrevented || root.classList.contains('is-preloading') || document.querySelector('dialog[open]')) return;
    if (ownScroll(e.target)) { if (running) { running = false; target = current = scrollY; } return; }   /* v443: hand over cleanly */
    if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;                 /* sideways gestures stay native */
    e.preventDefault();
    const unit = e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? innerHeight : 1;
    if (!running) target = current = scrollY;                              /* never resume from a stale target */
    target = clamp(target + e.deltaY * unit * WHEEL);
    /* 2026-12-17: never glide across the edge of a held scene — stop on it, the next scroll plays its first step */
    const B = window.__rvBounds && window.__rvBounds();
    if (B) for (const [f, l] of B) { if (current < f - 1 && target > f) target = f; else if (current > l + 1 && target < l) target = l; }
    run();
  }, { passive: false });
  /* keyboard, scrollbar drag, find-in-page: follow the native position */
  addEventListener('scroll', () => { if (ours) { ours = false; return; } if (!running) { target = current = scrollY; } }, { passive: true });
  addEventListener('keydown', () => { if (running) { running = false; target = current = scrollY; } });
  addEventListener('resize', () => { target = clamp(target); });
  /* in-page links glide too */
  document.addEventListener('click', (e) => {
    const a = e.target.closest('a[href^="#"]');
    if (!a || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey) return;
    const id = a.getAttribute('href').slice(1); if (!id) return;
    const el = document.getElementById(id); if (!el) return;
    e.preventDefault();
    /* the same offset the browser uses for a native jump: the page's scroll-padding + the target's scroll-margin */
    const mt = (parseFloat(getComputedStyle(el).scrollMarginTop) || 0) + (parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0);
    window.resvesScrollTo(el.getBoundingClientRect().top + scrollY - mt);
    history.pushState(null, '', '#' + id);
    setTimeout(() => el.focus && el.focus({ preventScroll: true }), 900);
  });
})();

/* ---------- Motion system (v90): one observer for every data-m entrance ----------
   Marks come from the build (tools/motion.py); start states are CSS under html.m-js (set in <head>).
   Each element is revealed once (unobserved after), so no replays on scroll back; anything already on
   screen at load — or skipped over by an anchor jump / back-forward restore — reveals as it shows.
   Stagger children get eased, capped indices (0, .8, 1.5, 2.1 … max 8 steps). Reduced motion: nothing runs. */
(() => {
  const root = document.documentElement;
  if (!root.classList.contains('m-js') || matchMedia('(prefers-reduced-motion: reduce)').matches) { root.classList.remove('m-js'); return; }
  root.classList.add('m-live');
  const els = [...document.querySelectorAll('[data-m]')];
  els.filter((el) => el.dataset.m === 'stagger').forEach((el) => {
    [...el.children].forEach((c, i) => c.style.setProperty('--m-i', Math.pow(Math.min(i, 8), 0.85).toFixed(2)));
  });
  const show = (el) => el.classList.add('m-in');
  if (!('IntersectionObserver' in window)) { els.forEach(show); return; }
  const io = new IntersectionObserver((entries) => entries.forEach((e) => {
    if (e.isIntersecting) { show(e.target); io.unobserve(e.target); }
  }), { rootMargin: '0px 0px -3% 0px', threshold: 0 });   /* starts a touch earlier (user, 2026-12-17: quicker entrances) */
  els.forEach((el) => io.observe(el));
  /* highlights (v92): a key phrase is marked a beat after its line has arrived, once */
  const marks = [...document.querySelectorAll('.mk')];
  const mio = new IntersectionObserver((entries) => entries.forEach((e) => {
    if (e.isIntersecting) { e.target.classList.add('is-lit'); mio.unobserve(e.target); }
  }), { rootMargin: '0px 0px -12% 0px', threshold: 1 });
  marks.forEach((m) => mio.observe(m));
  /* back/forward cache: the page comes back as it was left, already revealed — nothing to redo */
  addEventListener('pageshow', (e) => { if (e.persisted) { els.forEach(show); marks.forEach((m) => m.classList.add('is-lit')); } });
})();


/* ---------- What's included: floating objects (v91, ref casamomo.at) ----------
   Each object carries its place per stage (data-ox-o="k:x,y,wVW,rot,depth;…", x/y = % of the stage).
   A paused GSAP timeline holds the whole choreography over 0 → 3 (one unit per step): objects that stay
   glide to their next place, objects that leave rise and fade, new ones rise in from below with a turn.
   The pinned stage calls window.resvesOx(pos) with its eased, resting position; we set progress = pos/3,
   plus a small depth drift (CSS `translate`, separate from GSAP's transform). GSAP is fetched only when
   the section comes near; without it (or with reduced motion) each stage simply shows its own objects.
   Not pinned: each stage gets a row of its own objects (clones). */
(() => {
  const ox = document.querySelector('[data-ox]');
  if (!ox) return;
  const wi = ox.closest('[data-wi]'), stage = wi.querySelector('.wi__stage');
  const rm = matchMedia('(prefers-reduced-motion: reduce)');
  const items = [...ox.querySelectorAll('[data-ox-o]')].map((el) => ({
    el,
    at: Object.fromEntries(el.dataset.oxO.split(';').map((s) => { const [k, v] = s.split(':'); return [+k, v.split(',').map(Number)]; })),
  }));
  const N = 3;
  /* full-bleed mode (v91 on request): one photo per stage fills the stage, crossfading with a slow settle */
  const fulls = [...ox.querySelectorAll('[data-ox-full]')].sort((a, b) => a.dataset.oxFull - b.dataset.oxFull);
  /* not pinned: a row of each stage's objects under its copy */
  ox.querySelectorAll('[data-ox-stage]').forEach((st) => {
    const k = +st.dataset.oxStage;
    const own = items.filter((it) => it.at[k] && it.el.tagName === 'IMG');
    if (!own.length) return;
    const row = document.createElement('div'); row.className = 'ox__row'; row.setAttribute('aria-hidden', 'true');
    own.forEach((it) => { const c = it.el.cloneNode(); c.removeAttribute('data-ox-o'); c.removeAttribute('style'); row.append(c); });
    st.append(row);
  });
  if (fulls.length) ox.querySelectorAll('[data-ox-stage]').forEach((st) => {
    const f = fulls[+st.dataset.oxStage]; if (!f || f === fulls[0]) return;   /* stage 0's photo is the intro's own thumb, just above (v97) */
    const row = document.createElement('div'); row.className = 'ox__row'; row.setAttribute('aria-hidden', 'true');
    const c = f.cloneNode(); ['data-ox-full', 'data-wi-last', 'style'].forEach((a) => c.removeAttribute(a)); row.append(c); st.append(row);
  });

  let g = null, tl = null, pos = 0, built = '';
  const base = (it) => it.at[Math.min(...Object.keys(it.at).map(Number))];
  const place = (it) => { const b = base(it); Object.assign(it.el.style, { left: `${b[0]}%`, top: `${b[1]}%`, width: `${b[2]}vw` }); };
  const buildFull = () => {
    if (!g || built === 'full') return;
    built = 'full';
    if (tl) tl.kill();
    tl = g.timeline({ paused: true });
    const SHUT = 'inset(100% 0% 0% 0%)', OPEN = 'inset(0% 0% 0% 0%)';
    fulls.forEach((el, k) => g.set(el, { opacity: 1, clipPath: k ? SHUT : OPEN, scale: k ? 1.08 : 1, transformOrigin: '60% 50%' }));
    for (let k = 0; k < Math.min(N, fulls.length - 1); k++) {
      /* the next photo wipes up over the current one (no double exposure) while settling from 1.08 */
      tl.fromTo(fulls[k + 1], { clipPath: SHUT, scale: 1.08 }, { clipPath: OPEN, scale: 1, duration: 0.7, ease: 'power3.inOut' }, k + 0.15)
        .to(fulls[k], { scale: 1.04, duration: 0.85, ease: 'none' }, k + 0.15);                    /* the current one drifts on under it */
    }
    tl.progress(Math.min(1, Math.max(0, pos / N)));
  };
  const build = () => {
    if (fulls.length) { buildFull(); return; }
    const W = stage.clientWidth, H = stage.clientHeight, key = `${W}x${H}`;
    if (!g || key === built) return;
    built = key;
    if (tl) tl.kill();
    tl = g.timeline({ paused: true, defaults: { ease: 'power2.inOut' } });
    items.forEach((it) => {
      place(it);
      const b = base(it);
      const st = (k) => { const a = it.at[k]; return { x: (a[0] - b[0]) / 100 * W, y: (a[1] - b[1]) / 100 * H, scale: a[2] / b[2], rotation: a[3] }; };
      const first = Math.min(...Object.keys(it.at).map(Number));
      if (first === 0) g.set(it.el, { xPercent: -50, yPercent: -50, ...st(0), opacity: 1 });
      else g.set(it.el, { xPercent: -50, yPercent: -50, ...st(first), y: st(first).y + H * 0.24, rotation: it.at[first][3] + 10, scale: st(first).scale * 0.86, opacity: 0 });
      for (let k = 0; k < N; k++) {
        const now = it.at[k], next = it.at[k + 1];
        if (now && next) tl.to(it.el, { ...st(k + 1), duration: 1 }, k);
        else if (now && !next) tl.to(it.el, { y: st(k).y - H * 0.2, rotation: now[3] - 8, scale: st(k).scale * 1.05, opacity: 0, duration: 0.55, ease: 'power2.in' }, k);
        else if (!now && next) tl.fromTo(it.el,
          { ...st(k + 1), y: st(k + 1).y + H * 0.24, rotation: next[3] + 10, scale: st(k + 1).scale * 0.86, opacity: 0 },
          { ...st(k + 1), opacity: 1, duration: 0.6, ease: 'expo.out', immediateRender: false }, k + 0.4);
      }
    });
    tl.progress(Math.min(1, Math.max(0, pos / N)));
  };
  /* without GSAP / reduced motion: each stage shows its own objects in place */
  const plain = () => {
    const k = Math.round(pos);
    fulls.forEach((el, i) => { el.style.opacity = i === k ? '1' : '0'; el.style.transform = 'none'; });
    items.forEach((it) => {
      const a = it.at[k];
      if (!a) { it.el.style.opacity = '0'; return; }
      Object.assign(it.el.style, { left: `${a[0]}%`, top: `${a[1]}%`, width: `${a[2]}vw`, transform: `translate(-50%, -50%) rotate(${a[3]}deg)`, opacity: '1' });
    });
  };
  const render = () => {
    if (!wi.classList.contains('is-pinned')) return;
    /* clean entry (v97): nothing of the scene shows under section 02; the growing photo lands as stage 0 */
    const into = -wi.getBoundingClientRect().top;
    ox.style.setProperty('--ox-in', into >= 0 ? '1' : '0');   /* v97: the photo is there the moment the flyer lands */
    ox.style.setProperty('--ox-txt', Math.min(1, Math.max(0, into / (innerHeight * 0.5))).toFixed(3));   /* then the wash + copy */
    if (g && !rm.matches) {
      build();
      tl.progress(Math.min(1, Math.max(0, pos / N)));
      const d = pos - Math.round(pos);                                   /* a little float while moving between rests */
      items.forEach((it) => { const a = it.at[Math.round(pos)] || base(it); it.el.style.translate = `0 ${(-d * a[4] * 46).toFixed(1)}px`; });
    } else plain();
  };
  window.resvesOx = (p) => { pos = p; render(); };
  addEventListener('scroll', () => { if (wi.classList.contains('is-pinned')) { const t = wi.getBoundingClientRect().top; if (t > -innerHeight && t < innerHeight * 1.2) render(); } }, { passive: true });

  /* 02 → 03 (v97, ref quietcubes.com): the intro's small photo (bottom left) grows out of its frame to the
     centre and on to fill the screen while the section rises (its top 95% → 0 of the screen); at the pin it is
     stage 0's own full-bleed photo (same picture, same crop), then the wash and the copy arrive over it (--ox-txt).
     Scroll-driven, so it reverses; desktop with motion only (otherwise the photo simply sits in the stage). */
  /* v177: the flight starts from the intro's arch (the hero's picture resting there), not from a small photo */
  const thumb = document.querySelector('[data-hero-media]') || document.querySelector('.un__thumb');
  const full0 = fulls[0];
  if (thumb && full0) {
    const wide = matchMedia('(min-width: 900px)');
    let flyer = null, frameDone = 0;
    const lerp = (a, b, t) => a + (b - a) * t;
    const io = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
    const fly = () => {
      frameDone = 0;
      /* v267: with the travelling circle there is no left frame to land in — the picture simply scrolls away */
      const on = wide.matches && !rm.matches && wi.classList.contains('is-pinned') && !document.documentElement.classList.contains('trav-ready');
      const vh = innerHeight, t = Math.min(1, Math.max(0, (vh * 0.95 - wi.getBoundingClientRect().top) / (vh * 0.95)));
      thumb.style.visibility = on && t > 0 ? 'hidden' : '';
      const flying = on && t > 0 && t < 1;
      if (!flying) { if (flyer) flyer.style.display = 'none'; return; }
      if (!flyer) {
        flyer = document.createElement('div'); flyer.className = 'ox-flyer'; flyer.setAttribute('aria-hidden', 'true');
        const fi = document.createElement('img'); fi.alt = ''; fi.decoding = 'async';
        fi.sizes = '100vw'; fi.srcset = full0.getAttribute('srcset') || ''; fi.src = full0.getAttribute('src');
        flyer.append(fi); document.body.append(flyer);
      }
      /* v173: it lands in the middle column's arch frame (the photos are framed now, no longer full-bleed) */
      const objs = ox.querySelector('.ox__objs');
      const A = thumb.getBoundingClientRect(), T = objs.getBoundingClientRect(), e = io(t);
      const rA = A.width / 2, rT = T.width / 2, rB = 24;   /* arch → arch */
      const top = lerp(rA, rT, e).toFixed(1), bot = lerp(20, rB, e).toFixed(1);
      Object.assign(flyer.style, { display: 'block', left: `${lerp(A.left, T.left, e)}px`, top: `${lerp(A.top, T.top, e)}px`,
        width: `${lerp(A.width, T.width, e)}px`, height: `${lerp(A.height, T.height, e)}px`, borderRadius: `${top}px ${top}px ${bot}px ${bot}px` });
      flyer.firstChild.style.objectPosition = `${lerp(50, 60, e)}% 50%`;   /* ends on the stage photo's own crop */
    };
    const queueFly = () => { if (!frameDone) frameDone = requestAnimationFrame(fly); };
    addEventListener('scroll', queueFly, { passive: true });
    addEventListener('resize', queueFly);
    fly();
  }
  addEventListener('resize', () => { built = ''; requestAnimationFrame(render); });
  rm.addEventListener('change', () => { items.forEach((it) => it.el.removeAttribute('style')); built = ''; render(); });
  /* GSAP: fetched once the section is within a screen (self-hosted next to the stylesheet; already there after the intro) */
  const loadGsap = () => {
    if (window.gsap) { g = window.gsap; render(); return; }
    const css = document.querySelector('link[rel="stylesheet"][href*="assets/"]');
    const sc = document.createElement('script');
    sc.src = (css ? css.href.replace(/[^/]*$/, '') : '/assets/') + 'vendor/gsap.min.js';
    sc.onload = () => { g = window.gsap || null; render(); };
    document.head.append(sc);
  };
  if (rm.matches) { render(); return; }
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { io.disconnect(); loadGsap(); } }, { rootMargin: '100% 0px 100% 0px' });
    io.observe(wi);
  } else loadGsap();
  render();
})();


/* ---------- v98 object system: entrance once, idle float while visible, a small scroll drift ----------
   Objects come from tools/objects.py (stage). Hero objects wait for the intro to finish. */
(() => {
  const objs = [...document.querySelectorAll('[data-obj]')];
  if (!objs.length) return;
  const root = document.documentElement;
  const rm = matchMedia('(prefers-reduced-motion: reduce)');
  const enter = (o) => {
    if (o.classList.contains('is-in')) return;
    const go = () => { o.classList.add('is-in'); setTimeout(() => o.classList.add('is-idle'), 1300); };
    if (root.classList.contains('is-preloading')) { const t = setInterval(() => { if (!root.classList.contains('is-preloading')) { clearInterval(t); setTimeout(go, 500); } }, 150); }
    else go();
  };
  if (!('IntersectionObserver' in window) || rm.matches) { objs.forEach((o) => o.classList.add('is-in', 'is-vis')); return; }
  const io = new IntersectionObserver((es) => es.forEach((e) => {
    e.target.classList.toggle('is-vis', e.isIntersecting);
    if (e.isIntersecting && e.intersectionRatio > 0.35) enter(e.target);
  }), { threshold: [0, 0.35, 0.6] });
  objs.forEach((o) => io.observe(o));
  addEventListener('pageshow', (e) => { if (e.persisted) objs.forEach((o) => o.classList.add('is-in', 'is-idle')); });
  /* drift: -1 (below the middle of the screen) … 1 (above), one rAF per scroll */
  const drift = objs.filter((o) => o.hasAttribute('data-obj-drift'));
  let raf = 0;
  const run = () => { raf = 0; const h = innerHeight / 2;
    drift.forEach((o) => { if (!o.classList.contains('is-vis')) return; const r = o.getBoundingClientRect();
      o.style.setProperty('--obj-drift', Math.max(-1, Math.min(1, (h - (r.top + r.height / 2)) / h)).toFixed(3)); }); };
  if (drift.length) { addEventListener('scroll', () => { if (!raf) raf = requestAnimationFrame(run); }, { passive: true }); run(); }
})();

/* ---------- v111 footer watermark (offices): its letters come in one by one from the right when it is seen ---------- */
(() => {
  const w = document.querySelector('.fe--clean .fe__word');
  if (!w) return;
  const chars = [...w.textContent.trim()];
  w.textContent = '';
  chars.forEach((ch, i) => { const s = document.createElement('span'); s.textContent = ch; s.style.setProperty('--r', String(chars.length - 1 - i)); w.append(s); });
  if (!('IntersectionObserver' in window)) { w.classList.add('is-on'); return; }
  const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { w.classList.add('is-on'); io.disconnect(); } }, { threshold: 0.35 });
  io.observe(w);
})();


/* ---------- v116 Homepage dome (ref era-residence.com) ----------
   The cream dome (the brand's round-top arch) rises over the still film: as it travels from the bottom of the
   screen to the header it widens a little and its crest text settles; the copy inside enters once.
   --hd-p 0 → 1 on the dome only (transform/opacity; one rAF per scroll). Reduced motion: shown settled. */
(() => {
  const hd = document.querySelector('[data-hd]');
  if (!hd) return;
  const rm = matchMedia('(prefers-reduced-motion: reduce)');
  let raf = 0, last = '';
  const run = () => {
    raf = 0;
    const r = hd.getBoundingClientRect(), vh = innerHeight;
    if (r.top > vh * 1.2 || r.bottom < 0) return;
    const p = rm.matches ? 1 : Math.min(1, Math.max(0, (vh - r.top) / (vh * 0.9)));
    const v = p.toFixed(3);
    if (v !== last) { last = v; hd.style.setProperty('--hd-p', v); }
  };
  const q = () => { if (!raf) raf = requestAnimationFrame(run); };
  addEventListener('scroll', q, { passive: true }); addEventListener('resize', q); run();
  /* v119: each block of section 02 fades up once as it reaches the screen */
  const rev = [...hd.querySelectorAll('.hd-r')];
  if ('IntersectionObserver' in window && !rm.matches) {
    const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -12% 0px' });
    rev.forEach((el) => io.observe(el));
  } else rev.forEach((el) => el.classList.add('is-in'));
})();


/* (v125 drawn cup & chair on the contact section: removed in v135) */


/* ---------- v535 Homepage About: held scene in steps (replaces the v151 horizontal track) ----------
   ≥900px with motion: the section holds for four steps. 1 · the intro (label, title, line) plays in, centred in the
   screen; 2 · it glides to the left and stays, the first photo + its text arrive on the right; 3–4 · each scroll
   swaps the photo (wipe + settle) and its text. One step per scroll band; the CSS does the motion. Otherwise stacked. */
(() => {
  const sec = document.querySelector('[data-abs]');
  if (!sec) return;
  const run = sec.querySelector('[data-abs-run]'), track = sec.querySelector('[data-abs-track]');
  const bar = sec.querySelector('[data-abs-bar]'), now = sec.querySelector('[data-abs-now]');
  const panels = [...track.children], intro = panels[0], n = panels.length;
  /* v543: each word of the intro in its own inline-block (text nodes only; the markup stays) for the FLIP */
  const words = [];
  intro.querySelectorAll('.eyebrow__title, .abs__title, .abs__lead').forEach((root) => {
    const walk = document.createTreeWalker(root, NodeFilter.SHOW_TEXT), nodes = [];
    while (walk.nextNode()) if (walk.currentNode.nodeValue.trim()) nodes.push(walk.currentNode);
    nodes.forEach((t) => {
      const frag = document.createDocumentFragment();
      t.nodeValue.split(/(\s+)/).forEach((part) => {
        if (!part) return;
        if (/^\s+$/.test(part)) { frag.append(part); return; }
        const sp = document.createElement('span'); sp.className = 'fw'; sp.textContent = part; frag.append(sp); words.push(sp);
      });
      t.replaceWith(frag);
    });
  });
  const rm = matchMedia('(prefers-reduced-motion: reduce)'), wide = matchMedia('(min-width: 900px)');
  let raf = 0, live = false, last = -1, on = false, swapT = 0, swapE = 0;
  const set = (i) => {
    if (i === last) return; last = i;
    now.textContent = String(Math.max(1, i)).padStart(2, '0');   /* 2026-12-18: the three stories count 01 / 03 (no intro step) */
    { const c = now.parentElement; if (c && /\/\s*0\d\s*$/.test(c.lastChild.nodeValue || '')) c.lastChild.nodeValue = ' / ' + String(n - 1).padStart(2, '0'); }
    const was0 = sec.classList.contains('is-s0');
    if (live && was0 !== (i === 0) && sec.classList.contains('is-seen') && words.length) {
      /* v543: FLIP, word by word — every word travels from its place in the centred block to its place in the left
         column (and back), in a soft wave; the column itself jumps, the words carry the motion */
      const first = words.map((w) => w.getBoundingClientRect());
      words.forEach((w) => w.getAnimations().forEach((a) => a.cancel()));
      intro.style.transition = 'none';
      sec.classList.toggle('is-s0', i === 0); sec.classList.toggle('is-c', i === 0);
      void intro.offsetWidth;
      const lastR = words.map((w) => w.getBoundingClientRect());
      words.forEach((w, k) => {
        const dx = first[k].left - lastR[k].left, dy = first[k].top - lastR[k].top;
        if (Math.abs(dx) < 0.5 && Math.abs(dy) < 0.5) return;
        w.animate([{ transform: `translate(${dx.toFixed(1)}px, ${dy.toFixed(1)}px)` }, { transform: 'none' }],
          { duration: 1100, delay: Math.min(k * 9, 380), easing: 'cubic-bezier(0.77, 0, 0.175, 1)', fill: 'backwards' });
      });
      requestAnimationFrame(() => { intro.style.transition = ''; });
    } else { sec.classList.toggle('is-s0', i === 0); sec.classList.toggle('is-c', i === 0); }
    panels.forEach((el, k) => { el.classList.toggle('is-current', k === i); el.classList.toggle('is-past', k > 0 && k < i); el.toggleAttribute('inert', live && k > 0 && k !== i); });
  };
  const frame = () => {
    raf = 0;
    if (!live) return;
    const r = run.getBoundingClientRect(), len = r.height - innerHeight;
    const p = len > 0 ? Math.min(1, Math.max(0, -r.top / len)) : 0;
    /* v539: on the way in the intro rides up with the page (no empty screen before it), and plays in once half the
       section above has gone */
    intro.style.setProperty('--pre', (r.top > 0 ? -Math.min(r.top, innerHeight) * 0.62 : 0).toFixed(1) + 'px');
    if (r.top < innerHeight * 0.55) sec.classList.add('is-seen');
    /* v720: the centred title only holds briefly (it took a whole screen of scroll — a quarter of the run); the three
       stories share the rest */
    /* 2026-12-18 (user): no centred-title step — arriving from section 02 the scene is already in three columns
       (title left, photo, story 01): one scroll less */
    const T0 = 0.07; set(Math.max(1, p < T0 ? 1 : Math.min(n - 1, 1 + Math.floor((p - T0) / (1 - T0) * (n - 1) * 0.999))));
    bar.style.setProperty('--p', p.toFixed(4));
  };
  const measure = () => {
    live = wide.matches && !rm.matches;
    sec.classList.toggle('is-steps', live);
    sec.classList.remove('is-pinned');
    if (live) {
      intro.style.transition = 'none'; intro.style.transform = 'none';
      const I = intro.getBoundingClientRect(), mid = document.documentElement.clientWidth / 2;   /* v543: the screen's own middle */
      intro.style.transform = ''; void intro.offsetWidth; intro.style.transition = '';
      sec.style.setProperty('--ix', (mid - (I.left + I.width / 2)).toFixed(1) + 'px');
    } else { panels.forEach((el) => { el.classList.add('is-current'); el.classList.remove('is-past'); el.removeAttribute('inert'); }); }
    last = -1; frame();
  };
  const q = () => { if (!raf) raf = requestAnimationFrame(frame); };
  new IntersectionObserver(([e]) => { on = e.isIntersecting; if (on) q(); }, { rootMargin: '0px 0px 10% 0px' }).observe(run);   /* v539 */
  addEventListener('scroll', () => { if (on && live) q(); }, { passive: true });
  let rt = 0;
  addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(measure, 120); });
  wide.addEventListener('change', measure); rm.addEventListener('change', measure);
  addEventListener('load', measure); if (document.fonts && document.fonts.ready) document.fonts.ready.then(measure);
  measure();
})();


/* ---------- v129 Homepage dome: the framed mark enters once (hairlines in → logo → stem; CSS does the timing) ---------- */
(() => {
  const hd = document.querySelector('[data-hd]'), mark = hd && hd.querySelector('.hd__mark');
  if (!mark) return;
  if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) { hd.classList.add('is-framed'); return; }
  const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { hd.classList.add('is-framed'); io.disconnect(); } }, { rootMargin: '0px 0px -12% 0px' });
  io.observe(mark);
})();


/* ---------- v132 Footer: as the green panel rises over the final call's photo, the photo settles into a strip ---------- */
(() => {
  const fe = document.querySelector('.fe--clean'), inv = fe && fe.querySelector('.fe__invite'), foot = fe && fe.querySelector('.fe__foot');
  if (!inv || !foot || !inv.querySelector('.fe__photo') || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  if (matchMedia('(max-width: 767px)').matches) return;   /* v870 phones: the final call is a plain photo card (no pinned strip, no shrink) */
  let raf = 0, on = false, last = -1;
  const run = () => {
    raf = 0;
    const vh = innerHeight, top = foot.getBoundingClientRect().top;
    const p = Math.min(1, Math.max(0, (vh - top) / (vh * 0.55)));
    const key = top.toFixed(0);
    if (key === last) return;
    last = key;
    const gut = parseFloat(getComputedStyle(foot).paddingLeft) || 24;   /* the footer's own gutter: the strip lines up with its columns */
    const w = document.documentElement.clientWidth;
    inv.style.setProperty('--fe-p', p.toFixed(4));
    /* v142: the headline and the two calls stay on the photo, centred in the strip left between the header and the
       rising footer (the label and the location line fade away); a short strip scales them down a little */
    const inner = inv.querySelector('.fe__invite-inner'), tt = inner.querySelector('.fe__title'), ac = inner.querySelector('.fe__actions');
    if (tt && ac) {
      const hdr = parseFloat(getComputedStyle(inv).paddingTop) || 72;
      const q0 = Math.min(1, Math.max(0, (vh - top) / (vh * 0.25)));
      const gap = 28, collapse = Math.max(0, ac.offsetTop - (tt.offsetTop + tt.offsetHeight) - gap);   /* v147: the buttons close up under the headline as the location line fades */
      inv.style.setProperty('--fe-col', (-q0 * collapse).toFixed(1) + 'px');
      const visTop = inner.offsetTop + tt.offsetTop, visBot = inner.offsetTop + ac.offsetTop + ac.offsetHeight - q0 * collapse, c0 = (visTop + visBot) / 2;
      const stripTop = hdr + 12, stripBot = Math.min(vh, top), want = (stripTop + stripBot) / 2;
      const fit = Math.min(1, Math.max(0.7, (stripBot - stripTop - 32) / (visBot - visTop)));
      const q = Math.min(1, Math.max(0, (vh - top) / (vh * 0.25)));   /* fully placed early: the strip keeps shrinking after */
      inv.style.setProperty('--fe-ty', (q * (want - c0)).toFixed(1) + 'px');
      inv.style.setProperty('--fe-sc', (1 - q * (1 - fit)).toFixed(3));
      inv.style.setProperty('--fe-oy', (c0 - inner.offsetTop).toFixed(1) + 'px');
    }
    const sc = 1 - p * 0.08;   /* 2026-12-24: narrows less, so it stays near the footer's columns */
    inv.style.setProperty('--fe-s', sc.toFixed(4));   /* v182: the framed photo narrows a little more as the footer rises */
    /* 2026-12-24 (review): the rising footer used to cut the photo with a flat edge; now the photo ends 24px above
       the footer with its own rounded corners (clip in the photo's own, unscaled pixels) */
    const ph = inv.querySelector('.fe__photo'), pr = ph.getBoundingClientRect();
    const cut = Math.max(0, pr.bottom - (top - 24)) / sc, rad = (parseFloat(getComputedStyle(ph).borderTopLeftRadius) || 24) / sc;
    ph.style.clipPath = cut > 0 ? `inset(0 0 ${cut.toFixed(1)}px round ${rad.toFixed(1)}px)` : '';
    /* 2026-12-25 (user): as the frame closes from below, the picture moves up by half the cut, so the visible part
       is the middle of the photo, not its top */
    const img = ph.querySelector('img'); if (img) img.style.translate = cut > 0 ? `0 ${(-cut / 2).toFixed(1)}px` : '';
  };
  const q = () => { if (on && !raf) raf = requestAnimationFrame(run); };
  new IntersectionObserver(([e]) => { on = e.isIntersecting; q(); }, { rootMargin: '10% 0px' }).observe(fe);
  addEventListener('scroll', q, { passive: true }); addEventListener('resize', () => { last = -1; q(); });
})();


/* ---------- v134 Final call: its lines rise in, one after another, as the photo comes up ---------- */
(() => {
  const inner = document.querySelector('.fe--clean .fe__photo') && document.querySelector('.fe--clean .fe__invite-inner');
  if (!inner) return;
  if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) { inner.classList.add('is-in'); return; }
  const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { inner.classList.add('is-in'); io.disconnect(); } }, { rootMargin: '0px 0px -12% 0px' });
  io.observe(inner);
})();


/* ---------- v135 Contact map: tapping a landmark keeps its tip + route on (one at a time); tap elsewhere / Esc clears ---------- */
(() => {
  const nm = document.querySelector('[data-nm]');
  if (!nm) return;
  const lms = [...nm.querySelectorAll('.nm__lm')];
  const clear = () => lms.forEach((b) => { b.classList.remove('is-on'); b.setAttribute('aria-pressed', 'false'); });
  lms.forEach((b) => {
    b.setAttribute('aria-pressed', 'false');
    b.addEventListener('click', (e) => { e.stopPropagation(); const on = !b.classList.contains('is-on'); clear(); if (on) { b.classList.add('is-on'); b.setAttribute('aria-pressed', 'true'); } });
  });
  document.addEventListener('click', (e) => { if (!nm.contains(e.target)) clear(); });
  nm.addEventListener('keydown', (e) => { if (e.key === 'Escape') clear(); });
})();


/* ---------- v141 Homepage dome: the crest text runs along its arc as a slow, endless marquee (left → right) ----------
   The line is written four times; the offset moves by exactly one copy and wraps, so the loop never jumps.
   It runs only while the dome is on screen; reduced motion: still, one copy centred on the crest. */
(() => {
  const hd = document.querySelector('[data-hd]'), tp = hd && hd.querySelector('[data-hd-path]');
  if (!tp) return;
  const svg = tp.closest('svg'), path = svg.querySelector('path'), text = tp.parentNode, reps = +tp.dataset.reps || 1;
  hd.classList.add('is-arced');
  let unit = 0, len = 0;
  const measure = () => { unit = text.getComputedTextLength() / reps; len = path.getTotalLength(); };
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) {
    const still = () => { measure(); tp.setAttribute('startOffset', ((len - unit) / 2 - unit).toFixed(1)); };
    (document.fonts ? document.fonts.ready : Promise.resolve()).then(still); return;
  }
  const V = 42;   /* path units per second (1 unit = 0.1vw): calm */
  let on = false, raf = 0, last = 0, x = 0;
  const tick = (now) => {
    raf = 0; if (!on) return;
    const dt = last ? Math.min(0.05, (now - last) / 1000) : 0; last = now;
    x = (x + V * dt) % unit;
    tp.setAttribute('startOffset', (x - unit).toFixed(2));
    raf = requestAnimationFrame(tick);
  };
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(() => {
    measure();
    new IntersectionObserver(([e]) => { on = e.isIntersecting; last = 0; if (on && !raf) raf = requestAnimationFrame(tick); }).observe(svg);
    addEventListener('resize', measure);
  });
})();


/* ---------- v163 Header drawer (≤899px): the menu button opens the site links + EN|PT under the header ---------- */
(() => {
  const header = document.querySelector('[data-lp-header]'), btn = header && header.querySelector('[data-lp-burger]');
  const nav = header && header.querySelector('#lp-menu'), lang = header && header.querySelector('.lp-header__end > .lang, .lp-nav > .lang');
  if (!btn || !nav) return;
  const end = header.querySelector('.lp-header__end'), label = btn.querySelector('.visually-hidden');
  const mq = matchMedia('(max-width: 1199px)');   /* v399 */
  const place = () => { if (lang && lang.parentElement !== end) end.prepend(lang); };   /* v165: EN|PT stays in the header (compact) on phones too */
  const set = (open) => {
    header.classList.toggle('is-open', open);
    document.documentElement.classList.toggle('lp-menu-open', open);
    btn.setAttribute('aria-expanded', String(open));
    label.textContent = open ? label.dataset.close : label.dataset.open;
  };
  btn.addEventListener('click', () => set(!header.classList.contains('is-open')));
  nav.addEventListener('click', (e) => { if (e.target.closest('a')) set(false); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && header.classList.contains('is-open')) { set(false); btn.focus(); } });
  mq.addEventListener('change', () => { place(); if (!mq.matches) set(false); });
  place();
})();


/* ---------- v167 Phones: the intro's arch sized from the real copy — it starts just under the title, spans the
   content width and takes the height left above the line, price and calls (never covered by the quote bar). ---------- */
(() => {
  const hero = document.querySelector('[data-sf-hero]'), un = hero && hero.querySelector('.sf-next.un');
  const title = un && un.querySelector('#intro-title'), side = un && un.querySelector('.un__side');
  if (!title || !side) return;
  const mq = matchMedia('(max-width: 899px)');
  let last = '';
  const fit = () => {
    if (!mq.matches || !hero.classList.contains('is-pinned')) { if (last) { un.style.removeProperty('--un-ft'); un.style.removeProperty('--un-fh'); un.style.removeProperty('--un-top'); un.style.removeProperty('--un-gap'); last = ''; dispatchEvent(new Event('resize')); } return; }
    /* v226: the quote bar only shows after the hero, so the bottom keeps just the WhatsApp button's room; the spare
       height becomes air between title, picture and copy (16–44px), the block centred between header and button */
    const H = un.clientHeight, fab = document.querySelector('.fab-wa');
    const bar = fab && fab.offsetHeight ? Math.round(fab.offsetHeight + (parseFloat(getComputedStyle(fab).bottom) || 16) + 12) : 16;
    const orbRow = un.querySelector('.un__orb') && innerWidth < 900 && !matchMedia('(prefers-reduced-motion: reduce)').matches ? 88 + 10 + 4 : 0;   /* v299: the desk drawing sits in this row, left */
    const barRoom = orbRow ? orbRow + 24 : bar;   /* v313: phones — the drawing is the block's last row; the block (title → drawing) sits centred between header and screen bottom */
    const hdr = document.querySelector('[data-lp-header]').offsetHeight + 8;
    const air = orbRow ? 16 : 0;   /* v313: the same air above the title as below the drawing */
    const eb = un.querySelector('.un__eyebrow');   /* 2026-12-20: the "Who we are" label sits above the title (26px, landing.css) */
    const th = title.offsetHeight + (eb && eb.offsetParent ? 26 : 0), sh = side.offsetHeight, room = H - hdr - air - barRoom - th - sh;
    const gap = Math.round(Math.min(40, Math.max(18, room * 0.1)));
    const fh = Math.round(Math.max(150, Math.min(H * (innerWidth < 900 ? 0.46 : 0.4), room - 2 * gap)));   /* v308: phones: a taller picture */
    const spare = Math.max(0, room - fh);
    const top = Math.round(hdr + air + Math.max(0, (spare - 2 * gap) / 2));
    const key = `${top}|${fh}|${gap}`;
    if (key === last) return;
    last = key;
    un.style.setProperty('--un-top', `${top}px`);
    un.style.setProperty('--un-ft', `${top + th + gap}px`); un.style.setProperty('--un-fh', `${fh}px`); un.style.setProperty('--un-gap', `${gap}px`);
    dispatchEvent(new Event('resize'));   /* the hero re-measures its flight target */
  };
  let t = 0;
  addEventListener('resize', () => { clearTimeout(t); t = setTimeout(fit, 150); });
  addEventListener('load', fit);
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(fit);
  fit();
})();


/* ---------- v170 Phones: a section that fits one screen is one screen, its content centred under the header ---------- */
(() => {
  const mq = matchMedia('(max-width: 767px)');
  const secs = [...document.querySelectorAll('main > section.section:not(.abs):not([hidden]), main > .qm')];
  if (true) return;   /* v753: off — a stretched section added its own air and made the gaps between sections uneven on phones (one gap everywhere now) */
  if (!secs.length) return;
  let lastW = 0;
  const run = () => {
    const header = document.querySelector('[data-lp-header]'), room = innerHeight - (header ? header.offsetHeight : 72);
    /* v748: decided once per screen width (the class used to be taken off and put back on every run — load, fonts —
       which reflowed the phone card rows and counted as a large layout shift on load) */
    if (lastW === innerWidth) return;   /* the phone's address bar showing / hiding (height only) changes nothing */
    lastW = innerWidth;
    secs.forEach((s) => s.classList.remove('is-screen'));
    const fit = secs.map((s) => mq.matches && s.offsetHeight <= room);
    secs.forEach((s, i) => { if (fit[i]) s.classList.add('is-screen'); });
  };
  let t = 0;
  addEventListener('resize', () => { clearTimeout(t); t = setTimeout(run, 200); });
  addEventListener('load', run);
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(run);
  run();
})();


/* ---------- v171 Offices "What's included" on phones / tablets (≤899px): a short pinned stepper ----------
   The statement and the three groups sit on one held screen; each step of scroll fades the current one out and the
   next one in (4 steps), then the page scrolls on as usual. Desktop keeps its own pinned scene. */
(() => {
  const ox = document.querySelector('.wi .ox');
  if (!ox) return;
  const base = [...ox.querySelectorAll(':scope > .ox__stage')];
  if (base.length < 2) return;
  let stages = base, split = [];   /* a stage with a second list (.ox__h2) becomes two steps on phones, so each fits one screen */
  const mq = matchMedia('(max-width: 899px)'), rm = matchMedia('(prefers-reduced-motion: reduce)');
  let pin = null, cur = -1, raf = 0;
  if (!rm.matches && document.querySelector('[data-un-orb]') && document.querySelector('.wi .ox__intro')) return;
  if (document.querySelector('.sf-hero--merged')) return;   /* Dec 2026: the offices landing (merged hero) keeps the three boxes stacked — no pinned stepper (client: less scroll motion) */   /* v288: the offices page plays the travelling-circle scene on phones instead (v262) */
  const frame = () => {
    raf = 0;
    if (!pin) return;
    const r = ox.getBoundingClientRect(), len = Math.max(1, ox.offsetHeight - innerHeight);
    const p = Math.min(1, Math.max(0, -r.top / len));
    const i = Math.min(stages.length - 1, Math.floor(p * stages.length * 0.9999));
    if (i !== cur) { cur = i; stages.forEach((s, k) => s.classList.toggle('is-cur', k === i)); ox.style.setProperty('--step', i); }
  };
  const q = () => { if (pin && !raf) raf = requestAnimationFrame(frame); };
  const on = () => {
    if (pin) return;
    pin = document.createElement('div'); pin.className = 'ox__pin';
    stages = [];
    base.forEach((st) => {
      stages.push(st);
      const h2 = null;   /* v205: group 3 stays one step on phones (its second list follows on, under a small title) */
      if (!h2) return;
      const home = h2.parentElement;
      const extra = document.createElement('article'); extra.className = 'ox__stage ox__stage--split';
      const moved = [h2]; let n = h2.nextElementSibling;
      while (n && !n.matches('.wi__next, .ox__row')) { moved.push(n); n = n.nextElementSibling; }
      moved.forEach((el) => extra.append(el));
      split.push({ home, extra, moved, before: n });
      stages.push(extra);
    });
    ox.append(pin); stages.forEach((s) => pin.append(s));
    ox.classList.add('ox--steps'); ox.style.setProperty('--n', stages.length); cur = -1; frame();
  };
  const off = () => {
    if (!pin) return;
    split.forEach(({ home, extra, moved, before }) => { moved.forEach((el) => home.insertBefore(el, before)); extra.remove(); });
    split = [];
    base.forEach((s) => { s.classList.remove('is-cur'); ox.insertBefore(s, pin); });
    stages = base;
    pin.remove(); pin = null; ox.classList.remove('ox--steps');
  };
  const set = () => (mq.matches && !rm.matches ? on() : off());
  mq.addEventListener('change', set); rm.addEventListener('change', set);
  addEventListener('scroll', q, { passive: true }); addEventListener('resize', q);
  set();
})();


/* ---------- v177 Offices intro: the line sits right under the title, whatever its length ---------- */
(() => {
  const un = document.querySelector('.sf-hero .sf-next.un'), title = un && un.querySelector('#intro-title');
  if (!title || !un.querySelector('.un__caption')) return;
  const set = () => un.style.setProperty('--un-tb', `${title.offsetHeight}px`);
  addEventListener('resize', set); addEventListener('load', set);
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(set); set();
})();


/* ---------- v230 Offices section titles: letter-by-letter fill (ref piergorelli.com) ----------
   Each [data-hm] title is split into words (kept whole: no break inside a word) and letters. A letter is drawn as an
   outline; its solid copy (::before, same glyph) fades in when the fill reaches it. The fill follows the scroll (the
   title's way up the screen), and while a title is on screen it also creeps on with time, so titles inside pinned
   scenes (which don't move while the page scrolls) fill too. Fills once, opacity only; screen readers get the whole
   title from aria-label. Reduced motion, or no script: the titles are simply solid. */
(() => {
  const hs = [...document.querySelectorAll('[data-hm]')];
  if (!hs.length || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  if (true) return;   /* v261: the letter fill is retired — titles now rise line by line (v261 below) */
  const SKIP = 'svg, img, picture, .visually-hidden, [aria-hidden="true"]';
  const items = hs.map((h) => {
    h.setAttribute('aria-label', h.textContent.replace(/\s+/g, ' ').trim());
    const walker = document.createTreeWalker(h, NodeFilter.SHOW_TEXT, { acceptNode: (n) => (!n.nodeValue.trim() || (n.parentElement && n.parentElement.closest(SKIP)) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT) });
    const nodes = []; while (walker.nextNode()) nodes.push(walker.currentNode);
    const chars = [];
    nodes.forEach((n) => {
      const ink = getComputedStyle(n.parentElement).color, frag = document.createDocumentFragment();
      n.nodeValue.split(/(\s+)/).forEach((w) => {
        if (!w) return;
        if (/^\s+$/.test(w)) { frag.appendChild(document.createTextNode(w)); return; }
        const word = document.createElement('span'); word.className = 'hm__w'; word.setAttribute('aria-hidden', 'true');
        Array.from(w).forEach((ch) => {
          const c = document.createElement('span'); c.className = 'hm__c'; c.dataset.c = ch; c.textContent = ch;
          c.style.setProperty('--ink', ink); word.appendChild(c); chars.push(c);
        });
        frag.appendChild(word);
      });
      n.parentNode.replaceChild(frag, n);
    });
    h.classList.add('is-hm');
    return { h, chars, k: 0, t0: 0 };
  });
  const TIME = 2600;                         /* ms for a title to fill by itself while on screen */
  let raf = 0;
  const frame = (now) => {
    raf = 0;
    const vh = innerHeight;
    let live = false, left = false;
    items.forEach((it) => {
      if (it.k >= it.chars.length) return;
      left = true;
      const r = it.h.getBoundingClientRect();
      const vis = r.bottom > 0 && r.top < vh && r.width && (!it.h.checkVisibility || it.h.checkVisibility({ opacityProperty: true, visibilityProperty: true }));
      if (!vis) { it.t0 = 0; return; }
      live = true;
      if (!it.t0) it.t0 = now;
      const byScroll = (vh * 0.9 - r.top) / (vh * 0.55);          /* 0 when the title enters low, 1 by ~a third up */
      const byTime = (now - it.t0) / TIME;
      const p = Math.max(0, Math.min(1, Math.max(byScroll, byTime)));
      const k = Math.round(p * it.chars.length);
      for (let i = it.k; i < k; i++) it.chars[i].classList.add('is-f');
      if (k > it.k) it.k = k;
      if (it.k >= it.chars.length) it.h.classList.add('is-hm-done');
    });
    if (live) raf = requestAnimationFrame(frame);
    if (!left) clearInterval(tick);
  };
  /* nothing on screen: no frame loop; a light look every half second catches panels that fade in without a scroll */
  const tick = setInterval(() => { if (!document.hidden) kick(); }, 500);
  const kick = () => { if (!raf) raf = requestAnimationFrame(frame); };
  addEventListener('scroll', kick, { passive: true });
  addEventListener('pageshow', (e) => { if (e.persisted) items.forEach((it) => { it.chars.forEach((c) => c.classList.add('is-f')); it.k = it.chars.length; }); });
  kick();
})();


/* ---------- v261 Text rises line by line (ref warszawskiul.com: GSAP fromTo .line {translateY(140%) skewY(-10deg)}
   → {translateY(0) skewY(0)}, 1s, stagger 0.1, Power2.easeOut) ----------
   Headings and paragraphs are split into words, each word in its own mask (.lw > .lw__i); the words of one drawn
   line share a delay, so every line rises from below its own baseline, tilted, and straightens, one line after
   another. Runs once per element when it is really on screen (pinned scenes included: re-checked every 500ms).
   transform only. No script or reduced motion: nothing is hidden. */
(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const SEL = [
    'main [data-m="heading"]', 'main p[data-m="text"]', 'main [data-hm]',
    'main [data-acf$="_subtitle"]:not([data-acf="hero_subtitle"])', 'main p[data-acf$="_text"]:not([data-acf="intro_text"])',
    'main [data-acf="community_text"] p', 'main [data-acf="faq_intro"]', 'main .og__text', 'main .fe__title',
    'footer .fe__title', 'footer .fe__desc',
    'main p.label', 'main .eyebrow', 'footer .fe__label',   /* v318: the small top titles rise too — first in their block */
  ].join(',');
  const SKIP = 'svg, img, picture, button, .visually-hidden, [aria-hidden="true"], .lw, .tbc';
  const els = [...new Set(document.querySelectorAll(SEL))].filter((el) => !el.closest('.uh, .un, .modal, .preloader, .aw__title, [data-hr]') && el.textContent.trim());
  if (!els.length) return;
  const split = (el) => {
    /* build-time word masks (v228 .mw / .mw__i) are reused as they are */
    if (el.querySelector('.mw')) { el.querySelectorAll('.mw').forEach((m) => m.classList.add('lw')); el.querySelectorAll('.mw__i').forEach((m) => m.classList.add('lw__i')); return; }
    const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT, { acceptNode: (n) => (!n.nodeValue.trim() || (n.parentElement && n.parentElement.closest(SKIP)) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT) });
    const nodes = []; while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach((n) => {
      const frag = document.createDocumentFragment();
      n.nodeValue.split(/(\s+)/).forEach((w) => {
        if (!w) return;
        if (/^\s+$/.test(w)) { frag.appendChild(document.createTextNode(w)); return; }
        const m = document.createElement('span'); m.className = 'lw';
        const i = document.createElement('span'); i.className = 'lw__i'; i.textContent = w;
        m.appendChild(i); frag.appendChild(m);
      });
      n.parentNode.replaceChild(frag, n);
    });
    /* a "to confirm" mark rises as one word */
    el.querySelectorAll('.tbc').forEach((t) => { if (t.parentElement.classList.contains('lw__i')) return; const m = document.createElement('span'); m.className = 'lw'; const i = document.createElement('span'); i.className = 'lw__i'; t.replaceWith(m); i.appendChild(t); m.appendChild(i); });
  };
  const lines = (el) => {   /* 2026-12-20 speed: every word measured first, then every --li written (one layout, not one per word) */
    let li = -1, top = null;
    const ws = [...el.querySelectorAll('.lw')], idx = ws.map((w) => {
      const r = w.getBoundingClientRect(), t = Math.round(r.top);
      if (top === null || Math.abs(t - top) > r.height * 0.5) { li += 1; top = t; }
      return li;
    });
    ws.forEach((w, k) => { const c = w.firstElementChild; if (c && c.style.getPropertyValue('--li') !== String(idx[k])) c.style.setProperty('--li', idx[k]); });
    el.style.setProperty('--lines', li + 1);
  };
  /* a paragraph waits a beat for the heading of its own block */
  const isText = (el) => !/^H[1-6]$/.test(el.tagName) && !el.hasAttribute('data-hm') && el.getAttribute('data-m') !== 'heading';
  const isLabel = (el) => el.matches('.label, .eyebrow, .fe__label');
  /* v318 order inside a block: the label first, the title a beat later, then the text */
  els.forEach((el) => { split(el); el.setAttribute('data-lr', ''); el.style.setProperty('--lr-d', isLabel(el) ? '0ms' : isText(el) ? '240ms' : '110ms'); });
  const pending = new Set(els);
  const relayout = () => pending.forEach(lines);
  const seen = (el) => {
    const r = el.getBoundingClientRect();
    if (!r.width || r.bottom < 0 || r.top > innerHeight * 0.9) return false;
    /* 2026-12-18: outside the held scenes a line rises with its block's own fade (it used to wait for the block to be
       visible first — a second wait); inside them a hidden step still keeps its lines until it is shown */
    const scene = el.closest('.abs, .fz, .wi, .pk, .apn, [data-apx], .ax, .og, .ox, .mj, .fv, .sf-hero, .ahs, .osx, .osl, [data-lr-gate]');
    return el.checkVisibility ? el.checkVisibility({ opacityProperty: !!scene, visibilityProperty: true }) : true;
  };
  /* v277: like warszawskiul, text also LEAVES in place — its lines drop back below their baseline (skewY +10deg,
     0.55s ease-in, last line first, 70ms apart) and fade; coming back, they rise again. Leaves when it is almost out
     at the top (bottom < 28% of the screen) or pushed below the fold on the way up; re-enters inside the band. */
  const out = new Map();
  const leave = (el) => {
    el.classList.remove('is-lr'); el.classList.add('is-lr-out');
    clearTimeout(out.get(el)); out.set(el, setTimeout(() => { if (!el.classList.contains('is-lr')) el.classList.remove('is-lr-out'); }, 1100));
  };
  const hdrEl = document.querySelector('[data-lp-header], .lp-header, .site-header');
  let hdrB = 0, hdrT = 0;
  const hdrBottom = () => { const now = performance.now(); if (now - hdrT > 500) { hdrT = now; hdrB = hdrEl ? Math.max(0, hdrEl.getBoundingClientRect().bottom) : 72; } return hdrB; };
  const gone = (el) => {
    if (el.closest('.wi, .sf-hero, .fh, .mj, .ah2, .ahs, .cx, .aw, .fu, .hx, .oc, .wr, .ax, .fz, #floors')) return false;   /* pinned scenes / page heroes: a line near the top must stay (v473) */
    const r = el.getBoundingClientRect();
    const hb = hdrBottom();   /* v324: a line leaves only as it reaches the header's edge (it used to go at 28% of the screen) */
    return !!r.width && (r.bottom < hb + 8 || r.top > innerHeight * 0.96);
  };
  let raf = 0;
  const check = () => {
    raf = 0;
    els.forEach((el) => {
      const on = el.classList.contains('is-lr');
      const ogp = el.closest('.og__one') || (innerWidth < 900 && el.closest('[data-lr-gate]'));   /* v287 Location / v300 phone pricing follow their own switch */
      if (ogp) { const go = ogp.classList.contains(ogp.matches('.og__one') ? 'og-go' : 'gate-go'); if (go && !on) { if (pending.has(el)) { lines(el); pending.delete(el); } el.classList.remove('is-lr-out'); el.classList.add('is-lr'); } else if (!go && on) el.classList.remove('is-lr'); return; }
      if (!on && seen(el) && (el.closest('.wi, .sf-hero, .fh, .mj, .ah2, .ahs, .cx, .aw, .fu, .hx, .oc, .wr, .ax, .fz, #floors') || el.getBoundingClientRect().bottom > hdrBottom() + 48)) {
        if (pending.has(el)) { lines(el); pending.delete(el); }
        clearTimeout(out.get(el)); el.classList.remove('is-lr-out'); el.classList.add('is-lr');
      } else if (on && gone(el)) leave(el);
    });
  };
  const onScroll = () => { if (!raf) raf = requestAnimationFrame(check); };
  const tick = setInterval(() => { if (!document.hidden && !window.__rvGlide) check(); }, 200);   /* 2026-12-18: 500 → 200 ms — a line inside a block that fades in no longer waits up to half a second (skipped during glides) */
  addEventListener('scroll', onScroll, { passive: true });
  let t = 0; addEventListener('resize', () => { clearTimeout(t); t = setTimeout(() => els.forEach(lines), 150); });
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(() => { relayout(); check(); });
  addEventListener('pageshow', (e) => { if (e.persisted) els.forEach((el) => el.classList.add('is-lr')); });
  document.documentElement.classList.add('has-lr');
  relayout(); check();
})();


/* ---------- v262 The travelling circle (offices, desktop): one cream circle links section 02 → 03 → the features ----------
   02: the circle behind the desk drawing (.un__orb) lifts off as the hero leaves and glides to the middle column of
   What's included, growing until the whole statement sits inside it (it is a multiply layer, so the copy reads through).
   03 → features: it swells to cover the screen and becomes the ground of the features view — the 15 items, 3 groups of
   5, in the warszawskiul manner (large line icons drawn stroke by stroke, a small cream circle behind each), one group
   per scroll step. → pricing: the cover lifts and the circle draws back into the centre. The right-hand list box of
   What's included is not shown on desktop any more (its lists feed the view). transform + opacity only. */
(() => {
  const wi = document.querySelector('[data-wi]') || document.querySelector('.wi'), hero = document.querySelector('.sf-hero'), orb = document.querySelector('[data-un-orb]');
  const intro = wi && wi.querySelector('.ox__intro'), stages = wi ? [...wi.querySelectorAll('.ox > .ox__stage:not(.ox__intro)')] : [];
  if (!wi || !hero || !orb || !intro || stages.length !== 3) return;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const desk = matchMedia('(min-width: 900px)');
  /* the layer: circle (multiply) · full ground · features view */
  const trav = document.createElement('div'); trav.className = 'trav'; trav.setAttribute('aria-hidden', 'true');
  const circ = document.createElement('div'); circ.className = 'trav__c';
  const fill = document.createElement('div'); fill.className = 'trav__fill';
  const view = document.createElement('div'); view.className = 'fxv';
  const head = document.createElement('div'); head.className = 'fxv__head';
  const num = document.createElement('p'); num.className = 'fxv__num';
  const titles = document.createElement('div'); titles.className = 'fxv__titles';
  const groups = document.createElement('div'); groups.className = 'fxv__groups';
  stages.forEach((st, g) => {
    const t = document.createElement('h3'); t.className = 'fxv__title'; t.setAttribute('aria-label', ((st.querySelector('h3') || {}).textContent || '').trim());
    /* v280: the same word masks as every other title (v261/v277): rise in, drop out */
    ((st.querySelector('h3') || {}).textContent || '').trim().split(/\s+/).forEach((w, k) => { if (k) t.append(' '); const m = document.createElement('span'); m.className = 'lw'; m.setAttribute('aria-hidden', 'true'); const i = document.createElement('span'); i.className = 'lw__i'; i.textContent = w; m.append(i); t.append(m); });
    titles.append(t);
    const ul = document.createElement('ul'); ul.className = 'fxv__group';
    st.querySelectorAll('.wi__list li').forEach((li, k) => { const c = li.cloneNode(true); c.style.setProperty('--k', k); c.querySelectorAll('[data-lr]').forEach((x) => x.removeAttribute('data-lr')); ul.append(c); });
    groups.append(ul);
  });
  num.innerHTML = '<b>01</b> / 03';
  head.append(num, titles); view.append(head, groups); trav.append(fill, view);
  circ.setAttribute('aria-hidden', 'true'); document.body.append(circ, trav);   /* the circle is its own layer so its multiply reaches the page */
  document.documentElement.classList.add('has-trav');
  /* v288 phones (stacked layout, < 900px): the same story without the pinned stage — the statement holds (sticky) while a
     spacer after it gives the scroll for: circle arrives → swells into the ground → the three groups → the ground fades.
     The section 02 drawing sits by the price, where the circle sets off. */
  const phoneMQ = matchMedia('(max-width: 899px)');
  const po2 = wi.querySelector('.po2');
  if (po2) {   /* v300: the pricing's parts, in reading order, each with its turn (--gi) */
    po2.setAttribute('data-lr-gate', '');
    [...po2.querySelectorAll('.po2__head p, .po2__head h2, .po2__col, .po2__foot')].forEach((el, i) => { el.style.setProperty('--gi', i); if (el.hasAttribute('data-lr') || el.matches('h2')) el.style.setProperty('--lr-d', `${i * 110}ms`); });
  }
  const space = document.createElement('div'); space.className = 'ox__phspace'; space.setAttribute('aria-hidden', 'true'); intro.after(space);
  const placeOrb = () => {
    if (!phoneMQ.matches) { orb.style.removeProperty('top'); return; }
    const un = hero.querySelector('.un'), side = un && un.querySelector('.un__side');
    if (!un || !side) return;
    const ur = un.getBoundingClientRect(), sr = side.getBoundingClientRect(), d = orb.offsetHeight || 68;
    /* v299: under the buttons, left — in the row the picture's fit keeps free (shared with the WhatsApp button, right);
       only where even the smallest picture leaves no room (≈ 320 × 640) it sits beside the price */
    /* layout positions (offsetTop), not boxes: the copy may still be mid-entrance (translated) when this runs */
    const off = (el) => { let t = 0; for (let e = el; e && e !== un; e = e.offsetParent) t += e.offsetTop; return t; };
    const btns = [...side.querySelectorAll('.btn')], last = btns.length ? Math.max(...btns.map((b) => off(b) + b.offsetHeight)) : off(side) + side.offsetHeight;
    const under = last + 10, price = side.querySelector('.lp-price'), D = 88;   /* v310: larger */
    const short = under + D > un.clientHeight - 2 && !!price;
    orb.classList.toggle('un__orb--side', short);
    if (short) orb.style.top = `${Math.round(off(price) + price.offsetHeight - (orb.offsetHeight || 60))}px`;
    else orb.style.top = `${Math.round(under)}px`;   /* v313: right under the buttons — the last row of the centred block */
  };
  addEventListener('resize', placeOrb); addEventListener('load', placeOrb); setTimeout(placeOrb, 600);
  const B = 1200;                                    /* the circle's own box; it is placed and sized by transform */
  const lerp = (a, b, t) => a + (b - a) * t, clamp = (v) => Math.max(0, Math.min(1, v));
  const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  const ring = (el, grow) => { const r = el.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2, d: grow ? Math.hypot(r.width, r.height) * grow : r.width }; };
  let raf = 0, lastG = -1;
  const frame = () => {
    raf = 0;
    const S = window.resvesSEG;
    const phone = !desk.matches && phoneMQ.matches && hero.classList.contains('is-pinned') && !wi.classList.contains('is-pinned');
    const on = phone || (desk.matches && S && wi.classList.contains('is-pinned') && hero.classList.contains('is-pinned'));
    document.documentElement.classList.toggle('trav-phone', !!phone);
    if (phone) {   /* v309: phones read section 03 as ordinary scroll (no pinned scene): only the drawing's erase stays here */
      trav.style.visibility = 'hidden'; circ.style.visibility = 'hidden';
      ['trav-on', 'trav-past', 'trav-fade'].forEach((c) => document.documentElement.classList.remove(c));
      const unE = hero.querySelector('.sf-next.un');
      if (unE) unE.classList.remove('is-erased');   /* v810 phones: the drawing is drawn once and stays (it used to erase as the hero left) */
      return;
    }
    document.documentElement.classList.toggle('trav-ready', !!on);
    if (!on) { trav.style.visibility = 'hidden'; circ.style.visibility = 'hidden'; document.documentElement.classList.remove('trav-on'); const fl = document.querySelector('.ox-flyer'); if (fl) fl.style.opacity = ''; return; }
    const y = scrollY, vh = innerHeight, vw = innerWidth;
    const heroEnd = hero.getBoundingClientRect().top + y + hero.offsetHeight - vh;
    let Y1, Y2, G0, G1, G2, G3, GE, PAST;
    if (phone) {   /* v288: S0 = the statement has stuck at the top; the spacer below is the scene's length */
      const S0 = space.getBoundingClientRect().top + y - vh, Hs = space.offsetHeight;
      /* v292: the spacer pulls the next section up by one screen (margin-bottom −100svh), so the pricing starts rising at
         E while the ground fades — no empty screen after the features */
      /* v300: the pricing already sits at the top of the screen, under the view, when the last group ends (spacer
         margin −220svh); there the ground fades out on a timer (no scroll) and the pricing enters part by part */
      const P0 = po2 ? po2.getBoundingClientRect().top + y : S0 + Hs;
      Y1 = heroEnd - vh * 0.05; Y2 = S0; G0 = S0 + vh * 0.3; G1 = G0 + vh * 0.5; G2 = P0 - 2; G3 = P0 + vh;
      GE = G2; PAST = S0 + Hs + vh;   /* the statement stays stuck (hidden) to the end of its box, under the pricing */
      if (po2) po2.classList.toggle('gate-go', y >= G2);
    } else {
      const wiTop = wi.getBoundingClientRect().top + y, R = wi.offsetHeight - wi.querySelector('.wi__stage').offsetHeight;
      const d = S.s1 - S.s0;
      Y1 = heroEnd - vh * 0.05; Y2 = wiTop + R * S.s0 * 0.5; G0 = wiTop + R * S.s0; G1 = wiTop + R * (S.s0 + d * 0.2);
      G2 = wiTop + R * (S.a0 - 0.012); G3 = wiTop + R * (S.a0 + (S.a1 - S.a0) * 0.4);   /* v270: the ground fades while the pricing rises */
      GE = wiTop + R * (S.s1 - d * 0.06); PAST = wiTop + R + vh;
    }
    /* v264: section 02's picture no longer has a left frame to land in: it fades as it leaves its arch */
    const flyer = document.querySelector('.ox-flyer');
    if (flyer) flyer.style.opacity = (1 - clamp((y - heroEnd) / (vh * 0.35))).toFixed(3);
    /* v269: the statement's copy waits for the circle and rises in once it has arrived (again on every arrival) */
    const arrived = y >= Y2 - vh * 0.08 || (document.documentElement.classList.contains('inc-on') && wi.getBoundingClientRect().top < vh * 0.55);   /* v664: no circle to wait for — the copy rises as the section comes up */
    intro.classList.toggle('trav-in', arrived);
    if (arrived) intro.querySelectorAll('[data-lr]:not(.is-lr)').forEach((el) => el.classList.add('is-lr'));   /* never left waiting on a fast scroll */
    /* v271: leaving section 02 the drawing erases (the same strokes, backwards) before its circle sets off */
    const unEl = hero.querySelector('.sf-next.un');
    if (unEl) unEl.classList.toggle('is-erased', y >= heroEnd - vh * (phone ? 0.02 : 0.07));   /* v322: the strokes erase only just before the circle sets off (Y1 = −0.05vh) — no long 'circle without drawing' moment */   /* phones: section 02 is on screen only briefly */
    const drawn = hero.querySelector('.un.is-drawn');
    document.documentElement.classList.toggle('trav-past', y >= G1 && y < PAST);   /* the statement has been carried into the features: it stays gone */
    const active = drawn && y >= Y1 && y < G3;
    document.documentElement.classList.toggle('trav-on', !!active);
    if (!active) { trav.style.visibility = 'hidden'; circ.style.visibility = 'hidden'; return; }
    trav.style.visibility = 'visible'; circ.style.visibility = 'visible';
    let T;
    if (phone) {   /* the statement's own copy (the sticky box is a whole screen): the circle around its lines.
                      v303: from layout offsets + the scroll position only — the copy's rise (transforms) no longer
                      moves the circle, so it holds still instead of trembling */
      let t = 1e9, b = -1e9, w = 0;
      [...intro.children].forEach((k) => { if (!k.offsetHeight) return; t = Math.min(t, k.offsetTop); b = Math.max(b, k.offsetTop + k.offsetHeight); w = Math.max(w, k.offsetWidth); });
      const introTop = Math.max(0, space.getBoundingClientRect().top - intro.offsetHeight);   /* where the statement sits: from the spacer under it (never transformed) */
      T = { x: vw / 2, y: Math.round(introTop + (t + b) / 2), d: Math.round(Math.min(Math.hypot(w, b - t) * 0.92, vw * 1.08)) };
    } else { T = ring(intro, 0.8); T.d = Math.min(T.d, vh * 0.9); }   /* v279: never taller than the screen */
    const O = ring(orb);   /* v279: never taller than the screen */
    const F = { x: vw / 2, y: vh / 2, d: Math.hypot(vw, vh) * 1.04 };
    let c, fo = 0, vo = 0, co = 1;
    if (y < Y2) { const k = ease(clamp((y - Y1) / (Y2 - Y1))); c = { x: lerp(O.x, T.x, k), y: lerp(O.y, T.y, k), d: lerp(O.d, T.d, k) }; }
    else if (y < G0) c = T;
    else if (y < G1) { const k = ease(clamp((y - G0) / (G1 - G0))); c = { x: lerp(T.x, F.x, k), y: lerp(T.y, F.y, k), d: lerp(T.d, F.d, k) }; fo = clamp((k - 0.6) / 0.35); vo = clamp((k - 0.85) / 0.15); }
    else if (y < G2) { c = F; fo = 1; vo = 1; }
    else if (phone) { c = F; fo = 0; vo = 0; co = 0; }   /* v300: the fade itself is a transition (.trav-fade) */
    else { const k = ease(clamp((y - G2) / (G3 - G2))); c = F; fo = clamp(1 - k); vo = clamp(1 - k * 2.5); co = clamp(1 - k); }   /* v270: the ground simply fades; the pricing rises right after */
    document.documentElement.classList.toggle('trav-fade', !!phone && y >= G2);
    circ.style.transform = `translate3d(${(c.x - B / 2).toFixed(1)}px, ${(c.y - B / 2).toFixed(1)}px, 0) scale(${(c.d / B).toFixed(4)})`;
    fill.style.opacity = fo.toFixed(3);
    circ.style.opacity = co.toFixed(3);
    view.style.opacity = vo.toFixed(3);
    view.classList.toggle('is-on', vo > 0.5);
    /* v275: no group is current until the view is actually visible, so group 01 plays its entrance too */
    const g = vo <= 0.5 ? -1 : y < G1 ? 0 : Math.min(2, Math.floor(3 * clamp((y - G1) / (GE - G1))));
    if (g !== lastG) {
      lastG = g;
      if (g >= 0) num.innerHTML = `<b>${String(g + 1).padStart(2, '0')}</b> / 03`;
      [...titles.children].forEach((t, i) => {
        if (t.classList.contains('is-current') && i !== g) { t.classList.add('is-out'); clearTimeout(t._out); t._out = setTimeout(() => t.classList.remove('is-out'), 700); }
        if (i === g) { clearTimeout(t._out); t.classList.remove('is-out'); }
        t.classList.toggle('is-current', i === g);
      });
      [...groups.children].forEach((u, i) => u.classList.toggle('is-current', i === g));
    }
  };
  const kick = () => { if (!raf) raf = requestAnimationFrame(frame); };
  addEventListener('scroll', kick, { passive: true });
  addEventListener('resize', kick);
  frame();
})();


/* ---------- v306 Phones: a section loads as a whole, not element by element ----------
   On a phone, the moment a section comes in (one scroll is enough), all its parts start from the top and enter in
   order on a timer — label, title (line by line), text, cards, list, form… — instead of each part waiting until it is
   itself on screen. Scrolling back above the section resets it, so it plays again next time. Pricing (v300) and
   Location (v287) already work this way; this covers community, FAQ, the quote section and the footer. */
(() => {
  if (innerWidth >= 900 || matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) return;
  const secs = [...new Set(document.querySelectorAll('main .wi .ox__intro, main .wi .po2, main #community, main #faq, main .fq, main #quote, footer .fe__invite, footer .fe__foot'))];   /* v309: + the statement and the pricing */
  const PARTS = ['.label', 'h2', 'p', '.btn', '.tm__rating', '.tm__track', '.tm__nav', '.faq__item', 'ul.qm__alt > li', '.qm__form',
                 '.fe__brand', '.fe__col', '.fe__contact > *', '.fe__pills', '.fe__legal > *', '.fe__actions > *'].join(',');
  secs.forEach((sec) => {
    if (sec.hasAttribute('data-lr-gate')) return;   /* the pricing keeps its own parts and turns (v300/v302) */
    const all = [...sec.querySelectorAll(PARTS)].filter((el) => !el.closest('.fxv, .fe__word, [aria-hidden="true"], .visually-hidden, .fe__photo') && el.offsetParent !== null);
    const parts = all.filter((el) => !all.some((o) => o !== el && o.contains(el)));
    if (!parts.length) return;
    sec.setAttribute('data-lr-gate', '');
    parts.forEach((el, i) => {
      const k = Math.min(i, 12);
      el.style.setProperty('--gi', k); el.classList.add('ph-part');
      [el, ...el.querySelectorAll('[data-lr]')].forEach((x) => { if (x.hasAttribute('data-lr')) x.style.setProperty('--lr-d', `${k * 110}ms`); });
    });
  });
  const io = new IntersectionObserver((es) => es.forEach((e) => {
    if (e.isIntersecting) e.target.classList.add('gate-go');
    else if (e.boundingClientRect.top > 0) e.target.classList.remove('gate-go');   /* back above it: ready to play again */
  }), { rootMargin: '0px 0px -12% 0px' });
  secs.forEach((sec) => sec.hasAttribute('data-lr-gate') && io.observe(sec));
  /* v309: the fifteen features, one under another: each group title and each item comes in as it reaches the screen
     (its icon draws, its circle grows, its line rises) — ordinary scroll, one by one */
  const items = [...document.querySelectorAll('.wi .ox > .ox__stage:not(.ox__intro) :is(.ox__num, .wi__h, .wi__list > li)')];
  items.forEach((el) => el.classList.add('ph-item'));
  const io2 = new IntersectionObserver((es) => es.forEach((e) => {
    if (e.isIntersecting) e.target.classList.add('is-in');
    else if (e.boundingClientRect.top > 0) e.target.classList.remove('is-in');
  }), { rootMargin: '0px 0px -8% 0px' });
  items.forEach((el) => io2.observe(el));
})();


/* ---------- v315 Office cards: a size bar (this office's m² against the largest) — read from the cards' own figures ---------- */
(() => {
  const cols = [...document.querySelectorAll('.po2__col')];
  const area = (c) => parseFloat(((c.querySelector('.po2__fig') || {}).textContent || '').replace(',', '.'));
  const max = Math.max(0, ...cols.map(area).filter((n) => n > 0));
  if (!max) return;
  cols.forEach((c) => { const n = area(c); if (n > 0) c.style.setProperty('--size', `${(n / max * 100).toFixed(1)}%`); else c.classList.add('po2__col--nosize'); });
})();

/* ---------- v323 Footer hours: "Team in now" while the team is on site (Mon–Fri 9:00–18:00, Lisbon time) ---------- */
(() => {
  const pills = [...document.querySelectorAll('[data-team-now]')];
  if (!pills.length || !window.Intl) return;
  const check = () => {
    let on = false;
    try {
      const p = Object.fromEntries(new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Lisbon', weekday: 'short', hour: '2-digit', minute: '2-digit', hour12: false }).formatToParts(new Date()).map((x) => [x.type, x.value]));
      const mins = (+p.hour % 24) * 60 + +p.minute;
      on = !['Sat', 'Sun'].includes(p.weekday) && mins >= 9 * 60 && mins < 18 * 60;
    } catch (e) {}
    pills.forEach((el) => { el.hidden = !on; });
  };
  check(); setInterval(check, 60000);
})();

/* v327 Features page (after two26.studio): statement words fill with the scroll, stickers land; the ribbon slides;
   a path is drawn through every feature as the reader goes down; questions open as chat bubbles. Without JS or with
   reduced motion everything is simply there. */
(() => {
  const fs = document.querySelector('.fs'), fp = document.querySelector('.fp'), rb = document.querySelector('[data-rb]'), qa = document.querySelector('[data-qa]');
  if (qa) qa.addEventListener('click', (ev) => {
    const b = ev.target.closest('.qa__btn'); if (!b) return;
    const open = b.getAttribute('aria-expanded') === 'true';
    qa.querySelectorAll('.qa__btn').forEach((x) => { x.setAttribute('aria-expanded', 'false'); document.getElementById(x.getAttribute('aria-controls')).hidden = true; });
    if (!open) { b.setAttribute('aria-expanded', 'true'); document.getElementById(b.getAttribute('aria-controls')).hidden = false; }
  });
  if (!fs && !fp && !rb) return;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const clamp = (v) => Math.max(0, Math.min(1, v));
  let words = [], stks = [], rows = [], line = null, len = 0, track = null, lastOn = -1, marks = [];
  if (fs) { fs.classList.add('is-armed'); words = [...fs.querySelectorAll('.fs__w')]; stks = [...fs.querySelectorAll('.fs__stk')]; }
  const build = () => {   /* v329: like a metro line — down from each icon, across in the gap between rows, down into the next icon;
                              it never crosses a title (the icons sit in their own column) */
    if (!fp) return;
    const tr = track.getBoundingClientRect(), phone = innerWidth < 900, R = 36;
    const firstIc = fp.querySelector('.fp__icon').getBoundingClientRect(), phoneX = firstIc.left + firstIc.width / 2 - tr.left;
    const items = rows.map((r) => {
      const box = r.getBoundingClientRect(), a = (r.querySelector('.fp__icon') || r.querySelector('.fp__chip')).getBoundingClientRect();
      return { x: phone ? phoneX : a.left + a.width / 2 - tr.left, y: a.top + a.height / 2 - tr.top, top: box.top - tr.top, bottom: box.bottom - tr.top };
    });
    const f = (v) => v.toFixed(1);
    let d = `M${f(items[0].x)} 0 V${f(items[0].y)}`;
    for (let i = 1; i <= items.length; i++) {
      const a = items[i - 1], b = items[i] || { x: a.x, y: tr.height, top: tr.height };
      const gy = (a.bottom + b.top) / 2, dx = b.x - a.x;
      if (Math.abs(dx) < 2) { d += ` V${f(b.y)}`; continue; }
      const r = Math.min(R, Math.abs(dx) / 2, (gy - a.y) - 2, (b.y - gy) - 2), s = Math.sign(dx);
      d += ` V${f(gy - r)} Q${f(a.x)} ${f(gy)} ${f(a.x + s * r)} ${f(gy)} H${f(b.x - s * r)} Q${f(b.x)} ${f(gy)} ${f(b.x)} ${f(gy + r)} V${f(b.y)}`;
    }
    line.setAttribute('d', d); len = line.getTotalLength();
    line.style.strokeDasharray = `${len} ${len}`;
    /* v361: the length of line at each row's icon (the path only goes down, so search on y) — a row shows exactly while
       the drawn line has reached it, in both scroll directions */
    marks = items.map((it) => { let lo = 0, hi = len; for (let k = 0; k < 22; k++) { const m = (lo + hi) / 2; if (line.getPointAtLength(m).y < it.y) lo = m; else hi = m; } return hi; });
  };
  if (fp) {
    track = fp.querySelector('.fp__track'); line = fp.querySelector('.fp__line'); rows = [...fp.querySelectorAll('.fp__row, .fp__group')];
    fp.classList.add('is-armed'); build();
    if ('ResizeObserver' in window) new ResizeObserver(() => { build(); tick(); }).observe(track);
  }
  let queued = false;
  const tick = () => {
    queued = false; const vh = innerHeight;
    if (fs) {
      const r = fs.getBoundingClientRect();   /* v341: progress through the pinned run (section height − one screen) */
      const p = clamp(-r.top / Math.max(1, r.height - vh) * 1.12);
      const on = Math.round(p * words.length);
      if (on !== lastOn) { words.forEach((w, i) => w.classList.toggle('is-on', i < on)); lastOn = on; }
      stks.forEach((s, i) => s.classList.toggle('is-on', p > 0.18 + i * 0.22));
    }
    /* v457: the path is no longer tied to the scroll position — see the time-driven loop below */
    if (rb) rb.setAttribute('startOffset', `${(-((scrollY * 0.04) % 50)).toFixed(2)}%`);
  };
  addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(tick); } }, { passive: true });
  addEventListener('load', () => { build(); tick(); });
  /* v457 every feature: once the section is reached the path draws itself slowly, on its own clock; scrolling down
     speeds it up, scrolling up slows it (it never runs backwards). Rows come in as the line reaches their icon. */
  if (fp) {
    let drawn = 0, started = false, lastT = 0, lastY = scrollY, boost = 0;
    const BASE = 850;                       /* v465: px of path per second (a row ≈ 1600px of path → ≈ one feature every 2 s) */
    const loop = (t) => {
      if (!len) { requestAnimationFrame(loop); return; }
      const dt = lastT ? Math.min(0.05, (t - lastT) / 1000) : 0; lastT = t;
      const dy = scrollY - lastY; lastY = scrollY;
      boost = boost * 0.9 + (dy > 0 ? dy * 2.2 : 0);           /* scrolling down pushes it along */
      let mult = dy < 0 ? 0.35 : 1;                              /* scrolling up holds it back */
      const tip = track.getBoundingClientRect().top + (line.getPointAtLength(Math.min(drawn, len)).y || 0);
      if (tip > innerHeight * 1.35) mult *= 0.4;                 /* well ahead of the reader: ease off */
      drawn = Math.min(len, drawn + (BASE * mult) * dt + boost * dt * 8);
      line.style.strokeDashoffset = (len - drawn).toFixed(1);
      rows.forEach((row, i) => { if (!row.classList.contains('is-on') && drawn >= (marks[i] ?? 0) - 8) row.classList.add('is-on'); });
      if (drawn < len) requestAnimationFrame(loop);
    };
    const go = () => { if (started) return; started = true; lastY = scrollY; drawn = Math.max(drawn, (marks[0] ?? 0) - 4); requestAnimationFrame(loop); };   /* the first stop shows at once */
    if ('IntersectionObserver' in window) { const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { go(); io.disconnect(); } }), { rootMargin: '0px 0px -12% 0px' }); io.observe(track); }
    else go();
  }
  tick();
})();

/* v334 page tone on pages without the photo hero (Features): the main tone code sits after the hero's early return,
   so it never ran here — the ground stayed paper at the footer. Same grounds, same seams, same header flip. */
(() => {
  if (document.querySelector('[data-sf-hero]')) return;
  const header = document.querySelector('[data-lp-header]'); if (!header) return;
  const clamp = (v) => Math.max(0, Math.min(1, v)), smooth = (t) => t * t * (3 - 2 * t);
  const hex = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  const rgbOf = (tok) => { const h = hex(tok); return [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)); };
  const TONE_TOKEN = { paper: '--color-bg', light: '--color-bg-light', soft: '--color-bg-soft', linen: '--color-bg-alt', sage: '--color-bg-sage', moss: '--color-bg-moss', dark: '--color-scrim', deep: '--color-surface-darkest' };
  const TONES = [...document.querySelectorAll('main > [data-tone], footer[data-tone]')]
    .filter((el, i, all) => !all.some((o) => o !== el && o.contains(el)))
    .map((el) => [el, rgbOf(el.matches('.fe--clean, .tm--dark:not(.tm--light), .mb--dark, .qm:not(.ct-book)') ? '--color-surface-darkest' : (TONE_TOKEN[el.dataset.tone] || '--color-bg'))]);
  if (!TONES.length) return;
  const toned = TONES.map(([el]) => el), fpEl = document.querySelector('.fp');
  /* v498 About panels: while the three held panels pass, the page ground walks their own soft tones (blending over the
     last part of each step), so the ground stays one seamless colour with the sections around */
  const apx = document.querySelector('[data-apx]'), apxRow = apx && TONES.find(([el]) => el === apx);
  const APX = ['--linho-50', '--sage-100', '--linho-100'].map(rgbOf);
  const apxLive = matchMedia('(min-width: 768px) and (prefers-reduced-motion: no-preference)');
  /* v659 The space · Every feature: each of the three sets has its own ground (soft green · warm sand · light sage); the
     page ground (and the header) blends to it over 0.7 s when the set changes */
  const fzS = document.querySelector('[data-fz]'), fzRow = fzS && TONES.find(([el]) => el === fzS);
  const FZ = ['--color-bg-moss', '--linho-100', '--sage-100'].map(rgbOf);
  let fzFrom = null, fzTo = null, fzT0 = 0;
  const top = (el) => el.getBoundingClientRect().top + scrollY;
  let last = '', queued = false;
  const render = () => {
    queued = false;
    if (fzRow) {
      const want = fzS.classList.contains('is-live') ? FZ[Math.min(FZ.length - 1, +(fzS.dataset.fzStep || 0))] : FZ[0];
      if (want !== fzTo) { fzFrom = fzRow[1].slice(); fzTo = want; fzT0 = performance.now(); }
      const t = smooth(clamp((performance.now() - fzT0) / 700));
      fzRow[1] = fzFrom.map((c, n) => Math.round(c + (fzTo[n] - c) * t));
      if (t < 1 && !queued) { queued = true; requestAnimationFrame(render); }
    }
    if (apxRow && apxLive.matches) {
      const span = Math.max(1, apx.offsetHeight - innerHeight), u = clamp(-apx.getBoundingClientRect().top / span) * APX.length;
      const k = Math.min(APX.length - 1, Math.floor(u)), f = u - k, b = 0.22;
      const t = k < APX.length - 1 ? smooth(clamp((f - (1 - b)) / b)) : 0, nx = APX[Math.min(APX.length - 1, k + 1)];
      apxRow[1] = APX[k].map((c, n) => Math.round(c + (nx[n] - c) * t));
    }
    let col = TONES[0][1];
    for (let i = 0; i < TONES.length; i++) {
      const next = TONES[i + 1];
      if (!next) { col = TONES[i][1]; break; }
      const nTop = top(next[0]);
      const isFoot = next[0].matches('footer, .fe') && (!next[0].matches('.fe--clean') || !!next[0].querySelector('.fe__photo')) && innerWidth > 767;   /* v872 phones: the final call is a card — the ground turns green as it comes in */
      /* 2026-12-24 (review): on phones the green began while the section above (About's logos) was still the
         content on screen; there it now turns only once the closing card is well into view */
      const footPhone = !isFoot && innerWidth <= 767 && next[0].matches('footer, .fe');
      const at = isFoot ? scrollY + header.offsetHeight : scrollY + innerHeight * (footPhone ? 0.3 : 0.55);   /* v340: the offices' soft seam — the ground turns over half a screen, centred mid-view */
      if (at < nTop) {
        const bl = isFoot ? header.offsetHeight : innerHeight * (footPhone ? 0.25 : 0.5);
        const t = smooth(clamp((at - (nTop - bl)) / bl));
        col = TONES[i][1].map((c, k) => Math.round(c + (next[1][k] - c) * t));
        break;
      }
    }
    const v = `rgb(${col[0]} ${col[1]} ${col[2]})`;   // check-tokens: allow — a blend of two token colours
    if (v !== last && (window.__rvToneStep || (window.__rvToneStep = (() => { let prev = null; return (col, tones) => { const exact = tones.some((r) => r[1][0] === col[0] && r[1][1] === col[1] && r[1][2] === col[2]); if (prev && !exact && Math.max(Math.abs(col[0] - prev[0]), Math.abs(col[1] - prev[1]), Math.abs(col[2] - prev[2])) < 2) return false; prev = col.slice(); return true; }; })()))(col, TONES)) { last = v; document.body.style.backgroundColor = v; header.style.setProperty('--tone', v); if (fpEl) fpEl.style.setProperty('--fp-ground', v); }   /* the icons' masks follow the ground */
    const lineV = header.offsetHeight;
    let tone = 'paper';
    for (const el of toned) {
      const line = el.matches('footer, .fe') ? (!el.matches('.fe--clean') || el.querySelector('.fe__photo') ? lineV : innerHeight * 0.45) : lineV;
      if (el.getBoundingClientRect().top <= line) tone = el.dataset.tone;
    }
    if (document.body.dataset.tone !== tone) document.body.dataset.tone = tone;
  };
  const queue = () => { if (!queued) { queued = true; requestAnimationFrame(render); } };
  addEventListener('scroll', queue, { passive: true }); addEventListener('resize', queue); addEventListener('load', queue);
  render();
})();

/* v335 Features map: the walks list drives the map — the chosen walk's landmark gets .is-on (its dashed route walks
   on the map). As the section arrives the icons draw in order and the walks play in turn, until the visitor picks one. */
(() => {
  const ct = document.querySelector('.ct--walk'); if (!ct) return;
  const rows = [...ct.querySelectorAll('[data-walk]')]; if (!rows.length) return;
  const lms = [...ct.querySelectorAll('.nm__lm[data-lm]')];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let i = 0, timer = 0, user = false;
  const pick = (k) => {
    i = k; const id = rows[k].dataset.walk;
    rows.forEach((r, n) => r.setAttribute('aria-pressed', n === k ? 'true' : 'false'));
    lms.forEach((l) => l.classList.toggle('is-on', l.dataset.lm === id));
  };
  const stop = () => { user = true; clearInterval(timer); };
  rows.forEach((r, k) => {
    r.addEventListener('click', (e) => { e.stopPropagation(); stop(); pick(k); });   /* the map clears its landmarks on clicks outside it (v135) */
    r.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') { stop(); pick(k); } });
    r.addEventListener('focus', () => { stop(); pick(k); });
  });
  lms.forEach((l) => l.addEventListener('click', () => { const k = rows.findIndex((r) => r.dataset.walk === l.dataset.lm); if (k >= 0) { stop(); pick(k); } }));
  if (reduce) { pick(0); return; }
  ct.classList.add('is-armed');
  new IntersectionObserver(([e], io) => {
    if (!e.isIntersecting) return;
    io.disconnect(); ct.classList.add('is-in');
    setTimeout(() => { if (user) return; pick(0); timer = setInterval(() => { if (!user) pick((i + 1) % rows.length); }, 3200); }, 1100);
  }, { threshold: 0.35 }).observe(ct);
})();

/* v345 About: the big word's letters rise with the scroll; each stacked panel's title and list come in when it does */
(() => {
  const word = document.querySelector('[data-ai-word]'), apn = document.querySelector('.apn');
  if (!word && !apn) return;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  if (apn) {
    apn.classList.add('is-armed');
    apn.querySelectorAll('.apn__list').forEach((ul) => [...ul.children].forEach((li, n) => li.style.setProperty('--n', n)));
    /* v498: on wider screens the panels are held in one screen and switched by the scroll (below); here only phones */
    if (!matchMedia('(min-width: 768px)').matches) {
      const io = new IntersectionObserver((es) => es.forEach((e) => e.target.classList.toggle('is-in', e.isIntersecting)), { rootMargin: '0px 0px -12% 0px' });
      apn.querySelectorAll('.apn__card').forEach((c) => io.observe(c));
    }
  }
  if (word) {
    word.classList.add('is-armed');
    const n = word.querySelectorAll('.lt').length;
    let q = false;
    const tick = () => {
      q = false; const r = word.getBoundingClientRect();
      const p = Math.max(0, Math.min(1, (innerHeight * 0.95 - r.top) / (innerHeight * 0.55)));
      word.style.setProperty('--p', (p * n / 14).toFixed(3));
    };
    addEventListener('scroll', () => { if (!q) { q = true; requestAnimationFrame(tick); } }, { passive: true });
    tick();
  }
})();

/* v345 the reviews carousel on pages without the photo hero (About): the main code sits after the hero's early return.
   Same code, copied verbatim, run only there. */
(() => {
  if (document.querySelector('[data-sf-hero]')) return;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const tm = document.querySelector('[data-tm]');
  if (tm) {
    const cards = [...tm.querySelectorAll('[data-tc]')];
    const count = tm.querySelector('[data-tm-count]');
    const n = cards.length;
    let cur = 0, t0 = performance.now(), held = 0, hold = false, seen = false;
    /* v247: from 900px all three reviews sit side by side — no slide, no auto-advance, none hidden */
    const allOn = () => matchMedia('(min-width: 900px)').matches && !!tm.closest('.tm--light');
    const place = () => cards.forEach((c, k) => {
      let d = ((k - cur) % n + n) % n; if (d > n / 2) d -= n;
      c.dataset.pos = String(d);
      c.setAttribute('aria-hidden', String(d !== 0 && !allOn()));
      c.style.setProperty('--tp', '0');
    }) || shift();
    /* v99 floating carousel (offices): the track slides so the current card leads, without running past the last one */
    const track = tm.querySelector('.tm__track');
    const floating = !!tm.closest('.tm--dark');
    const shift = () => {
      if (!floating) return;
      const per = allOn() ? n : matchMedia('(min-width: 900px)').matches ? 2.35 : 1;
      track.style.setProperty('--tm-shift', String(Math.max(0, Math.min(cur, n - per))));
    };
    const go = (k) => { cur = (k + n) % n; place(); count.textContent = String(cur + 1).padStart(2, '0'); t0 = performance.now(); held = 0; };
    place();
    tm.querySelector('[data-tm-prev]').addEventListener('click', () => go(cur - 1));
    tm.querySelector('[data-tm-next]').addEventListener('click', () => go(cur + 1));
    tm.addEventListener('keydown', (e) => { if (e.key === 'ArrowRight') go(cur + 1); if (e.key === 'ArrowLeft') go(cur - 1); });
    const pause = (on) => { const now = performance.now(); if (on && !hold) held += now - t0; if (!on && hold) t0 = now; hold = on; };
    tm.addEventListener('pointerenter', () => pause(true)); tm.addEventListener('pointerleave', () => pause(false));
    tm.addEventListener('focusin', () => pause(true)); tm.addEventListener('focusout', () => pause(false));
    /* the progress loop runs only while the carousel is on screen (it ran every frame for the whole visit) */
    let raf = 0;
    const loop = (now) => {
      raf = 0;
      if (!seen || document.hidden) return;
      if (!hold && !allOn()) {
        const prog = Math.min(1, (held + now - t0) / 7000);
        cards[cur].style.setProperty('--tp', prog.toFixed(4));
        if (prog >= 1) go(cur + 1);
      }
      raf = requestAnimationFrame(loop);
    };
    const run = () => { if (!reduce && !raf && seen && !document.hidden) raf = requestAnimationFrame(loop); };
    new IntersectionObserver(([e]) => { seen = e.isIntersecting; if (seen) { t0 = performance.now() - held; run(); } }, { threshold: 0.3 }).observe(floating ? track : tm);
    if (floating) {
      cards.forEach((c, k) => c.addEventListener('click', () => { if (k !== cur) go(k); }));      /* a peeking card comes forward */
      let x0 = null;                                                                               /* swipe */
      track.addEventListener('pointerdown', (e) => { x0 = e.clientX; });
      track.addEventListener('pointerup', (e) => { if (x0 === null) return; const dx = e.clientX - x0; x0 = null; if (Math.abs(dx) > 40) go(cur + (dx < 0 ? 1 : -1)); });
      track.addEventListener('pointercancel', () => { x0 = null; });
      addEventListener('resize', shift);
    }
    document.addEventListener('visibilitychange', () => { if (!document.hidden) { t0 = performance.now() - held; run(); } });
  }
})();

/* v346 About: the hero arch's photos crossfade; the numbers count up once when they come in */
(() => {
  const arch = document.querySelector('[data-ah-slides]'), nums = [...document.querySelectorAll('[data-count]')];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (arch && !reduce) {
    const ss = [...arch.querySelectorAll('.ah__s')]; let k = 0;
    ss.slice(1).forEach((im) => { im.loading = 'eager'; });
    setInterval(() => { if (document.hidden) return; ss[k].classList.remove('is-on'); k = (k + 1) % ss.length; ss[k].classList.add('is-on'); }, 4200);
  }
  if (!nums.length || reduce || !('IntersectionObserver' in window)) return;
  const fmt = (v, el) => { const d = +el.dataset.dec; const s = v.toFixed(d); return el.dataset.count.includes(',') ? s.replace('.', ',') : s; };
  nums.forEach((el) => {
    const to = parseFloat(el.dataset.count.replace(',', '.')), from = to >= 1000 ? to - 19 : 0;
    el.textContent = fmt(from, el);
    const io = new IntersectionObserver(([e]) => {
      if (!e.isIntersecting) return; io.disconnect();
      const t0 = performance.now(), dur = 1400;
      const step = (now) => { const p = Math.min(1, (now - t0) / dur), q = 1 - Math.pow(1 - p, 3);
        el.textContent = fmt(from + (to - from) * q, el); if (p < 1) requestAnimationFrame(step); else el.textContent = el.dataset.count; };
      requestAnimationFrame(step);
    }, { threshold: 0.6 });
    io.observe(el);
  });
})();

/* v348 Memberships: the hero photos drift a little with the scroll; the split headline's photos open as it crosses the
   screen; the plan cards rise in as they come */
(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const par = [...document.querySelectorAll('[data-mh-par]')], msp = document.querySelector('.msp'), grid = document.querySelector('.msc__grid');
  if (grid && 'IntersectionObserver' in window) {
    grid.classList.add('is-armed');
    const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -12% 0px' });
    grid.querySelectorAll('.msc').forEach((c) => io.observe(c));
  }
  if (!par.length && !msp) return;
  if (msp) msp.classList.add('is-armed');
  let q = false;
  const tick = () => {
    q = false; const vh = innerHeight;
    par.forEach((el) => { el.style.translate = `0 ${(scrollY * +el.dataset.mhPar).toFixed(1)}px`; });
    if (msp) { const r = msp.getBoundingClientRect(); msp.style.setProperty('--p', Math.max(0, Math.min(1, (vh * 0.9 - r.top) / (vh * 0.7))).toFixed(3)); }
  };
  addEventListener('scroll', () => { if (!q) { q = true; requestAnimationFrame(tick); } }, { passive: true });
  tick();
})();

/* v362 About hero: the isometric room assembles on load (pieces drop in, back to front), floats and follows the pointer
   a little while idle, and comes apart while the hero is pinned — each piece flies out along its own vector. */
(() => {
  const hero = document.querySelector('[data-ah2]'); if (!hero) return;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  hero.classList.add('is-armed');
  const ps = [...hero.querySelectorAll('.iso-p')].map((el, i) => ({ el, i, dx: +el.dataset.dx, dy: +el.dataset.dy, r: +el.dataset.r, z: +el.dataset.depth, ph: i * 1.7 }));
  const copy = hero.querySelector('.ah2__copy');
  const t0 = performance.now(); let mx = 0, my = 0, tx = 0, ty = 0, on = true, raf = 0;
  const clamp = (v) => Math.max(0, Math.min(1, v)), eIn = (t) => t * t * t, eOut = (t) => 1 - Math.pow(1 - t, 3);
  addEventListener('pointermove', (e) => { mx = e.clientX / innerWidth - 0.5; my = e.clientY / innerHeight - 0.5; }, { passive: true });
  new IntersectionObserver(([e]) => { on = e.isIntersecting; if (on && !raf) raf = requestAnimationFrame(frame); }).observe(hero);
  function frame(now) {
    raf = 0; if (!on) return;
    const t = (now - t0) / 1000, run = hero.offsetHeight - innerHeight;
    const p = clamp(-hero.getBoundingClientRect().top / Math.max(1, run));
    tx += (mx - tx) * 0.06; ty += (my - ty) * 0.06;
    ps.forEach((q) => {
      const a = eOut(clamp((t - 0.15 - q.i * 0.07) / 0.8));                    // assemble: drop in back to front
      const s = eIn(clamp((p - 0.05 - (q.i % 5) * 0.03) / 0.75));              // scatter with the scroll
      const fl = Math.sin(t * 1.1 + q.ph) * 2.2 * q.z * (1 - s);               // idle float, deeper pieces more
      const x = q.dx * s + tx * 14 * q.z, y = q.dy * s + fl + ty * 10 * q.z - (1 - a) * 90;
      q.el.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) rotate(${(q.r * s).toFixed(2)}deg)`;
      q.el.style.opacity = (a * (1 - clamp((s - (q.dy > 0 ? 0.2 : 0.5)) / 0.45))).toFixed(3);   /* pieces heading down fade sooner (they would cross the headline) */
    });
    if (copy) { copy.style.transform = `translateY(${(-p * 40).toFixed(1)}px)`; }
    raf = requestAnimationFrame(frame);
  }
  raf = requestAnimationFrame(frame);
})();

/* v365 Features floors: on hover (or keyboard focus) a card's photo turns into its video; it pauses when you leave */
(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !matchMedia('(hover: hover)').matches) return;
  document.querySelectorAll('.wk__card').forEach((card) => {
    const v = card.querySelector('[data-wk-vid]'); if (!v) return;
    const on = () => { v.preload = 'auto'; const p = v.play(); card.classList.add('is-playing'); if (p) p.catch(() => card.classList.remove('is-playing')); };
    const off = () => { card.classList.remove('is-playing'); setTimeout(() => { if (!card.classList.contains('is-playing')) v.pause(); }, 500); };
    card.addEventListener('pointerenter', on); card.addEventListener('pointerleave', off);
    card.addEventListener('focusin', on); card.addEventListener('focusout', off);
  });
})();

/* v399 Features floors on touch screens (no hover): the card's video plays while the card is well in view, pauses
   when it leaves; skipped on reduced motion or data saver */
(() => {
  if (matchMedia('(hover: hover)').matches || matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) return;
  if (navigator.connection && navigator.connection.saveData) return;
  const io = new IntersectionObserver((es) => es.forEach((e) => {
    const card = e.target, v = card.querySelector('[data-wk-vid]'); if (!v) return;
    if (e.isIntersecting) { v.preload = 'auto'; const p = v.play(); card.classList.add('is-playing'); if (p) p.catch(() => card.classList.remove('is-playing')); }
    else { card.classList.remove('is-playing'); v.pause(); }
  }), { threshold: 0.6 });
  document.querySelectorAll('.wk__card').forEach((c) => io.observe(c));
})();

/* v370 Memberships hero: the last word turns every 2.4 s; the film sits on its slot in the first line and opens to the
   full screen as the pinned hero scrolls (the copy fades back); reduced motion: no film, the first word only. */
(() => {
  const hero = document.querySelector('[data-mj]'); if (!hero) return;
  const ws = [...hero.querySelectorAll('.mj__w')];
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) {   /* v399: the film's loop stops too (its poster stays) */
    const fv = hero.querySelector('.mj__film video'); if (fv) { fv.removeAttribute('autoplay'); fv.pause(); }
    return;
  }
  let k = 0;
  /* v817: the word box takes the width of the word on show, so the film + word row stays centred and the film glides
     as the plan name changes */
  const stk = hero.querySelector('.mj__stk');
  const fitStk = () => {   /* v819: one fixed width — the longest plan name — so the film never moves when the word changes */
    if (!stk) return; if (innerWidth < 768) { stk.style.width = ''; return; }
    let m = 0; ws.forEach((w) => { const r = document.createRange(); r.selectNodeContents(w); m = Math.max(m, r.getBoundingClientRect().width); });
    stk.style.width = `${Math.ceil(m + 4)}px`; requestAnimationFrame(() => dispatchEvent(new Event('scroll')));
  };
  setInterval(() => { if (document.hidden) return; const a = ws[k]; a.classList.remove('is-on'); a.classList.add('is-out'); setTimeout(() => a.classList.remove('is-out'), 700);
    k = (k + 1) % ws.length; ws[k].classList.add('is-on'); }, 2400);
  addEventListener('resize', fitStk); if (document.fonts) document.fonts.ready.then(fitStk); setTimeout(fitStk, 300);
  hero.classList.add('is-armed');
  /* v403: the film title split into masked words (the offices' heading reveal), the accent span kept */
  const ot = hero.querySelector('.mj__otitle');
  if (ot && !ot.dataset.split) {
    ot.dataset.split = '1'; ot.setAttribute('aria-label', ot.textContent.replace(/\s+/g, ' ').trim());
    let i = 0;
    const wrapWords = (node) => [...node.childNodes].forEach((n) => {
      if (n.nodeType === 3) {
        const frag = document.createDocumentFragment();
        n.textContent.split(/(\s+)/).forEach((t) => {
          if (!t) return;
          if (/^\s+$/.test(t)) { frag.append(' '); return; }
          const o = document.createElement('span'); o.className = 'mo-w'; o.setAttribute('aria-hidden', 'true');
          const w = document.createElement('span'); w.className = 'mo-w__i'; w.style.setProperty('--i', i++); w.textContent = t; o.append(w); frag.append(o);
        });
        n.replaceWith(frag);
      } else if (n.nodeType === 1) wrapWords(n);
    });
    wrapWords(ot);
    ot.parentElement.style.setProperty('--n', i);
  }
  const pin = hero.querySelector('.mj__pin'), slot = hero.querySelector('[data-mj-slot]'), film = hero.querySelector('[data-mj-film]'), wrap = hero.querySelector('.mj__wrap'), tickEl = hero.querySelector('.mj__tick');
  const clamp = (v) => Math.max(0, Math.min(1, v)), ease = (t) => t * t * (3 - 2 * t), lerp = (a, b, t) => a + (b - a) * t;
  /* v684: the slot (and so the small film) moves out of the middle row to the upper left of "Coworking", tilted;
     the middle row keeps only the changing word, centred and larger */
  const s1 = hero.querySelector('.mj__s1'), ttl = hero.querySelector('.mj__title'), wideMj = matchMedia('(min-width: 768px)');
  const placeSlot = () => {
    const on = false;   /* v817: the film stays in the middle row, beside the changing plan name (no longer tilted up by "Coworking") */
    hero.classList.toggle('mj--tl', !!on);
    if (!on) { slot.style.left = slot.style.top = ''; return; }
    const T = (slot.offsetParent || ttl).getBoundingClientRect(), S = s1.getBoundingClientRect(), w = slot.offsetWidth, h = slot.offsetHeight;
    const gx = S.left - w * 0.6, gy = S.top - h + 8;    /* v690: a little lower and closer to the word */                       /* v686: above the word, at its upper left */
    let L = gx - T.left, Tp = gy - T.top;
    slot.style.left = `${L.toFixed(1)}px`; slot.style.top = `${Tp.toFixed(1)}px`;
    const R = slot.getBoundingClientRect();                                  /* correct for any offset inside its box */
    L += gx - R.left; Tp += gy - R.top;
    slot.style.left = `${L.toFixed(1)}px`; slot.style.top = `${Tp.toFixed(1)}px`;
    requestAnimationFrame(() => dispatchEvent(new Event('scroll')));   /* the film follows the slot's new place */
  };
  placeSlot(); addEventListener('resize', placeSlot); addEventListener('load', placeSlot); if (document.fonts) document.fonts.ready.then(placeSlot);
  [900, 1800, 3000].forEach((t) => setTimeout(placeSlot, t));   /* v686: again once the title has risen into place */
  let q = false;
  /* v817: the film's opening no longer follows the scroll position. The first scroll down (past 8px into the hero)
     starts it and it runs on its own, slow and smooth (1.5 s), to the full "Every plan…" view; back at the top it
     closes the same way. mjP is the progress 0…1; tick() draws it. */
  let mjP = 0, mjTo = 0, mjA = null;
  const DUR = 1500, inOut = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  const runTo = (to) => {
    if (mjTo === to) return; mjTo = to;
    const from = mjP, t0 = performance.now(), span = Math.abs(to - from) * DUR;
    cancelAnimationFrame(mjA);
    const step = (now) => { const k = span ? Math.min(1, (now - t0) / span) : 1; mjP = from + (to - from) * inOut(k); tick(); if (k < 1) mjA = requestAnimationFrame(step); };
    mjA = requestAnimationFrame(step);
  };
  addEventListener('scroll', () => { const y = -hero.getBoundingClientRect().top; runTo(y > 8 ? 1 : 0); }, { passive: true });
  const tick = () => {
    q = false;
    const pr = pin.getBoundingClientRect(), sr = slot.getBoundingClientRect();
    const p = clamp(mjP);   /* v817: time-driven (see below) — the first scroll starts the opening, it then runs on its own */
    /* v371: it opens to the page's content box (container width, under the header), not the whole screen */
    const wr = wrap.getBoundingClientRect(), hh = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--header-h')) * 16 || 72;
    const tx = wr.left - pr.left, ty = hh + 16, tw = wr.width, th = pr.height - ty - 32;
    const x = lerp(sr.left - pr.left, tx, p), y = lerp(sr.top - pr.top, ty, p), w = lerp(sr.width, tw, p), h = lerp(sr.height, th, p);
    const c = hero.classList.contains('mj--c');   /* v372: centred variant — a tilted card with small corners that straightens */
    const tilt = c && hero.classList.contains('mj--tl') ? lerp(-11, 0, p) : 0;   /* v684: the small film sits tilted by "Coworking" and straightens as it opens */
    film.style.cssText = `left:${x.toFixed(1)}px;top:${y.toFixed(1)}px;width:${w.toFixed(1)}px;height:${h.toFixed(1)}px;--mj-r:${lerp(sr.height / 2, 28, p).toFixed(1)}px;border-radius:var(--mj-r);transform:rotate(${tilt.toFixed(2)}deg)`;
    film.style.setProperty('--op', clamp((p - 0.6) / 0.35).toFixed(3));
    /* v403: once the film has opened, its copy comes in in order (title words, then the text); it resets when the film
       closes again, so it plays each time */
    if (p > 0.86 && !film.classList.contains('is-open')) film.classList.add('is-open');
    else if (p < 0.6 && film.classList.contains('is-open')) film.classList.remove('is-open');
    wrap.style.opacity = (1 - clamp(p * 1.6)).toFixed(3);
    if (tickEl) tickEl.style.opacity = (1 - clamp(p * 2.2)).toFixed(3);
  };
  addEventListener('scroll', () => { if (!q) { q = true; requestAnimationFrame(tick); } }, { passive: true });
  addEventListener('resize', tick); addEventListener('load', tick); tick();
  if (stk) { let raf = 0; const follow = () => { tick(); raf = requestAnimationFrame(follow); }; stk.addEventListener('transitionrun', () => { cancelAnimationFrame(raf); follow(); }); stk.addEventListener('transitionend', () => { cancelAnimationFrame(raf); tick(); }); }   /* v817: the film follows its slot while the row re-centres */
})();

/* v374 other solutions: each panel rises in and its icon draws when it comes into view */
(() => {
  const os = document.querySelector('.os'); if (!os || matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) return;
  os.classList.add('is-armed');
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -12% 0px' });
  os.querySelectorAll('.os__item').forEach((it) => io.observe(it));
})();

/* v396 eyebrow labels: rise + tracking-in when they come on screen (all pages; the photo heroes keep their own intro) */
(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) return;
  const els = [...document.querySelectorAll('main .label, footer .label, main .eyebrow')]
    .filter((el) => !el.closest('.sf-hero, .preloader, dialog, .lp-header, [hidden], [data-hr]') && !el.matches('.visually-hidden'));
  if (!els.length) return;
  document.documentElement.classList.add('ey-js');
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('ey-in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
  els.forEach((el) => { el.classList.add('ey'); io.observe(el); });
})();

/* v405 Features hero: the "Free coffee & tea" sticker is where the lamp hangs from — its bottom sits on the top of
   the lamp's cord at every width (the cord's place depends on the scene's size, so it is measured, not guessed) */
(() => {
  const stk = document.querySelector('.ip--features .fh__stk--3'), cord = document.querySelector('.ip--features .fh__scene .sc-hang line');
  if (!stk || !cord) return;
  const title = stk.offsetParent, wide = matchMedia('(min-width: 768px)');
  const place = () => {
    if (!wide.matches || !title) { stk.style.left = stk.style.top = stk.style.right = stk.style.bottom = ''; return; }
    /* v406: from the scene's own box + viewBox (the lamp itself animates in, so its live box is not used) */
    const svg = cord.ownerSVGElement, vb = svg.viewBox.baseVal, r = svg.getBoundingClientRect(), t = title.getBoundingClientRect();
    const k = Math.min(r.width / vb.width, r.height / vb.height), ox = r.left + (r.width - vb.width * k) / 2, oy = r.top + (r.height - vb.height * k) / 2;
    const x = ox + (cord.x1.baseVal.value - vb.x) * k - t.left, y = oy + (cord.y1.baseVal.value - vb.y) * k - t.top;
    stk.style.right = 'auto'; stk.style.bottom = 'auto';
    stk.style.left = `${(x - stk.offsetWidth * 0.38).toFixed(1)}px`;
    stk.style.top = `${(y - stk.offsetHeight + 6).toFixed(1)}px`;   /* the cord tucks in under the sticker */
  };
  addEventListener('resize', place); addEventListener('load', place);
  if (document.fonts) document.fonts.ready.then(place);
  place();
})();

/* v410 Features floors: each floor comes in once it is on screen (photo, rule, name, words, text — CSS v410) */
(() => {
  const sec = document.querySelector('#floors'); if (!sec || !('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const cards = [...sec.querySelectorAll('.wk__card')]; if (!cards.length) return;
  sec.classList.add('wk-armed');
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -12% 0px' });
  cards.forEach((c) => io.observe(c));
})();

/* v414 Contact find-us screen: Map | Shopfront switch, Copy address, and the live "team on site now" line */
(() => {
  const fu = document.querySelector('[data-fu]'); if (!fu) return;
  const map = fu.querySelector('.nm'), shop = fu.querySelector('.fu__shop'), tabs = [...fu.querySelectorAll('[data-fu-view]')];
  tabs.forEach((b) => b.addEventListener('click', () => {
    const v = b.dataset.fuView;
    tabs.forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
    if (map) map.hidden = v !== 'map'; if (shop) shop.hidden = v !== 'shop';
  }));
  const cp = document.querySelector('.fu__copybtn');
  if (cp) cp.addEventListener('click', async () => {
    const label = cp.querySelector('span'), old = label.textContent;
    try { await navigator.clipboard.writeText(cp.dataset.copy); label.textContent = cp.dataset.done; }
    catch (e) { window.prompt('', cp.dataset.copy); }
    setTimeout(() => { label.textContent = old; }, 2200);
  });
  const st = document.querySelector('[data-fu-status]');
  if (st && window.Intl) {
    const check = () => {
      let on = false;
      try {
        const p = Object.fromEntries(new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Lisbon', weekday: 'short', hour: '2-digit', minute: '2-digit', hour12: false }).formatToParts(new Date()).map((x) => [x.type, x.value]));
        const m = (+p.hour % 24) * 60 + +p.minute; on = !['Sat', 'Sun'].includes(p.weekday) && m >= 540 && m < 1080;
      } catch (e) {}
      st.classList.toggle('is-on', on); st.querySelector('[data-on]').hidden = !on; st.querySelector('[data-off]').hidden = on;
    };
    check(); setInterval(check, 60000);
  }
})();
(() => {   /* v414b: the Contact form section comes in once on screen */
  const b = document.querySelector('.ip--contact .ct-book'); if (!b || !('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  b.classList.add('fu-armed');
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { b.classList.add('is-in'); io.disconnect(); } }), { rootMargin: '0px 0px -10% 0px' });
  io.observe(b);
})();

/* v421 Contact load (after sondertattoolondon.com/find-the-shop): title words rise out of a mask, then the blocks in
   order (CSS); the form part when it scrolls in */
(() => {
  const fu = document.querySelector('.fu'); if (!fu || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const t = fu.querySelector('.fu__title');
  if (t && !t.dataset.split) {
    t.dataset.split = '1'; t.setAttribute('aria-label', t.textContent.replace(/\s+/g, ' ').trim()); let i = 0;
    const walk = (node) => [...node.childNodes].forEach((n) => {
      if (n.nodeType === 3) { const f = document.createDocumentFragment();
        n.textContent.split(/(\s+)/).forEach((w) => { if (!w) return; if (/^\s+$/.test(w)) { f.append(' '); return; }
          const o = document.createElement('span'); o.className = 'mo-w'; o.setAttribute('aria-hidden', 'true');
          const s = document.createElement('span'); s.className = 'mo-w__i'; s.style.setProperty('--i', i++); s.textContent = w; o.append(s); f.append(o); });
        n.replaceWith(f); } else if (n.nodeType === 1) walk(n); });
    walk(t);
  }
  fu.classList.add('fu-go');
  const book = fu.querySelector('.fu__book');
  if (book) {
    book.querySelectorAll('.form-grid > *').forEach((e, k) => e.style.setProperty('--fi', k));
    const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { book.classList.add('is-in'); io.disconnect(); } }), { rootMargin: '0px 0px -12% 0px' });
    io.observe(book);
  }
})();

/* v429 Other solutions (after two26.studio/about): the line under each stacked card draws as the next card arrives */
(() => {
  const sec = document.querySelector('#other-solutions'); if (!sec || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const items = [...sec.querySelectorAll('.os__item')]; if (!items.length) return;
  let q = false;
  const tick = () => {
    q = false; const vh = innerHeight;
    items.forEach((it, i) => {
      const r = it.getBoundingClientRect(), next = items[i + 1];
      /* v433: the last card's line completes while it holds (the list ends after the hold space) */
      const target = next ? next.getBoundingClientRect().top : it.parentElement.getBoundingClientRect().bottom;
      const p = Math.max(0, Math.min(1, 1 - (target - r.bottom) / (vh * (next ? 0.6 : 0.4))));
      it.style.setProperty('--lp', p.toFixed(3));
    });
  };
  addEventListener('scroll', () => { if (!q) { q = true; requestAnimationFrame(tick); } }, { passive: true });
  addEventListener('resize', tick); tick();
})();

/* v435 Features "The space" (after edge.studio): wordmark with the video through it → the letters open → the line */
(() => {
  const sec = document.querySelector('[data-fv]'); if (!sec || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const zoom = sec.querySelector('.fv__zoom'), shade = sec.querySelector('.fv__shade'), copy = sec.querySelector('.fv__copy'), vid = sec.querySelector('video');
  /* v828 PHONES: the wordmark set like the logo — RES over VÉS — in a portrait frame, each line ~88% of the screen's
     width, the two lines centred; the zoom goes into the wide foot of the V (a clean, solid opening) so the film fills
     the screen without the slanted letter edges sweeping across it */
  const svg = sec.querySelector('.fv__cover');
  const phoneWord = () => {
    if (!svg || innerWidth > 767) return;
    svg.setAttribute('viewBox', '0 0 900 1600');
    const texts = [...svg.querySelectorAll('.fv__word, .fv__edge')];
    const W = 900, CX = 450, want = W * 0.88;
    let fs = 560;
    const lay = () => texts.forEach((t) => {
      t.removeAttribute('textLength'); t.removeAttribute('lengthAdjust'); t.style.fontSize = `${fs}px`; t.style.letterSpacing = '-0.03em';
      t.setAttribute('x', CX);
      const ts = t.querySelectorAll('tspan');
      ts.forEach((x, i) => { x.removeAttribute('x'); x.removeAttribute('y'); x.removeAttribute('dy'); if (i === 0 || i === 3) x.setAttribute('x', CX); });
      ts[0].setAttribute("y", 800 - fs * 0.06); if (ts[3]) ts[3].setAttribute("y", 800 - fs * 0.06 + fs * 1.0);
    });
    const lineW = (t, a, b) => { let l = Infinity, r = -Infinity; for (let i = a; i <= b; i++) { const e = t.getExtentOfChar(i); l = Math.min(l, e.x); r = Math.max(r, e.x + e.width); } return r - l; };
    lay();
    const ref = texts[0];
    try { const w = Math.max(lineW(ref, 0, 2), lineW(ref, 3, 5)); if (w > 0) { fs = fs * want / w; lay(); } } catch (e) { return; }
    /* centre the pair vertically */
    try { const b = ref.getBBox(), dy = 800 - (b.y + b.height / 2);
      texts.forEach((t) => { const ts = t.querySelectorAll('tspan'); [0, 3].forEach((i) => { if (ts[i]) ts[i].setAttribute('y', (parseFloat(ts[i].getAttribute('y')) + dy).toFixed(1)); }); }); } catch (e) { /* ignore */ }
    /* zoom origin: inside the V's foot */
    try { const v = ref.getExtentOfChar(3); zoom.style.transformOrigin = `${(v.x + v.width / 2).toFixed(1)}px ${(v.y + v.height * 0.74).toFixed(1)}px`; } catch (e) { /* ignore */ }
    sec.classList.add('fv--phone');
  };
  /* 2026-12-18 user: PHONES skip the wordmark motion — the section is the film in the page's box with the line over it
     (no hold, no letters); the line rises in when the box comes into view */
  const still = matchMedia('(max-width: 767px)').matches;
  if (still) sec.classList.add('fv--still');
  else { phoneWord(); if (document.fonts && document.fonts.ready) document.fonts.ready.then(phoneWord); }
  /* v436: the line split into masked words (the accent <em>s kept) so it can rise in word by word */
  const line = sec.querySelector('.fv__text'); let wi = 0, lastW = null;
  if (line && !line.dataset.split) { line.dataset.split = '1'; line.setAttribute('aria-label', line.textContent.replace(/\s+/g, ' ').trim());
    const walk = (node) => [...node.childNodes].forEach((n) => {
      if (n.nodeType === 3) { const f = document.createDocumentFragment();
        n.textContent.split(/(\s+)/).forEach((w, k) => { if (!w) return; if (/^\s+$/.test(w)) { f.append(' '); return; }
          if (k === 0 && /^[,.;:!?]/.test(w) && lastW) { const p = w.match(/^[,.;:!?]+/)[0]; lastW.textContent += p; w = w.slice(p.length); if (!w) return; }   /* punctuation stays with its word */
          const o = document.createElement('span'); o.className = 'mo-w'; o.setAttribute('aria-hidden', 'true');
          const i = document.createElement('span'); i.className = 'mo-w__i'; i.style.setProperty('--i', wi++); i.textContent = w; o.append(i); f.append(o); lastW = i; });
        n.replaceWith(f); } else if (n.nodeType === 1) walk(n); });
    walk(line); }
  const clamp = (v) => Math.max(0, Math.min(1, v)), ease = (t) => t * t * (3 - 2 * t);
  let q = false;
  /* 2026-12-20 (user): the wordmark sits exactly in the middle of what is visible under the header (desktop): its box is
     measured and the letters + the zoom point moved by the difference */
  let wordDy = 0;
  const centreWord = () => {
    if (still || !svg || innerWidth <= 767) return;
    const texts = [...svg.querySelectorAll('.fv__word, .fv__edge')]; if (!texts.length) return;
    try {
      const vb = svg.viewBox.baseVal, b = svg.getBoundingClientRect(); if (!b.height) return;
      const k = Math.min(b.width / vb.width, b.height / vb.height), offY = (b.height - vb.height * k) / 2;
      const hh = (document.querySelector('[data-lp-header]') || {}).offsetHeight || 72;
      const want = (b.height / 2 + hh / 2 - offY) / k + vb.y;   /* the centre of the visible area, in view-box units */
      const bb = texts[0].getBBox(), dy = want - (bb.y + bb.height / 2);
      if (Math.abs(dy) < 0.5) return;
      wordDy += dy;
      texts.forEach((t) => t.setAttribute('y', (parseFloat(t.getAttribute('y')) + dy).toFixed(1)));
      zoom.style.transformOrigin = `893px ${(430 + wordDy).toFixed(1)}px`;
      if (typeof refresh === 'function') refresh();
    } catch (e) { /* ignore */ }
  };
  /* v674: only the first scroll is the user's — once the section has pinned and the wordmark starts to grow, the rest
     (zoom through the letters → the film opens → the line rises over it) plays on its own clock, slow and smooth.
     Going back above the section resets it. */
  const inOut = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  /* 2026-12-20 (user): the original motion again — the first scroll zooms through the letters — but quicker (1.3 s, was
     2.2 s); the line over the film comes in earlier (from 70 % of the zoom, was 86 %) */
  const DUR = 1300;
  let z = 0, raf = 0, t0 = 0, played = false;
  const setZ = (v) => {
    z = v;
    zoom.style.setProperty('--fv-s', (1 + Math.pow(z, 2.6) * 60).toFixed(3));
    zoom.style.setProperty('--fv-o', (1 - clamp((z - 0.72) / 0.2)).toFixed(3));
    if (z > 0.7 && !copy.classList.contains('is-on')) { copy.classList.add('is-on'); shade.classList.add('is-on'); }
  };
  const run = (now) => { const k = clamp((now - t0) / DUR); setZ((1 - Math.cos(Math.PI * k)) / 2); raf = k < 1 ? requestAnimationFrame(run) : 0; };
  const tick = () => {
    q = false;
    const r = sec.getBoundingClientRect(), vh = innerHeight;
    if (!played && -r.top > vh * 0.06) { played = true; t0 = performance.now(); cancelAnimationFrame(raf); raf = requestAnimationFrame(run); }
    else if (played && r.top > vh * 0.35) {   /* back above: ready to play again */
      played = false; cancelAnimationFrame(raf); raf = 0; setZ(0); copy.classList.remove('is-on'); shade.classList.remove('is-on');
    }
  };
  if (still) {
    const on = () => { copy.classList.add('is-on'); shade.classList.add('is-on'); };
    if ('IntersectionObserver' in window) { const sio = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { on(); sio.disconnect(); } }), { threshold: 0.35 }); sio.observe(sec); } else on();
  } else {
    addEventListener('scroll', () => { if (!q) { q = true; requestAnimationFrame(tick); } }, { passive: true });
    addEventListener('resize', tick); setZ(0); tick();
  }
  /* v631: the letters open one by one by writing an SVG attribute (letters stay black, their fill-opacity rises 0 → 1) frame by frame and re-pointing the
     mask each frame — Safari and Firefox cache a <mask> and never repaint it when its contents change through CSS */
  const mLetters = [...sec.querySelectorAll('.fv__l')], paper = sec.querySelector('.fv__paper'), mref = paper && paper.getAttribute('mask');
  const refresh = () => { if (!paper) return; paper.removeAttribute('mask'); void paper.getBBox(); paper.setAttribute('mask', mref); };
  /* 2026-12-20 (user): a real letter-by-letter entrance as soon as the visitor scrolls out of the hero — each letter rises
     into place while it fills (110 ms apart, 700 ms each, ease-out). A tspan's dy is relative to the glyph before it, so
     each letter gets its own offset minus the previous one; the outline twin (.fv__le) moves with it. */
  const eLetters = [...sec.querySelectorAll('.fv__le')], GAP = 110, LDUR = 700, RISE = 150;
  const paint = (k) => { let prev = 0;
    mLetters.forEach((l, i) => { const t = Math.max(0, Math.min(1, (k - i * GAP) / LDUR)), e = 1 - Math.pow(1 - t, 3);
      const o = (1 - e) * RISE, dy = (o - prev).toFixed(2); prev = o;
      l.setAttribute('fill-opacity', Math.min(1, t * 1.6).toFixed(3)); l.setAttribute('dy', dy);
      if (eLetters[i]) { eLetters[i].setAttribute('dy', dy); eLetters[i].setAttribute('stroke-opacity', e.toFixed(3)); } }); };
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { centreWord(); refresh(); });            /* the cut-out redrawn in the display face */
  centreWord(); addEventListener('resize', () => { centreWord(); refresh(); });
  /* the letters open one by one when the section arrives (2026-12-20: quicker — 70 ms apart, 380 ms each; was 140 / 600) */
  paint(0); refresh();
  const openLetters = () => { sec.classList.add('fv-in'); const t0 = performance.now(), end = (mLetters.length - 1) * GAP + LDUR;
    const step = (now) => { const k = now - t0; paint(k); refresh(); if (k < end) requestAnimationFrame(step); }; requestAnimationFrame(step); };
  if ('IntersectionObserver' in window) { const lio = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { openLetters(); lio.disconnect(); } }), { threshold: 0, rootMargin: '0px 0px -8% 0px' }); lio.observe(sec); }   /* the first scroll out of the hero starts it */
  else { paint(1e4); refresh(); }
  /* v476: the clip is short (3.6 s) — it is loaded once into memory (blob) so the loop never re-fetches or stalls,
     and plays a little slower so the loop comes round less often */
  /* v631: the clip streams straight away (phones take the light 640 cut) so it plays while it loads; the in-memory
     copy (v476: the loop never re-fetches) is made in the background and the twin takes it for the seamless loop.
     If the browser refuses autoplay (iOS Low Power Mode) the poster stays in the letters and the first touch starts it. */
  /* 2026-12-20 (user: slow): the clip streams and plays at once (it used to be fetched whole into memory first, the
     letters showing only the poster meanwhile); loading starts one screen and a half before the section */
  let fvLoaded = false;
  const fvLoad = () => {
    if (fvLoaded || !vid) return; fvLoaded = true;
    const srcEl = vid.querySelector('source'), full = (srcEl || vid).getAttribute('src');
    const src = innerWidth < 900 ? full.replace(/\.mp4$/, '-640.mp4') : full;
    if (srcEl) srcEl.remove();
    vid.classList.add('is-front'); vid.loop = true; vid.preload = 'auto'; vid.src = src; vid.load();
    sec.fvFront = () => vid;
    const kick = () => { if (vid.paused && sec.getBoundingClientRect().bottom > 0 && sec.getBoundingClientRect().top < innerHeight) vid.play().catch(() => {}); };
    addEventListener('touchstart', kick, { passive: true, once: true }); addEventListener('click', kick, { once: true });
  };
  if (vid) vid.addEventListener('playing', () => { vid.playbackRate = 0.8; });
  if (vid && 'IntersectionObserver' in window) new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { fvLoad(); const f = sec.fvFront ? sec.fvFront() : vid; if (f.src) f.play().catch(() => {}); } else sec.querySelectorAll('.fv__vid').forEach((v) => v.pause()); }), { rootMargin: '150% 0px' }).observe(sec);   /* loads well before the view (2026-12-20; was 400px) */
})();

/* v440 Other solutions (after bakerstudio.nl): the track runs sideways with the scroll; the card nearest the centre opens */
(() => {
  const sec = document.querySelector('[data-osx]'); if (!sec) return;
  const track = sec.querySelector('.osx__track'), panel = sec.querySelector('.osx__panel'), art = sec.querySelector('.osx__art');
  const cards = [...sec.querySelectorAll('.osx__card')];
  /* v444: the title in masked words + the lead, revealed when the section arrives */
  const ttl = sec.querySelector('.osx__title');
  if (ttl && !ttl.dataset.split) { ttl.dataset.split = '1'; ttl.setAttribute('aria-label', ttl.textContent.replace(/\s+/g, ' ').trim()); let wi = 0;
    const walk = (node) => [...node.childNodes].forEach((n) => {
      if (n.nodeType === 3) { const f = document.createDocumentFragment();
        n.textContent.split(/(\s+)/).forEach((w) => { if (!w) return; if (/^\s+$/.test(w)) { f.append(' '); return; }
          const o = document.createElement('span'); o.className = 'mo-w'; o.setAttribute('aria-hidden', 'true');
          const i = document.createElement('span'); i.className = 'mo-w__i'; i.style.setProperty('--i', wi++); i.textContent = w; o.append(i); f.append(o); });
        n.replaceWith(f); } else if (n.nodeType === 1) walk(n); });
    walk(ttl); }
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { sec.classList.add('osx-in'); io.disconnect(); } }), { threshold: 0.15 }); io.observe(sec); }
  else sec.classList.add('osx-in');
  /* v677: no sideways track any more (on request) — three cards side by side, each with its own icon */
  sec.classList.add('osx--grid');
  if (art) cards.forEach((c, i) => {
    const d = art.querySelector(`.osx__draw[data-k="${i}"]`); if (!d) return;
    const ic = document.createElement('span'); ic.className = 'osx__icon'; ic.setAttribute('aria-hidden', 'true');
    const blk = document.createElement('i'); blk.className = 'osx__blk'; ic.append(blk, d.cloneNode(true)); c.prepend(ic);
  });
  cards.forEach((c) => c.classList.add('is-on'));
  const live = () => false;
  const clamp = (v) => Math.max(0, Math.min(1, v));
  let q = false;
  const tick = () => {
    q = false;
    if (!live()) { track.style.removeProperty('--osx-x'); cards.forEach((c) => c.classList.add('is-on')); return; }
    const r = sec.getBoundingClientRect(), p = clamp(-r.top / Math.max(1, r.height - innerHeight));
    const pw = panel.clientWidth, last = cards[cards.length - 1];
    const lastCentre = last.offsetLeft + last.offsetWidth / 2;
    const max = Math.max(0, lastCentre - pw / 2);
    const x = -max * p;
    track.style.setProperty('--osx-x', `${x.toFixed(1)}px`);
    let best = 0, bd = Infinity;
    cards.forEach((c, i) => { const d = Math.abs(c.offsetLeft + c.offsetWidth / 2 + x - pw / 2); if (d < bd) { bd = d; best = i; } });
    cards.forEach((c, i) => c.classList.toggle('is-on', i === best));
    if (art.dataset.on !== String(best)) { art.dataset.on = best; art.querySelectorAll('.osx__draw').forEach((d) => d.classList.toggle('is-on', d.dataset.k === String(best))); }
  };
  addEventListener('scroll', () => { if (!q) { q = true; requestAnimationFrame(tick); } }, { passive: true });
  addEventListener('resize', tick); addEventListener('load', tick); tick();
})();

/* v452 Floors: the line of the card in view shows in the held column (outside the cards), swapping as you scroll */
(() => {
  const sec = document.querySelector('#floors'); if (!sec) return;
  const head = sec.querySelector('.wk__head'), cards = [...sec.querySelectorAll('.wk__card')]; if (!head || !cards.length) return;
  const now = document.createElement('p'); now.className = 'wk__now'; now.setAttribute('aria-hidden', 'true');
  now.innerHTML = '<b></b><span></span>'; head.append(now);
  const data = cards.map((c) => ({ n: (c.querySelector('.wk__name') || {}).textContent || '', t: ((c.querySelector('.wk__text') || {}).firstChild || {}).textContent || '' }));
  let cur = -1, q = false, tm = 0;
  const show = (i) => {
    if (i === cur) return; const first = cur < 0; cur = i;
    const put = () => { now.querySelector('b').textContent = data[i].n; now.querySelector('span').textContent = data[i].t.trim(); now.classList.remove('is-swap'); };
    if (first) { put(); return; }
    now.classList.add('is-swap'); clearTimeout(tm); tm = setTimeout(put, 320);
  };
  const tick = () => {
    q = false; const mid = innerHeight / 2; let best = 0, bd = Infinity;
    cards.forEach((c, i) => { const r = c.getBoundingClientRect(); const d = Math.abs(r.top + r.height / 2 - mid); if (d < bd) { bd = d; best = i; } });
    show(best);
  };
  addEventListener('scroll', () => { if (!q) { q = true; requestAnimationFrame(tick); } }, { passive: true });
  tick();
})();






/* v495 Features — a road through the office: entering the held section turns the page ground to the stop's tone;
   its progress sets a target on the road (rest at each station, then roll on) and the ball eases towards it, so
   the ride stays soft however the wheel moves. The view follows the ball; the card of the station reached shows.
   Phones / reduced motion: the cards are simply stacked (all shown). */
(() => {
  const sec = document.querySelector('[data-wr-sec]'); if (!sec) return;
  const walk = sec.querySelector('.wr__walk'), stage = sec.querySelector('.wr__stage'), world = sec.querySelector('.wr__world'), road = sec.querySelector('[data-wr-road]');
  const ball = sec.querySelector('[data-wr-ball]'), spin = sec.querySelector('[data-wr-spin]');
  const rooms = [...sec.querySelectorAll('.wr__room')], sts = [...sec.querySelectorAll('[data-wr-st]')], nEl = sec.querySelector('[data-wr-n]');
  const live = () => matchMedia('(min-width: 768px) and (prefers-reduced-motion: no-preference)').matches;
  const N = rooms.length, L = road.getTotalLength(), VH = 1000;
  const at = sts.map((g) => { const x = +g.dataset.x; let lo = 0, hi = L; for (let k = 0; k < 40; k++) { const m = (lo + hi) / 2; if (road.getPointAtLength(m).x < x) lo = m; else hi = m; } return lo; });
  let cur = -1, target = at[0], pos = at[0], raf = 0;
  const show = (i) => { if (i === cur) return; cur = i; sec.dataset.step = String(i);
    rooms.forEach((r, k) => { r.classList.toggle('is-on', k === i); r.toggleAttribute('inert', k !== i); });
    sts.forEach((g, k) => { g.classList.toggle('is-on', k === i); if (k <= i) g.classList.add('is-seen'); });
    nEl.textContent = String(i + 1).padStart(2, '0'); };
  const range = () => { const sTop = sec.getBoundingClientRect().top + scrollY; return [sTop, Math.max(sTop + 1, sTop + sec.offsetHeight - innerHeight)]; };
  const ease = (t) => 0.5 - Math.cos(Math.PI * t) / 2;
  /* the target on the road for a scroll progress: N-1 rides, each rests 35% at its station and rolls 65% */
  const toS = (p) => { if (p >= 0.9999) return at[N - 1]; const u = p * (N - 1), i = Math.floor(u), f = u - i; return at[i] + (at[i + 1] - at[i]) * ease(Math.max(0, (f - 0.35) / 0.65)); };
  const place = () => {
    const k = stage.clientHeight / VH, bw = walk.clientWidth, aim = bw < 1024 ? 0.76 : 0.7, ww = Math.round(+world.dataset.w * k);
    if (world.style.width !== ww + 'px') { world.style.width = ww + 'px'; world.style.height = stage.clientHeight + 'px'; }
    const pt = road.getPointAtLength(pos);
    world.style.transform = `translate3d(${(bw * aim - pt.x * k).toFixed(1)}px, 0, 0)`;
    ball.setAttribute('transform', `translate(${pt.x.toFixed(1)} ${(pt.y - 6).toFixed(1)})`);
    spin.setAttribute('transform', `rotate(${(pos / 34 * 57.3 % 360).toFixed(1)})`);
    /* the card: the station the ball is nearest to */
    let i = 0; for (let n = 1; n < N; n++) if (pos > (at[n - 1] + at[n]) / 2) i = n; show(i);
  };
  const loop = () => { const d = target - pos; pos += Math.abs(d) < 0.5 ? d : d * 0.075; place(); raf = Math.abs(target - pos) > 0.1 ? requestAnimationFrame(loop) : 0; };
  const tick = () => {
    if (!live()) { sec.classList.remove('is-in'); rooms.forEach((r) => { r.classList.add('is-on'); r.removeAttribute('inert'); }); cur = -1; return; }
    const [a, b] = range(), r = sec.getBoundingClientRect();
    sec.classList.toggle('is-in', r.top < innerHeight * 0.35 && r.bottom > innerHeight * 0.65);
    target = toS(Math.max(0, Math.min(0.9999, (scrollY - a) / (b - a))));
    if (!raf) raf = requestAnimationFrame(loop);
  };
  addEventListener('scroll', tick, { passive: true });
  addEventListener('resize', () => { cur = -1; world.style.width = ''; place(); tick(); }); tick(); pos = target; place();
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { sec.querySelectorAll('.ey').forEach((l) => l.classList.add('ey-in')); sec.querySelectorAll('[data-lr]').forEach((l) => l.classList.add('is-lr')); io.disconnect(); } }), { threshold: 0.02 }); io.observe(sec); }
})();

/* v497 About intro: the big word is fitted to the full width (capped by the screen height so the section fits one
   screen), each letter learns its x so the one photo runs through all of them, and the section plays in once */
(() => {
  const sec = document.querySelector('[data-ax]'); if (!sec) return;
  const word = sec.querySelector('[data-ax-word]'), lts = [...word.querySelectorAll('.lt')], wrap = sec.querySelector('.ax__wrap');
  const fit = () => {
    word.style.fontSize = '100px';
    const nat = word.getBoundingClientRect().width, cw = wrap.clientWidth;
    const cap = innerWidth < 768 ? Infinity : innerHeight * 0.3;
    const fs = Math.max(40, Math.min(cw / nat * 100 * 0.995, cap));
    word.style.fontSize = fs.toFixed(1) + 'px';
    const left = word.getBoundingClientRect().left;
    word.style.setProperty('--ww', word.getBoundingClientRect().width.toFixed(1) + 'px');
    lts.forEach((l) => l.style.setProperty('--x', (l.getBoundingClientRect().left - left).toFixed(1) + 'px'));
    word.classList.add('is-photo');
  };
  const go = () => { fit(); };
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(go); else go();
  go(); addEventListener('resize', go);
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) return;
  sec.classList.add('is-armed');
  const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { sec.classList.add('is-in'); io.disconnect(); } }, { threshold: 0.05 });   /* 2026-12-17: starts as soon as it arrives (was 30% in) */
  io.observe(sec);
  /* v724: one reading order, top to bottom, once the title is well on screen — label, the line word by word,
     COMMUNITY letter by letter, the line under it, then the numbers */
  const t = sec.querySelector('.ax__title');
  const io2 = new IntersectionObserver(([e]) => { if (e.isIntersecting) { sec.classList.add('ax-go'); io2.disconnect(); } }, { rootMargin: '0px 0px -6% 0px' });   /* 2026-12-17: as the title arrives (was 30% up the screen) */
  io2.observe(t);
})();


/* v498 About panels (Light · Work · People): held in one screen on wider screens — the scroll picks the panel (one
   equal step each); the panel's copy, icon, title letters, tags and photo play in, the one leaving fades away. After the
   third, the page scrolls on as usual. Phones / reduced motion: the panels simply follow one another. */
(() => {
  const sec = document.querySelector('[data-apx]'); if (!sec) return;
  const cards = [...sec.querySelectorAll('.apn__card')];
  const live = matchMedia('(min-width: 768px) and (prefers-reduced-motion: no-preference)');
  let cur = -2, q = false;
  const set = (i) => { if (i === cur) return; cur = i; sec.dataset.step = String(Math.max(0, i));
    cards.forEach((c, k) => { c.classList.toggle('is-in', k === i); c.toggleAttribute('inert', i >= 0 && k !== i); }); };
  const tick = () => {
    q = false;
    if (!live.matches) { cards.forEach((c) => c.removeAttribute('inert')); cur = -2; return; }
    const r = sec.getBoundingClientRect(), span = Math.max(1, sec.offsetHeight - innerHeight);
    if (r.top > innerHeight * 0.8) { set(-1); return; }   /* not reached yet: the first panel plays in as the section arrives */
    const p = Math.max(0, Math.min(0.9999, -r.top / span));
    set(Math.floor(p * cards.length));
  };
  addEventListener('scroll', () => { if (!q) { q = true; requestAnimationFrame(tick); } }, { passive: true });
  addEventListener('resize', tick); live.addEventListener('change', tick); tick();
})();
/* v500 About: as on the offices page — the last panel's photo (People) shrinks into the small frame in the reviews
   title while the page moves on from the held panels (scroll-driven, reversible): first it flies and narrows into a
   thin line between "Our" and "members", then the line opens while the words part (--tg on the slot, 0 → 1) */
(() => {
  const sec = null, slot = null;   /* v726: no photo flight into the reviews title on About (on request) */
  if (!sec) return;
  if (!sec || !slot) return;
  const cards = [...sec.querySelectorAll('.apn__card')], last = cards[cards.length - 1], pic = last && last.querySelector('.apn__pic'), img = pic && pic.querySelector('img');
  if (!pic || !img) return;
  const clamp = (v) => Math.max(0, Math.min(1, v)), lerp = (a, b, t) => a + (b - a) * t, inOut = (t) => t * t * (3 - 2 * t);
  const live = matchMedia('(min-width: 768px) and (prefers-reduced-motion: no-preference)');
  const rad = (el) => parseFloat(getComputedStyle(el).borderTopLeftRadius) || 0;
  let flyer = null, q = false;
  const off = () => { slot.style.removeProperty('--tg'); slot.style.removeProperty('--slot-o'); pic.style.visibility = ''; if (flyer) flyer.style.display = 'none'; };
  const render = () => {
    q = false;
    if (!live.matches) { off(); return; }
    const vh = innerHeight, t = clamp((vh * 1.2 - slot.getBoundingClientRect().top) / vh);
    const g = inOut(clamp((t - 0.65) / 0.35));
    slot.style.setProperty('--tg', g.toFixed(3));
    slot.style.setProperty('--slot-o', t >= 1 ? '1' : '0');
    const flying = t > 0 && t < 1 && last.classList.contains('is-in');
    if (!flying) { pic.style.visibility = ''; if (flyer) flyer.style.display = 'none'; if (t > 0 && t < 1) slot.style.setProperty('--slot-o', '1'); return; }
    if (!flyer) { flyer = document.createElement('div'); flyer.className = 'tm-flyer'; flyer.setAttribute('aria-hidden', 'true'); flyer.append(Object.assign(document.createElement('img'), { alt: '' })); document.body.append(flyer); }
    const fi = flyer.firstChild;
    if (fi.getAttribute('src') !== img.getAttribute('src')) { fi.srcset = img.getAttribute('srcset') || ''; fi.sizes = '30vw'; fi.src = img.getAttribute('src'); }
    pic.style.visibility = 'visible';
    const A = pic.getBoundingClientRect(), B = slot.getBoundingClientRect(), e0 = clamp(t / 0.65), e = e0 * e0 * (3 - 2 * e0);
    const Ln = { left: B.left + B.width / 2 - 1.5, top: B.top, width: 3, height: B.height };
    const r0 = Math.min(rad(pic), A.width / 2);
    const p = t < 0.65
      ? { left: lerp(A.left, Ln.left, e), top: lerp(A.top, Ln.top, e), width: lerp(A.width, Ln.width, e), height: lerp(A.height, Ln.height, e), r: lerp(r0, 2, e) }
      : { left: Math.min(B.left, Ln.left), top: B.top, width: Math.max(3, B.width), height: B.height, r: lerp(2, rad(slot) || 8, g) };
    Object.assign(flyer.style, { display: 'block', left: `${p.left}px`, top: `${p.top}px`, width: `${p.width}px`, height: `${p.height}px`, borderRadius: `${p.r}px` });
    pic.style.visibility = 'hidden';
  };
  addEventListener('scroll', () => { if (!q) { q = true; requestAnimationFrame(render); } }, { passive: true });
  addEventListener('resize', render); live.addEventListener('change', render); render();
})();

/* v509 Features 'every feature, out of the room': while the section holds, the room comes apart with the scroll; six of
   its own pieces fly out (position + scale, measured: room piece → place in the ring) and become the first step's
   features, the title glides from under the room to the middle; the next scroll steps swap in the other sets.
   Narrow screens / reduced motion: everything simply listed. */
(() => {
  const sec = document.querySelector('[data-fz]'); if (!sec) return;
  const live = matchMedia('(min-width: 900px) and (prefers-reduced-motion: no-preference)');
  const pin = sec.querySelector('.fz__pin'), art = sec.querySelector('.fz__art'), head = sec.querySelector('.fz__head'), nEl = sec.querySelector('[data-fz-n]');
  const sets = [...sec.querySelectorAll('[data-fz-set]')];
  const ps = [...sec.querySelectorAll('.fz__art .fz-p:not(.is-feat):not(.is-arch), .fz__art .iso-p:not(.is-feat)')].map((el, i) => ({ el, i, dx: +el.dataset.dx, dy: +el.dataset.dy, r: +el.dataset.r }));
  const fl = [...sets[0].querySelectorAll('[data-fz-from]')].map((it, n) => ({ n, obj: it.querySelector('.fz__obj'), g: it.querySelector('.fz__g'),
    piece: sec.querySelector(`[data-fz-piece="${it.dataset.fzFrom}"]`), dx: 0, dy: 0, sc: 1 }));
  const clamp = (v) => Math.max(0, Math.min(1, v)), ease = (t) => t * t * (3 - 2 * t), lerp = (a, b, t) => a + (b - a) * t;
  let hyMax = 0, cur = -2, q = false;
  /* v522 the arch wall is carried: from its place in the drawing to behind the title (and it stays there) */
  const archEl = sec.querySelector('.fz__arch'), archSrc = sec.querySelector('[data-fz-arch]');
  let AA = null, AB = null;
  const measure = () => {
    ps.forEach((p) => { p.el.style.transform = ''; });
    if (archEl && archSrc) {
      const P = pin.getBoundingClientRect(), a = archSrc.getBoundingClientRect();
      AA = { l: a.left - P.left, t: a.top - P.top, w: a.width, h: a.height };
      const hw = head.offsetWidth, hh = head.offsetHeight, w = Math.min(P.width * 0.36, hw + 90), h = hh + 190;   /* v525: a narrower arch */
      AB = { l: (P.width - w) / 2, t: P.height / 2 - hh / 2 - 120, w, h };
    }
    fl.forEach((f) => { f.obj.style.transform = ''; });
    hyMax = Math.max(0, art.offsetTop + art.offsetHeight + 64 - (pin.clientHeight / 2 - head.offsetHeight / 2));
    fl.forEach((f) => {
      if (!f.piece || !f.g) return;
      const A = f.piece.getBoundingClientRect(), B = f.g.getBoundingClientRect(), O = f.obj.getBoundingClientRect();
      if (!B.width) return;
      f.sc = A.width / B.width;
      f.dx = (A.left + A.width / 2) - (B.left + B.width / 2); f.dy = (A.top + A.height / 2) - (B.top + B.height / 2);
      f.obj.style.transformOrigin = `${(B.left + B.width / 2 - O.left).toFixed(1)}px ${(B.top + B.height / 2 - O.top).toFixed(1)}px`;
    });
  };
  const show = (i, words) => {
    sec.classList.toggle('is-sets', words);
    if (i !== cur) { const had = cur >= 0; cur = i; sec.dataset.fzStep = String(Math.max(0, i)); dispatchEvent(new Event('scroll')); sets.forEach((s, k) => { s.classList.toggle('is-on', k === i); s.toggleAttribute('inert', k !== i); }); nEl.textContent = String(i + 1).padStart(2, '0');
      if (had && archEl && words) { archEl.classList.remove('is-pulse'); void archEl.offsetWidth; archEl.classList.add('is-pulse'); } }
  };
  const reset = () => { if (archEl) archEl.style.cssText = ''; sec.classList.remove('is-live', 'is-sets'); ps.forEach((p) => { p.el.style.transform = ''; p.el.style.opacity = ''; });
    fl.forEach((f) => { f.obj.style.transform = ''; f.obj.style.transformOrigin = ''; }); head.style.removeProperty('--hy');
    sets.forEach((s) => { s.classList.add('is-on'); s.removeAttribute('inert'); }); cur = -2; };
  const tick = () => {
    q = false;
    if (!live.matches) { reset(); return; }
    sec.classList.add('is-live');
    const run = Math.max(1, sec.offsetHeight - innerHeight), p = clamp(-sec.getBoundingClientRect().top / run);
    const s = ease(clamp((p - 0.03) / 0.24));
    ps.forEach((q) => {
      const k = ease(clamp((s - (q.i % 4) * 0.04) / 0.8));
      q.el.style.transform = `translate(${(q.dx * k).toFixed(1)}px, ${(q.dy * k).toFixed(1)}px) rotate(${(q.r * k).toFixed(1)}deg)`;
      q.el.style.opacity = (1 - clamp((k - 0.02) / (q.dy > 0 ? 0.3 : 0.38))).toFixed(3);   /* pieces heading down fade at once (they would cross the title) */
    });
    fl.forEach((f) => {
      const t = clamp((s - f.n * 0.035) / 0.82), k = ease(t);
      const back = 1 + 2.2 * Math.pow(t - 1, 3) + 1.2 * Math.pow(t - 1, 2);                   /* ease-out-back: a little overshoot on landing */
      const tilt = Math.sin(t * Math.PI) * (f.n % 2 ? 14 : -14);                               /* tumbles a little in flight */
      f.obj.style.transform = `translate(${(f.dx * (1 - k)).toFixed(1)}px, ${(f.dy * (1 - k) - Math.sin(t * Math.PI) * 40).toFixed(1)}px) rotate(${tilt.toFixed(2)}deg) scale(${lerp(f.sc, 1, back).toFixed(4)})`;
    });
    head.style.setProperty('--hy', `${((1 - s) * hyMax).toFixed(1)}px`);
    if (archEl && AA && AB) {
      const e = ease(clamp(s / 0.9));
      archEl.style.cssText = `left:${lerp(AA.l, AB.l, e).toFixed(1)}px;top:${lerp(AA.t, AB.t, e).toFixed(1)}px;width:${lerp(AA.w, AB.w, e).toFixed(1)}px;height:${lerp(AA.h, AB.h, e).toFixed(1)}px`;
    }
    show(s < 0.97 ? 0 : p < 0.52 ? 0 : p < 0.77 ? 1 : 2, s >= 0.97);
  };
  const re = () => { if (!live.matches) { reset(); return; } measure(); cur = -2; tick(); };
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { sec.querySelectorAll('.ey').forEach((l) => l.classList.add('ey-in')); sec.querySelectorAll('[data-lr]').forEach((l) => l.classList.add('is-lr')); sec.classList.add('is-seen'); io.disconnect(); } }), { threshold: 0.15 }); io.observe(sec); }
  addEventListener('scroll', () => { if (!q) { q = true; requestAnimationFrame(tick); } }, { passive: true });
  addEventListener('resize', re); live.addEventListener('change', re);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(re);
  re();
})();

/* v511 Memberships 'Pick your plan': each card comes in as it reaches the screen; the held column shows the plan in
   view (name · line · words), swapping as you scroll (as the Features floors) */
(() => {
  const sec = document.querySelector('[data-pk-sec]'); if (!sec) return;
  const cards = [...sec.querySelectorAll('[data-pk-card]')], now = sec.querySelector('.pk__now');
  if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    sec.classList.add('is-armed');
    const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -12% 0px' });
    cards.forEach((c) => io.observe(c));
  }
  /* (v513: the held column's plan is picked by the stack script below) */
})();

/* v513 Pick your plan: the cards stack (the one behind settles back and dims a little as the next slides over it),
   the plan on top shows in the held column, and the hero's film shrinks into the title's frame and plays on there
   (first into a thin line between "your" and "plan", then the words part and it opens — the offices' move). */
(() => {
  const sec = document.querySelector('[data-pk-sec]'); if (!sec) return;
  const cards = [...sec.querySelectorAll('[data-pk-card]')];
  cards.forEach((c) => c.querySelectorAll('.pk__rows li').forEach((li, i) => li.style.setProperty('--r', i)));
  const wide = matchMedia('(min-width: 1024px)'), still = matchMedia('(prefers-reduced-motion: reduce)');
  const clamp = (v) => Math.max(0, Math.min(1, v)), lerp = (a, b, t) => a + (b - a) * t, smooth = (t) => t * t * (3 - 2 * t);
  /* the stack */
  const stack = () => {
    if (true) {   /* v581: no stack — the cards simply scroll by, one after another */ cards.forEach((c) => { c.style.removeProperty('--sc'); c.style.removeProperty('--dim'); }); return; }
    cards.forEach((c, i) => {
      const n = cards[i + 1]; if (!n) { c.style.setProperty('--sc', '1'); c.style.setProperty('--dim', '0'); return; }
      const r = c.getBoundingClientRect(), nr = n.getBoundingClientRect();
      const k = clamp((r.top + r.height - nr.top) / Math.max(1, r.height));
      c.style.setProperty('--sc', (1 - 0.06 * k).toFixed(4)); c.style.setProperty('--dim', (0.12 * k).toFixed(3));
    });
  };
  /* (v514: no film flight into the title — removed on request) */
  /* the plan on top shows in the held column */
  const now = sec.querySelector('.pk__now');
  const nEl = now && now.querySelector('[data-pk-name]'), lEl = now && now.querySelector('[data-pk-line]'), tEl = now && now.querySelector('[data-pk-text]');
  let cur = 0, tm = 0;
  const pick = () => {
    if (!now) return; let best = 0;
    cards.forEach((c, i) => { if (c.getBoundingClientRect().top < innerHeight * 0.55) best = i; });
    if (best === cur) return; cur = best; const c = cards[best];
    /* v581: the old plan leaves upward, the new one rises in line by line (name · line · words) */
    clearTimeout(tm); now.classList.remove('is-enter'); now.classList.add('is-leave');
    const idx = now.querySelector('[data-pk-idx]'); if (idx) idx.textContent = String(best + 1).padStart(2, '0');   /* v604 counter + segments */
    now.querySelectorAll('.pk__segs > i').forEach((g, i) => g.classList.toggle('is-on', i <= best));
    tm = setTimeout(() => { nEl.textContent = c.querySelector('.pk__name').textContent; lEl.textContent = c.dataset.line; tEl.textContent = c.dataset.text;
      now.classList.remove('is-leave'); void now.offsetWidth; now.classList.add('is-enter'); }, 320);
  };
  let q = false;
  const tick = () => { q = false; stack(); pick(); };
  addEventListener('scroll', () => { if (!q) { q = true; requestAnimationFrame(tick); } }, { passive: true });
  addEventListener('resize', tick); wide.addEventListener('change', tick); tick();
})();

/* v528 About hero: the photo slider (autoplay with a progress line, the cards pick a slide; pauses on hover, off
   screen, hidden tab) and, on wider screens, the flight — while the page scrolls to "Who we are", the photo in view
   leaves the box, shrinks and takes the arch, landing as that section's photo (reversible, scroll-driven). */
(() => {
  const sec = document.querySelector('[data-ahs]'); if (!sec) return;
  const box = sec.querySelector('.ahs__box'), slides = [...sec.querySelectorAll('.ahs__slide')], cards = [...sec.querySelectorAll('.ahs__card, .ahs__seg')];
  const track = sec.querySelector('.ahs__track'), bar = sec, now = sec.querySelector('.ahs__now');
  const copy = sec.querySelector('.ahs__copy'), nav = sec.querySelector('.ahs__nav'), slidesEl = sec.querySelector('.ahs__slides'), shade = sec.querySelector('.ahs__shade');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches, n = slides.length, DUR = 4000;   /* v658: 4 s a photo (was 6.5) */
  let cur = 0, start = performance.now(), hold = false, flying = false, visible = true;
  requestAnimationFrame(() => requestAnimationFrame(() => sec.classList.add('is-in')));
  const go = (k) => {
    cur = (k + n) % n; start = performance.now();
    slides.forEach((s, i) => s.classList.toggle('is-on', i === cur));
    cards.forEach((c, i) => { c.classList.toggle('is-on', i === cur); if (i === cur) c.setAttribute('aria-current', 'true'); else c.removeAttribute('aria-current'); c.classList.toggle('is-past', i < cur); });
    if (track) track.style.setProperty('--at', String(Math.min(cur, Math.max(0, n - 2))));
    now.textContent = String(cur + 1).padStart(2, '0');
  };
  cards.forEach((c, i) => c.addEventListener('click', () => go(i)));
  /* v529: no pause on hover — the slides always run */
  if ('IntersectionObserver' in window) new IntersectionObserver(([e]) => { visible = e.isIntersecting; }, { threshold: 0.2 }).observe(box);
  const loop = (t) => {
    if (!reduce && !hold && !flying && visible && !document.hidden) {
      const f = (t - start) / DUR;
      if (f >= 1) go(cur + 1); else bar.style.setProperty('--ap', f.toFixed(4));
    } else if (hold || flying || !visible || document.hidden) { start = t - (parseFloat(bar.style.getPropertyValue('--ap')) || 0) * DUR; }
    requestAnimationFrame(loop);
  };
  go(0); requestAnimationFrame(loop);

  /* the flight */
  const pic = document.querySelector('.aw__pic'), pimg = pic && pic.querySelector('img'); if (!pic || !pimg) return;
  const live = matchMedia('(min-width: 900px) and (prefers-reduced-motion: no-preference)');
  const clamp = (v) => Math.max(0, Math.min(1, v)), lerp = (a, b, t) => a + (b - a) * t, ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  const rad = (el) => parseFloat(getComputedStyle(el).borderTopLeftRadius) || 0;
  const radB = (el) => parseFloat(getComputedStyle(el).borderBottomLeftRadius) || 0;   /* the arch: 999 on top, 28 at the bottom */
  const awSec = pic.closest('.aw');
  let flyer = null, q = false, shown = -1;
  const swapPic = () => {   /* the arch shows the photo that flew in */
    const si = slides[cur].querySelector('img');
    if (shown === cur) return; shown = cur;
    pimg.srcset = si.getAttribute('srcset') || ''; pimg.src = si.getAttribute('src'); pimg.alt = si.alt;
    if (flyer) { const fi = flyer.firstChild; fi.srcset = pimg.srcset; fi.sizes = '60vw'; fi.src = pimg.src; }
  };
  const rest = () => { flying = false; if (flyer) flyer.style.display = 'none'; pic.style.visibility = ''; slidesEl.style.visibility = ''; shade.style.visibility = ''; box.style.background = '';
    copy.style.removeProperty('--ahs-o'); copy.style.opacity = ''; nav.style.opacity = ''; sec.classList.remove('is-away'); };
  /* 2026-12-18: the flight's length is measured on resize only, and once the flight is settled at either end the
     frame does nothing (it read two rects and rewrote styles on every scroll frame — the About page's scroll hitches) */
  let Dc = 0, settled = '';
  const measureD = () => { const P = pic.getBoundingClientRect(); Dc = Math.max(1, P.top + scrollY - (innerHeight - P.height) / 2); settled = ''; };
  addEventListener('resize', measureD); addEventListener('load', measureD);
  const render = () => {
    q = false;
    if (!live.matches) { if (awSec) awSec.classList.remove('is-fly'); rest(); return; }
    if (!Dc) measureD();
    const t0 = clamp(scrollY / Dc), end = t0 <= 0 ? 'top' : t0 >= 1 ? 'end' : '';
    if (awSec) { awSec.classList.add('is-fly'); awSec.style.setProperty('--awt', t0.toFixed(3)); }   /* 2026-12-20: Who we are comes in with the flight (homepage --s1/--s3) */
    if (end && end === settled) return;
    settled = end;
    const P = pic.getBoundingClientRect(), A = box.getBoundingClientRect();
    const D = Dc;
    const t = clamp(scrollY / D);
    if (t <= 0) { rest(); return; }
    if (t <= 0.06) sec.classList.remove('is-away');
    if (!flying) { flying = true; swapPic(); }
    sec.classList.toggle('is-away', t > 0.06);   /* v815: the words leave quickly once the photo sets off, and come straight back (with their motion) when you scroll back — no more scroll-tied fade */
    slidesEl.style.visibility = 'hidden'; shade.style.visibility = 'hidden'; box.style.background = 'transparent';
    if (t >= 1) { if (flyer) flyer.style.display = 'none'; pic.style.visibility = ''; return; }
    if (!flyer) { flyer = document.createElement('div'); flyer.className = 'ahs-flyer'; flyer.setAttribute('aria-hidden', 'true'); flyer.append(Object.assign(document.createElement('img'), { alt: '' })); document.body.append(flyer); shown = -1; swapPic(); }
    const e = ease(t), r0 = rad(box), tr = lerp(r0, P.width / 2, e), br = lerp(r0, radB(pic) || r0, e);
    const A0top = A.top + scrollY;   /* v583: start from where the box sat on screen (as if held), not from the box scrolling away under the header */
    Object.assign(flyer.style, { display: 'block', left: `${lerp(A.left, P.left, e)}px`, top: `${lerp(A0top, P.top, e)}px`, width: `${lerp(A.width, P.width, e)}px`, height: `${lerp(A.height, P.height, e)}px`,
      borderRadius: `${tr}px ${tr}px ${br}px ${br}px / ${tr}px ${tr}px ${br}px ${br}px` });
    pic.style.visibility = 'hidden';
  };
  const ask = () => { if (!q) { q = true; requestAnimationFrame(render); } };
  addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask); live.addEventListener('change', ask);
  cards.forEach((c) => c.addEventListener('click', () => { shown = -1; }));
  render();
})();

/* v541 Home features row: plays in once (circles pop, lines draw, names rise, one feature after another) */
(() => {
  const row = document.querySelector('[data-fr]'); if (!row) return;
  if (!('IntersectionObserver' in window)) { row.classList.add('is-in'); return; }
  const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { row.classList.add('is-in'); io.disconnect(); } }, { rootMargin: '0px 0px -12% 0px' });
  io.observe(row);
  /* v722: each card plays in when it itself comes into view (the second row had played before it was seen), the cards of
     one line one after another */
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  let cards = [...row.querySelectorAll('.fr')]; cards.forEach((c) => { c.dataset.fs = 'arm'; });
  const cols = () => { const t0 = cards.length ? cards[0].offsetTop : 0; let n = 0; for (const c of row.querySelectorAll('.fr')) { if (c.offsetTop !== t0) break; n++; } return Math.max(1, n); };
  let q = false;
  const check = () => { q = false; const lim = innerHeight * 0.86, n = cols(); cards = cards.filter((c) => { if (c.getBoundingClientRect().top < lim) { c.style.setProperty('--fsi', [...row.children].indexOf(c) % n); c.dataset.fs = 'in'; return false; } return true; }); };
  addEventListener('scroll', () => { if (!q) { q = true; requestAnimationFrame(check); } }, { passive: true }); requestAnimationFrame(check);
})();



/* v557 Home other solutions: the postcard and the ticket arrive once */
(() => {
  const s = document.querySelector('[data-os]'); if (!s) return;
  if (!('IntersectionObserver' in window)) { s.classList.add('is-in'); return; }
  const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { s.classList.add('is-in'); io.disconnect(); } }, { rootMargin: '0px 0px -12% 0px' });
  io.observe(s.querySelector('.os__desk'));
  const io2 = new IntersectionObserver(([e]) => { if (e.isIntersecting) { s.querySelectorAll('.ey').forEach((l) => l.classList.add('ey-in')); io2.disconnect(); } }, { threshold: 0.05 });
  io2.observe(s.querySelector('.os__head'));
})();

/* v559 Home other solutions index: the row under the pointer (or focus) opens, the others close; the first by default */
(() => {
  const list = document.querySelector('[data-osl]'); if (!list) return;
  const rows = [...list.children];
  const open = (r) => rows.forEach((x) => x.classList.toggle('is-on', x === r));
  rows.forEach((r) => { r.addEventListener('pointerenter', () => open(r)); r.addEventListener('focusin', () => open(r)); });
  list.addEventListener('pointerleave', () => open(null));   /* v561: rows stay open; hover only lights the name */
})();

/* v566 Home: the photo slot in the Other solutions title — line → frame on arrival; then, while the Community section
   comes up, the photo leaves the slot and grows into that section's picture (its small framed card), which then opens
   as before (home.js). Scroll-driven, reversible; wider screens with motion. */
(() => {
  const os = document.querySelector('[data-os]'), slot = os && os.querySelector('[data-os-slot]'), cx = document.querySelector('[data-cx]');
  if (!slot) return;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  if (!reduce.matches && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { os.classList.add('is-slot'); setTimeout(() => { os.classList.add('is-slot2'); setTimeout(() => { os.classList.add('is-slot3'); dispatchEvent(new Event('scroll')); }, 950); }, 650); io.disconnect(); } }, { rootMargin: '0px 0px -12% 0px' });
    io.observe(slot);
  } else os.classList.add('is-slot', 'is-slot2', 'is-slot3');
  const media = cx && cx.querySelector('[data-cx-media]'); if (!media) return;
  const live = matchMedia('(min-width: 900px) and (prefers-reduced-motion: no-preference)');
  const clamp = (v) => Math.max(0, Math.min(1, v)), lerp = (a, b, t) => a + (b - a) * t, ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  let flyer = null, q = false;
  const off = (wait) => { if (flyer) flyer.style.display = 'none'; slot.classList.remove('is-away'); media.classList.toggle('is-os-wait', !!wait); };
  const render = () => {
    q = false;
    if (!live.matches) { off(false); return; }
    const C = cx.getBoundingClientRect(), vh = innerHeight, vw = document.documentElement.clientWidth;
    const sTop = slot.getBoundingClientRect().top + scrollY, cTop = C.top + scrollY;
    const s0 = sTop - vh * 0.42, s1 = cTop;        /* 0: the slot sits a little above the middle → 1: Community pins */
    const t = clamp((scrollY - s0) / Math.max(1, s1 - s0));
    if (!os.classList.contains('is-slot3')) { off(false); return; }   /* v577: scrolled past before the slot opened: the card shows as is */
    if (t <= 0 || t >= 1) { off(t < 1); return; }   /* until it leaves, the photo is the title's: Community's card waits empty */
    if (!flyer) { flyer = document.createElement('div'); flyer.className = 'os-flyer'; flyer.setAttribute('aria-hidden', 'true');
      const im = document.createElement('img'); im.alt = ''; const mi = media.querySelector('img'); im.src = slot.querySelector('img').currentSrc || slot.querySelector('img').src; mi.loading = 'eager'; im.addEventListener('load', () => {}, { once: true }); if (mi.complete && mi.naturalWidth) im.src = mi.currentSrc || mi.src; else mi.addEventListener('load', () => { im.src = mi.currentSrc || mi.src; }, { once: true }); flyer.append(im); document.body.append(flyer); }   /* v573: start from the slot's loaded photo, swap to the large one when ready */
    const A = slot.getBoundingClientRect();
    const B = { left: vw * 0.27, top: C.top + vh * 0.17, width: vw * 0.46, height: vh * 0.66 };   /* the card Community opens from (home.css --cx-tx / --cx-ty) */
    const e = ease(t), r = lerp(parseFloat(getComputedStyle(slot).borderTopLeftRadius) || 6, 24, e);
    Object.assign(flyer.style, { display: 'block', left: `${lerp(A.left, B.left, e)}px`, top: `${lerp(A.top, B.top, e)}px`, width: `${lerp(A.width, B.width, e)}px`, height: `${lerp(A.height, B.height, e)}px`, borderRadius: `${r}px` });
    slot.classList.add('is-away'); media.classList.add('is-os-wait');
  };
  addEventListener('scroll', () => { if (!q) { q = true; requestAnimationFrame(render); } }, { passive: true });
  addEventListener('resize', render); live.addEventListener('change', render); render();
})();

/* v567/v570 Home: the Community scene's photo flies into the reviews title's frame exactly as on the offices page —
   driven by the title itself (over a whole screen of scroll): the first 65% the photo travels and narrows into a thin
   line between "Our" and "members", then the line opens while the words part (--tg 0 → 1 on the slot); the frame
   shows its own photo once it has landed (--slot-o). Reversible; wider screens with motion. */
(() => {
  const cx = document.querySelector('[data-cx]'), tm = document.querySelector('body.hp #community'), slot = tm && tm.querySelector('[data-tm-slot]');
  if (!cx || !slot) return;
  const media = cx.querySelector('[data-cx-media]'), stage = cx.querySelector('.cx__stage'), src = media.querySelector('img');
  const live = matchMedia('(min-width: 768px) and (prefers-reduced-motion: no-preference)');
  const clamp = (v) => Math.max(0, Math.min(1, v)), lerp = (a, b, t) => a + (b - a) * t, inOut = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  const rad = (el) => parseFloat(getComputedStyle(el).borderTopLeftRadius) || 0;
  const probe = document.createElement('i'); probe.className = 'cx__probe'; probe.setAttribute('aria-hidden', 'true'); stage.append(probe);
  let flyer = null, q = false;
  const off = () => { slot.style.removeProperty('--tg'); slot.style.removeProperty('--slot-o'); media.style.removeProperty('visibility'); if (flyer) flyer.style.display = 'none'; };
  const render = () => {
    q = false;
    if (!live.matches || !cx.classList.contains('is-live')) { off(); return; }
    const vh = innerHeight, t = clamp((vh * 1.2 - slot.getBoundingClientRect().top) / vh);
    const g = inOut(clamp((t - 0.65) / 0.35));
    slot.style.setProperty('--tg', g.toFixed(3));
    slot.style.setProperty('--slot-o', t >= 1 ? '1' : '0');
    const flying = t > 0 && t < 1;
    if (!flying) { media.style.removeProperty('visibility'); if (flyer) flyer.style.display = 'none'; return; }
    if (!flyer) { flyer = document.createElement('div'); flyer.className = 'tm-flyer'; flyer.setAttribute('aria-hidden', 'true'); flyer.append(Object.assign(document.createElement('img'), { alt: '' })); document.body.append(flyer); }
    const fi = flyer.firstChild; if (!fi.src) { fi.srcset = src.getAttribute('srcset') || ''; fi.sizes = '60vw'; fi.src = src.getAttribute('src'); }
    const A = probe.getBoundingClientRect(), B = slot.getBoundingClientRect(), e0 = clamp(t / 0.65), e = e0 * e0 * (3 - 2 * e0);
    const Ln = { left: B.left + B.width / 2 - 1.5, top: B.top, width: 3, height: B.height };
    const p = t < 0.65
      ? { left: lerp(A.left, Ln.left, e), top: lerp(A.top, Ln.top, e), width: lerp(A.width, Ln.width, e), height: lerp(A.height, Ln.height, e), r: lerp(rad(probe), 2, e) }
      : { left: Math.min(B.left, Ln.left), top: B.top, width: Math.max(3, B.width), height: B.height, r: lerp(2, rad(slot) || 8, g) };
    Object.assign(flyer.style, { display: 'block', left: `${p.left}px`, top: `${p.top}px`, width: `${p.width}px`, height: `${p.height}px`, borderRadius: `${p.r}px` });
    media.style.visibility = 'hidden';
  };
  addEventListener('scroll', () => { if (!q) { q = true; requestAnimationFrame(render); } }, { passive: true });
  addEventListener('resize', render); live.addEventListener('change', render); render();
})();


/* v575 ONE VISIBLE GAP, every page (replaces v549). The held full-screen scenes (a sticky 100svh stage) keep empty air
   above / below their content; the next section is pulled in by that much, so the gap you SEE between any two sections
   (and before the footer) is the standard --sec-gap. Layout boxes (offsets, no transforms) of the stage's content. */
(() => {
  const main = document.querySelector('main'); if (!main) return;
  const wide = matchMedia('(min-width: 900px)');
  const small = () => (matchMedia('(max-width: 767px)').matches ? 1 : 0.55);   /* v780 the logos band's gap, as a share of --sec-gap · v788 phones: the full standard gap (it read cramped) */
  const SEL = 'h1,h2,h3,p,li,figure,img,video,picture,a.btn,.btn,svg,button,[class*="__nav"],.osl__row,.pk__card,.mb__card,.tm__card,.fr,[class*="__card"],[class*="__media"],[class*="__pic"],[class*="__art"],[class*="__box"],.osx__panel,.qm__form';   /* v613: a held panel's own ground counts (Other solutions) */
  const top = (el, root) => { let y = 0, e = el; while (e && e !== root) { y += e.offsetTop; e = e.offsetParent; if (e && !root.contains(e)) return null; } return e === root ? y : null; };
  const stageOf = (s) => [s, ...s.querySelectorAll(':scope > *, :scope > * > *')].find((e) => getComputedStyle(e).position === 'sticky' && !e.matches('.pk__side')) || null;   /* v613: Pick your plan's sticky side column is not a held scene (the cards set its end) */
  const span = (stage) => {
    let lo = Infinity, hi = -Infinity;
    stage.querySelectorAll(SEL).forEach((el) => {
      if (!el.offsetParent) return;   /* v580: decorative pictures and films count too: they fill the screen */
      const cs = getComputedStyle(el); if (cs.display === 'none') return;
      if (el.closest('.visually-hidden, [hidden], .wi__zoom') || (el.closest('details:not([open])') && !el.closest('summary'))) return;   /* v746: closed answers, screen-reader text and hidden layers are not content you see */
      const y = top(el, stage); if (y == null || el.offsetHeight < 4) return;
      lo = Math.min(lo, y); hi = Math.max(hi, y + el.offsetHeight);
    });
    return lo === Infinity ? null : { lead: Math.max(0, lo), trail: Math.max(0, stage.clientHeight - hi) };
  };
  const fit = () => {
    const kids = [...main.children].filter((e) => e.offsetHeight > 0);
    kids.forEach((k) => k.style.removeProperty('margin-top'));   /* v753: phones too (their own --sec-gap) */
    const probe = document.createElement('div'); probe.style.cssText = 'position:absolute;visibility:hidden;height:var(--sec-gap)';   /* v734: --sec-gap is a clamp() — measure it (parseFloat gave NaN → the 147 fallback) */
    document.body.appendChild(probe); const gap = probe.offsetHeight || 147; probe.remove();
    const info = kids.map((k) => { const st = stageOf(k); const sp = st ? span(st) : span(k); if (sp) sp.held = !!st; return sp; });   /* v728: every section, not only the held scenes — its own inner air counts too */
    /* v643: the Connection photo opens from a clip — the air above that clip (at rest, --cx-g 0) counts as its lead */
    kids.forEach((k, i) => {
      const m = k.matches('.cx.is-live') && k.querySelector('.cx__media'); if (!m) return;
      const g0 = k.style.getPropertyValue('--cx-g'); k.style.setProperty('--cx-g', '0');
      const cut = parseFloat((getComputedStyle(m).clipPath.match(/inset\(([\d.]+)px/) || [])[1]) || 0;
      if (g0) k.style.setProperty('--cx-g', g0); else k.style.removeProperty('--cx-g');
      if (cut) info[i] = { lead: ((info[i] && info[i].lead) || 0) + cut, trail: (info[i] && info[i].trail) || 0, cut };
    });
    for (let i = 1; i < kids.length; i++) {
      const trail = (info[i - 1] && info[i - 1].trail) || 0, lead = (info[i] && info[i].lead) || 0;
      const near = kids[i].matches('.lgs, [data-gap="small"]') || kids[i - 1].matches('.lgs');   /* v900: a section can ask for the small gap above it */   /* v780 the logos band (Home, About): a smaller gap above and below it, on request */
      if (!trail && !lead && !near) continue;
      const g = near ? Math.round(gap * small()) : Math.max(parseFloat(getComputedStyle(kids[i]).marginTop) || 0, gap);
      const gx = g + (!wide.matches && kids[i - 1].matches('.tm') ? 40 : 0);   /* v850 phones: the testimonials' slider row (cards stacked, arrows) reads tighter than it is — a little more air after it */   /* v734: an old fixed CSS margin never shrinks the standard gap */
      const floor = wide.matches || (info[i - 1] && info[i - 1].held) ? 24 - ((info[i] && info[i].cut) || 0) : -trail;   /* v759: never over a held (sticky) scene */   /* v753 phones: the margin may eat into the previous section's empty bottom padding (never its content) */
      kids[i].style.setProperty('margin-top', `${Math.round(Math.max(floor, gx - trail - lead))}px`, 'important');   /* v580: never below a small gap — no overlap */
    }
    const lastI = kids.length - 1, foot = document.querySelector('footer');
    kids[lastI].style.removeProperty('margin-bottom');
    if (foot && info[lastI]) {   /* v728: the same visible gap before the footer's own first content */
      const fl = (span(foot) || { lead: 0 }).lead, tr = info[lastI].trail || 0;
      const gf = kids[lastI].matches('.lgs') ? Math.round(gap * small()) : gap;   /* v780 */
      kids[lastI].style.setProperty('margin-bottom', `${Math.round(Math.max(wide.matches ? 24 : -tr, gf - tr - fl))}px`, 'important');
    }
  };
  let t = 0; const q = () => { clearTimeout(t); t = setTimeout(fit, 200); };
  addEventListener('load', q); addEventListener('resize', q); wide.addEventListener('change', q); if (document.fonts) document.fonts.ready.then(q); q();
})();

/* v578 the visit pop-up: a "Book a visit" that names a plan (data-plan) preselects it in "What are you looking for?" */
document.addEventListener('click', (e) => {
  const t = e.target.closest('[data-open-dialog="visit"][data-plan]'); if (!t) return;
  const sel = document.querySelector('#visit select[name="need"], #visit select[name="office"]'); if (!sel) return;   /* v650: a dropdown now; offices landing: which space */
  const v = ({ coworking: 'hot-desk', 'meeting-event': 'meeting-room' })[t.dataset.plan] || t.dataset.plan;
  if ([...sel.options].some((o) => o.value === v)) sel.value = v;
}, true);

/* v584 About · Who we are plays in once (underlines draw, the purpose bar grows) */
(() => {
  const s = document.querySelector('.aw'); if (!s) return;
  if (!('IntersectionObserver' in window)) { s.classList.add('is-in'); return; }
  const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { s.classList.add('is-in'); io.disconnect(); } }, { rootMargin: '0px 0px -12% 0px' });
  io.observe(s);
})();

/* v588 every text block enters: any heading / line / call in main that has no entrance of its own (outside the
   choreographed scenes) rises in when it reaches the screen; About · Who we are plays as one wave. */
(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) return;
  const SCENES = '.sf-hero,.rv,.wi,.cx,.qm,.ahs,.abs,.apn,.ax,.fz,.mj,.fh,.pk,.os,.ftr--row,.ah2,.fu,.hx,.oc,.wr,.ox,#floors,#offices-home,dialog,[aria-hidden="true"]';
  const has = (el) => { for (let e = el; e && e.tagName !== 'MAIN'; e = e.parentElement) { if (e.hasAttribute('data-hr') || e.hasAttribute('data-m') || e.hasAttribute('data-lr') || e.classList.contains('is-lr') || e.classList.contains('m-auto') || /__in\b|sf-in|reveal/.test(e.className)) return true; } return false; };
  const els = [...document.querySelectorAll('main h2, main h3, main p, main li, main .btn, main a.link')]
    .filter((el) => el.offsetParent && el.textContent.trim() && !el.closest(SCENES) && !has(el));
  const aw = document.querySelector('.aw');
  if (aw) aw.querySelectorAll('.aw__lab, .aw__title, .aw__purpose').forEach((el, i) => { el.classList.add('m-auto'); el.style.setProperty('--ma', i); });
  els.forEach((el) => { el.classList.add('m-auto'); const sib = [...el.parentElement.children].filter((c) => c.classList.contains('m-auto')); el.style.setProperty('--ma', Math.min(5, sib.indexOf(el))); });
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('m-auto--in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -12% 0px' });
  document.querySelectorAll('.m-auto').forEach((el) => { if (el.getBoundingClientRect().top < innerHeight * 0.88) el.classList.add('m-auto--in'); else io.observe(el); });
})();

/* v589 privacy policy: the contents list follows the section you are reading */
(() => {
  const links = [...document.querySelectorAll('[data-lg-toc]')]; if (!links.length || !('IntersectionObserver' in window)) return;
  const map = new Map(links.map((a) => [a.getAttribute('href').slice(1), a]));
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { links.forEach((a) => a.classList.remove('is-on')); const a = map.get(e.target.id); if (a) a.classList.add('is-on'); } }), { rootMargin: '-30% 0px -60% 0px' });
  map.forEach((_, id) => { const s = document.getElementById(id); if (s) io.observe(s); });
})();

/* v614 the same entrance where a scene turns into a plain list: on phones the pinned scenes (Home concept, The space
   features, Other solutions cards, Contact) stack and their text had no motion; on every width the line under the
   contact form. Only text that is fully shown when it arrives gets it (anything another system already hides is left). */
(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) return;
  const run = () => {
    const phone = matchMedia('(max-width: 899px)').matches;
    const sel = (phone ? ['.abs', '.fz', '.osx', '.fu', '.fu__row > *'] : ['.fu__more', '.fu__row > *']).map((s) => s.includes('__') ? s : `${s} h2, ${s} h3, ${s} p, ${s} li, ${s} .btn, ${s} a.link`).join(',');
    const shown = (el) => { for (let e = el; e && e.tagName !== 'MAIN'; e = e.parentElement) { const c = getComputedStyle(e); if (parseFloat(c.opacity) < 0.95 || (c.transform !== 'none' && c.transform !== 'matrix(1, 0, 0, 1, 0, 0)')) return false; } return true; };
    const els = [...document.querySelectorAll(sel)].filter((el) => el.offsetParent && el.textContent.trim() && !el.closest('[aria-hidden="true"],dialog,[data-hr]')
      && !el.classList.contains('m-auto') && !el.parentElement.closest('.m-auto') && el.getBoundingClientRect().top > innerHeight * 0.9 && shown(el))
      .filter((el, i, a) => !a.some((o) => o !== el && o.contains(el)));
    if (!els.length) return;
    els.forEach((el) => { el.classList.add('m-auto'); const sib = [...el.parentElement.children].filter((c) => c.classList.contains('m-auto')); el.style.setProperty('--ma', Math.min(4, sib.indexOf(el))); });
    const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('m-auto--in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -10% 0px' });
    els.forEach((el) => io.observe(el));
  };
  const go = () => { setTimeout(run, 300); setTimeout(run, 1600); };   /* second pass: text whose wrapper was still settling at load */
  if (document.readyState === 'complete') go(); else addEventListener('load', go, { once: true });
})();


/* v618 footer "Back to top" on every page (its handler lived inside a homepage-only block) */
document.addEventListener('click', (e) => {
  const b = e.target.closest('[data-to-top]'); if (!b || e.defaultPrevented) return;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (window.resvesScrollTo) window.resvesScrollTo(0); else scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
  const logo = document.querySelector('.site-logo'); if (logo) logo.focus({ preventScroll: true });
});
/* v621 Home hero facts: each number counts up once as its stat rises (keeps the decimal comma/point, the year
   counts from 2010); skipped with reduced motion */
(() => {
  if (!document.body.classList.contains('hp') || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const facts = [...document.querySelectorAll('.sf-hero .uh__facts li')];
  const pre = facts.map((li) => { const b = li.querySelector('b'); return b ? [(parseFloat(getComputedStyle(li).animationDelay) || 0) * 1000, b.getBoundingClientRect().width] : null; });   /* 2026-12-20 speed: all reads first */
  facts.forEach((li, i) => {
    const b = li.querySelector('b'); if (!b) return;
    const raw = b.textContent.trim(), m = raw.match(/^(\d+)([.,]\d+)?(.*)$/); if (!m) return;
    const dec = m[2] ? m[2].length - 1 : 0, sep = m[2] ? m[2][0] : '', end = parseFloat(m[1] + (m[2] ? '.' + m[2].slice(1) : ''));
    const from = end > 1000 ? end - 9 : 0, fmt = (v) => (dec ? v.toFixed(dec).replace('.', sep) : String(Math.round(v))) + m[3];
    const delayMs = pre[i][0];
    if (window.__heroReadyAt && performance.now() - window.__heroReadyAt > delayMs - 60) return;   /* 2026-12-20: the stat already rose (the first paint started the hero): it keeps its number */
    b.style.minWidth = pre[i][1] + 'px'; b.style.justifyContent = 'center';
    b.textContent = fmt(from);
    const go = () => setTimeout(() => {
      const t0 = performance.now(), d = 1100;
      const tick = (t) => { const p = Math.min(1, (t - t0) / d), e = 1 - Math.pow(1 - p, 3);
        b.textContent = fmt(from + (end - from) * e); if (p < 1) requestAnimationFrame(tick); };
      requestAnimationFrame(tick);
    }, Math.max(0, delayMs + 150 - (window.__heroReadyAt ? performance.now() - window.__heroReadyAt : 0)));
    const hero = li.closest('.sf-hero');
    if (!hero || hero.classList.contains('is-ready')) { go(); return; }
    const mo = new MutationObserver(() => { if (hero.classList.contains('is-ready')) { mo.disconnect(); requestAnimationFrame(go); } });
    mo.observe(hero, { attributes: true, attributeFilter: ['class'] });
  });
})();
/* v622 Blog index topic filter: pressing a topic shows only its cards (aria-pressed on the chips, an empty note when
   nothing matches); the cards fade back in */
(() => {
  const list = document.querySelector('.bl--v2 .bl__list'); if (!list) return;
  const chips = [...list.querySelectorAll('[data-bl-filter]')], cards = [...list.querySelectorAll('.bl__card')], none = list.querySelector('.bl__none');
  list.addEventListener('click', (e) => {
    const c = e.target.closest('[data-bl-filter]'); if (!c) return;
    const f = c.dataset.blFilter; let n = 0;
    chips.forEach((x) => x.setAttribute('aria-pressed', String(x === c)));
    cards.forEach((card) => { const on = f === 'all' || card.dataset.cat === f; card.hidden = !on; if (on) { n++;
      card.animate?.([{ opacity: 0, transform: 'translateY(12px)' }, { opacity: 1, transform: 'none' }], { duration: 450, easing: 'cubic-bezier(0.19, 1, 0.22, 1)' }); } });
    if (none) none.hidden = n > 0;
  });
})();
/* v628 Blog post cover: as tall as what is left of the first screen under the title (min 256px, max 672px); CSS
   keeps a fallback; phones use their 4:3 photo */
(() => {
  const c = document.querySelector('.bp__cover'); if (!c) return;
  const fit = () => {
    if (innerWidth < 600) { c.style.removeProperty('--bp-h'); return; }
    const top = c.getBoundingClientRect().top + scrollY;
    c.style.setProperty('--bp-h', Math.round(Math.min(672, Math.max(256, innerHeight - top - 28))) + 'px');
  };
  fit(); addEventListener('resize', fit, { passive: true }); document.fonts?.ready.then(fit);
})();

/* v632 Phones (≤767): the intro block — title, picture, line, text, price, button — one even gap between every row
   (16px, 12px on short screens); the picture takes the height left so the whole block fits one screen, centred
   between the header and the bottom edge. */
(() => {
  const hero = document.querySelector('[data-sf-hero]'), un = hero && hero.querySelector('.sf-next.un');
  const title = un && un.querySelector('#intro-title'), side = un && un.querySelector('.un__side'), frame = un && un.querySelector('.un__frame');
  if (!title || !side || !frame) return;
  const mq = matchMedia('(max-width: 767px)');
  let last = '';
  const fit = () => {
    if (!mq.matches || !hero.classList.contains('is-pinned')) { if (un.classList.contains('un--fit')) { un.classList.remove('un--fit'); last = ''; } return; }
    const H = un.clientHeight, hdr = document.querySelector('[data-lp-header]').offsetHeight;
    let G = 16, fh, avail, th, sh;
    for (const g of [16, 12]) {
      G = g; un.style.setProperty('--p-g', `${G}px`); un.classList.add('un--fit');
      th = title.offsetHeight; sh = side.offsetHeight;
      avail = H - hdr - G - th - G - G - sh - G;
      fh = Math.min(avail, Math.round(H * 0.4));
      if (fh >= 120) break;
    }
    fh = Math.max(110, fh);
    const top = Math.round(hdr + G + Math.max(0, (avail - fh) / 2));
    const key = `${top}|${fh}|${G}|${th}|${sh}`;
    if (key === last) return; last = key;
    un.style.setProperty('--p-tt', `${top}px`);
    un.style.setProperty('--p-ft', `${top + th + G}px`);
    un.style.setProperty('--p-fh', `${fh}px`);
    un.style.setProperty('--p-st', `${top + th + G + fh + G}px`);
    dispatchEvent(new Event('resize'));   /* the hero re-measures its flight target */
  };
  let t = 0;
  addEventListener('resize', () => { clearTimeout(t); t = setTimeout(fit, 180); });
  addEventListener('load', fit);
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(fit);
  new MutationObserver(fit).observe(hero, { attributes: true, attributeFilter: ['class'] });
  fit();
})();

/* v661 Private offices intro: the desk icon above "Find the right office…" — it takes the line's place, the line moves
   down under it (both are placed by the pinned hero's own rules; this only re-reads them on load / resize). */
(() => {
  const orb = document.querySelector('.un__orb'), cap = document.querySelector('.un__caption'); if (!orb || !cap) return;
  const wide = matchMedia('(min-width: 768px)');
  const place = () => {
    cap.style.removeProperty('margin-top');
    if (orb.classList.contains('is-placed')) { orb.style.removeProperty('top'); orb.classList.remove('is-placed'); }   /* v796: only undo its own placement — on phones the drawing's top is set by placeOrb (v299), wiping it threw the drawing up under the header */
    if (!wide.matches || !orb.closest('.sf-hero.is-pinned') || orb.offsetParent !== cap.offsetParent) return;
    const gap = 20;   /* v663: the icon under the line (on request) */
    orb.style.top = `${cap.offsetTop + cap.offsetHeight + gap}px`; orb.classList.add('is-placed');
  };
  addEventListener('load', place); addEventListener('resize', place); wide.addEventListener('change', place);
  if (document.fonts) document.fonts.ready.then(place); setTimeout(place, 600);
})();

/* v662 Private offices · What's included (desktop, on request): no travelling circle and no full-screen group views.
   The statement (label, two-line title, lead, line) sits wide on the ground; as the scene scrolls it shrinks and docks
   under the header, and three boxes rise in under it one after another — each group's five items, icon + text, small
   and stacked. Before the pricing both fade out (where the old view faded). Driven by the scene's own scroll map. */
(() => {
  const wi = document.querySelector('[data-wi]') || document.querySelector('.wi'), intro = wi && wi.querySelector('.ox__intro'), stage = wi && wi.querySelector('.wi__stage');
  const groups = wi ? [...wi.querySelectorAll('.ox > .ox__stage:not(.ox__intro)')] : [];
  const header = document.querySelector('[data-lp-header]');
  if (!wi || !intro || !stage || groups.length !== 3) return;
  const live = matchMedia('(min-width: 900px) and (prefers-reduced-motion: no-preference)');
  const inc = document.createElement('div'); inc.className = 'inc'; inc.setAttribute('aria-hidden', 'true');   /* the lists stay readable in the groups themselves */
  const wrap = document.createElement('div'); wrap.className = 'inc__row container'; inc.append(wrap);
  const boxes = groups.map((g, i) => {
    const b = document.createElement('div'); b.className = 'inc__box'; b.style.setProperty('--i', i);
    const n = document.createElement('p'); n.className = 'inc__num'; n.textContent = `0${i + 1}`;
    const h = document.createElement('h3'); h.className = 'inc__title'; h.textContent = ((g.querySelector('h3') || {}).textContent || '').trim();
    const ul = document.createElement('ul'); ul.className = 'inc__list';
    g.querySelectorAll('.wi__list li').forEach((li, j) => {
      const c = li.cloneNode(true); c.removeAttribute('style'); c.querySelectorAll('[data-lr]').forEach((x) => x.removeAttribute('data-lr'));
      /* v665: the client's own icon family (bold line + a slanted colour block) where it has the drawing; the others
         keep our line icon, drawn bolder with the same kind of colour block */
      const ic = c.querySelector('.wi__icon'), key = ic && ic.dataset.ic;
      const im = key && document.querySelector(`symbol#${key} image`), src = im && (im.dataset.href || im.getAttribute('href'));
      /* v702: one icon language everywhere — our thin line drawing on a soft circle (the client's raster icons had
         slanted blocks baked in) */
      if (ic) { ic.classList.add('is-line'); c.style.setProperty('--j', j); }
      ul.append(c);
    });
    b.append(n, h, ul); wrap.append(b); return b;
  });
  stage.append(inc);
  const clamp = (v) => Math.max(0, Math.min(1, v)), ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  let geo = null, q = false;
  /* v739: the dock is no longer scrubbed by the scroll — one small scroll into the scene sets it off and it plays on
     its own clock (same duration and curve up and down, interruptible from wherever it is) */
  const DUR = () => (parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--m-text')) || 1200);
  let kv = 0, goal = 0, last = 0, ticking = false;
  const tick = (now) => {
    const dt = last ? now - last : 16; last = now;
    const step = dt / Math.max(1, DUR());
    kv = goal > kv ? Math.min(goal, kv + step) : Math.max(goal, kv - step);
    render();
    if (kv !== goal) requestAnimationFrame(tick); else { ticking = false; last = 0; }
  };
  const aim = (g) => { if (g === goal && (ticking || kv === g)) return; goal = g; if (!ticking) { ticking = true; last = 0; requestAnimationFrame(tick); } };
  const measure = () => {   /* the statement's own block, untransformed, relative to the stage */
    const kids = [...intro.children].filter((k) => k.offsetHeight);
    if (!kids.length) return null;
    const keep = intro.style.transform; intro.style.transform = 'none';
    const S = stage.getBoundingClientRect(), I = intro.getBoundingClientRect();
    const rs = kids.map((k) => k.getBoundingClientRect());
    const lead0 = intro.querySelector('.wi__lead'), leadB = lead0 ? lead0.getBoundingClientRect().bottom : null;
    intro.style.transform = keep;
    const top = Math.min(...rs.map((r) => r.top)) - S.top, bot = Math.max(...rs.map((r) => r.bottom)) - S.top;
    const lb = leadB != null ? leadB - S.top : bot;
    return { top, h: bot - top, hd: lb - top, origin: top - (I.top - S.top), H: stage.clientHeight, head: header ? header.offsetHeight : 72 };
  };
  const off = () => { kv = goal = 0; document.documentElement.classList.remove('inc-on'); intro.style.removeProperty('--inc-o'); intro.style.removeProperty('transform'); intro.style.removeProperty('transform-origin'); inc.style.opacity = '0'; inc.style.visibility = 'hidden'; };
  const render = () => {
    q = false;
    const S = window.resvesSEG;
    if (!live.matches || !S || !wi.classList.contains('is-pinned')) { off(); return; }
    document.documentElement.classList.add('inc-on');
    if (!geo) geo = measure(); if (!geo) return;
    const p = clamp(-wi.getBoundingClientRect().top / Math.max(1, wi.offsetHeight - stage.offsetHeight));
    const t = clamp((p - S.s0) / (S.s1 - S.s0));
    if (t > 0.03) aim(1); else if (t <= 0.005) aim(0);                  /* v739: one scroll in docks it, back to the top undocks it */
    const k = ease(kv);                                                  /* the statement shrinks and docks, on its own clock */
    const s = 1 - 0.28 * k, dockTop = geo.head + 22;
    intro.style.setProperty('--inc-txt', (1 - clamp(k * 1.6)).toFixed(3));   /* the small line gives way; label, title, lead stay */
    const enter = Math.max(0, wi.getBoundingClientRect().top);          /* v664: while the scene comes up, the statement holds mid-screen */
    const mid = (geo.head + geo.H) / 2 - (geo.top + geo.h / 2);        /* v669: the statement's block sits exactly mid-screen (under the header) */
    const dy = (dockTop - geo.top) * k + mid * (1 - k) - enter;
    intro.style.transformOrigin = `50% ${geo.origin.toFixed(1)}px`;
    intro.style.transform = `translate3d(0, ${dy.toFixed(1)}px, 0) scale(${s.toFixed(4)})`;
    const below = dockTop + geo.hd * 0.72 + 44;                           /* where the boxes start, under the docked statement */
    inc.style.setProperty('--inc-top', `${Math.round(below)}px`);
    const e = wi.querySelector('.po2') ? ease(clamp((p - (S.a0 - 0.012)) / ((S.a1 - S.a0) * 0.4 + 0.012))) : 0;   /* leave before the pricing (v712: none left in the stage — it simply scrolls on) */
    inc.style.visibility = kv > 0.5 && e < 1 ? 'visible' : 'hidden';
    inc.style.opacity = (1 - e).toFixed(3);
    intro.style.setProperty('--inc-o', (1 - e).toFixed(3));
    /* v672: the boxes no longer follow the scroll — once the statement has docked they play in on their own, one
       after another (CSS), and leave together if the page goes back above */
    if (kv > 0.9 && goal === 1) inc.classList.add('is-shown'); else if (goal === 0) inc.classList.remove('is-shown');
    intro.style.setProperty('--inc-s', s.toFixed(4));
  };
  const queue = () => { if (!q) { q = true; requestAnimationFrame(render); } };
  addEventListener('scroll', queue, { passive: true });
  addEventListener('resize', () => { geo = null; intro.style.removeProperty('transform'); queue(); });
  live.addEventListener('change', () => { geo = null; queue(); });
  addEventListener('load', () => { geo = null; queue(); });
  if (document.fonts) document.fonts.ready.then(() => { geo = null; queue(); });
  queue();
})();

/* v681 Pick your plan: the workspace scene under the held head draws in when the column arrives */
(() => {
  const side = document.querySelector('.pk__side'); if (!side || !side.querySelector('.pk__scene')) return;
  if (!('IntersectionObserver' in window)) { side.classList.add('is-drawn'); return; }
  const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { side.classList.add('is-drawn'); io.disconnect(); } }, { threshold: 0.4 });
  io.observe(side.querySelector('.pk__scene'));
})();

/* v685 Other solutions (Memberships): the three cards play in one after another when the row comes into view */
(() => {
  const tr = document.querySelector('.osx--grid .osx__track'); if (!tr) return;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) { tr.classList.add('is-in'); return; }
  tr.classList.add('is-armed');
  /* v693: only once the cards are well on screen (they had played before they were seen) */
  const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { tr.classList.add('is-in'); io.disconnect(); } }, { threshold: 0.4 });
  io.observe(tr);
})();

/* v710 Private offices (desktop, no pinned stage): each part of What's included · offices · Location rises in when it
   comes into view; the parts of one row follow each other (--sx) */
(() => {
  const wi = document.querySelector('[data-wi]') && document.querySelector('main'); if (!wi || !document.querySelector('.wi--flow') || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const groups = [
    [...wi.querySelectorAll('.po2__head > *, .po2__title, .po2__intro')],
    [...wi.querySelectorAll('.po2__col, .po2__foot')],   /* v740: the foot row plays right after the four cards (one group) */
    [...wi.querySelectorAll('.og__left > *, .og__right > :not(.og__list)')],
    [...wi.querySelectorAll('.og__map, .og__pic[data-og-first]')],
    [...wi.querySelectorAll('.og__list > li')],
  ];
  const wide = matchMedia('(min-width: 900px)');
  let armed = [], q = false;
  /* data attributes (some scripts here rewrite these elements' class / style) */
  const ogOne = document.querySelector('.wi--flow .og__one'), ogList = ogOne && ogOne.querySelector('.og__list');
  const check = () => { q = false; const lim = innerHeight * 0.88; armed = armed.filter((el) => { if (el.dataset.sx === 'in') return false;
    if (el.getBoundingClientRect().top < lim) { el.dataset.sx = 'in';
    if (el.matches('.po2__col')) wi.querySelectorAll('.po2__foot[data-sx="arm"]').forEach((f) => { f.dataset.sx = 'in'; });   /* v740: with the cards, not when it reaches the screen */
    if (ogOne && ogOne.contains(el)) { ogOne.classList.add('og-go'); ogOne.querySelectorAll('[data-lr]').forEach((x) => x.classList.add('is-lr')); if (ogList) setTimeout(() => ogList.classList.add('is-drawn'), 300); }   /* v712: Location's own reveal, now outside the stage */
    return false; } return true; }); };
  /* v753 phones: Location's lines wait for og-go / is-drawn, which only the desktop pass gave them (they never showed) */
  if (ogOne && !wide.matches && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver(([e]) => { if (!e.isIntersecting) return; ogOne.classList.add('og-go'); ogOne.querySelectorAll('[data-lr]').forEach((x) => x.classList.add('is-lr'));
      if (ogList) setTimeout(() => ogList.classList.add('is-drawn'), 300); io.disconnect(); }, { rootMargin: '0px 0px -12% 0px' });
    io.observe(ogOne.closest('section') || ogOne);   /* the panel itself has no box (display: contents) — watch its section */
  }
  const arm = () => {
    if (!wide.matches) return;
    groups.forEach((g) => g.forEach((el, i) => { if (el.dataset.sx) return; el.dataset.sx = 'arm'; el.dataset.sxi = String(Math.min(i, 7)); armed.push(el); }));
    requestAnimationFrame(check);
  };
  addEventListener('scroll', () => { if (!q) { q = true; requestAnimationFrame(check); } }, { passive: true });
  arm(); wide.addEventListener('change', arm);
})();

/* v759 PHONES (≤767px): one spacing rhythm inside every section. Each section's visible blocks are read in order
   (labels, titles, texts, buttons, pictures, cards — never the inside of a card) and the gap between two stacked
   blocks is set from one table, whatever the old margins / gaps / paddings were. Heroes, held (sticky) scenes and
   positioned layers are left alone. Runs before the section-gap engine (which then sees the final heights). */
(() => {
  const main = document.querySelector('main'); if (!main) return;
  const mq = matchMedia('(max-width: 767px)');
  const T = {   /* previous kind → next kind: px */
    label: { head: 12, sub: 12, text: 12, act: 16, card: 24, label: 12 },
    head: { label: 24, head: 12, sub: 16, text: 16, act: 20, card: 32 },
    sub: { label: 24, head: 24, sub: 12, text: 8, act: 16, card: 16 },
    text: { label: 32, head: 32, sub: 24, text: 12, act: 20, card: 32 },
    act: { label: 32, head: 32, sub: 20, text: 20, act: 12, card: 20 },   /* v809: a button / link sits as far from what is under it as from what is above it (20) */
    card: { label: 32, head: 32, sub: 16, text: 12, act: 20, card: 16 },
  };
  const MEDIA = /^(FIGURE|IMG|VIDEO|PICTURE|FORM|SVG|CANVAS|IFRAME|DETAILS|TABLE)$/;
  const kind = (e) => {
    if (e.matches('.label, .eyebrow, [class*="__kicker"], [class*="__step"]')) return 'label';
    if (/^H[12]$/.test(e.tagName)) return 'head';
    if (/^H[3-6]$/.test(e.tagName)) return 'sub';
    if (e.matches('.btn, .actions, a.link, button, [class*="__actions"]')) return 'act';
    if (/^(P|BLOCKQUOTE|DL|LI)$/.test(e.tagName)) return 'text';
    return 'card';
  };
  const cardish = (e) => { const c = getComputedStyle(e);
    const clear = /,\s*0\)$|transparent/.test(c.backgroundColor);   /* a fully transparent ground */
    if (parseFloat(c.borderTopWidth) > 0 && c.borderTopStyle !== 'none' && e.offsetWidth > 200) return true;   /* a row with a rule on top moves as one */
    return c.backgroundImage !== 'none' || ((!clear || parseFloat(c.borderTopWidth) > 0) && parseFloat(c.borderTopLeftRadius) > 6); };
  const shown = (e) => { const c = getComputedStyle(e); return c.display !== 'none' && c.visibility !== 'hidden' && e.offsetHeight > 3 && e.offsetWidth > 3; };
  const loose = (e) => { const p = getComputedStyle(e).position; return p === 'absolute' || p === 'fixed' || p === 'sticky'; };
  const top = (el) => { let y = 0, e = el; while (e) { y += e.offsetTop; e = e.offsetParent; } return y; };
  const blocksOf = (sec) => {
    const out = [];
    const walk = (el) => { for (const k of el.children) {
      if (k.matches('[hidden], .visually-hidden, dialog, [aria-hidden="true"], script, style, template')) continue;
      if (getComputedStyle(k).display === 'contents') { walk(k); continue; }
      if (!shown(k) || loose(k)) continue;
      if (k.tagName === 'LI' && !cardish(k)) { if (k.textContent.trim() || k.querySelector('img, svg')) out.push(k); continue; }   /* a list line is one block (its icon and text together) */
      if (MEDIA.test(k.tagName.toUpperCase()) || /^(H[1-6]|P|BLOCKQUOTE|DL)$/.test(k.tagName) || k.matches('.cn, .btn, .actions, a.link, .ofx__teaser, button, [class*="__actions"], [class*="__obj"], [class*="__art"]') || cardish(k)) { out.push(k); continue; }
      walk(k);
    } };
    walk(sec); return out;
  };
  const skipSec = (sec, i) => i === 0 || sec.matches('.sf-hero, .ahs, .mj, .fh, .bl__hero, .bp__hero, .lg__hero, .cv, .fv, .apn, [data-sf-hero], .cs, .ho') ||
    [sec, ...sec.querySelectorAll('*')].some((e) => getComputedStyle(e).position === 'sticky');
  const done = new Set();
  const run = () => {
    done.forEach((e) => e.style.removeProperty('margin-top')); done.clear();
    if (!mq.matches) return;
    [...main.children].filter((s) => s.offsetHeight > 0).forEach((sec, i) => {
      if (skipSec(sec, i)) return;
      const bl = blocksOf(sec);
      let prev = null, prevB = 0;
      bl.forEach((b) => {
        const t = top(b);
        if (prev && t >= prevB - 2 && getComputedStyle(b).display !== 'inline') {
          /* an item of a multi-column grid / wrapping row: the first one moves the whole grid (its row stays level),
             the others keep the grid's own gaps */
          const par = b.parentElement, pc = par && getComputedStyle(par);
          const multi = pc && (pc.display.includes('grid') ? pc.gridTemplateColumns.split(' ').length > 1 : (pc.display.includes('flex') && pc.flexDirection.startsWith('row') && pc.flexWrap !== 'nowrap'));
          const first = multi && [...par.children].find((c) => shown(c)) === b;
          const mover = multi ? (first ? par : null) : b;
          if (mover) {
            if (sec.id === 'floors' && b.matches('.wk__card')) { if (b.previousElementSibling && b.previousElementSibling.matches('.wk__card')) { b.style.setProperty('margin-top', '12px', 'important'); done.add(b); } prev = b; prevB = top(b) + b.offsetHeight; return; }   /* v873: floor cards box to box */
            if (sec.id === 'plans' && b.matches('.pk__card')) { if (b.previousElementSibling && b.previousElementSibling.matches('.pk__card')) { b.style.setProperty('margin-top', '16px', 'important'); done.add(b); } prev = b; prevB = top(b) + b.offsetHeight; return; }   /* v868: plan cards 28px apart, box to box */
            const want = b.matches('.ax__lead') ? 2 : (sec.id === 'other-solutions' && (b.matches('.os__title') || b.closest('.os__desk'))) ? 28 : (sec.id === 'plans' && b.matches('.pk__title, .pk__lead')) ? 10 : T[kind(prev)][kind(b)];   /* v864: Other solutions — label, title and cards one even 28px apart */   /* v842: the line under COMMUNITY continues the title's sentence — about 13px between the letters, like the lines above */
            const d = Math.round(want - (t - prevB));
            let mt = (parseFloat(getComputedStyle(mover).marginTop) || 0) + d;
            if (mover.matches('.ox__h')) mt = Math.max(mt, 24);
            if (mover.matches('#quote .qm__text') && document.body.hasAttribute('data-cta-v2')) mt = 0;
            if (b.matches('#included article.ox__stage') && prev && prev.matches('.wi__lead') && document.body.hasAttribute('data-cta-v2')) mt = (parseFloat(getComputedStyle(mover).marginTop) || 0) + (40 - (t - prevB));   /* phones: 40px from the description to the first box (user, 2026-12-16) */
            if (mover.matches('.ofx__div-t') && document.body.hasAttribute('data-cta-v2')) mt = (parseFloat(getComputedStyle(mover).marginTop) || 0) + (56 - (t - prevB));   /* phones: the Team Space heading keeps 56px from the last office card (user, 2026-12-16) */   /* offices landings: the two quote lines are two lines, 12px apart (user, 2026-12-16) */
            if (mover.matches('#about .abs__panel--story:nth-child(n+3) .abs__h')) mt = 0;   /* v860: each concept story after the first opens 40px below the one before (its panel's own padding) */   /* v851: a group title never slides up under the cream box above it */
            if (mover.closest && mover.closest('#community .rv2--solo')) { prev = b; prevB = top(b) + b.offsetHeight; return; }
            if (mover.closest && (mover.closest('.mb__pills') || (innerWidth < 900 && mover.closest('#community .tm__grid')))) { prev = b; prevB = top(b) + b.offsetHeight; return; }   /* 2026-12-20: the plan pills and the phone reviews (re-ordered with CSS: cards, then the Google rating) keep their own spacing */   /* reviews on phones are re-ordered with CSS order (Google button after the cards): the DOM-order rhythm must not move them (2026-12-16) */
            if (Math.abs(d) > 1 || mover.matches('.ox__h')) { mover.style.setProperty('margin-top', `${mt}px`, 'important'); done.add(mover); }
          }
        }
        const bt = top(b), bb = bt + b.offsetHeight;
        if (!prev || bb > prevB) { prev = b; prevB = bb; }
      });
    });
  };
  let w = 0;
  const go = () => { if (w === innerWidth) return; w = innerWidth; run(); };
  go(); addEventListener('resize', () => { clearTimeout(go.t); go.t = setTimeout(go, 200); });
  if (document.fonts) document.fonts.ready.then(() => { w = 0; go(); });
})();

/* v764 PHONES (≤767px): one entrance for every section (header and footer untouched). Each content block — label,
   title, text, button, picture, card — waits hidden 20px low and rises in as it reaches the screen; blocks that
   arrive together follow each other 80ms apart (one wave). Heroes and held scenes keep their own entrances.
   Reduced motion: no entrance. */
(() => {
  const main = document.querySelector('main'); if (!main) return;
  if (!matchMedia('(max-width: 767px)').matches || matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) return;
  const shown = (e) => { const c = getComputedStyle(e); return c.display !== 'none' && c.visibility !== 'hidden' && e.offsetHeight > 3 && e.offsetWidth > 3; };
  const loose = (e) => { const p = getComputedStyle(e).position; return p === 'absolute' || p === 'fixed' || p === 'sticky'; };
  const cardish = (e) => { const c = getComputedStyle(e); const clear = /,\s*0\)$|transparent/.test(c.backgroundColor);
    return c.backgroundImage !== 'none' || ((!clear || parseFloat(c.borderTopWidth) > 0) && parseFloat(c.borderTopLeftRadius) > 6); };
  const BLOCK = /^(H[1-6]|P|BLOCKQUOTE|DL|FIGURE|IMG|VIDEO|PICTURE|FORM|SVG|DETAILS|TABLE)$/;
  const blocksOf = (sec) => {
    const out = [];
    const walk = (el) => { for (const k of el.children) {
      if (k.matches('[hidden], .visually-hidden, dialog, [aria-hidden="true"], script, style, template')) continue;
      if (getComputedStyle(k).display === 'contents') { walk(k); continue; }
      if (!shown(k) || loose(k)) continue;
      if (k.hasAttribute('data-hr')) continue;                    /* v900: section heads have their own wave */
      if (k.querySelector('[data-hr]')) { walk(k); continue; }
      /* a sideways row (scroller, marquee) enters as one piece — its items slide in from the side otherwise */
      const kc = getComputedStyle(k);
      if (k.children.length >= 1 && (/auto|scroll|hidden|clip/.test(kc.overflowX) && k.scrollWidth > k.clientWidth + 4)) { out.push(k); continue; }
      if (k.tagName === 'LI' || BLOCK.test(k.tagName.toUpperCase()) || k.matches('.cn, .btn, .actions, a.link, .ofx__teaser, button, [class*="__actions"], [class*="__obj"], [class*="__art"]') || cardish(k)) { out.push(k); continue; }
      walk(k);
    } };
    walk(sec); return out;
  };
  const skip = (sec, i) => (i === 0 && !sec.matches('.fu, .ct')) || sec.matches('.sf-hero, .ahs, .mj, .fh, .cv, .fv, [data-sf-hero]') ||   /* the contact page's one section is not a hero */
    [sec, ...sec.querySelectorAll('*')].some((e) => getComputedStyle(e).position === 'sticky');
  let batch = [], t = 0;
  const flush = () => { t = 0; batch.sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top || a.getBoundingClientRect().left - b.getBoundingClientRect().left)
    .forEach((el, k) => { const n = Math.min(k, 5); el.style.setProperty('--mr', n); el.dataset.mr = 'in';
      setTimeout(() => { el.dataset.mr = 'done'; el.style.removeProperty('--mr'); }, 900 + n * 80); }); batch = []; };   /* then back to its own transitions (hover etc.) */
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (!e.isIntersecting) return; io.unobserve(e.target); batch.push(e.target); if (!t) t = requestAnimationFrame(flush); }),
    { rootMargin: '0px 0px -8% 0px' });
  const arm = () => {
    [...main.children].filter((s) => s.offsetHeight > 0).forEach((sec, i) => {
      if (skip(sec, i)) return;
      blocksOf(sec).forEach((b) => { if (b.dataset.mr || b.getBoundingClientRect().top < innerHeight * 0.92) return; b.dataset.mr = 'arm'; io.observe(b); });   /* on screen / passed already: left as it is */
    });
  };
  if (document.readyState === 'complete') arm(); else addEventListener('load', arm, { once: true });
  setTimeout(arm, 1200);   /* also once everything has settled (late layout) */
})();

/* v768 PHONES · privacy contents: a compact bar that stays at the top while reading — where you are (03 / 08 + the
   section's title) and a thin progress line; tap it to open the full list, pick a section to jump and close it. */
(() => {
  const nav = document.querySelector('.lg__toc'); if (!nav) return;
  const links = [...nav.querySelectorAll('[data-lg-toc]')]; if (!links.length) return;
  const en = !(document.documentElement.lang || '').startsWith('pt');
  const bar = document.createElement('button');
  bar.type = 'button'; bar.className = 'lg__mbar'; bar.setAttribute('aria-expanded', 'false');
  bar.innerHTML = `<span class="lg__mbar-n"><b>01</b> / ${String(links.length).padStart(2, '0')}</span><span class="lg__mbar-t"></span><span class="lg__mbar-c" aria-hidden="true"></span><i class="lg__mbar-p" aria-hidden="true"></i>`;
  bar.setAttribute('aria-label', en ? 'Contents' : 'Índice');
  nav.prepend(bar);
  const n = bar.querySelector('b'), t = bar.querySelector('.lg__mbar-t'), p = bar.querySelector('.lg__mbar-p');
  const name = (a) => [...a.childNodes].filter((x) => x.nodeType === 3).map((x) => x.textContent).join('').trim();
  const set = (i) => { n.textContent = String(i + 1).padStart(2, '0'); t.textContent = name(links[i]); };
  set(0);
  const secs = links.map((a) => document.getElementById(a.getAttribute('href').slice(1))).filter(Boolean);
  const on = () => {
    let k = 0; secs.forEach((s, i) => { if (s.getBoundingClientRect().top < innerHeight * 0.35) k = i; }); set(k);
    const first = secs[0].getBoundingClientRect().top + scrollY, last = secs[secs.length - 1];
    const end = last.getBoundingClientRect().bottom + scrollY - innerHeight;
    p.style.transform = `scaleX(${Math.max(0, Math.min(1, (scrollY - first + innerHeight * 0.35) / Math.max(1, end - first))).toFixed(3)})`;
  };
  let q = false; addEventListener('scroll', () => { if (!q) { q = true; requestAnimationFrame(() => { q = false; on(); }); } }, { passive: true }); on();
  const close = () => { nav.classList.remove('is-open'); bar.setAttribute('aria-expanded', 'false'); };
  bar.addEventListener('click', () => { const o = nav.classList.toggle('is-open'); bar.setAttribute('aria-expanded', String(o)); });
  links.forEach((a) => a.addEventListener('click', close));
  document.addEventListener('click', (e) => { if (nav.classList.contains('is-open') && !nav.contains(e.target)) close(); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') close(); });
})();

/* v783 Home · The concept title never runs to four lines: wherever it would (a narrow column, a phone with larger
   system text, browser zoom), it takes its three intended lines — Natural light, / thoughtful details / & a
   community. — and the size steps down until each line fits. Re-checked on resize and when the fonts arrive. */
(() => {
  const h = document.getElementById('about-title'); if (!h) return;
  const lines = () => { const lh = parseFloat(getComputedStyle(h).lineHeight) || 1; return Math.round(h.getBoundingClientRect().height / lh); };
  const fit = () => {
    h.classList.remove('is-3'); h.style.removeProperty('font-size');
    if (lines() <= 3) return;
    h.classList.add('is-3');
    let fs = parseFloat(getComputedStyle(h).fontSize);
    for (let n = 0; n < 40 && lines() > 3 && fs > 20; n++) { fs *= 0.96; h.style.setProperty('font-size', fs.toFixed(1) + 'px', 'important'); }
  };
  let t = 0; const q = () => { clearTimeout(t); t = setTimeout(fit, 120); };
  addEventListener('resize', q); addEventListener('load', q); if (document.fonts) document.fonts.ready.then(q); q();
})();

/* v800 phones · The space, Every feature: the tiles come in one after another — each batch that reaches the screen
   together is staggered 90ms apart, in reading order */
(() => {
  const items = [...document.querySelectorAll('.fz .fz__set > .fz__it')];
  if (!items.length || !('IntersectionObserver' in window)) return;
  if (!matchMedia('(max-width: 767px)').matches || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  document.documentElement.classList.add('fz-seq');
  let batch = [], t = 0;
  const flush = () => {
    batch.sort((a, b) => items.indexOf(a) - items.indexOf(b)).forEach((el, i) => { el.style.setProperty('--fz-d', `${i * 90}ms`); el.classList.add('is-in'); });
    batch = [];
  };
  const io = new IntersectionObserver((es) => {
    es.forEach((e) => { if (e.isIntersecting) { batch.push(e.target); io.unobserve(e.target); } });
    clearTimeout(t); t = setTimeout(flush, 30);
  }, { rootMargin: '0px 0px -8% 0px' });
  items.forEach((el) => io.observe(el));
})();

/* v814 desktop (≥1024) · Membership 'Pick your plan' held horizontal scene (see landing.css v814): the section gets the
   length of the row's travel (plus a short hold at each end); while it holds, the page scroll moves the row left (--x);
   each card's place against the screen centre (--d −1…1, --ad = |d|) drives its arc, tilt, softening and photo drift;
   the counter, line and plan name follow the card in the middle. Keyboard focus inside an off-screen card scrolls the
   page to it. Reduced motion: html.pk-hx-still (a plain horizontal scroller). */
(() => {
  const sec = document.querySelector('#plans[data-pk-sec]'); if (!sec) return;
  const grid = sec.querySelector('.pk__grid'), track = sec.querySelector('.pk__cards');
  const cards = track ? [...track.querySelectorAll('[data-pk-card]')] : [];
  if (!grid || cards.length < 2) return;
  const wide = matchMedia('(min-width: 1024px)'), still = matchMedia('(prefers-reduced-motion: reduce)');
  const root = document.documentElement;
  const hx = document.createElement('div'); hx.className = 'pk__hx'; hx.setAttribute('aria-hidden', 'true');
  hx.innerHTML = `<span class="pk__hx-n"><b>01</b> / ${String(cards.length).padStart(2, '0')}</span><span class="pk__hx-line"><i></i></span><span class="pk__hx-name"></span>`;
  track.after(hx);
  const nB = hx.querySelector('b'), line = hx.querySelector('i'), name = hx.querySelector('.pk__hx-name');
  const names = cards.map((c) => (c.querySelector('.pk__name') || {}).textContent || '');
  const clamp = (v) => Math.max(0, Math.min(1, v)), ease = (t) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2);
  let on = false, dist = 0, hold = 0, top = 0, run = 0, cur = -1, tl = 0, x0 = 0;
  const reset = () => { sec.style.removeProperty('height'); track.style.removeProperty('transform'); line.style.removeProperty('transform'); cards.forEach((c) => { c.style.removeProperty('opacity'); }); document.querySelectorAll('#plans .pk__pic img').forEach((im) => im.style.removeProperty('transform')); };
  const measure = () => {
    /* 2026-12-24 (user/review): the four plans now stand side by side to compare (CSS grid) — no pinned run */
    const live = false;
    root.classList.toggle('pk-hx', live); root.classList.toggle('pk-hx-still', false);
    on = live; reset(); if (!on) return;
    const vh = innerHeight;
    tl = track.getBoundingClientRect().left;
    const cen = (c) => tl + c.offsetLeft + c.offsetWidth / 2;
    x0 = innerWidth / 2 - cen(cards[0]);                  /* the first plan starts in the middle… */
    dist = Math.max(0, cen(cards[cards.length - 1]) - cen(cards[0]));   /* …and the row travels until the last one is there */
    hold = Math.round(vh * 0.18);
    run = dist + hold * 2;
    sec.style.height = `${Math.round(vh + run)}px`;
    top = sec.getBoundingClientRect().top + scrollY;
    frame(true);
  };
  /* v822 smoother: the row's place follows the scroll through a light spring (each frame closes 16% of the gap), and it
     is written straight to transform / opacity — no CSS variables, so no style recalculation down the cards — and the
     work stops once the row has settled. Offsets (offsetLeft / width) are read once per measure. */
  let geo = [], xs = 0, xt = 0, ps = 0, loop = 0;
  const imgs = cards.map((c) => c.querySelector('.pk__pic img'));
  const target = () => { const y = scrollY - top, p = dist ? clamp((y - hold) / dist) : 0; return { x: x0 - dist * ease(p), p: ease(p) }; };
  const draw = (x, p) => {
    track.style.transform = `translate3d(${x.toFixed(2)}px,0,0)`;
    const mid = innerWidth / 2;
    let best = 0, bd = Infinity;
    geo.forEach((g, i) => {
      const d = Math.max(-1, Math.min(1, (tl + g.c + x - mid) / mid)), ad = Math.abs(d);
      cards[i].style.setProperty('opacity', (1 - ad * 0.28).toFixed(3), 'important');
      if (imgs[i]) imgs[i].style.transform = `translate3d(${(-d * 10).toFixed(1)}px,0,0) scale(1.045)`;
      if (ad < bd) { bd = ad; best = i; }
    });
    line.style.transform = `scaleX(${p.toFixed(4)})`;
    if (best !== cur) { cur = best; nB.textContent = String(best + 1).padStart(2, '0'); name.textContent = names[best]; }
  };
  const spin = () => {
    loop = 0; if (!on) return;
    const t = target(); xt = t.x;
    xs += (xt - xs) * 0.2; ps += (t.p - ps) * 0.2;
    if (Math.abs(xt - xs) < 0.15) { xs = xt; ps = t.p; }
    draw(xs, ps);
    if (xs !== xt) loop = requestAnimationFrame(spin);
  };
  const frame = (snap) => {
    if (!on) return;
    geo = cards.map((c) => ({ c: c.offsetLeft + c.offsetWidth / 2 }));
    if (snap) { const t = target(); xs = xt = t.x; ps = t.p; draw(xs, ps); return; }
    if (!loop) loop = requestAnimationFrame(spin);
  };
  /* v824: while the scene holds, the header has no ground or shadow (the scene's own ground runs under it) */
  const hdr = () => { const y = scrollY - top; root.classList.toggle('pk-hx-hold', on && y >= -1 && y <= run + 1); };
  addEventListener('scroll', () => { hdr(); if (on && !loop) loop = requestAnimationFrame(spin); }, { passive: true });
  /* v822: the four cards come in together (one after another) as soon as the section is reached — not each one late,
     when it slides into view from the right */
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(([e]) => { if (!e.isIntersecting || !on) return; cards.forEach((c, i) => setTimeout(() => c.classList.add('is-in'), i * 110)); io.disconnect(); }, { threshold: 0.12 });
    io.observe(sec);
  }
  let t = 0; const re = () => { clearTimeout(t); t = setTimeout(measure, 150); };
  addEventListener('resize', re); wide.addEventListener('change', re); still.addEventListener('change', re);
  addEventListener('load', measure); if (document.fonts) document.fonts.ready.then(measure);
  track.addEventListener('focusin', (e) => {
    if (!on) return; const c = e.target.closest('[data-pk-card]'); if (!c) return;
    const i = cards.indexOf(c), e2 = cards.length > 1 ? i / (cards.length - 1) : 0;
    const p = e2 < 0.5 ? Math.sqrt(e2 / 2) : 1 - Math.sqrt(2 * (1 - e2)) / 2;   /* the scroll point where the eased row shows this card */
    scrollTo({ top: top + hold + dist * p, behavior: 'auto' });
  });
  measure();
})();

/* v825 Private offices · Location: the copy column's parts (label, title, lead, label, big line, text, the four facts)
   play in one after another (80ms apart) once the section is a fifth on screen */
(() => {
  const sec = document.querySelector('#location'); if (!sec || !('IntersectionObserver' in window)) return;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const parts = [...sec.querySelectorAll('.og__side > *, .og__list > li')].filter((e) => !e.matches('.og__list'));
  if (!parts.length) return;
  parts.forEach((e, i) => e.style.setProperty('--oi-d', `${i * 80}ms`));
  document.documentElement.classList.add('og-seq');
  const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { sec.classList.add('og-in'); io.disconnect(); } }, { threshold: 0.2 });
  io.observe(sec);
})();

/* v847 phones · About 'COMMUNITY': the photo inside the letters drawn as SVG (text filled with an image pattern) — the
   CSS text clip (background-clip: text) left the word blank on iPhones. The word keeps its size: the SVG's viewBox is
   the text's own box, the SVG fills the word's width. */
(() => {
  const w = document.querySelector('.ax__word.is-photo'); if (!w || innerWidth > 767) return;
  const m = (w.getAttribute('style') || '').match(/--img:\s*url\(([^)]+)\)/); if (!m) return;
  const src = '/img/kitchen-coffee-corner-800.webp';   /* v861: a warmer, more colourful photo (yellow chairs, wood) — the coworking floor read as a pale grey wash in the letters */
  const word = w.textContent.replace(/\s+/g, '').toUpperCase();
  const NS = 'http://www.w3.org/2000/svg';
  const build = () => {
    const cs = getComputedStyle(w);
    const svg = document.createElementNS(NS, 'svg'); svg.setAttribute('aria-hidden', 'true'); svg.setAttribute('focusable', 'false');
    const id = 'axp' + Math.random().toString(36).slice(2, 7);
    const defs = document.createElementNS(NS, 'defs'), pat = document.createElementNS(NS, 'pattern'), im = document.createElementNS(NS, 'image');
    pat.setAttribute('id', id); pat.setAttribute('patternUnits', 'objectBoundingBox'); pat.setAttribute('patternContentUnits', 'objectBoundingBox'); pat.setAttribute('width', '1'); pat.setAttribute('height', '1');
    im.setAttribute('href', src); im.setAttribute('width', '1'); im.setAttribute('height', '1'); im.setAttribute('preserveAspectRatio', 'xMidYMid slice');
    pat.append(im); defs.append(pat); svg.append(defs);
    const t = document.createElementNS(NS, 'text');
    [...word].forEach((ch, i) => { const sp = document.createElementNS(NS, 'tspan'); sp.textContent = ch; sp.setAttribute('class', 'axl'); sp.style.setProperty('--i', i); t.append(sp); });   /* v874: one tspan a letter — they come in one by one */ t.setAttribute('x', '0'); t.setAttribute('y', '0');
    Object.assign(t.style, { fontFamily: cs.fontFamily, fontWeight: cs.fontWeight, fontSize: '100px', letterSpacing: '-0.035em' });
    t.setAttribute('fill', 'var(--color-card)'); t.style.fill = 'var(--color-card)';   /* v863: white letters with the fine ink outline (the photo inside read badly on phones) */
    /* v861: a fine ink outline over the photo letters, so the word reads even where the photo is light */
    const o = t.cloneNode(true); o.setAttribute('fill', 'none'); o.setAttribute('stroke', 'currentColor'); o.setAttribute('stroke-width', '1.8'); o.setAttribute('stroke-opacity', '0.8'); o.setAttribute('aria-hidden', 'true');
    svg.append(t, o);
    w.textContent = ''; w.append(svg); w.classList.add('ax__word--svg');
    /* v874: the letters appear one by one, after the line above has risen (the section's own entrance) */
    if (!matchMedia('(prefers-reduced-motion: reduce)').matches && 'IntersectionObserver' in window) {
      w.classList.add('axl-armed');
      const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { setTimeout(() => w.classList.add('axl-in'), 650); io.disconnect(); } }, { threshold: 0.4 });
      io.observe(w);
    }
    const b = t.getBBox();
    svg.setAttribute("viewBox", `${b.x.toFixed(1)} ${(b.y + b.height * 0.075).toFixed(1)} ${b.width.toFixed(1)} ${(b.height * 0.8).toFixed(1)}`);
  };
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(build);
})();

/* Dec 2026 · entrance motion for the offices landing's new parts (merged hero, offices cards, team panel, What's
   included box headers, Location copy). One short fade + rise per element, a small stagger inside a group, once.
   The hero plays on load; the rest starts a little before it reaches the screen, so nothing is waited for. */
(() => {
  if (!document.querySelector('.sf-hero--merged') || matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) return;
  const groups = [
    ['.hx__pill, .hx__h1, .hx__text, .hx__status, .hx__band', 90, true],
    ['.ofx__head > *', 70], ['.ofx__card', 80], ['.ofx__divider, .ofx__team', 90],
    ['.wi .ixh', 0], ['.og__left > *, .og__right > *', 60],
  ];
  const watch = [];
  groups.forEach(([sel, step, now]) => {
    [...document.querySelectorAll(sel)].filter((el) => !el.hasAttribute('data-hr')).forEach((el, i) => {   /* v900: section heads have their own wave */
      el.setAttribute('data-rv', ''); el.style.setProperty('--rv-d', `${Math.min(i, 5) * step}ms`);
      if (now) requestAnimationFrame(() => requestAnimationFrame(() => el.classList.add('is-rv'))); else watch.push(el);
    });
  });
  document.documentElement.classList.add('rv-on');
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting || e.boundingClientRect.top < 0) { e.target.classList.add('is-rv'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px', threshold: 0.05 });
  watch.forEach((el) => io.observe(el));
  /* a jump past a group (anchor link, fast fling) never crosses it: on scroll, whatever is above the fold is shown */
  let rq = 0;
  addEventListener('scroll', () => { if (rq) return; rq = requestAnimationFrame(() => { rq = 0; watch.forEach((el) => { if (!el.classList.contains('is-rv') && el.getBoundingClientRect().top < innerHeight * 0.92) { el.classList.add('is-rv'); io.unobserve(el); } }); }); }, { passive: true });
  /* safety: anything still hidden after 2.5 s (e.g. scrolled past by an anchor jump) is shown */
  setTimeout(() => watch.forEach((el) => { if (el.getBoundingClientRect().top < innerHeight) el.classList.add('is-rv'); }), 2500);
})();

/* Premium Team Space slider (2026-12-15): prev/next + counter over a native scroll-snap track */
(() => {
  document.querySelectorAll('[data-ofx-slider]').forEach((root) => {
    const track = root.querySelector('[data-ofx-track]'), prev = root.querySelector('[data-ofx-prev]'), next = root.querySelector('[data-ofx-next]'), now = root.querySelector('[data-ofx-now]');
    const n = track.children.length;
    const idx = () => Math.round(track.scrollLeft / Math.max(1, track.clientWidth));
    const go = (i) => { i = Math.max(0, Math.min(n - 1, i)); window.__railTo(track, i * track.clientWidth, !matchMedia('(prefers-reduced-motion: reduce)').matches); };
    const thumbs = [...(root.closest('.ofx__team-media') || root).querySelectorAll('[data-ofx-go]')];   /* v2: the gallery strip under the photo */
    thumbs.forEach((b) => b.addEventListener('click', () => { go(+b.dataset.ofxGo); if (typeof auto === 'function') auto(); }));
    const sync = () => { const i = idx(); now.textContent = i + 1; prev.disabled = i <= 0; next.disabled = i >= n - 1;
      thumbs.forEach((b, k) => { if (k === i) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); }); };
    prev.addEventListener('click', () => go(idx() - 1));
    next.addEventListener('click', () => go(idx() + 1));
    track.addEventListener('keydown', (e) => { if (e.key === 'ArrowLeft') { e.preventDefault(); go(idx() - 1); } else if (e.key === 'ArrowRight') { e.preventDefault(); go(idx() + 1); } });
    let t; track.addEventListener('scroll', () => { clearTimeout(t); t = setTimeout(sync, 60); }, { passive: true });
    addEventListener('resize', () => go(idx()), { passive: true });
    sync();
    /* autoplay (user, 2026-12-15): one photo every 4.5 s, back to the first after the last; pauses on hover, focus,
       off screen and in a hidden tab; a click / swipe restarts the clock; none with reduced motion */
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    let hold = false, seen = false, timer = 0;
    var auto = () => { clearInterval(timer); if (reduce || n < 2) return;
      timer = setInterval(() => { if (hold || !seen || document.hidden) return; const i = idx();
        if (i >= n - 1) window.__railTo(track, 0, true); else go(i + 1); }, 4500); };
    [prev, next].forEach((b) => b.addEventListener('click', auto));
    root.addEventListener('pointerenter', () => { hold = true; }); root.addEventListener('pointerleave', () => { hold = false; });
    root.addEventListener('focusin', () => { hold = true; }); root.addEventListener('focusout', () => { hold = false; });
    track.addEventListener('touchstart', auto, { passive: true });
    if ('IntersectionObserver' in window) new IntersectionObserver(([e]) => { seen = e.isIntersecting; }, { threshold: 0.4 }).observe(root); else seen = true;
    auto();
  });
})();

/* v900 head reveal (2026-12-15, user): in every section the top title, the main title and the description enter in
   that order, a short beat apart: one wave per section head. Marks come from the build (tools/head_reveal.py);
   the title is the lead (travels furthest), the eyebrow and the description support it. Above-the-fold heads wait
   for the preloader. No script / reduced motion: nothing is hidden. */
(() => {
  const root = document.documentElement;
  const els = [...document.querySelectorAll('[data-hr]')];
  if (!els.length) return;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) { els.forEach((el) => el.classList.add('hr-in', 'hr-now')); return; }
  const groups = []; let prev = 99;
  els.forEach((el) => { const k = +el.dataset.hr; if (k <= prev) groups.push([]); groups[groups.length - 1].push(el); prev = k; });
  const D = [[0], [0, 60], [0, 60, 120]];   /* 2026-12-20: quicker beat (was 90 / 180) */                               /* 2026-12-18: one even beat everywhere (eyebrow → title → description) */
  groups.forEach((g) => g.forEach((el, i) => el.style.setProperty('--hr-d', `${D[g.length - 1][i]}ms`)));
  const hidden = root.classList.contains('m-js');                       /* pages that hide from first paint */
  const play = (g) => g.forEach((el) => el.classList.add('hr-in'));
  const lead = (g) => g.find((el) => /^H[12]$/.test(el.tagName)) || g[0];
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (!e.isIntersecting) return; io.unobserve(e.target); play(e.target._hr); }), { rootMargin: '0px 0px -10% 0px' });
  const start = () => groups.forEach((g) => {
    const l = lead(g); l._hr = g;
    const r = l.getBoundingClientRect();
    if (!hidden && r.top < innerHeight) { g.forEach((el) => el.classList.add('hr-in', 'hr-now')); return; }   /* already on screen and visible: no flash */
    if (!hidden) g.forEach((el) => el.classList.add('hr-wait'));
    io.observe(l);
  });
  if (root.classList.contains('is-preloading')) addEventListener('preloader:done', () => requestAnimationFrame(start), { once: true });
  else start();
})();

/* Reviews slider (2026-12-15, user): one row of member + team reviews that moves on by itself — one card every 5 s,
   back to the start after the last; pauses on hover, on focus, off screen and in a hidden tab; prev/next, swipe and
   the arrow keys; no autoplay with reduced motion. */
(() => {
  document.querySelectorAll('[data-rvs]').forEach((root) => {
    const track = root.querySelector('[data-rvs-track]'); if (!track) return;
    const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const behavior = reduce ? 'auto' : 'smooth';
    const step = () => { const c = track.children[0]; return c ? c.getBoundingClientRect().width + (parseFloat(getComputedStyle(track).columnGap) || 0) : track.clientWidth; };
    const atEnd = () => track.scrollLeft + track.clientWidth >= track.scrollWidth - 4;
    const go = (d) => {
      if (d > 0 && atEnd()) window.__railTo(track, 0, behavior === 'smooth');
      else if (d < 0 && track.scrollLeft < 4) window.__railTo(track, track.scrollWidth, behavior === 'smooth');
      else window.__railTo(track, track.scrollLeft + d * step(), behavior === 'smooth');
    };
    let hold = false, seen = false, timer = 0;
    const restart = () => { clearInterval(timer); if (!reduce) timer = setInterval(() => { if (!hold && seen && !document.hidden) go(1); }, 5000); };
    root.querySelector('[data-rvs-prev]').addEventListener('click', () => { go(-1); restart(); });
    root.querySelector('[data-rvs-next]').addEventListener('click', () => { go(1); restart(); });
    track.addEventListener('keydown', (e) => { if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); go(e.key === 'ArrowRight' ? 1 : -1); restart(); } });
    root.addEventListener('pointerenter', () => { hold = true; }); root.addEventListener('pointerleave', () => { hold = false; });
    root.addEventListener('focusin', () => { hold = true; }); root.addEventListener('focusout', () => { hold = false; });
    track.addEventListener('touchstart', () => { restart(); }, { passive: true });
    if ('IntersectionObserver' in window) new IntersectionObserver(([e]) => { seen = e.isIntersecting; }, { threshold: 0.35 }).observe(root); else seen = true;
    restart();
  });
})();

/* §9 (2026-12-15) phones: the header slides away while you scroll down and comes back as soon as you scroll up, so
   the top bar + the bottom bar never take more than one of them at a time while reading. Never with the menu open. */
(() => {
  if (!document.body.hasAttribute('data-cta-v2')) return;
  const mq = matchMedia('(max-width: 767px)'), root = document.documentElement, header = document.querySelector('.lp-header');
  if (!header) return;
  let last = scrollY, rq = 0;
  const menuOpen = () => !!document.querySelector('.lp-header [aria-expanded="true"], dialog[open]');
  addEventListener('scroll', () => { if (rq) return; rq = requestAnimationFrame(() => { rq = 0;
    const y = scrollY, d = y - last;
    if (!mq.matches || menuOpen() || y < 160) root.classList.remove('hdr-up');
    else if (d > 8) root.classList.add('hdr-up');
    else if (d < -8) root.classList.remove('hdr-up');
    if (Math.abs(d) > 8 || y < 160) last = y;
  }); }, { passive: true });
  header.addEventListener('focusin', () => root.classList.remove('hdr-up'));
})();

/* Community photos (user, 2026-12-16): the four photos come in one after another as the row reaches the screen —
   each rises, unmasks from below and settles from a slight zoom; once; nothing hidden without JS or with reduced motion */
(() => {
  const ul = document.querySelector('#life .rv__photos');
  if (!ul || matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) return;
  ul.classList.add('is-armed');
  const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { ul.classList.add('is-in'); io.disconnect(); } }, { threshold: 0.2, rootMargin: '0px 0px -8% 0px' });
  io.observe(ul);
  setTimeout(() => { if (ul.getBoundingClientRect().top < innerHeight) ul.classList.add('is-in'); }, 4000);
})();

/* Client logos (#life .tl, user 2026-12-16): still runs on its own, but can now be dragged with the mouse (and
   swiped on touch). JS takes over the CSS loop: x moves at the same pace (half the run per 42 s / 30 s on phones),
   hover pauses, a drag moves it by hand and it carries on from there; wraps on the two copies. Reduced motion:
   untouched (the still, wrapped row). */
(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  document.querySelectorAll('#life .tl').forEach((tl) => {
    const run = tl.querySelector('.tl__run');
    if (!run) return;
    run.style.animation = 'none';
    tl.classList.add('is-drag');
    tl.querySelectorAll('img').forEach((i) => { i.draggable = false; });
    let x = 0, half = 0, last = 0, hover = false, drag = null, vis = true;
    const measure = () => { half = run.scrollWidth / 2; };
    const speed = () => half / (matchMedia('(max-width: 699px)').matches ? 30000 : 42000);
    const wrap = () => { if (!half) return; x = ((x % half) - half) % half; };
    const step = (t) => {
      const dt = last ? Math.min(64, t - last) : 0; last = t;
      if (!drag && !hover && vis && !document.hidden) x -= speed() * dt;
      wrap(); run.style.transform = `translate3d(${x}px, 0, 0)`;
      requestAnimationFrame(step);
    };
    tl.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') hover = true; });
    tl.addEventListener('pointerleave', () => { hover = false; });
    tl.addEventListener('pointerdown', (e) => { drag = { x0: e.clientX, start: x, moved: false }; tl.setPointerCapture(e.pointerId); tl.classList.add('is-dragging'); });
    tl.addEventListener('pointermove', (e) => { if (!drag) return; const d = e.clientX - drag.x0; if (Math.abs(d) > 3) drag.moved = true; x = drag.start + d; });
    const end = () => { if (!drag) return; drag = null; tl.classList.remove('is-dragging'); };
    tl.addEventListener('pointerup', end); tl.addEventListener('pointercancel', end);
    tl.addEventListener('click', (e) => { e.preventDefault(); }, true);
    if ('IntersectionObserver' in window) new IntersectionObserver((es) => es.forEach((en) => { vis = en.isIntersecting; })).observe(tl);
    measure(); addEventListener('resize', measure); addEventListener('load', measure);
    requestAnimationFrame(step);
  });
})();

/* Offices landings: ONE visible gap between every section (user, 2026-12-16). Runs after the page-wide equaliser and
   corrects what it misreads: it measures each section's real content (layout boxes, transforms ignored: entrance
   animations don't skew it) and sets every margin so the white space you SEE between two sections, and before the
   footer, is exactly --sec-gap. */
(() => {
  if (!document.body.hasAttribute('data-cta-v2')) return;
  const main = document.querySelector('main'); if (!main) return;
  const SEL = 'h1,h2,h3,p,li,figure,img,video,picture,a.btn,.btn,button,blockquote,[class*="__card"],[class*="__pic"],[class*="__box"],[class*="__panel"],.qm__form,.ox__stage,.tl,.rv2__score';   /* + the Google score: it sits above the review cards (user, 2026-12-16) */
  const docTop = (el) => { let y = 0, e = el; while (e) { y += e.offsetTop; e = e.offsetParent; } return y; };
  const span = (root) => {
    let lo = Infinity, hi = -Infinity;
    root.querySelectorAll(SEL).forEach((el) => {
      if (!el.offsetParent || el.offsetHeight < 4) return;
      if (el.closest('.visually-hidden, [hidden], .wi__zoom, .sf-hero__media, dialog') || (el.closest('details:not([open])') && !el.closest('summary'))) return;
      const cs = getComputedStyle(el); if (cs.visibility === 'hidden' || cs.position === 'fixed') return;
      /* the box where it rests: its rectangle when nothing moves it (exact, also for flex-reordered items), the
         layout offsets when an entrance transform is still pending */
      const moved = !document.documentElement.classList.contains('no-motion') && (cs.transform !== 'none' || (cs.translate && cs.translate !== 'none') || el.closest('[data-hr]:not(.hr-in), .is-rv:not(.is-in)'));
      let y, h = el.offsetHeight;
      if (moved) y = docTop(el); else { const r = el.getBoundingClientRect(); y = r.top + scrollY; h = r.height; }
      lo = Math.min(lo, y); hi = Math.max(hi, y + h);
    });
    return lo === Infinity ? null : { lo, hi };
  };

  const gapPx = () => { const p = document.createElement('div'); p.style.cssText = 'position:absolute;visibility:hidden;height:var(--sec-gap)'; main.appendChild(p); const g = p.offsetHeight; p.remove(); return g; };
  const fix = () => {
    const G = gapPx(); if (!G) return;
    const kids = [...main.children].filter((e) => e.offsetHeight > 0);
    for (let pass = 0; pass < 2; pass++) {
      for (let i = 1; i < kids.length; i++) {
        /* after the hero: measure from its edge (its dark ground is part of what you see), not from its content */
        const a = kids[i - 1].matches('.sf-hero') ? { hi: Math.max(...[kids[i - 1], kids[i - 1].querySelector('.hx__deck')].filter(Boolean).map((e) => e.getBoundingClientRect().bottom)) + scrollY } : span(kids[i - 1])   /* + the facts box when it hangs below the hero (phones) */, b = span(kids[i]); if (!a || !b) continue;
        const want = kids[i].id === 'life' ? Math.round(G * (document.documentElement.classList.contains('life-logos-only') ? 0.15 : (innerWidth >= 768 ? 0.5 : 1))) : (kids[i].id === 'quote' && innerWidth >= 768) || kids[i].id === 'community' || kids[i].id === 'included' || ((kids[i].id === 'location' || kids[i].id === 'faq') && innerWidth >= 1024) ? Math.round(G * 1.25) : G;   /* Location: a little more air above and below on desktop (user, 2026-12-17) */   /* offices → included: a little more air too (user, 2026-12-16) */   /* reviews: a little more air above (user, 2026-12-16) */   /* the quote section gets a little more air (user, 2026-12-16) */   /* reviews + community read as one on desktop (small gap); on phones they are two sections, the full gap (user, 2026-12-16) */
        const d = want - (b.lo - a.hi); if (Math.abs(d) < 1) continue;
        const m = (parseFloat(getComputedStyle(kids[i]).marginTop) || 0) + d;
        kids[i].style.setProperty('margin-top', `${Math.round(m)}px`, 'important');
      }
      const foot = document.querySelector('footer'), last = kids[kids.length - 1];
      const a = last && span(last), f = foot && span(foot);
      if (a && f) { const d = (last.id === 'quote' && innerWidth >= 768 ? Math.round(G * 1.25) : G) - (f.lo - a.hi); if (Math.abs(d) >= 1) last.style.setProperty('margin-bottom', `${Math.round((parseFloat(getComputedStyle(last).marginBottom) || 0) + d)}px`, 'important'); }
    }
  };
  let t = 0; const q = () => { clearTimeout(t); t = setTimeout(fix, 450); };
  addEventListener('load', q); addEventListener('resize', q); if (document.fonts) document.fonts.ready.then(q); q();
})();

/* Quote photo enters like the Location photo (user, 2026-12-16): armed until it reaches the screen, then the arch
   wipes up from the bottom while the picture settles from 1.12. Reduced motion: shown at once. */
(() => {
  const pic = document.querySelector('#quote .qm__pic'); if (!pic) return;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window) || document.documentElement.classList.contains('no-motion')) return;
  pic.classList.add('is-armed');
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (!e.isIntersecting) return; pic.classList.add('is-in'); io.disconnect(); }), { rootMargin: '0px 0px -12% 0px' });
  io.observe(pic);
})();

/* The floating WhatsApp button steps aside once the footer is on screen: the footer has its own (user, 2026-12-16) */
(() => {
  const fab = document.querySelector('.fab-wa'), foot = document.querySelector('footer');
  if (!fab || !foot || !('IntersectionObserver' in window)) return;
  new IntersectionObserver((es) => es.forEach((e) => document.documentElement.classList.toggle('is-at-footer', e.isIntersecting)), { rootMargin: '0px 0px -80px 0px' }).observe(foot);
})();

/* Community strip parked (user, 2026-12-16): only its client logos stay, directly under the review cards and
   starting where the cards start. The tagline lives on in the footer. */
(() => {
  const life = document.getElementById('life'), rv = document.querySelector('#community .rv2__reviews');
  if (!life || !rv) return;
  document.documentElement.classList.add('life-logos-only');
  const place = () => {
    const box = life.querySelector('.rv__life') || life;
    const x = innerWidth >= 1200 ? Math.max(0, Math.round(rv.getBoundingClientRect().left - box.getBoundingClientRect().left)) : 0;
    life.style.setProperty('--rv-x', `${x}px`);
  };
  place(); addEventListener('resize', place); addEventListener('load', place); if (document.fonts) document.fonts.ready.then(place);
})();

/* deck-in trial: measure the box so the title block centres in the film above it */
(() => {
  const hero = document.querySelector('.sf-hero--deck-in'), deck = hero && hero.querySelector('.hx__deck');
  if (!deck) return;
  const set = () => hero.style.setProperty('--deck-h', `${Math.round(deck.getBoundingClientRect().height)}px`);
  set(); addEventListener('resize', set); addEventListener('load', set);
})();

/* Offices landings: one spacing inside every section head (user, 2026-12-16): eyebrow → title → description are
   always 14px apart (visible gap), whatever each block's own margins or its container's gap were; the Location
   sub-head ("Campo de Ourique" → its paragraph) and the Team Space head too. Runs before the section-gap pass. */
(() => {
  if (!document.body.hasAttribute('data-cta-v2')) return;
  const GAP = 14;
  const HEADS = [
    ['#offices .ofx__head', '.ofx__label', '.ofx__title', '.ofx__lead'],
    ['#included', '.label.eyebrow', '#included-title', '.wi__lead'],
    ['#community', '.label.eyebrow', '#community-title', '.rv__lead'],
    ['#location', '.og__label:not(.ey)', '#location-title', '.og__lead'],
    ['#location', '.og__label.ey', null, '.og__big'],
    ['#faq', '.label.eyebrow', '#faq-title', '.fq__intro'],
    ['#quote', '.label.eyebrow', '#quote-title', '.qm__lead', '.qm__text'],
    ['#team-space', '.ofx__team-eyebrow', 'h3', '.ofx__team-text, .ofx__team-body > p:not([class*="eyebrow"])'],
  ];
  const vis = (e) => e && e.offsetParent !== null && e.getBoundingClientRect().height > 2;
  const pull = (a, b) => {   /* set b's margin so the white space between a and b is GAP */
    if (!vis(a) || !vis(b)) return;
    const d = GAP - (b.getBoundingClientRect().top - a.getBoundingClientRect().bottom);
    if (Math.abs(d) < 1) return;
    b.style.setProperty('margin-top', `${Math.round((parseFloat(getComputedStyle(b).marginTop) || 0) + d)}px`, 'important');
  };
  const run = () => HEADS.forEach(([root, e, t, l, ...rest]) => {
    const r = document.querySelector(root); if (!r) return;
    const E = [...r.querySelectorAll(e)].find(vis), T = t ? [...r.querySelectorAll(t)].find(vis) : null, L = [...r.querySelectorAll(l)].find(vis);
    if (T) { pull(E, T); pull(T, L); } else pull(E, L);
    rest.forEach((x) => { const X = [...r.querySelectorAll(x)].find(vis); pull(L, X); });   /* a second description line (quote) */
  });
  let q = 0; const go = () => { clearTimeout(q); q = setTimeout(run, 250); };
  addEventListener('load', go); addEventListener('resize', go); if (document.fonts) document.fonts.ready.then(go); go();
})();

/* Phones, hero facts box (user, 2026-12-16): the box sits at the fold — only its price shows on the first screen, the
   rest (location, availability, facts) on scroll. If the hero copy is already taller, the box just follows it. */
(() => {
  const hero = document.querySelector('.sf-hero--deck-in'), deck = hero && hero.querySelector('.hx__deck');
  const tk = deck && deck.querySelector('.hx__ticket'); if (!tk) return;
  const fit = () => {
    deck.style.removeProperty('margin-top');
    return;   /* v3 (user, 2026-12-16): on phones the box now hangs from the hero's foot in CSS; no push needed */
    const top = deck.getBoundingClientRect().top + scrollY, price = tk.getBoundingClientRect().bottom + scrollY - top;
    const push = Math.round(innerHeight - 84 - price - top);   /* clear of the WhatsApp button */
    if (push > 0) deck.style.setProperty('margin-top', `${push}px`, 'important');
  };
  let t = 0; const q = () => { clearTimeout(t); t = setTimeout(fit, 120); };
  fit(); addEventListener('load', fit); addEventListener('resize', q); if (document.fonts) document.fonts.ready.then(fit);
})();

/* Location map: the address card sits above-left of the Resvés pin with its tail on the pin, kept inside the visible
   map (clip-path inset respected) at every width (user, 2026-12-17). */
(() => {
  const map = document.querySelector('#location .og__map'); if (!map) return;
  const card = map.querySelector('.og__card'), pin = map.querySelector('.og__mk--home'); if (!card || !pin) return;
  const place = () => {
    const m = map.getBoundingClientRect(); if (!m.width) return;
    const p = pin.getBoundingClientRect(), W = card.offsetWidth, H = card.offsetHeight;
    const px = p.left + p.width / 2 - m.left, py = p.top - m.top;   /* pin centre x, pin top y, in map coords */
    const ins = (getComputedStyle(map).clipPath.match(/inset\(([\d.]+)(%|px)/) || []);
    const clipTop = ins[1] ? (ins[2] === '%' ? m.height * ins[1] / 100 : +ins[1]) : 0;
    const left = Math.round(Math.min(Math.max(8, px - W + 30), m.width - W - 8));
    const top = Math.round(Math.max(clipTop + 8, py - 14 - H));
    card.style.setProperty('left', `${left}px`, 'important');
    card.style.setProperty('top', `${top}px`, 'important');
    card.style.setProperty('--tail-x', `${Math.round(Math.min(Math.max(14, px - left - 7), W - 28))}px`);
    card.classList.add('is-placed');
  };
  let t = 0; const q = () => { clearTimeout(t); t = setTimeout(place, 150); };
  place(); addEventListener('load', place); addEventListener('resize', q); if (document.fonts) document.fonts.ready.then(place);
  if ('ResizeObserver' in window) new ResizeObserver(q).observe(map);
})();

/* Held scenes in steps (user, 2026-12-17 — the client asked for less scrolling): inside a held scene each scroll gesture
   glides to the next stop and the motion there plays complete, instead of following the wheel. Groups of stops:
   · homepage: hero top → end of the 01 → 02 scene → About intro centred → each About story;
   · The Space, features: the room as it arrives → the first features in the ring → set 2 → set 3.
   A group takes over only once its scene is (nearly) on screen; past its last stop the page scrolls normally again,
   and the same in reverse. Input is held while a glide plays (trackpad momentum too). Only where the scenes are live
   (wide screens, motion on); phones keep native scrolling. */
(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  const docTop = (el) => el.getBoundingClientRect().top + scrollY;
  const hero = document.querySelector('[data-sf-hero]:not(.sf-hero--merged):not([data-hero-static])');
  const abs = document.querySelector('[data-abs]'), absRun = abs && abs.querySelector('[data-abs-run]');
  const fz = document.querySelector('[data-fz]');
  const ahs = document.querySelector('[data-ahs]'), awPic = ahs && document.querySelector('.aw__pic');
  const wide = matchMedia('(min-width: 900px)');
  const mj = document.querySelector('.mj .mj__pin') && document.querySelector('.mj');
  const fv = document.querySelector('[data-fv]'), pk = document.querySelector('#plans[data-pk-sec]'), apx = document.querySelector('[data-apx]');
  const fe = document.querySelector('.fe--clean'), feInv = fe && fe.querySelector('.fe__invite .fe__photo') && fe.querySelector('.fe__invite'), feFoot = fe && fe.querySelector('.fe__foot');
  if (!hero && !abs && !fz && !awPic && !mj && !fv && !pk && !apx && !feInv) return;
  const groups = () => {
    const G = [];
    const home = [];
    if (hero && hero.classList.contains('is-pinned')) {
      const e = hero.offsetTop + hero.offsetHeight - innerHeight;
      if (e > 40) home.push({ y: 0, d: 1150 }, { y: e, d: 1150 });
    }
    if (absRun && abs.classList.contains('is-steps')) {
      const top = docTop(absRun), len = absRun.offsetHeight - innerHeight;
      const n = abs.querySelector('[data-abs-track]').children.length, T0 = 0.07, band = (1 - T0) / (n - 1);
      /* 2026-12-18 user: section 2 → 3 is plain scrolling (no long glide from the hero's end); the page locks once the
         concept reaches the top (story 01), then one scroll per story (01 → 02 → 03) and plain scrolling again */
      if (len > 40) {
        const st = [{ y: top, d: 850 }];
        for (let k = 2; k < n - 1; k++) st.push({ y: top + len * (T0 + (k - 0.5) * band), d: 850 });
        st.push({ y: top + len, d: 850 });                                               /* last story, end of the hold */
        G.push({ stops: st, lead: Math.round(innerHeight * 0.12) });
      }
    }
    if (home.length > 1) G.push({ stops: home, lead: 0 });
    /* About hero: the photo in the box flies into the arch of "Who we are" — complete when that photo sits mid-screen */
    if (awPic && wide.matches) {
      const D = Math.ceil(docTop(awPic) - (innerHeight - awPic.offsetHeight) / 2) + 1;   /* +1: past the last frame of the flight */
      if (D > 40) G.push({ lead: 0, stops: [{ y: 0, d: 1150 }, { y: D, d: 1150 }] });
    }
    if (fz && fz.classList.contains('is-live')) {
      const top = docTop(fz), len = fz.offsetHeight - innerHeight;
      /* tick(): the room comes apart over p .03 → .27 (first set complete at s ≥ .97), set 2 from p .52, set 3 from .77 */
      if (len > 40) G.push({ lead: 0, stops: [{ y: top, d: 850 }, { y: top + len * 0.30, d: 1200 }, { y: top + len * 0.645, d: 850 }, { y: top + len, d: 850 }] });
    }
    const hold = (el, d) => { const top = docTop(el), len = el.offsetHeight - innerHeight; if (len > 40) G.push({ lead: 0, stops: [{ y: top, d }, { y: top + len, d }] }); };
    /* Memberships hero (the film opens on its own clock) and The Space statement (zoom through the letters): one scroll
       carries the page to the end of the hold while the motion plays */
    if (mj && getComputedStyle(mj.querySelector('.mj__pin')).position === 'sticky') hold(mj, 1100);
    if (fv && [...fv.querySelectorAll('*')].some((e) => getComputedStyle(e).position === 'sticky')) hold(fv, 1000);
    /* Memberships, plan cards side by side (≥1024): one stop per card, centred */
    if (pk && document.documentElement.classList.contains('pk-hx')) {
      const top = docTop(pk), run = pk.offsetHeight - innerHeight, hd = Math.round(innerHeight * 0.18), dist = run - 2 * hd;
      const n = pk.querySelectorAll('[data-pk-card]').length, inv = (v) => (v <= 0.5 ? Math.sqrt(v / 2) : 1 - Math.sqrt((1 - v) / 2));
      if (run > 40 && n > 1) { const st = [{ y: top, d: 800 }]; for (let k = 1; k < n - 1; k++) st.push({ y: top + hd + dist * inv(k / (n - 1)), d: 800 }); st.push({ y: top + run, d: 800 }); G.push({ lead: 0, stops: st }); }
    }
    /* About panels (Light · Work · People, ≥768): one stop per panel */
    if (apx && matchMedia('(min-width: 768px)').matches) {
      const top = docTop(apx), span = apx.offsetHeight - innerHeight, n = apx.querySelectorAll('.apn__card').length;
      if (span > 40 && n > 1) { const st = [{ y: top, d: 800 }]; for (let k = 1; k < n - 1; k++) st.push({ y: top + span * (k + 0.5) / n, d: 800 }); st.push({ y: top + span, d: 800 }); G.push({ lead: 0, stops: st }); }
    }
    /* Footer, every page (≥768): the final call in full → one scroll: the green panel rises and the photo settles */
    /* (2026-12-18: the footer is no longer a step — stopping on its edge on every page read as the scroll catching) */
    G.forEach((g) => { g.stops = g.stops.map((o) => ({ ...o, y: Math.round(o.y) })).sort((a, b) => a.y - b.y); });
    G.sort((a, b) => a.stops[0].y - b.stops[0].y);
    return G;
  };
  let playing = false, holdUntil = 0, holdCap = 0, touchY = null;
  const play = (to, dur) => {
    const from = scrollY; if (Math.abs(to - from) < 2) return;
    playing = true; window.__rvGlide = true; const t0 = performance.now();
    const step = (now) => {
      const t = Math.min(1, (now - t0) / dur);
      scrollTo(0, from + (to - from) * ease(t));
      if (t < 1) requestAnimationFrame(step);
      else { playing = false; window.__rvGlide = false; holdUntil = performance.now() + 250; tailEnd = performance.now() + 600; }   /* touch / keys: a short beat after a step */
    };
    requestAnimationFrame(step);
  };
  let bq = null, bt = 0;
  window.__rvBounds = () => { const n = performance.now(); if (!bq || n - bt > 500) { bq = groups().map((g) => [g.stops[0].y, g.stops[g.stops.length - 1].y]); bt = n; } return bq; };
  /* 2026-12-20 (user: "the page jumps down half-way"): the inner pages' held scenes (The space statement + features,
     Memberships film + cards, About panels) take the wheel only once the scene's top has reached the top of the screen
     (lead 0; it used to be 0.6 of a screen early — one wheel then glided a long way down by itself) */
  /* +1 down, -1 up: true when the gesture was taken over */
  const take = (dir) => {
    if (playing || performance.now() < holdUntil) return true;
    if (document.querySelector('dialog[open]') || document.documentElement.classList.contains('lp-menu-open')) return false;
    const y = scrollY;
    for (const g of groups()) {
      const S = g.stops, first = S[0].y, last = S[S.length - 1].y;
      if (dir > 0 && y >= first - g.lead && y < last - 2) {
        const nx = S.find((o) => o.y > y + 2); if (nx) { play(nx.y, nx.d); return true; }
      }
      if (dir < 0 && y > first + 2 && y <= last + 2) {
        const pv = [...S].reverse().find((o) => o.y < y - 2);
        const from = S.find((o) => o.y >= y - 2) || S[S.length - 1];
        if (pv) { play(pv.y, from.d); return true; }
      }
    }
    return false;
  };
  /* 2026-12-17: one GESTURE = one step. A trackpad sends a long stream of small deltas (and its momentum tail); once a
     step has started, the rest of that stream is swallowed until the hand lifts (a gap of 220 ms) or pushes again (a
     clear surge in delta). A fixed hold could not tell a long swipe from a new one: steps ran on by themselves. */
  let lastW = 0, lastA = 0, tail = false, tailEnd = 0;
  addEventListener('wheel', (e) => {
    if (e.ctrlKey || Math.abs(e.deltaX) > Math.abs(e.deltaY) || !e.deltaY) return;
    const now = performance.now(), a = Math.abs(e.deltaY), gap = now - lastW, surge = a > lastA * 1.6 + 6;
    lastW = now; lastA = a;
    if (tail && (playing || (gap < 220 && !surge && (a < 50 || now < tailEnd)))) { e.preventDefault(); e.stopImmediatePropagation(); return; }   /* trackpad (small deltas): its stream and momentum are swallowed until the hand lifts; mouse wheel (notches ≥ 50): .6 s after a step at most, so turning the wheel on keeps scrolling */
    tail = false;
    if (take(e.deltaY > 0 ? 1 : -1)) { e.preventDefault(); e.stopImmediatePropagation(); tail = true; }
  }, { passive: false, capture: true });
  /* touch (2026-12-18): once a swipe has started a step, the whole swipe is ours until the finger lifts — the rest of
     it used to fall back to native scrolling and fight the glide (the page "stuck" on phones) */
  let touchTaken = false;
  addEventListener('touchstart', (e) => { touchY = e.touches[0].clientY; touchTaken = playing; }, { passive: true });
  addEventListener('touchend', () => { touchY = null; touchTaken = false; }, { passive: true });
  addEventListener('touchcancel', () => { touchY = null; touchTaken = false; }, { passive: true });
  addEventListener('touchmove', (e) => {
    if (touchTaken) { if (e.cancelable) e.preventDefault(); return; }
    if (touchY === null) return;
    const dy = touchY - e.touches[0].clientY;
    if (Math.abs(dy) < 12 && !playing) return;
    if (take(dy > 0 ? 1 : -1)) { if (e.cancelable) e.preventDefault(); touchTaken = true; }
  }, { passive: false });
  addEventListener('keydown', (e) => {
    if (e.target.closest && e.target.closest('input, textarea, select, [contenteditable]')) return;
    const dir = ['ArrowDown', 'PageDown', ' '].includes(e.key) ? 1 : ['ArrowUp', 'PageUp'].includes(e.key) ? -1 : 0;
    if (dir && take(dir)) e.preventDefault();
  });
})();

/* PT date fields say "tu" (user, 2026-12-17): components.js stays as it is (older page copies load it), the
   placeholder it sets is reworded here once the pickers exist. */
(() => {
  if (!/^pt/i.test(document.documentElement.lang)) return;
  const fix = () => document.querySelectorAll('input.dp__field[placeholder="Escolha uma data"]').forEach((i) => { i.placeholder = 'Escolhe uma data'; });
  fix(); addEventListener('load', fix); setTimeout(fix, 1500);
})();

/* Entrance speed, whole site (user + client, 2026-12-18): nobody waits for a section to finish loading in. Every
   entrance (CSS transition or animation of opacity / transform / clip / filter) completes within one budget —
   0.9 s from the moment it was created, start delay included. Longer ones are sped up as a whole (what is left of the
   delay and the duration together), so order, stagger and easing stay as designed; only the tempo is shared. When one
   entrance starts, the waiting ones of the same section (word-by-word lines, staggered cards) are fitted at once.
   Untouched: hover-length motion (already under budget), loops, ambient motion (> 4 s), and the heroes whose motion
   is timed to a glide. */
(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !document.getAnimations) return;
  const BUDGET = 900, AMBIENT = 4000;
  const SKIP = '[data-sf-hero], [data-ahs], .mj__pin, [data-fv]:not(.fv--still), [data-lp-header], dialog, [hidden]';   /* The Space statement on phones is a plain box (fv--still): it follows the budget */
  const PROPS = /^(opacity|transform|translate|scale|rotate|clip-path|-webkit-clip-path|filter|stroke-dashoffset)$/;
  const done = new WeakSet();
  const fit = (a) => {
    if (done.has(a) || a.playState === 'finished') return; done.add(a);
    const t = a.effect && a.effect.getTiming && a.effect.getTiming(); if (!t || t.iterations === Infinity) return;
    if (a.transitionProperty && !PROPS.test(a.transitionProperty)) return;
    const total = Math.max(0, t.delay || 0) + (+t.duration || 0) * (t.iterations || 1);
    if (total <= BUDGET || total > AMBIENT) return;
    const ct = Math.max(0, +a.currentTime || 0);                       /* time since it was created, delay included */
    a.playbackRate = Math.max(1, (total - ct) / Math.max(240, BUDGET - ct));
  };
  const scopes = new Set(); let q = 0;
  const flush = () => { q = 0; scopes.forEach((sc) => sc.getAnimations({ subtree: true }).forEach((a) => { const el = a.effect && a.effect.target; if (el && !el.closest(SKIP)) fit(a); })); scopes.clear(); };
  const on = (e) => {
    const el = e.target; if (!(el instanceof Element) || el.closest(SKIP)) return;
    if (e.type === 'transitionrun') { if (!PROPS.test(e.propertyName)) return; el.getAnimations().forEach((a) => { if (a.transitionProperty === e.propertyName) fit(a); }); }
    scopes.add(el.closest('main > *, footer, .fe') || el);
    if (!q) q = requestAnimationFrame(flush);
  };
  document.addEventListener('transitionrun', on, true);
  document.addEventListener('animationstart', on, true);
})();


/* 2026-12-23 (user: the phone arrows did nothing on a real phone) · move a scroll-snap rail from code, reliably:
   Safari (iOS) can ignore or undo a smooth scrollTo on a rail with scroll-snap-type: mandatory, so the snap is
   switched off while the rail moves and put back when it stops; without smooth support it simply jumps there. */
window.__railTo = (el, left, smooth) => {
  /* 2026-12-24 (user: arrows did nothing on a real phone): no native smooth scrollTo — iOS Safari drops or snaps back a
     programmatic smooth scroll on a scroll-snap rail. The move is drawn frame by frame by setting scrollLeft (works in
     every browser), with snapping off during the move and back on at the end. */
  if (el.__railRaf) cancelAnimationFrame(el.__railRaf);
  const prevSnap = el.__railSnap != null ? el.__railSnap : el.style.scrollSnapType;
  el.__railSnap = prevSnap;
  el.style.scrollSnapType = 'none';
  const max = el.scrollWidth - el.clientWidth, to = Math.max(0, Math.min(max, left)), from = el.scrollLeft;
  const finish = () => { el.scrollLeft = to; requestAnimationFrame(() => { el.style.scrollSnapType = prevSnap; el.__railSnap = null; el.__railRaf = 0; }); };
  if (!smooth || Math.abs(to - from) < 2) { finish(); return; }
  const dur = Math.min(650, 260 + Math.abs(to - from) * 0.35), t0 = performance.now();
  const ease = (t) => 1 - Math.pow(1 - t, 3);
  const step = (now) => {
    const t = Math.min(1, (now - t0) / dur);
    el.scrollLeft = from + (to - from) * ease(t);
    if (t < 1) el.__railRaf = requestAnimationFrame(step); else finish();
  };
  el.__railRaf = requestAnimationFrame(step);
};

/* 2026-12-20 · homepage offices slider (#offices-home, tools/concept_v2.py): a native scroll-snap track (touch, trackpad,
   keyboard). The nav is the offices themselves (.ho__tabs): the active office's line fills while its slide is on, and when
   it is full the next office comes (autoplay, back to the first after the last). It waits on hover, on focus, off screen,
   in a hidden tab, with the pause button and with reduced motion (then no autoplay at all). A click on a name goes there. */
(() => {
  const root = document.querySelector('#offices-home');
  const track = root && root.querySelector('[data-ho-track]');
  if (!track) return;
  const slides = [...track.querySelectorAll('[data-ho-slide]')], n = slides.length;
  const tabs = [...root.querySelectorAll('[data-ho-go]')], prev = root.querySelector('[data-ho-prev]'), next = root.querySelector('[data-ho-next]');
  const playBtn = root.querySelector('[data-ho-pause]'), nameEl = root.querySelector('[data-ho-name]');
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  let cur = -1, lockUntil = 0, userPaused = false, hover = false, focus = false, seen = false;
  const fillOf = (i) => tabs[i] && tabs[i].querySelector('i');
  const restartFill = (i) => { const f = fillOf(i); if (!f) return; f.style.animation = 'none'; void f.offsetWidth; f.style.animation = ''; };
  const mark = (i, force) => {
    if (i === cur && !force) return; cur = i;
    tabs.forEach((b, k) => { k === i ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current'); b.classList.toggle('is-done', k < i); });
    slides.forEach((s, k) => s.classList.toggle('is-on', k === i));
    const row = tabs[i] && tabs[i].closest('.ho__tabs');
    if (row && row.scrollWidth > row.clientWidth + 2) { const li = tabs[i].parentElement; row.scrollTo({ left: Math.max(0, li.offsetLeft - (row.clientWidth - li.offsetWidth) / 2), behavior: still.matches ? 'auto' : 'smooth' }); }
    restartFill(i);
  };
  const go = (i) => {
    i = ((i % n) + n) % n;
    lockUntil = performance.now() + 900;   /* the smooth scroll must not re-mark (two cards per screen: the end shows two) */
    window.__railTo(track, slides[i].offsetLeft - slides[0].offsetLeft, !still.matches);
    mark(i, true);
  };
  const sync = () => {   /* paused = the fill waits */
    const run = !still.matches && !userPaused && !hover && !focus && seen && !document.hidden;
    root.classList.toggle('is-auto', !still.matches);
    root.classList.toggle('is-held', !run);
    root.classList.toggle('is-stopped', userPaused);
    if (playBtn) { const p = userPaused; playBtn.setAttribute('aria-pressed', String(p)); playBtn.setAttribute('aria-label', p ? playBtn.dataset.lPlay : playBtn.dataset.lPause); playBtn.classList.toggle('is-paused', p); }
  };
  tabs.forEach((b, k) => { const f = fillOf(k); if (f) f.addEventListener('animationend', () => { if (k === cur && !still.matches) go(cur + 1); }); });
  let raf = 0;
  track.addEventListener('scroll', () => {
    if (raf || performance.now() < lockUntil) return;
    raf = requestAnimationFrame(() => {
      raf = 0;
      const x = track.scrollLeft, base = slides[0].offsetLeft;
      let best = 0, bd = Infinity;
      slides.forEach((s, k) => { const d = Math.abs(s.offsetLeft - base - x); if (d < bd) { bd = d; best = k; } });
      if (x + track.clientWidth >= track.scrollWidth - 4 && cur > best) best = cur;   /* at the end two cards show: keep the later one marked */
      mark(best);
    });
  }, { passive: true });
  const stop = () => { if (!userPaused) { userPaused = true; sync(); } };   /* 2026-12-20 (user): simple arrows + dots, no pause button — the first hand on it stops the autoplay */
  tabs.forEach((b) => b.addEventListener('click', () => { stop(); go(+b.dataset.hoGo); }));
  if (prev) prev.addEventListener('click', () => { stop(); go(cur - 1); });
  if (next) next.addEventListener('click', () => { stop(); go(cur + 1); });
  if (playBtn) playBtn.addEventListener('click', () => { userPaused = !userPaused; sync(); });
  track.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowRight') { e.preventDefault(); stop(); go(cur + 1); }
    if (e.key === 'ArrowLeft') { e.preventDefault(); stop(); go(cur - 1); }
  });
  const zone = root.querySelector('.ho__slider');
  [zone, root.querySelector('.ho__dots')].forEach((z) => { if (!z) return;
    z.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') { hover = true; sync(); } });
    z.addEventListener('pointerleave', () => { hover = false; sync(); }); });
  root.addEventListener('focusin', (e) => { focus = e.target.matches(':focus-visible'); sync(); });   /* keyboard focus waits; a mouse click does not stop it */
  root.addEventListener('focusout', (e) => { focus = !!(e.relatedTarget && root.contains(e.relatedTarget) && e.relatedTarget.matches(':focus-visible')); sync(); });
  track.addEventListener('pointerdown', stop, { passive: true });   /* a swipe: the visitor drives from here */
  document.addEventListener('visibilitychange', sync);
  still.addEventListener('change', sync);
  if ('IntersectionObserver' in window) new IntersectionObserver(([e]) => { seen = e.isIntersecting; sync(); }, { threshold: 0.35 }).observe(track);
  else seen = true;
  mark(0, true); sync();
})();

/* 2026-12-20 · homepage plans rail (#memberships, tools/concept_v2.plans_rail): on desktop the section holds while the six
   cards slide sideways — the whole slide takes at most ~1.1 screens of scroll (two or three scrolls), then the page goes
   on; on phones / short screens the rail is a native swipe. The counter and the bar follow either way. */
(() => {
  const pin = document.querySelector('[data-mb-pin]');
  if (!pin) return;
  const stick = pin.querySelector('.mb__stick'), vp = pin.querySelector('.mb__vp'), rail = pin.querySelector('[data-mb-rail]');
  const slots = [...rail.querySelectorAll('[data-mb-slot]')], now = pin.querySelector('[data-mb-now]'), fill = pin.querySelector('[data-mb-fill]');
  const mq = matchMedia('not all');   /* 2026-12-20 (user): four plans fit — no held slide on desktop any more (phones/tablets still swipe) */
  let travel = 0, dist = 0, top = 0, on = false, raf = 0;
  const mark = (p, x) => {
    if (fill) fill.style.transform = `scaleX(${Math.max(0.04, p).toFixed(3)})`;
    const k = Math.min(slots.length - 1, Math.max(0, Math.round(p * (slots.length - 1))));   /* by progress: with a short slide the left-edge card barely changes */
    if (now) now.textContent = String(k + 1).padStart(2, '0');
  };
  const layout = () => {
    const offset = (parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--header-h')) || 72) + 12;
    on = mq.matches && stick.offsetHeight + offset <= innerHeight - 4;   /* hold only when the whole section fits the screen */
    pin.classList.toggle('is-pinned', on);
    if (!on) { pin.style.height = ''; rail.style.transform = ''; mark(0, rail.scrollLeft); return; }
    rail.style.transform = '';
    travel = Math.max(0, rail.scrollWidth - vp.clientWidth);
    dist = Math.round(Math.min(travel, innerHeight * 1.1));
    pin.style.height = `${stick.offsetHeight + dist}px`;
    top = pin.getBoundingClientRect().top + scrollY;
    frame();
  };
  const frame = () => {
    raf = 0;
    if (!on || !dist) return;
    const offset = parseFloat(getComputedStyle(stick).top) || 0;
    const p = Math.min(1, Math.max(0, (scrollY + offset - top) / dist));
    const x = p * travel;
    rail.style.transform = `translate3d(${-x.toFixed(1)}px,0,0)`;
    mark(p, x);
  };
  addEventListener('scroll', () => { if (on && !raf) raf = requestAnimationFrame(frame); }, { passive: true });
  rail.addEventListener('scroll', () => { if (!on) mark(rail.scrollLeft / Math.max(1, rail.scrollWidth - rail.clientWidth), rail.scrollLeft); }, { passive: true });
  addEventListener('resize', layout); addEventListener('load', layout);
  if ('ResizeObserver' in window) new ResizeObserver(() => { if (!raf) requestAnimationFrame(layout); }).observe(stick);
  layout();
})();

/* 2026-12-20 (user) · Home "The space": the round photo rises from the bottom once a third of it is on screen */
(() => {
  const f = document.querySelector('[data-cs-rise]'); if (!f) return;
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) { f.classList.add('is-in'); return; }
  f.classList.add('is-armed');
  const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { f.classList.add('is-in'); io.disconnect(); } }, { threshold: 0.33 });
  io.observe(f);
})();

/* 2026-12-20 fix · arches: a 999px top radius makes the browser scale every corner down (the radii overflow the box), so
   the 28px bottom corners rendered ~7px. Each arch gets its exact top radius (half its width) in --arch-r instead. */
(() => {
  const els = document.querySelectorAll('.cs__arch, .apn__pic, .nf__arch, .og__pic, .qm__pic, .aw__pic, .un__frame');
  if (!els.length) return;
  const put = (el, w) => { const v = `${(w / 2).toFixed(1)}px`; if (el.style.getPropertyValue('--arch-r') !== v) el.style.setProperty('--arch-r', v); };
  /* 2026-12-20 speed: the ResizeObserver reports every width at once (its first callback runs for all of them), no forced layout */
  if ('ResizeObserver' in window) { const ro = new ResizeObserver((es) => es.forEach((e) => put(e.target, e.borderBoxSize && e.borderBoxSize[0] ? e.borderBoxSize[0].inlineSize : e.target.offsetWidth))); els.forEach((el) => ro.observe(el)); }
  else { const ws = [...els].map((el) => el.offsetWidth); els.forEach((el, k) => put(el, ws[k])); }
})();

/* 2026-12-20 (user, phones) · Memberships: the swipe gets the plan names as its nav — a row of pills under the cards
   (the active one dark, a tap goes to that plan); replaces "01 / 04" + line below 1024px */
(() => {
  const sec = document.querySelector('#memberships'), rail = sec && sec.querySelector('[data-mb-rail]');
  return;   /* 2026-12-23 (user): plan-name chips retired everywhere — the shared carousel nav (.cn, below) replaces them */
  const slots = [...rail.querySelectorAll('[data-mb-slot]')]; if (slots.length < 2) return;
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const row = document.createElement('div'); row.className = 'mb__pills'; row.setAttribute('role', 'group');
  const lab = sec.querySelector('h2'); row.setAttribute('aria-label', lab ? lab.textContent.replace(/\s+/g, ' ').trim() : 'Plans');
  const pills = slots.map((s, k) => {
    const b = document.createElement('button'); b.type = 'button'; b.className = 'mb__pill';
    const nm = s.querySelector('.mb__name'); b.textContent = nm ? nm.textContent.replace(/\s+/g, ' ').trim() : String(k + 1);
    b.addEventListener('click', () => window.__railTo(rail, slots[k].offsetLeft - slots[0].offsetLeft, !still.matches));
    row.append(b); return b;
  });
  const vp = sec.querySelector('.mb__vp'); (vp || rail).after(row);
  let cur = -1;
  const mark = () => {
    const x = rail.scrollLeft, base = slots[0].offsetLeft; let best = 0, bd = Infinity;
    slots.forEach((s, k) => { const d = Math.abs(s.offsetLeft - base - x); if (d < bd) { bd = d; best = k; } });
    if (x + rail.clientWidth >= rail.scrollWidth - 4) best = slots.length - 1;
    if (best === cur) return; cur = best;
    pills.forEach((b, k) => (k === best ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current')));
    if (row.scrollWidth > row.clientWidth + 2) row.scrollTo({ left: Math.max(0, pills[best].offsetLeft - (row.clientWidth - pills[best].offsetWidth) / 2), behavior: still.matches ? 'auto' : 'smooth' });
  };
  let q = 0; rail.addEventListener('scroll', () => { if (!q) q = requestAnimationFrame(() => { q = 0; mark(); }); }, { passive: true });
  mark();
})();

/* 2026-12-20 (user, phones) · Reviews: the card in front is large, the two others peek at the sides; a swipe or a tap on
   a peeking card brings it forward; under them, one segment per review (the active one fills while it is on) */
(() => {
  const tm = document.querySelector('#community [data-tm]'); if (!tm) return;
  const cards = [...tm.querySelectorAll('[data-tc]')], prev = tm.querySelector('[data-tm-prev]'), next = tm.querySelector('[data-tm-next]');
  if (cards.length < 2 || !prev || !next) return;
  const phone = matchMedia('(max-width: 899px)');
  const segs = document.createElement('div'); segs.className = 'tm__segs'; segs.setAttribute('aria-hidden', 'true');
  cards.forEach(() => { const i = document.createElement('i'); i.append(document.createElement('b')); segs.append(i); });
  const nav = tm.querySelector('.tm__nav'); if (nav) nav.insertBefore(segs, next); else tm.append(segs);
  const sync = () => cards.forEach((c, k) => { const on = c.dataset.pos === '0'; segs.children[k].classList.toggle('is-on', on);
    segs.children[k].firstChild.style.transform = on ? `scaleX(${parseFloat(c.style.getPropertyValue('--tp')) || 0})` : ''; });
  new MutationObserver(sync).observe(tm, { subtree: true, attributes: true, attributeFilter: ['data-pos', 'style'] });
  sync();
  cards.forEach((c) => c.addEventListener('click', () => { if (!phone.matches) return; if (c.dataset.pos === '1') next.click(); else if (c.dataset.pos === '-1') prev.click(); }));
  let x0 = null, y0 = 0;
  tm.addEventListener('touchstart', (e) => { if (!phone.matches) return; x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; }, { passive: true });
  tm.addEventListener('touchend', (e) => { if (x0 === null) return; const dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0; x0 = null;
    if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) (dx < 0 ? next : prev).click(); }, { passive: true });
})();

/* 2026-12-20 (user): one icon family — every line icon draws with the same stroke on screen (1.6px), whatever its grid or
   size (48-grid icons at 20px and at 80px used to range from 0.7px to 2.7px). Icons drawn through <use> keep their
   symbol's own non-scaling stroke (var(--icon-stroke)). */
(() => {
  const SEL = '.fr__icon svg, .rv-ic, .ax__ic svg, .osx__draw, .fu__ic, .fu__chi, .wl__icon, .lg__ic, .bl__mi, .cs__ic svg, .wi__line, [data-icn], .os3__tick, .mb__ic';
  const PX = 1.6;
  /* 2026-12-20 speed: a ResizeObserver gives every icon's layout width (no getComputedStyle per icon, no read/write
     interleaving); content-box size is the layout size, a reveal's scale() does not count */
  const paint = (s, w) => {
    const vb = s.viewBox && s.viewBox.baseVal; if (!vb || !vb.width || !w) return;
    const sw = ((w < 24 ? 1.25 : w < 36 ? 1.4 : PX) * vb.width / w).toFixed(3);   /* small icons a touch lighter so their counters stay open */
    if (s.dataset.sw === sw) return; s.dataset.sw = sw;
    s.querySelectorAll('path, circle, rect, line, polyline, polygon, ellipse').forEach((el) => {
      if (el.getAttribute('stroke') === 'none' || /stroke:\s*none/.test(el.getAttribute('style') || '')) return;
      el.style.strokeWidth = sw;
    });
  };
  const ro = 'ResizeObserver' in window ? new ResizeObserver((es) => es.forEach((e) => paint(e.target, e.contentBoxSize && e.contentBoxSize[0] ? e.contentBoxSize[0].inlineSize : e.contentRect.width))) : null;
  const run = () => { if (ro) document.querySelectorAll(SEL).forEach((s) => ro.observe(s)); };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();


/* 2026-12-23 (user, phones) · ONE carousel nav on every page: arrows + dots (the offices slider's pattern).
   Scroll rails (memberships, team-space photos, offices-page reviews, blog "more stories") get it from their scroll
   position; the reviews stack and the About hero drive their own controls through it. Shown on phones (CSS). */
(() => {
  const still = matchMedia('(prefers-reduced-motion: reduce)');
  const pt = document.documentElement.lang.startsWith('pt');
  const clean = (t) => (t || '').replace(/\s+/g, ' ').trim();
  const chev = (d) => `<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="${d}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
  const make = (names, label, what, extra) => {
    const el = document.createElement('div'); el.className = 'cn' + (extra ? ' ' + extra : '');
    const btn = (cls, aria, d) => { const b = document.createElement('button'); b.type = 'button'; b.className = 'cn__arrow ' + cls; b.setAttribute('aria-label', aria); b.innerHTML = chev(d); return b; };
    const prev = btn('cn__prev', (pt ? 'Anterior: ' : 'Previous ') + what, 'M15 5l-7 7 7 7');
    const next = btn('cn__next', (pt ? 'Seguinte: ' : 'Next ') + what, 'M9 5l7 7-7 7');
    const ul = document.createElement('ul'); ul.className = 'cn__dots'; ul.setAttribute('aria-label', label);
    const dots = names.map((n) => { const li = document.createElement('li'); const b = document.createElement('button'); b.type = 'button'; b.className = 'cn__dot'; b.setAttribute('aria-label', n); li.append(b); ul.append(li); return b; });
    el.append(prev, ul, next);
    const set = (k, ends) => { dots.forEach((b, i) => (i === k ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current')));
      if (ends) { prev.disabled = k <= 0; next.disabled = k >= names.length - 1; } };
    return { el, prev, next, dots, set };
  };

  /* a scroll-snap rail: index from the scroll position, arrows / dots scroll to a slot */
  const rail = (sc, slots, names, label, what, place, opt = {}) => {
    if (!sc || slots.length < 2) return;
    const nav = make(names, label, what, opt.cls); place(nav.el);
    let cur = 0;
    const go = (k) => window.__railTo(sc, slots[k].offsetLeft - slots[0].offsetLeft, !still.matches);
    const mark = () => {
      nav.el.hidden = sc.scrollWidth <= sc.clientWidth + 4;   /* nothing to swipe at this width: no nav */
      const x = sc.scrollLeft, base = slots[0].offsetLeft; let best = 0, bd = Infinity;
      slots.forEach((s, k) => { const d = Math.abs(s.offsetLeft - base - x); if (d < bd) { bd = d; best = k; } });
      if (x + sc.clientWidth >= sc.scrollWidth - 4) best = slots.length - 1;
      cur = best; nav.set(best, true); if (opt.front) slots.forEach((sl, k) => sl.classList.toggle('is-front', k === best)); };
    nav.prev.addEventListener('click', () => go(Math.max(0, cur - 1)));
    nav.next.addEventListener('click', () => go(Math.min(slots.length - 1, cur + 1)));
    nav.dots.forEach((b, k) => b.addEventListener('click', () => go(k)));
    let q = 0; sc.addEventListener('scroll', () => { if (!q) q = requestAnimationFrame(() => { q = 0; mark(); }); }, { passive: true });
    addEventListener('resize', mark); mark();
  };
  /* a looping rail (2026-12-23, user: "always a loop — never empty left or right"): on phones a full copy of the
     cards sits on each side (aria-hidden, inert); when the rail comes to rest on a copy it jumps, unseen, to the real
     card in the same place. Desktop keeps the plain cards (no copies). */
  const loopRail = (sc, real, names, label, what, place) => {
    if (!sc || real.length < 2) return;
    const n = real.length, mq = matchMedia('(max-width: 899px)');
    const nav = make(names, label, what); place(nav.el);
    real.forEach((s, k) => { s.dataset.ri = k; });
    let clones = [], curEl = real[0];
    const all = () => [...sc.children];
    const left = (el) => el.offsetLeft - all()[0].offsetLeft;
    const jump = (el) => { const p = sc.style.scrollSnapType; sc.style.scrollSnapType = 'none'; sc.scrollLeft = left(el); requestAnimationFrame(() => { sc.style.scrollSnapType = p; }); };
    const clone = (s) => { const c = s.cloneNode(true); c.setAttribute('aria-hidden', 'true'); c.inert = true; c.classList.add('is-clone'); c.classList.remove('is-front'); return c; };
    const build = () => {
      clones.forEach((c) => c.remove()); clones = [];
      if (mq.matches) { const a = real.map(clone), b = real.map(clone); sc.prepend(...a); sc.append(...b); clones = [...a, ...b]; }
      jump(real[+(curEl.dataset.ri || 0)]); mark();
    };
    const nearest = () => { const x = sc.scrollLeft; let best = real[0], bd = Infinity; all().forEach((el) => { const d = Math.abs(left(el) - x); if (d < bd) { bd = d; best = el; } }); return best; };
    const mark = () => {
      nav.el.hidden = !mq.matches && sc.scrollWidth <= sc.clientWidth + 4;
      curEl = nearest(); const ri = +curEl.dataset.ri;
      nav.set(ri, false); all().forEach((el) => el.classList.toggle('is-front', el === curEl));
    };
    const settle = () => { mark(); if (curEl.classList.contains('is-clone')) { const real0 = real[+curEl.dataset.ri]; jump(real0); curEl = real0; mark(); } };
    const go = (el) => window.__railTo(sc, left(el), !still.matches);
    const step = (d) => { const list = all(), i = list.indexOf(curEl); const t = list[Math.max(0, Math.min(list.length - 1, i + d))]; go(t); };
    nav.prev.addEventListener('click', () => step(-1));
    nav.next.addEventListener('click', () => step(1));
    nav.dots.forEach((b, k) => b.addEventListener('click', () => { const ri = +curEl.dataset.ri; let d = k - ri; if (d > n / 2) d -= n; if (d < -n / 2) d += n; step(d); }));
    let q = 0, t = 0;
    sc.addEventListener('scroll', () => { if (!q) q = requestAnimationFrame(() => { q = 0; mark(); }); clearTimeout(t); t = setTimeout(settle, 140); }, { passive: true });
    if ('onscrollend' in window) sc.addEventListener('scrollend', settle);
    mq.addEventListener('change', build); addEventListener('resize', () => jump(curEl));
    build();
  };
  const heading = (sec, fb) => { const h = sec && sec.querySelector('h2'); return h ? clean(h.textContent) : fb; };

  /* Memberships (homepage) */
  const mb = document.querySelector('#memberships'), mbr = mb && mb.querySelector('[data-mb-rail]');
  if (mbr) { const sl = [...mbr.querySelectorAll('[data-mb-slot]')];
    rail(mbr, sl, sl.map((s, k) => clean(s.querySelector('.mb__name') && s.querySelector('.mb__name').textContent) || String(k + 1)), heading(mb, 'Plans'), pt ? 'plano' : 'plan', (n) => (mb.querySelector('.mb__vp') || mbr).after(n)); }

  /* Premium Team Space photos (offices page) */
  const ofx = document.querySelector('[data-ofx-track]');
  if (ofx) { const sl = [...ofx.children];
    rail(ofx, sl, sl.map((s, k) => `${k + 1} / ${sl.length}`), pt ? 'Fotografias do espaço de equipa' : 'Team space photos', pt ? 'fotografia' : 'photo', (n) => (ofx.closest('.ofx__team-pic') || ofx.parentElement).append(n), { cls: 'cn--dots' }); }   /* inside the card's photo: small dots on the image, no arrows (user) */

  /* Reviews as a rail (offices page) */
  const rv = document.querySelector('.rv2__reviews');
  if (rv) { const sl = [...rv.children];
    loopRail(rv, sl, sl.map((s, k) => clean(s.querySelector('.rv2__g-who') && s.querySelector('.rv2__g-who').textContent.replace(/^[A-Z]{1,3}(?=[A-Z][a-z])/, '')) || String(k + 1)), pt ? 'Avaliações' : 'Reviews', pt ? 'avaliação' : 'review', (n) => rv.after(n)); }   /* phones: the homepage's look — the card in front, the others peeking (CSS), looping */

  /* Private offices (2026-12-24, user): on phones the four office cards are one swipe rail with the shared nav */
  const ofg = document.querySelector('#offices .ofx__grid');
  if (ofg) { const sl = [...ofg.querySelectorAll(':scope > .ofx__card')];
    rail(ofg, sl, sl.map((s, k) => clean(s.querySelector('.ofx__nm') && s.querySelector('.ofx__nm').textContent) || String(k + 1)), pt ? 'Escritórios' : 'Offices', pt ? 'escritório' : 'office', (n) => ofg.after(n)); }

  /* Blog: "More stories" */
  const more = document.querySelector('.bl__grid--more');
  if (more) { const sl = [...more.querySelectorAll('.bl__card')];
    rail(more, sl, sl.map((s, k) => clean(s.querySelector('.bl__title') && s.querySelector('.bl__title').textContent) || String(k + 1)), heading(more, pt ? 'Mais histórias' : 'More stories'), pt ? 'história' : 'story', (n) => more.after(n)); }

  /* Reviews stack (homepage, About): its own prev / next; data-pos 0 = the card in front */
  const tm = document.querySelector('#community [data-tm]');
  const tprev = tm && tm.querySelector('[data-tm-prev]'), tnext = tm && tm.querySelector('[data-tm-next]');
  const cards = tm ? [...tm.querySelectorAll('[data-tc]')] : [];
  if (tprev && tnext && cards.length > 1) {
    const nav = make(cards.map((c, k) => clean(c.querySelector('figcaption b') && c.querySelector('figcaption b').textContent) || String(k + 1)), pt ? 'Avaliações' : 'Reviews', pt ? 'avaliação' : 'review', 'cn--tm');
    (tm.querySelector('.tm__nav') || tm.lastElementChild).after(nav.el);
    const front = () => Math.max(0, cards.findIndex((c) => c.dataset.pos === '0'));
    nav.prev.addEventListener('click', () => tprev.click());
    nav.next.addEventListener('click', () => tnext.click());
    nav.dots.forEach((b, k) => b.addEventListener('click', () => { const n = cards.length, d = (k - front() + n) % n;
      if (!d) return; if (d <= n / 2) for (let i = 0; i < d; i++) tnext.click(); else for (let i = 0; i < n - d; i++) tprev.click(); }));
    new MutationObserver(() => nav.set(front(), false)).observe(tm, { subtree: true, attributes: true, attributeFilter: ['data-pos'] });
    nav.set(front(), false);
  }

  /* About hero: keeps its own segment nav on phones too (2026-12-23, user) — no .cn here */
})();

/* 2026-12-24 (review): the plans progress row ("04 / 04 · Private offices") stayed pinned under the header after
   the plans had scrolled away; it fades out as soon as its section's end reaches the header */
(() => {
  const sec = document.querySelector('#plans'), hx = sec && sec.querySelector('.pk__hx'), hdr = document.querySelector('[data-lp-header]');
  if (!hx) return;
  let raf = 0;
  const run = () => { raf = 0; const gone = sec.getBoundingClientRect().bottom < (hdr ? hdr.offsetHeight : 72) + 120; hx.style.opacity = gone ? '0' : ''; hx.style.visibility = gone ? 'hidden' : ''; };
  addEventListener('scroll', () => { if (!raf) raf = requestAnimationFrame(run); }, { passive: true }); run();
})();

/* 2026-12-24 (review) · phones: the floating WhatsApp button steps aside whenever a control (button, link, field)
   or a card's call sits under it, so it never covers something you want to tap; it comes back once clear */
(() => {
  const fab = document.querySelector('.fab-wa'); if (!fab) return;
  const mq = matchMedia('(max-width: 767px)');
  const HIT = 'a, button, input, select, textarea, label, [role="button"], .btn';
  let raf = 0;
  const run = () => {
    raf = 0;
    if (!mq.matches) { fab.classList.remove('is-aside'); return; }
    const r = fab.getBoundingClientRect(); if (!r.width) return;
    const L = r.left - 8, R = r.right + 8, T = r.top - 8, B = r.bottom + 8;   /* the whole box (plus a little air), not a few points */
    /* sections that carry their own WhatsApp / contact chips (offices quote, contact booking): the button steps aside there */
    if ([...document.querySelectorAll('#quote, #book')].some((s) => { const q = s.getBoundingClientRect(); return q.bottom > T && q.top < B; })) { fab.classList.add('is-aside'); return; }
    const hit = [...document.querySelectorAll('main :is(' + HIT + ')')].some((e) => { if (e.closest('.quote-bar, .fab-wa')) return false; const q = e.getBoundingClientRect(); return q.width && q.right > L && q.left < R && q.bottom > T && q.top < B && getComputedStyle(e).visibility !== 'hidden'; });
    fab.classList.toggle('is-aside', hit);
  };
  const q = () => { if (!raf) raf = requestAnimationFrame(run); };
  addEventListener('scroll', q, { passive: true }); addEventListener('resize', q); mq.addEventListener('change', q); setTimeout(run, 800);
  if ('onscrollend' in window) addEventListener('scrollend', run); else addEventListener('scroll', () => { clearTimeout(run.t); run.t = setTimeout(run, 160); }, { passive: true });
})();


/* 2026-12-24 (user) · office cards: the bold line + two lines of the client's text; "Read more" opens the rest
   (the whole text stays in the page for search and screen readers) */
(() => {
  const pt = document.documentElement.lang.startsWith('pt');
  document.querySelectorAll('#offices .ofx__card .ofx__desc').forEach((d, k) => {
    if (!d.querySelector('.ofx__tagline')) return;
    d.classList.add('is-clamped'); d.id = d.id || `ofx-desc-${k}`;
    const b = document.createElement('button'); b.type = 'button'; b.className = 'ofx__more-t';
    b.setAttribute('aria-controls', d.id); b.setAttribute('aria-expanded', 'false');
    const label = () => { b.textContent = d.classList.contains('is-open') ? (pt ? 'Ler menos' : 'Read less') : (pt ? 'Ler mais' : 'Read more'); };
    label(); d.after(b);
    b.addEventListener('click', () => { d.classList.toggle('is-open'); b.setAttribute('aria-expanded', String(d.classList.contains('is-open'))); label(); });
    const fit = () => { if (d.classList.contains('is-open')) return; b.hidden = d.scrollHeight <= d.clientHeight + 2; };
    fit(); addEventListener('resize', fit); if (document.fonts) document.fonts.ready.then(fit);
  });
})();

/* 2026-12-24 (user) · Memberships "Pick your plan" as a plan deck: on wide screens the section holds for about two
   scrolls; on the left the four plans as a list (number, name, from-price) with a progress line, on the right one
   large card — scrolling (or a click on a plan) brings the next one forward. Phones, tablets and reduced motion keep
   the plain cards. */
(() => {
  const sec = document.querySelector('#plans'); if (!sec) return;
  const side = sec.querySelector('.pk__side'), cards = [...sec.querySelectorAll('.pk__cards > .pk__card')];
  if (!side || cards.length < 2) return;
  const root = document.documentElement, pt = root.lang.startsWith('pt');
  const mq = matchMedia('(min-width: 1024px) and (min-height: 640px)'), still = matchMedia('(prefers-reduced-motion: reduce)');
  const list = document.createElement('ol'); list.className = 'pk__tabs'; list.setAttribute('aria-label', pt ? 'Planos' : 'Plans');
  cards.forEach((c, k) => {
    if (!c.id) c.id = `pk-card-${k}`;
    const name = ((c.querySelector('.pk__name') || {}).textContent || '').trim();
    const price = c.querySelector('.pk__price');
    const li = document.createElement('li'), b = document.createElement('button');
    b.type = 'button'; b.className = 'pk__tab'; b.setAttribute('aria-controls', c.id);
    b.innerHTML = '<span class="pk__tab-n"></span><span class="pk__tab-name"></span><span class="pk__tab-price"></span>';
    b.querySelector('.pk__tab-n').textContent = String(k + 1).padStart(2, '0');
    b.querySelector('.pk__tab-name').textContent = name;
    b.querySelector('.pk__tab-price').textContent = price ? price.textContent.replace(/\s+/g, ' ').trim() : '';
    li.append(b); list.append(li);
  });
  const nav = document.createElement('div'); nav.className = 'pk__nav';
  const bar = document.createElement('span'); bar.className = 'pk__tabs-bar'; bar.setAttribute('aria-hidden', 'true'); bar.innerHTML = '<i></i>';
  nav.append(bar, list); side.append(nav);
  const tabs = [...list.querySelectorAll('.pk__tab')], fill = bar.querySelector('i'), n = cards.length;
  let on = false, cur = -1, raf = 0;
  const run = () => Math.max(1, sec.offsetHeight - innerHeight);
  const set = (k) => {
    if (k === cur) return; cur = k;
    cards.forEach((c, i) => { const a = i === k; c.classList.toggle('is-active', a); c.inert = on && !a; if (on && !a) c.setAttribute('aria-hidden', 'true'); else c.removeAttribute('aria-hidden'); });
    tabs.forEach((t, i) => { t.classList.toggle('is-active', i === k); t.setAttribute('aria-current', i === k ? 'true' : 'false'); });
  };
  const tick = () => { raf = 0; if (!on) return; const p = Math.max(0, Math.min(1, -sec.getBoundingClientRect().top / run())); fill.style.transform = `scaleY(${p.toFixed(3)})`; set(Math.min(n - 1, Math.floor(p * n))); };
  const mode = () => {
    on = mq.matches && !still.matches; root.classList.toggle('pk-deck', on); cur = -1;
    if (!on) { cards.forEach((c) => { c.inert = false; c.removeAttribute('aria-hidden'); c.classList.remove('is-active'); }); return; }
    tick();
  };
  tabs.forEach((t, k) => t.addEventListener('click', () => {
    if (!on) { cards[k].scrollIntoView({ behavior: still.matches ? 'auto' : 'smooth', block: 'start' }); return; }
    const y = sec.getBoundingClientRect().top + scrollY + run() * (k + 0.5) / n;
    if (window.resvesScrollTo) window.resvesScrollTo(y); else scrollTo({ top: y, behavior: 'smooth' });
  }));
  addEventListener('scroll', () => { if (!raf) raf = requestAnimationFrame(tick); }, { passive: true });
  addEventListener('resize', () => { if (!raf) raf = requestAnimationFrame(tick); });
  mq.addEventListener('change', mode); still.addEventListener('change', mode); mode();
})();


/* 2026-12-24 (QA) · contact on phones: a route chip draws its line on the map above — bring the map into view
   (it was off screen, so the tap seemed to do nothing) */
(() => {
  const map = document.querySelector('[data-nm]'); if (!map) return;
  const mq = matchMedia('(max-width: 767px)'), still = matchMedia('(prefers-reduced-motion: reduce)');
  document.addEventListener('click', (e) => {
    if (!mq.matches || !e.target.closest('.wl__row')) return;
    const r = map.getBoundingClientRect(), hdr = (document.querySelector('[data-lp-header]') || {}).offsetHeight || 60;
    if (r.top >= hdr && r.bottom <= innerHeight) return;   /* already in view */
    const y = r.top + scrollY - hdr - 12;
    if (window.resvesScrollTo && !still.matches) window.resvesScrollTo(y); else scrollTo({ top: y, behavior: still.matches ? 'auto' : 'smooth' });
  }, true);   /* capture: the chip's own handler stops the click */
})();
