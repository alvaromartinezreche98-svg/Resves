/* Documentation helpers for design-system.html only. */
(() => {
  const css = getComputedStyle(document.documentElement);
  const val = (t) => (t.startsWith('--') ? css.getPropertyValue(t).trim() : t);
  const hex = (h) => { h = h.replace('#', ''); return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16) / 255); };
  const lum = (h) => { const c = hex(h).map((x) => (x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4)); return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]; };
  const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + 0.05) / (y + 0.05); };

  /* Contrast table */
  document.querySelectorAll('#contrast tr[data-fg]').forEach((tr) => {
    const fg = val(tr.dataset.fg), bg = val(tr.dataset.bg);
    const r = ratio(fg, bg);
    const ui = tr.dataset.ui, forbid = tr.dataset.forbid;
    const pass = ui ? r >= 3 : r >= 4.5;
    const level = ui ? (r >= 3 ? 'Pass, UI 3:1' : 'Fail') : r >= 7 ? 'AAA' : r >= 4.5 ? 'AA' : r >= 3 ? 'Large text only' : 'Fail';
    tr.innerHTML = `
      <td><span class="pair" style="background:${bg};color:${fg}">Aa 17</span></td>
      <td><code>${tr.dataset.fg}</code> on <code>${tr.dataset.bg}</code></td>
      <td class="ratio">${r.toFixed(2)} : 1</td>
      <td><span class="verdict ${pass && !forbid ? 'verdict--pass' : 'verdict--fail'}">${forbid ? 'Never' : level}</span></td>
      <td>${tr.dataset.use}</td>`;
  });

  /* Live font sizes */
  const sizes = () => document.querySelectorAll('[data-measure]').forEach((el) => {
    const out = document.querySelector(`[data-size="${el.dataset.measure}"]`);
    if (out) out.textContent = `${Math.round(parseFloat(getComputedStyle(el).fontSize))}px`;
  });
  sizes(); addEventListener('resize', sizes);

  /* Spacing list */
  const list = document.getElementById('space-list');
  for (let i = 1; i <= 10; i++) {
    const v = css.getPropertyValue(`--space-${i}`).trim();
    const px = parseFloat(v) * 16;
    list.insertAdjacentHTML('beforeend', `<div class="space-row"><span class="tok" data-copy="--space-${i}">--space-${i}</span><span class="num">${px}px</span><i style="width:${px}px"></i></div>`);
  }

  /* Copy tokens */
  const toast = document.getElementById('toast');
  let tt;
  document.addEventListener('click', (e) => {
    const t = e.target.closest('[data-copy]');
    if (!t) return;
    const text = `var(${t.dataset.copy})`;
    (navigator.clipboard?.writeText(text) || Promise.reject()).catch(() => {}).finally(() => {
      toast.textContent = `Copied ${text}`;
      toast.classList.add('is-on'); clearTimeout(tt); tt = setTimeout(() => toast.classList.remove('is-on'), 1400);
    });
  });

  /* Motion demo */
  const tracks = document.querySelectorAll('.ease-track');
  tracks.forEach((t) => { t.querySelector('.ease-dot').style.transition = `left ${t.dataset.dur} ${t.dataset.ease}`; });
  document.getElementById('ease-run').addEventListener('click', () => tracks.forEach((t) => t.classList.toggle('go')));

  /* Phones: quote bar + FAB stacking, measured */
  const phones = [...document.querySelectorAll('#phones .phone')];
  const tog = document.getElementById('bar-toggle');
  const readout = document.getElementById('gap-readout');
  const check = () => {
    const gaps = phones.map((ph) => {
      const bar = ph.querySelector('.quote-bar'), fab = ph.querySelector('.fab-wa'), mark = ph.querySelector('.gap-mark');
      const b = bar.getBoundingClientRect(), f = fab.getBoundingClientRect(), p = ph.getBoundingClientRect();
      const gap = Math.round(b.top - f.bottom);
      mark.style.top = `${f.bottom - p.top}px`; mark.style.height = `${Math.max(gap, 0)}px`;
      mark.querySelector('b').textContent = `${gap}px`;
      mark.classList.toggle('is-on', ph.classList.contains('bar-on'));
      return gap;
    });
    const on = phones[0].classList.contains('bar-on');
    readout.classList.toggle('is-ok', on && gaps.every((g) => g === 16));
    readout.classList.toggle('is-bad', on && gaps.some((g) => g < 16));
    readout.textContent = on ? `Gap EN ${gaps[0]}px · PT ${gaps[1]}px ${gaps.every((g) => g === 16) ? '— no overlap' : '— check'}` : 'Bar hidden: button at 24px';
  };
  tog.addEventListener('click', () => {
    const on = !phones[0].classList.contains('bar-on');
    phones.forEach((ph) => {
      const bar = ph.querySelector('.quote-bar');
      ph.style.setProperty('--quote-bar-actual', `${bar.offsetHeight}px`);
      ph.classList.toggle('bar-on', on);
      bar.classList.toggle('is-visible', on);
    });
    tog.setAttribute('aria-pressed', String(on));
    tog.textContent = on ? 'Hide the quote bar' : 'Show the quote bar';
    setTimeout(check, 320);
  });

  /* Mobile drawer for the section list */
  const side = document.querySelector('.ds-side'), menu = document.querySelector('.ds-menu');
  const setMenu = (open) => { side.classList.toggle('is-open', open); menu.setAttribute('aria-expanded', String(open)); };
  menu.addEventListener('click', () => setMenu(!side.classList.contains('is-open')));
  side.querySelectorAll('.ds-nav a').forEach((a) => a.addEventListener('click', () => setMenu(false)));
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && side.classList.contains('is-open')) { setMenu(false); menu.focus(); } });

  /* Viewport preview */
  const vp = document.getElementById('vp');
  const frame = vp.querySelector('iframe');
  const H = 760;
  let w = 390;
  const fit = () => {
    const avail = vp.clientWidth;
    const s = Math.min(1, avail / w);
    frame.style.width = `${w}px`;
    frame.style.height = `${H}px`;
    frame.style.transform = `scale(${s})`;
    frame.style.marginLeft = s < 1 ? '0' : `${(avail - w) / 2}px`;
    vp.style.height = `${H * s}px`;
  };
  document.querySelectorAll('[data-vp]').forEach((b) => b.addEventListener('click', () => {
    document.querySelectorAll('[data-vp]').forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
    w = +b.dataset.vp; fit();
  }));
  fit(); addEventListener('resize', fit);

  /* Side nav scroll spy */
  const navLinks = [...document.querySelectorAll('.ds-nav a')];
  const io = new IntersectionObserver((es) => es.forEach((e) => {
    if (!e.isIntersecting) return;
    navLinks.forEach((a) => a.toggleAttribute('aria-current', a.getAttribute('href') === `#${e.target.id}`));
    navLinks.filter((a) => a.hasAttribute('aria-current')).forEach((a) => a.setAttribute('aria-current', 'true'));
  }), { rootMargin: '-35% 0px -60% 0px' });
  document.querySelectorAll('.ds-sec').forEach((s) => io.observe(s));
})();

/* Bilingual wrap lab */
(() => {
  const r = document.getElementById('lab-w'), out = document.getElementById('lab-out'), lab = document.getElementById('wrap-lab');
  if (!r) return;
  const set = () => { lab.style.setProperty('--lab-w', `${r.value}px`); out.textContent = `${r.value}px`; };
  r.addEventListener('input', set); set();
})();
