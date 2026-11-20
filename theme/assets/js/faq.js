/* Resvés — FAQ accordion
   Smooth height for <details class="faq__item">. Without JS (or with
   reduced motion) the native <details> toggle still works, just instantly.

   Markup:
   <details class="faq__item">
     <summary class="faq__q">Question <span class="faq__icon" aria-hidden="true"></span></summary>
     <div class="faq__body"><p class="faq__a">Answer</p></div>
   </details>
*/
(() => {
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const EASE = 'cubic-bezier(0.25, 1, 0.35, 1)';   // = --ease-soft
  const DURATION = 420;                            // = --dur-accordion

  document.querySelectorAll('.faq__item').forEach((item) => {
    const summary = item.querySelector('.faq__q');
    const body = item.querySelector('.faq__body');
    if (!summary || !body || typeof body.animate !== 'function') return;

    let heightAnim = null;
    let fadeAnim = null;

    const animate = (from, to, onDone) => {
      heightAnim?.cancel();
      fadeAnim?.cancel();
      // fill: 'both' holds the end state until onDone has updated the
      // <details>, then both animations are cancelled so the panel goes
      // back to its natural height with no one-frame jump.
      const h = body.animate(
        { height: [`${from}px`, `${to}px`] },
        { duration: DURATION, easing: EASE, fill: 'both' }
      );
      // The answer fades in a touch after the panel starts to open,
      // and fades out quicker than it closes, so text never looks clipped.
      const f = body.animate(
        { opacity: to > from ? [0, 1] : [1, 0] },
        { duration: to > from ? DURATION : DURATION * 0.6, delay: to > from ? 80 : 0, easing: EASE, fill: 'both' }
      );
      heightAnim = h;
      fadeAnim = f;
      h.onfinish = () => {
        onDone();
        h.cancel();
        f.cancel();
        if (heightAnim === h) { heightAnim = null; fadeAnim = null; }
      };
    };

    summary.addEventListener('click', (event) => {
      if (reduceMotion.matches) return; // let <details> toggle natively
      event.preventDefault();

      // Start from wherever the panel is right now (0 when closed,
      // mid-height when the user clicks during an animation).
      const current = item.open ? body.getBoundingClientRect().height : 0;
      const isOpening = !item.open || item.dataset.state === 'closing';

      if (isOpening) {
        item.dataset.state = 'opening';
        item.open = true;
        const target = body.scrollHeight;
        animate(current, target, () => { delete item.dataset.state; });
      } else {
        item.dataset.state = 'closing';
        animate(current, 0, () => {
          item.open = false;
          delete item.dataset.state;
        });
      }
    });
  });
})();
