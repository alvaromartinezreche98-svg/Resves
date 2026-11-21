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
`<p class="label eyebrow"><span class="eyebrow__pill" aria-hidden="true">03</span> <span class="eyebrow__title">Memberships</span></p>`
- **Pill**: the section's number in page order (01, 02 …), filled — deep green on light, yellow on dark. Decorative.
- **Title**: the label's text, unchanged, Ubuntu 700 13px uppercase, 0.12em.
- The markup is produced from the plain label at build (`tools/eyebrow.py`, run by `tools/stage.py`), so content keeps
  one field. In WordPress: one ACF text field for the label; the template prints the section number in the pill.
- Not converted: small utility labels inside components (address "Find us here", dialog caption, testimonial caption,
  quote bar).
