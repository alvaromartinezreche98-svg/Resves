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

## Offices landing: one continuous scroll (audit + overhaul, 21 Nov 2026)
The page is four scenes joined by hand-offs; each hand-off has one moving element so the eye always has a lead:
1. **Intro → hero**: the preloader arch shows the hero's own first frame (full-screen still behind the arch's
   clip-path, no layout animation) and opens into the hero.
2. **Hero → 02**: the hero picture shrinks into the arch of section 02 (hero scene).
3. **02 → What's included** (v97, ref quietcubes.com): the intro's small photo (bottom left) grows to the centre and
   on to fill the screen as the scene rises; at the pin it *is* stage 0's photo (same picture and crop, `--ox-in`),
   then the cream wash and the statement arrive over it line by line (`--ox-txt`). The arch stays in section 02. Stages change by a wipe from below
   (clip-path), and the copy goes out before the next copy comes in (no overlap).
4. **What's included → Offices → Location**: the lounge photo flies into the offices title frame, then into the
   Location arch (pinned stage). Location's card stack fades as the scene leaves (`--wi-exit`).
5. Community, FAQ, quote, footer: section entrances (`*__in`, `data-m`) and the page tone.

Load CLS (first visit with the intro): 0.003; without the intro 0.003; phones 0. Scroll-driven scenes still move
some boxes by layout (hero picture, Location arch): that is scroll-linked motion, not load shift.
Dead CSS is removed with `tools/prune_css.py <staged-dir> <css…> --write`, always followed by the pixel diff.

## v228 Text motion (23 Nov 2026)
- `data-m="heading"` headings are split into words at build (`tools/motion.py`, `split_heading`): `.mw` (mask, overflow
  hidden, padded so accents/descenders aren't cut, negative margin so nothing moves) › `.mw__i` (the word, `--wd` = eased
  delay 0, 58, 103, 143 … ms, capped at 620). Words rise 105% + fade (`m-word`, `--m-word` 900ms; 750ms on phones).
- Accent words (`.tw-hl`, `em`, `mark`, `.uh__mark`) get `.mw--acc`: +90ms, a slightly longer rise with a 4° settle;
  on fine pointers they lift 0.06em on hover.
- Hierarchy: the label shows with its heading; descriptions and the rest of the block follow one beat later
  (`--m-seq` 150ms, 110ms on phones).
- The scene titles on the offices page (hero lines, What's included halves, Offices, Location, Community, FAQ, quote)
  keep their own choreography; one-word headings keep the block reveal.
- End state verified against the previous build: same heading heights and positions (widths ±5px).

## v229 Offices section titles: one size + marker reveal (23 Nov 2026, ref ownthepatch.co.uk)
- `tools/heading_marker.py` (run by stage.py, offices EN + PT only) marks the section titles `.hm` and, except the
  intro title, `data-hm`. Type: `--fs-hm` (54px at 1440, 32px on phones), sentence case, the small aside words at
  full size, the line pieces flattened into one balanced sentence; the accent word keeps its colour.
- `landing.js` v229 splits a `data-hm` title into words, groups them by drawn line and lays one `.hm__bar` (text
  colour) over each line. When the title is really visible (`checkVisibility` with opacity; re-checked every 500ms
  for the pinned scenes) the bar grows from the left, the line's words switch on under it, the bar leaves to the right;
  lines 140ms apart, 780ms per bar. Bars are removed when done. Reduced motion: no bars, titles shown.
- This replaces the earlier title entrances on that page (What's included halves from the sides, Community/FAQ lines
  sliding in, quote lines). The intro title keeps its scroll-driven word reveal and only takes the new type.

## v230 Offices section titles: letter-by-letter fill (23 Nov 2026, ref piergorelli.com) — replaces the v229 marker bars
- landing.js v230 splits each `data-hm` title into words (no break inside a word) and letters (`.hm__c`, `data-c`).
  A letter is an outline (`-webkit-text-stroke`, its own colour, the accent word stays accent); its solid copy
  (`::before`) fades in (opacity, 320ms) when the fill reaches it. The fill follows the title's way up the screen,
  and creeps on with time while the title is visible (2.6s), so titles in pinned scenes fill too. Once, never back.
- The rAF loop runs only while a waiting title is on screen; a 500ms look catches panels that fade in without a scroll.
- `aria-label` on the title gives screen readers the whole sentence; the letter spans are `aria-hidden`.
- Reduced motion or no script: solid titles.

## v261 Text rises line by line (24 Nov 2026, ref warszawskiul.com) — replaces v228 word reveal, v230 letter fill and the fade-ups on the same text
- Their code: GSAP `fromTo(.line, {transform:'translateY(140%) skewY(-10deg)'}, {transform:'translateY(0) skewY(0)', duration:1, stagger:0.1, ease:Power2.easeOut})`.
- Ours (landing.js v261, landing.css v261): headings and paragraphs ([data-m] heading/text, offices [data-hm] titles,
  section subtitles/texts, footer title + line) are split into word masks (.lw > .lw__i); words of one drawn line share
  `--li`, so each line rises from below its baseline, tilted −10°, and straightens; 1s, 0.1s between lines,
  cubic-bezier(0.33, 1, 0.68, 1); paragraphs +160ms after their heading. Once per element, when really on screen
  (pinned scenes re-checked every 500ms). The hero title uses the same rise on its two lines.
- Kept as they were: the hero subline (word by word), section 02's scroll-lit paragraph, the desk/feature drawings.
- Checked: every marked element revealed after a full scroll on home, about, features, memberships, offices EN/PT,
  offices on phones; no console errors.

## v262 The travelling circle (24 Nov 2026, offices, desktop) — one circle links 02 → 03 → features → pricing
- landing.js v262 builds `.trav__c` (a fixed 200px circle, multiply, placed and sized by transform) and `.trav`
  (a full cream ground + the features view). Positions are read live each frame from the desk orb (`.un__orb`), the
  What's included statement (`.ox__intro`) and the viewport; the scroll windows come from the scene map
  (`window.resvesSEG`): hero end → s0·0.5 the orb's circle glides to the statement and grows round it; s0 → +20% of the
  groups range it swells to cover the screen and the features view fades in; three equal steps show the groups
  (01/02/03: large line icons drawn stroke by stroke, small circles behind, warszawskiul style); the last 6% → a0 the
  cover lifts and the circle draws back to the centre, then the pricing flight runs as before.
- The right-hand list box of What's included (and its white arch) is hidden on desktop; its lists feed the view
  (cloned at run time — the source keeps them for phones and screen readers). The statement stays hidden once carried.
- Phones, reduced motion, no script: unchanged (lists in the box).

## v900 Head reveal: one rule for every section head (15 Dec 2026)
On every page (EN + PT, home, offices, memberships, the space, about, contact, blog, thank-you, 404), every section's head enters as one wave. Only the head trio is involved; cards, lists, buttons and scenes keep their own motion.

| Element | Role | Starts | Duration | Motion |
|---|---|---|---|---|
| Eyebrow (top title) | Support | 0 ms | 620 ms | fade + 8px rise |
| Title (h1/h2) | Lead | 100 ms | 900 ms | fade + 22px rise |
| Description | Support | 170 ms | 760 ms | fade + 12px rise |

- The gaps shrink (100, then 70 ms), so the trio reads as a wave, not a metronome. Without an eyebrow the steps are 0 / 80 ms.
- **Build:** `tools/head_reveal.py`, run by stage.py last before each page is written.
  - It marks `data-hr="0|1|2"` on the eyebrow, the title and the description.
  - On those three elements only, it removes `data-m`, `data-m-k`, `style="--k"`, `*__in` and `sf-in`.
  - It skips the privacy policy's body, blog cards and article content.
- **Runtime:** landing.js v900.
  - One IntersectionObserver per head, on its title, with `rootMargin -10%`. Each head plays once.
  - Heads above the fold wait for `preloader:done`.
  - On pages without `m-js` (blog, thank-you, privacy), heads already on screen at load are shown at once (no flash); the rest wait.
- **CSS:** at the end of landing.css.
  - The animation runs on `filter: opacity()` + `translate`, so the old `!important` opacity/transform states of the section systems (`.ax`, `.tm`, `.fq`, `.wi`…) can't fight it.
  - Inner word/line masks inside the trio (`.ln`, `.mw__i`, `.lw__i`, `.sx__l1/2`) are switched off.
- **Other systems skip `[data-hr]`:** word lines (lw), eyebrow tracking (ey), m-auto (v588, v614), the offices rv entrance and the phone section entrance (v764 `data-mr`).
- **Reduced motion or no script:** nothing hidden, nothing moves.
- The heading marker (`.hm`, the outline-to-fill style of the titles) is unchanged; it is the titles' style, not their entrance.
