# Resvés design system — tokens and rules

Single source of truth: **`design-system/tokens.css`** (loaded first on every page). Page and
component styles read tokens only; `tools/check_tokens.py` fails the build (`tools/stage.py` runs
it before every deploy) on a raw colour (`#hex`, `rgb()`, `hsl()`) or a `px` font-size anywhere
outside `tokens.css`. Contrast figures: `docs/design-system-audit.md`.

Stack: static HTML + plain CSS custom properties + vanilla JS (no bundler, no Tailwind). The PT page
is generated from the EN page by `tools/make_pt.py`; never edit `pages/pt/` by hand.

## Usage rules

**Colour**
- Surfaces (resvescowork.pt neutrals): `--color-bg` (page, #F8F3EF), `--color-bg-alt` (alternate sections, #EAD8BC), `--color-surface` (cards, form, white),
  `--color-surface-dark` (navy band, pricing highlight), `--color-surface-darkest` (footer).
- Text: `--color-text` (headings, key copy), `--color-text-body` (paragraphs), `--color-text-muted`
  (labels, meta; ≥ 4.95:1 on both light grounds). On navy: `--color-text-on-dark`, `--color-text-muted-on-dark`.
- **One yellow** `--color-accent`: button fills, the yellow accent word on navy or over photos. Never text on light.
- **One coral** `--color-accent-text` (#DD7C59, the client's coral): the accent word in headings on light grounds — display sizes only (2.7:1, below 3:1; chosen by the client team).
- Borders: `--color-border` (light), `--color-border-on-dark`. Focus: `--color-focus` / `--color-focus-on-dark`.
- Translucent variants are written `color-mix(in srgb, var(--token) N%, transparent)` — never a new raw value.
- Never fade text with `opacity` to make it "secondary"; use the muted token.
- Page and component CSS reference **role** tokens only (`--color-*`), never palette primitives (`--ink`, `--papel-*`, `--azul-*`, `--sol-*`…); `tools/semantic_colors.py` maps any that slip in, by property.
- Green (the client's #67A16B, darkened for text): `--color-surface-dark` (#2E5631) for every dark surface (featured card, avatars, map pins, quote bar), `--color-surface-darkest` (#1F3D21) for the footer only. Photo overlays use `--color-scrim` (black, as on the client's site). Flat — no gradients on surfaces (gradients are reserved for photo scrims and masks).
- Gold (`--color-accent`): primary buttons, the accent word on dark, the featured price, focus on dark. On light grounds the accent word is `--color-accent-text`.
- Shadows: `--color-shadow` (warm neutral), `--color-shadow-accent` (under gold buttons), `--color-shadow-dark` (navy).

**Typography** — the client's own type (resvescowork.pt): `--font-display` / `--font-text` = PT Sans (headings bold, text regular),
`--font-label` = Ubuntu (eyebrows, buttons bold, the menu regular); Google Fonts load with `display=swap`.

| Role | Token | Used by |
|---|---|---|
| Hero H1 | `--fs-display` / `--lh-display` / `--ls-display` | `#hero-title` |
| Section H2 (all of them) | `--fs-h2` / `--lh-h2` / `--ls-h2` | intro statement, What's included, offices, location, community, FAQ, quote, footer |
| Card title H3 | `--fs-h3` | What's included group titles, dialog title, "Let's find your space" |
| Lead | `--fs-lead` | hero subline, intro paragraph, section leads |
| Body | `--fs-body` | paragraphs, list rows, FAQ |
| Small | `--fs-small` | sign-off, legal line, price unit, form labels |
| Eyebrow | `--fs-eyebrow` + `--ls-eyebrow` (uppercase) | labels, counters, office names, language switch |

- Minimum size anywhere: 12px (`--fs-eyebrow`). `--fs-h2` carries a `7.4vh` cap so pinned one-screen
  scenes fit on short laptops — it is still one token for every H2.
- Headings `text-wrap: balance`; paragraphs `text-wrap: pretty` (no lone last word).

**The small words inside headings — `.heading-aside`**: NEXT, IN, OF, YOUR, A, A NEW, WHEN YOU ARE,
AROUND YOU, FOR YOUR, STARTS… One class, one ratio (`--fs-aside-ratio: 0.4em` of the heading), sits on
the cap line of the next word (`vertical-align: top`), weight 400, uppercase, 78% of the heading's own
colour (works on light and on navy).

```html
<h2 id="offices-title">
  <span>The right <span class="tw-hl">space</span></span>
  <span><small class="heading-aside">for your</small> team</span>
</h2>
```

**Spacing & layout** — 4px base: `--space-1 … --space-12` = 4, 8, 12, 16, 24, 32, 48, 64, 96, 128, 160, 192.
Every section uses `--section-y` (64 → 128px) top and bottom, so the space between any two sections'
content is 2 × `--section-y`. Container: `--container-max` + `--gutter`.

**Shape** — radii `--radius-xs` 4, `--radius-sm` 12, `--radius-md` 18, `--radius-lg` 24, `--radius-pill`;
arches use `--radius-arch`. Cards: `--shadow-card` (+ `--shadow-card-hover`). Glass cards (What's
included boxes, testimonial card, Location cards' border/shadow): `background: var(--glass-bg);
backdrop-filter: var(--glass-blur); box-shadow: var(--glass-border), var(--shadow-glass)`.
Stacked Location cards keep an opaque `--color-surface` fill (a translucent card shows the next one through it).

**Buttons** — `.btn` + `.btn--primary` (yellow), `.btn--outline` (the secondary button), `.btn--on-dark`;
`.btn--sm` for the header. Height `--btn-h` (52px; 46px on screens ≤ 780px tall), `--btn-h-sm` 44px,
radius `--btn-radius`. States: hover (lift / fill), `:focus-visible` 2px ring offset 2px (yellow on dark),
`:active` scale `--press-scale-btn`, disabled 50% + `not-allowed`. Labels follow the client's copy
("Get your quote", "Request a quote", "Get my quote", "Book a visit"; PT as written by the client).

**Icons** — one sprite in the page. Every stroke icon: `currentColor`, `stroke-width: var(--icon-stroke)`
(1.75), `vector-effect: non-scaling-stroke` (same line weight at any size). Sizes: `--icon-size` 24px (UI),
`--icon-feature` (illustrated features), `1.125em` inside buttons. The feature icons' slanted accent
blocks use `--icon-tint-sun/-sage/-sand` (the client's own icon language, kept on purpose).
Regenerate: `python3 tools/make_icons.py pages/private-offices.html && python3 tools/icons_normalize.py`.

**Motion** — `--m-*` tokens (unchanged in this pass); `prefers-reduced-motion` zeroes them.

## Token reference (semantic layer)

### Colour: primitives added for the landing

| Token | Value | Note |
|---|---|---|
| `--cream-100` | `#F3EDE2` | page paper |
| `--cream-200` | `#EBE3D4` | the deeper step (alternate sections) |
| `--cream-50` | `#FBF8F2` | card / raised surface |
| `--map-ground` | `#EFE9DE` | the drawn map's ground |
| `--gold-700` | `#8A5A0E` | accent words on light: 5.08 on cream-100, 4.64 on cream-200 |
| `--white` | `#FFFFFF` |  |
| `--amber-900` | `#7A5200` | warm shadow tint under yellow buttons |
| `--oak-900` | `#3D3223` | warm photo scrim |
| `--oak-300` | `#D0BA9A` | oak hairline |
| `--map-ink` | `#4A4237` | small text on the map: 8.18 on map ground |
| `--whatsapp-700` | `#19673F` | WhatsApp hover |
| `--black` | `#000000` |  |

### Colour: roles

| Token | Value | Note |
|---|---|---|
| `--color-bg` | `var(--cream-100)` |  |
| `--color-bg-alt` | `var(--cream-200)` |  |
| `--color-surface` | `var(--cream-50)` | cards, boxes, form card |
| `--color-surface-dark` | `var(--azul-900)` | navy band, pricing highlight |
| `--color-surface-darkest` | `var(--azul-950)` | footer |
| `--color-text` | `var(--ink)` | 14.49 on bg |
| `--color-text-body` | `#4A4742` | 8.12 on bg |
| `--color-text-muted` | `var(--pedra-600)` | 5.42 on bg, 4.95 on bg-alt |
| `--color-text-on-dark` | `#F6F2EA` | 10.4 on surface-dark |
| `--color-text-muted-on-dark` | `#9AA8B4` | 4.79 on surface-dark, 6.17 on darkest |
| `--color-accent` | `var(--sol-500)` | the ONE yellow: button fills, accents on dark |
| `--color-accent-hover` | `var(--sol-600)` |  |
| `--color-on-accent` | `var(--ink)` | 9.71 on accent |
| `--color-accent-text` | `var(--gold-700)` | the ONE gold: accent words on light |
| `--color-border` | `color-mix(in srgb, var(--ink) 12%, transparent)` |  |
| `--color-border-strong` | `var(--ink)` |  |
| `--color-border-on-dark` | `color-mix(in srgb, var(--color-text-on-dark) 16%, transparent)` |  |
| `--color-scrim` | `var(--azul-950)` | photo overlays (alpha applied where used) |
| `--color-focus` | `var(--ink)` |  |
| `--color-focus-on-dark` | `var(--sol-500)` |  |
| `--color-whatsapp` | `var(--whatsapp)` |  |
| `--color-card` | `var(--color-surface)` |  |
| `--color-line` | `var(--color-border)` |  |
| `--color-line-on-dark` | `var(--color-border-on-dark)` |  |
| `--color-muted-on-dark` | `var(--color-text-muted-on-dark)` |  |
| `--color-dark` | `var(--color-surface-dark)` |  |
| `--color-dark-deep` | `var(--color-surface-darkest)` |  |
| `--color-action` | `var(--color-accent)` |  |
| `--color-action-hover` | `var(--color-accent-hover)` |  |
| `--color-on-action` | `var(--color-on-accent)` |  |

### Type: roles (fluid, min 12px)

| Token | Value | Note |
|---|---|---|
| `--fs-display` | `clamp(2.5rem, 1rem + 5vw, 6rem)` | hero H1: 40 → 88 at 1440 → 96 |
| `--fs-h2` | `min(clamp(2rem, 1.05rem + 3.4vw, 4.25rem), 7.4vh)` | every section H2: 32 → 66; capped so pinned one-screen scenes fit |
| `--fs-h3` | `clamp(1.5rem, 0.95rem + 1.1vw, 2rem)` | card titles: 24 → 31 → 32 |
| `--fs-lead` | `clamp(1.125rem, 0.95rem + 0.55vw, 1.5rem)` | large intro paragraphs: 18 → 23 → 24 |
| `--fs-body` | `clamp(1rem, 0.96rem + 0.12vw, 1.0625rem)` | 16 → 17 |
| `--fs-small` | `0.875rem` | 14: meta, fine print, buttons small |
| `--fs-eyebrow` | `0.75rem` | 12: uppercase labels, counters |
| `--fs-figure` | `min(clamp(2.75rem, 1.4rem + 3vw, 4.5rem), 7.2vh)` | m² figures (capped for one-screen pricing) |
| `--fs-price` | `clamp(1.5rem, 1rem + 1vw, 2.125rem)` |  |
| `--fs-aside-ratio` | `0.4em` | .heading-aside: small words inside headings |
| `--lh-display` | `1.0` |  |
| `--lh-h2` | `1.05` |  |
| `--lh-h3` | `1.1` |  |
| `--lh-lead` | `1.35` |  |
| `--lh-body` | `1.6` |  |
| `--lh-small` | `1.5` |  |
| `--lh-eyebrow` | `1.3` |  |
| `--ls-display` | `-0.03em` |  |
| `--ls-h2` | `-0.03em` |  |
| `--ls-h3` | `-0.02em` |  |
| `--ls-lead` | `-0.01em` |  |
| `--ls-body` | `0` |  |
| `--ls-eyebrow` | `0.1em` |  |
| `--fw-display` | `600` |  |
| `--fw-h3` | `600` |  |
| `--fw-lead` | `500` |  |
| `--fw-body` | `400` |  |
| `--fw-ui` | `500` |  |
| `--fw-aside` | `400` |  |

### Layout

| Token | Value | Note |
|---|---|---|
| `--container-max` | `var(--page-max)` |  |
| `--gutter` | `var(--page-gutter)` |  |

### Shape

| Token | Value | Note |
|---|---|---|
| `--radius-sm` | `12px` |  |
| `--radius-md` | `18px` |  |
| `--radius-lg` | `24px` |  |
| `--shadow-card` | `inset 0 0 0 1px var(--color-border), 0 30px 60px -45px color-mix(in srgb, var(--ink) 40%, transparent)` |  |
| `--shadow-card-hover` | `inset 0 0 0 1px var(--color-border), 0 40px 70px -40px color-mix(in srgb, var(--ink) 45%, transparent)` |  |
| `--shadow-glass` | `0 24px 48px -32px color-mix(in srgb, var(--ink) 45%, transparent)` |  |
| `--glass-bg` | `color-mix(in srgb, var(--color-surface) 86%, transparent)` |  |
| `--glass-blur` | `blur(14px) saturate(1.1)` |  |
| `--glass-border` | `inset 0 0 0 1px color-mix(in srgb, var(--white) 55%, transparent)` |  |

### Buttons

| Token | Value | Note |
|---|---|---|
| `--btn-h` | `52px` | ≥ 44px touch target |
| `--btn-h-sm` | `44px` |  |
| `--btn-px` | `var(--space-6)` |  |
| `--btn-px-sm` | `var(--space-5)` |  |
| `--btn-radius` | `var(--radius-pill)` |  |
| `--btn-font` | `500 var(--fs-body)/1 var(--font-text)` |  |
| `--focus-ring` | `0 0 0 2px var(--color-bg), 0 0 0 4px var(--color-focus)` | 2px ring, 2px offset |

### Icons

| Token | Value | Note |
|---|---|---|
| `--icon-size` | `24px` | UI icons: arrows, pins, buttons |
| `--icon-feature` | `clamp(42px, 5.8vh, 54px)` | illustrated feature icons (What's included, Location) |
| `--icon-stroke` | `1.75` | one stroke for every icon, kept constant at any size (non-scaling-stroke) |
| `--icon-tint-sun` | `var(--sol-500)` |  |
| `--icon-tint-sage` | `var(--salvia-300)` |  |
| `--icon-tint-sand` | `#DFC59A` |  |
