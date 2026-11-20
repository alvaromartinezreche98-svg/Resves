  const stairRects = () => {
    const W = wiStage.clientWidth, H = wiStage.clientHeight, head = header.offsetHeight;
    const gap = Math.max(16, W * 0.02);
    const top = head + 24, bottom = 48;
    const tw = W * 0.095, thh = tw * 1.25;
    const fw = W * 0.34;                                                    /* the frame sits on the true centre */
    const frame = { x: (W - fw) / 2, y: top, w: fw, h: H - top - bottom, r: 22, o: 1 };
    const sg = parseFloat(getComputedStyle(document.documentElement).fontSize) * 2;   /* --space-6: the copy column's gap */
    const next = { x: frame.x + fw + sg, y: H - bottom - thh, w: tw, h: thh, r: 14, o: 1 };     /* on the copy's left edge */
    const prev = { x: frame.x - tw - sg, y: top, w: tw, h: thh, r: 14, o: 1 };                  /* the same gap on the left */
    return {
      frame, next, prev,
      far: { ...next, x: next.x + W * 0.1, y: next.y + H * 0.12, o: 0 },
      gone: { ...prev, x: prev.x - W * 0.08, y: prev.y - H * 0.18, o: 0 },
    };
  };
  const mix = (A, B, t) => ({ x: lerp(A.x, B.x, t), y: lerp(A.y, B.y, t), w: lerp(A.w, B.w, t), h: lerp(A.h, B.h, t), r: lerp(A.r, B.r, t), o: lerp(A.o, B.o, t) });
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
      el.style.setProperty('--po', (k === 0 && stairT < 0.01 ? 1 : q.o * clamp((stairM - 0.4) / 0.6 + (k === 0 ? 1 : 0))).toFixed(3));
    });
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
    const t = pinned ? clamp((vh * 1.05 - wb) / (vh * 0.45)) : 1;   /* lands before the Community copy is on screen */
    const flying = pinned && t > 0 && t < 1 && !reduce;
    tmSlot.style.setProperty('--slot-o', t >= 1 || !pinned || reduce ? '1' : '0');
    if (hiddenPic && (hiddenPic !== pic || !flying)) { hiddenPic.style.visibility = ''; hiddenPic = null; }
    if (!flying) { if (flyer) flyer.style.display = 'none'; return; }
    if (!flyer) {
      flyer = document.createElement('div'); flyer.className = 'tm-flyer'; flyer.setAttribute('aria-hidden', 'true');
      flyer.append(document.createElement('img')); document.body.append(flyer);
    }
    const fi = flyer.firstChild;
    if (fi.getAttribute('src') !== img.getAttribute('src')) { fi.srcset = img.getAttribute('srcset') || ''; fi.src = img.getAttribute('src'); }
    const A = pic.getBoundingClientRect(), B = tmSlot.getBoundingClientRect(), e = inOut(t);
    Object.assign(flyer.style, {
      display: 'block', left: `${lerp(A.left, B.left, e)}px`, top: `${lerp(A.top, B.top, e)}px`,
      width: `${lerp(A.width, B.width, e)}px`, height: `${lerp(A.height, B.height, e)}px`,
      borderRadius: `${lerp(flyRadius(pic), flyRadius(tmSlot), e)}px`,
    });
    pic.style.visibility = 'hidden'; hiddenPic = pic;
  };
