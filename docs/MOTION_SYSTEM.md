# Motion system (21 Nov 2026)

One entrance system for every page, built on the existing motion tokens and the existing engine
(IntersectionObserver + CSS). GSAP is loaded only for the first-visit intro and ScrollTrigger is not on the
site, so no second animation runtime was added.

## Audit: what already moves, and stays as it is
| Pattern | Where | Mechanism |
|---|---|---|
| Hero titles: line-by-line masked reveal, upward | every page (`.uh__title .ln`) | `.ln` mask + `translateY(105%) → 0`, line 2 after line 1 (`--m-text`, `--m-stagger`) |
| Hero copy fade-up | every page (`.sf-in`, `--d`) | after the intro / on load |
| Pinned scenes | offices What's included (`.wi`), home About stair (`.st`), community scene (`.cx`) | scroll-driven (landing.js, home.js) |
| Section choreography | Community (`.tm__in`), FAQ (`.fq__in`), quote (`.qm__in`), footer | `.is-in` on the section |

## New: `data-m` entrances (every other section)
Marked at build by `tools/motion.py` (run by `tools/stage.py`); styles in `landing.css` v90; observer in `landing.js`.

| `data-m` | Used for | Motion | Duration |
|---|---|---|---|
| `label` | small labels / eyebrows | fade-up 10px | `--m-label` 700ms |
| `heading` | section headings, group titles | clip reveal rising out of its own box (+0.32em) | `--m-heading` 1100ms |
| `text` | descriptions and the rest of a heading block | fade-up `--m-shift` (24px, 18px on phones) | `--m-reveal` 950ms |
| `image` | figures, the map card | clip-path from below + picture settles from `--m-zoom` 1.12 | `--m-image` 1500ms / `--m-settle` 2000ms |
| `stagger` | grids and lists (cards, features, logos) | children fade-up one after another | `--m-reveal`, `--m-stagger` 90ms × eased index (max 8) |

- Inside a heading block, `data-m-k` orders label → heading → text (`--m-seq` 110ms apart): one wave, not a queue.
- Easing everywhere: `--m-ease` (fast start, long soft end).
- Each element reveals **once** (observer unobserves it): no replays on scroll back; back/forward cache shows the page as left.
- **No layout shift**: only opacity, transform and clip-path; animations have `from` states and fill backwards, so the end
  state is the element's own style (hover lifts, the featured card's offset are untouched).
- **No flash**: start states exist only under `html.m-js`, set in `<head>`; if landing.js doesn't start within 3.5s the
  class is removed and everything shows.
- **Reduced motion**: `m-js` is never set and the tokens are 0: everything is visible, nothing moves.
- Pages without landing.js (404, privacy, thank-you) keep the marks but never hide anything.

## Adding a section
Use the existing class patterns (`*__head` / `*__copy` blocks, `*__grid` / `*__list` collections, `<figure>`); the build marks
them. To opt a block out, give it its own entrance class (`*__in`) or put it in a choreographed section.
