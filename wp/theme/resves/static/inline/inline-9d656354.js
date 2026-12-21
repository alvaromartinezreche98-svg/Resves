/* Intro runs on the first visit only (v718: remembered in localStorage; or with ?intro=1); never with reduced motion.
     Set before first paint so the page never flashes underneath. */
  (function () {
    try {
      var force = /[?&]intro=1/.test(location.search);
      var seen = localStorage.getItem('resves-intro');
      var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
      /* motion system: hidden start states apply from the first paint; if landing.js never starts, show everything */
      if (!reduce) {
        document.documentElement.classList.add('m-js');
        setTimeout(function () { if (!document.documentElement.classList.contains('m-live')) document.documentElement.classList.remove('m-js'); }, 3500);
      }
      var seenNow = false; try { seenNow = sessionStorage.getItem('resves-intro-s') === '1'; } catch (e) {}
      if (!reduce && (force || !seenNow)) {   /* 2026-12-20 (user): the intro plays again on the homepage only, on the first load of a visit (once per browser session); ?intro=1 always plays it */
        document.documentElement.classList.add('is-preloading');
        if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
        /* the intro's motion engine, only when the intro plays (GSAP + MorphSVG, self-hosted next to the stylesheet) */
        var css = document.querySelector('link[rel="stylesheet"][href*="/assets/"]');
        var base = css ? css.href.replace(/[^\/]*$/, '') : '/assets/';
        ['gsap.min.js', 'MorphSVGPlugin.min.js'].forEach(function (f) {
          var el = document.createElement('script'); el.src = base + 'vendor/' + f; el.async = false; el.fetchPriority = 'high'; document.head.appendChild(el);
        });
      }
    } catch (e) {}
  })();
