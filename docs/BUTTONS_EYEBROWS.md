# Buttons and eyebrows v2 (21 Nov 2026)

Reference: johnbolster.design (`.dk-cta`: a pill whose trailing line grows 22 → 36 px on hover).
Tokens: `design-system/tokens.css` ("Buttons v2", "Eyebrow v2"). Styles: `pages/assets/landing.css` block **v86** (one place).

## Buttons
| Level | Markup | Light ground | Dark ground (photo, green, footer, header over the hero) |
|---|---|---|---|
| Primary | `.btn.btn--primary` | deep green fill, cream text | yellow fill, ink text |
| Secondary | `.btn.btn--outline` / `.btn--on-dark` | 1px deep-green ring, green text | 1px cream ring, cream text |
| Text link | `.link` | green words + a 14px line | cream |
| Small | add `.btn--sm` | 44px high, 12px type | same |

- Shape: pill (`--btn-radius`), 52px high (`--btn-h`; 44 small), Ubuntu 500, 13px, uppercase, 0.08em tracking.
- Every pill button ends in a 1.5px line (`--btn-line` 22px). The arrow icon is replaced by it; buttons with another
  icon (WhatsApp) keep the icon.
- **Hover — fine pointers only** (`@media (hover: hover) and (pointer: fine)`): the line grows to 36px and the
  button widens with it (450ms); primary darkens one step, secondary fills. Keyboard focus shows the same line.
- **Touch**: no hover state; on press the button scales to 0.98 and the line extends.
- Reduced motion: no transitions.

## Eyebrows (section top titles)
`<p class="label eyebrow"><span class="eyebrow__title">Memberships</span></p>`
- The label's text, unchanged, Ubuntu 700 13px uppercase, 0.12em; deep green-black on light, cream on dark.
- **No number and no filled pill** (removed on request, 21 Nov 2026).
- Produced from the plain label at build (`tools/eyebrow.py`, run by `tools/stage.py`); one ACF text field.
- Not converted: small utility labels inside components (address "Find us here", dialog caption, testimonial caption,
  quote bar).

## v231 Boutique hover (23 Nov 2026) — replaces the growing line
- One curve for every button and text link: `0.4s cubic-bezier(0.16, 1, 0.3, 1)` (colour, ring, arrow).
- The trailing line keeps its length (22px; 16px small; 14px links). On hover/focus (fine pointers) the arrow head
  is revealed at its tip (clip-path on a 1-element mask: shaft + chevron) and the arrow slides 3px forward. The
  label never moves and the button keeps its width. On press (touch too) the same arrow shows, scale 0.985.
- Depth by tone only: primary one palette shade deeper (Musgo on light, sun on dark/yellow), outlines fill. The only
  box-shadow on a button is the 1px inset ring of the outline; no drop/glow/coloured shadows, no hover lift.
- Where a layout hides the line (header CTA and intro calls on phones, offices card row), the arrow stays hidden.
- Styles: `pages/assets/landing.css` block v231.

## v232 No icon at rest (23 Nov 2026) — replaces v231's line
- At rest a button is only its label, centred (no line, no icon). On hover/focus (fine pointers) a minimal arrow
  (shaft + chevron) fades in and slides up to the label's end while the label moves half the arrow's width left,
  so label + arrow stay centred and the button keeps its size (transform + opacity, 0.4s site curve).
- The label span `.btn__t` is added at build by `tools/btn_label.py` (stage.py). Buttons that start with an icon
  (WhatsApp, phone) keep that icon and get no arrow. Text links: the arrow appears after the words, no shift.
- Small pills (header CTA, quote bar, Contact Us, `.btn--sm`) use a smaller arrow; the header CTA has 24px side
  padding on desktop. Touch: no hover, so no arrow.
