# Colour system v2 (21 Nov 2026)

Source of truth: `design-system/tokens.css`, block "COLOUR SYSTEM v2" (light) and "DARK THEME".
Components read **roles** (`--color-*`) only; primitives (`--green-800`, `--sun-500` …) stay in tokens.css.
`tools/check_tokens.py` rejects raw colour values anywhere else.

## References (measured 21 Nov 2026)
- **resvescowork.pt**: green `#67A16B`, coral `#DD7C59`, yellow `#F9BA24`, cream `#F8F3EF`, beige `#EAD8BC`.
- **segmentsix.de**: forest `#213C2C`, sage `#9DAE8C` / `#C7D1BF`, clay `#B57553` / `#D7A184`, paper `#F6F5EF`.
  Segment Six has **no brand yellow** (the only yellow on its page is a CSS Design Awards badge), so the
  yellow is Resvés' own, refined.

## Scales
| Family | Steps | Main use |
|---|---|---|
| Deep green | 950 `#101D16` · 900 `#162A20` · **800 `#1E3A2C`** · 700 `#2A4D3B` · 600 `#3B6650` · 500 `#55876A` | primary: dark bands, featured cards, footer, labels, links, outline buttons |
| Sage | **100 `#E7ECDF`** · 200 `#D5DECA` · 300 `#BCC9AE` · 400 `#9DAE8C` · 700 `#56664B` | community ground, muted text on green |
| Warm yellow | 300 `#FCD877` · **500 `#F7B928`** · 600 `#E8A713` · 700 `#B9820A` | primary buttons and eyebrow pills on dark grounds (photo, green), small accents |
| Clay | 300 `#E4B399` · 400 `#D48E6C` · 500 `#C2714F` · **600 `#A9593A`** · 700 `#8A4630` | accent words in headings, link hover, one warm detail per block |
| Cream | 50 `#FCFAF6` · **100 `#F7F2EA`** · 200 `#EFE6D7` · 300 `#E5D6BF` · 400 `#D6C2A3` | page and section grounds |
| Neutrals | white `#FFFFFF` · ink `#151A16` · black `#0B0F0C` · grey 800 `#2E3830` · grey 600 `#4F5B52` | cards, text |

## Roles (light → dark)
| Role | Light | Dark |
|---|---|---|
| `--color-bg` / `-alt` / `-sage` | cream 100 / cream 200 / sage 100 | `#101D16` / `#162A20` / `#1A3126` |
| `--color-surface` (cards) | white | `#1B3126` |
| `--color-surface-dark` / `-darkest` | green 800 / green 900 | `#0B140F` / `#070D0A` |
| `--color-text` / `-body` / `-muted` | ink / grey 800 / grey 600 | cream 100 / `#DCD8CE` / sage 300 |
| `--color-label` (eyebrows) | green 600 | sage 400 |
| `--color-primary` (+ `-hover`, `-active`, `--color-on-primary`) | green 800 / 700 / 900, cream text | sage 200 / cream / sage 300, green text |
| `--color-accent` (+ `-hover`, `-active`, `--color-on-accent`) | yellow 500 / 600, ink text | same |
| `--color-accent-text` | clay 600 | clay 400 |
| `--color-link` / `-hover` | green 700 / clay 600 | sage 200 / clay 300 |
| `--color-border` / `-strong` | green 900 at 13% / green 800 | cream at 14% / sage 200 |
| `--color-scrim` (photo overlays, footer tone) | `#101D16` | `#070D0A` |
| `--color-focus` / `-on-dark` | green 700 / yellow | yellow |

The dark theme follows the system setting; `<html data-theme="light">` or `"dark"` forces either.

## Where colours live
- **Section grounds** come from each section's `data-tone` (`paper`, `linen`, `sage`, `dark`); `landing.js` blends
  them as you scroll. Home: paper → paper → linen → paper → sage (community) → linen → deep green (footer).
- **Yellow**: on dark grounds only — primary buttons and eyebrow pills over the photo / on green, the hero's highlighted word,
  the featured card's name and price, focus on dark. On light grounds primary buttons are deep green (docs/BUTTONS_EYEBROWS.md).
- **Clay**: highlighted words in headings, link hover, counters, the values quote rule.
- **Deep green**: primary buttons and eyebrow pills on light grounds, outline buttons, links, featured cards, the pinned quote bar, footer.

## Contrast (WCAG 2.2, exact hex)
ink on cream 15.8 · body text 10.9 · muted text 6.4 (5.8 on linen, 5.9 on sage) · clay 600 on cream 4.5 ·
cream on green 800 11.9 · sage 300 on green 800 7.1 · yellow on green 800 7.0 · ink on yellow 10.0.
Checked on every page in both themes (phone and desktop) with a scripted audit of all visible text.

## v126 (2026-11-22, on request): the leaf green
The dark surfaces (footer and its call card, the dark panels and bands) use the brand's own leaf green instead of
the forest green: `--leaf-600 #427147` — the client's #67A16B deepened only as far as needed for cream text to pass
AA (5.1:1; the suggested #5E9465 gives 3.2:1, large text only). Cards / the call card on it: `--green-600`
(a shade deeper, cream 5.9:1). Muted text on it: `--sage-100` (4.5:1). Accent words on it: `--sun-300` (3.6:1,
headings only). Yellow buttons keep ink text.

## v127 — no boxed colour sections · one section per screen
- The green panels (homepage Memberships + reviews, offices quote form ground, footer call card) are gone:
  those sections are full-width (`data-tone="dark"` → `--color-surface-darkest`).
- Every main section paints its own tone token under its content, feathered top/bottom
  (`clamp(--space-7, 9vh, --space-9)`); the scroll tone (landing.js) fills the seams, so text never
  sits on the neighbour's colour and there is no edge.
- Desktop (≥1024 wide, ≥680 tall): main sections are min 100svh, content centred under the header,
  inner gaps scale with vh. "Other solutions" is its own short coda section (`#other-solutions`).

## v159 — one green
All saturated greens resolve to `--leaf-600` (#427147, the client's #67A16B deepened until cream text passes AA):
primary buttons, labels, links, focus ring, the featured card, dark surfaces, the footer, the WhatsApp button,
the icon tint. Hover / pressed = the same green with a little `--ink` mixed in (no second green). The near-black
ink, hairline borders and shadows keep their deep-green base; the light sage ground (`--color-bg-sage`) is a
tinted cream, not a green fill.

## v168 — the client's exact colours (on request)
- Green `#67A16B` (`--leaf-600`, every green: buttons, labels, links, footer, featured card, WhatsApp).
- Yellow `#F9BA24` (`--sun-500`, the call buttons; ink on it ≈ 10:1).
- Brick `#DD7C59` (`--clay-500/600`, accent words).
- Fonts unchanged: the client's site uses PT Sans (text, headings) and Ubuntu (labels) — already ours.
- Contrast: cream/white on the green 3.2:1 and green text on cream ≈ 2.9:1 (pass only for large / bold text);
  brick on cream ≈ 2.7:1 (display headings only). The earlier deepened values (#427147 green, #A9593A brick)
  passed AA at any size — revert v168 to get them back.
