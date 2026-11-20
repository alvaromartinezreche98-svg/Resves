# Technical audit

Audited 18 Nov 2026 from the live site's HTML and response headers, and from this repository. No WordPress admin, server or Search Console access yet; those findings are marked **needs access**.

## 1. The live site

### Stack (verified from headers and page source)

| Layer | What is running | Evidence |
| --- | --- | --- |
| CMS | WordPress 7.1.4 | `<meta name="generator">` |
| PHP | 8.4.27 | `x-powered-by` header |
| Web server / cache | nginx in front, LiteSpeed cache (`x-turbo-charged-by: LiteSpeed`, `x-cache: HIT`) | headers |
| Theme | Hello Biz (Elementor's starter theme) | `wp-content/themes/hello-biz` |
| Page builder | Elementor 4.4.1 + Elementor Pro (popups, forms, nav menu, sticky header) | generator meta, plugin paths |
| Forms | Elementor Pro forms (2 popups) and Ninja Forms (contact section, form id 1, rendered by JavaScript) | page source |
| SEO | Yoast SEO (robots.txt block, sitemaps, schema graph) | robots.txt, schema |
| Analytics | Site Kit by Google 1.192.0, GA4 `G-PYFVQBMCT4`, Google Tag Manager `GTM-T43V7BQH` | page source |
| Ads tracking | PixelYourSite, Meta Pixel `894739107628348` | page source |
| Consent | Cookiebot | page source |
| Booking | Calendly (`calendly.com/resvescowork/…`) on the ad pages only | links |
| Membership system | Nexudus (per the brief and client answer A) — **not linked anywhere on the site** | absence of links |
| Hosting | The client's own server (per the brief). A 2018 SiteGround sample post suggests the site started on SiteGround. Current host **needs access** | default post |

### Languages

- No multilingual plugin. Portuguese is a second, separate page (`/homepage-pt/`) plus a PT privacy page.
- Every page, the Portuguese ones included, declares `lang="en-US"`.
- No `hreflang` tags anywhere, so Google is not told the two homepages are translations of each other.
- Menus and switchers are hard-coded in Elementor, not managed by a translation layer.

### Page weight and performance

Measured from the homepage HTML (PageSpeed Insights could not be run: the free daily API quota was exhausted; rerun before Phase 02).

| Item | Homepage EN |
| --- | --- |
| HTML | 363 KB (very large; the page builder inlines CSS and duplicates sections) |
| Stylesheets | 27 |
| Script tags | 79 |
| Images | 93 `<img>`, 56 unique uploads, 0 WebP |
| Web fonts | six families loaded: PT Sans, Ubuntu, Ubuntu Sans, Work Sans, Roboto, Roboto Slab |
| Video | `RESVES-LastVersion.mp4`, 37 MB, `autoplay loop muted`, no poster, loaded on every visit including phones |
| Map | Google Maps iframe embedded on the homepage and every ad page |
| Third parties | GTM, GA4, Meta Pixel, Cookiebot, Google Maps |

Other findings:
- The HTML response is `cache-control: no-store` and sets a `PHPSESSID` cookie on a plain page view. Something (likely a plugin) starts a PHP session for every visitor, which can stop full-page caching.
- Client and press logos are served as 1024 px PNGs for slots a few hundred pixels wide.
- Several sections exist twice in the DOM, once for desktop and once for mobile, hidden with `elementor-hidden-*` (for example the Features grid). Both copies download and both are read by search engines.
- The ad pages are lighter (12 images) but still load 68–69 scripts.

### SEO (verified)

- **No H1 on any page** except the 404 and the category archive. The hero line "Your best coworking space in Lisbon" is an H2.
- No meta description on any page.
- Titles are internal names: "Homepage EN - Resvés", "Homepage PT - Resvés", "Promo Google 3 For 2 - TEST - Resvés".
- Expired promos, the TEST page, both thank-you pages, the SiteGround sample post and the empty category archive are all indexable.
- Thank-you pages being indexable lets people reach them without converting, which inflates conversion counts in Ads if they are used as goals.
- Schema: Yoast's WebSite / WebPage / BreadcrumbList only. No LocalBusiness, no opening hours, no reviews, no FAQ.
- Rankings and current keywords: **needs Search Console access**.

### Accessibility (from source; no screen-reader or contrast run yet)

- Heading order is broken: everything is H2/H3, and card prices are set as H2.
- The contact form only appears with JavaScript ("Notice: JavaScript is required for this content").
- Form labels exist on the Elementor forms. Date fields are plain text with a "DD/MM/YY" hint.
- Menu anchors do nothing on non-home pages (see `CURRENT_SITEMAP.md`).
- Emoji used as content in headings on thank-you pages.
- Not verified without a browser: contrast, focus states, keyboard access to the popups, tap target sizes. To check in Phase 02 with real devices.

### Legal and compliance

- No **Livro de Reclamações Eletrónico** link (required for Portuguese consumer-facing businesses).
- No legal company name or NIF anywhere.
- The privacy policy exists in EN and PT. The EN version ends with a stray "(Prices do not include taxes)".
- Cookiebot is installed. Whether it blocks GA4, GTM, the Meta Pixel and the Maps iframe before consent: **needs a consent test**.

## 2. This repository (`/home/coder/resves`)

The repository is **not the live site**. It holds design prototypes made during the brief, before this audit. Nothing here is deployed.

| Path | What it is | State |
| --- | --- | --- |
| `README.md` | One-line readme | — |
| `theme/assets/css/tokens.css`, `base.css`, `components.css` | Design tokens and components (v2: paper, oak, clay, sage; Bodoni Moda + Hanken Grotesk) | Prototype CSS, not a WordPress theme |
| `theme/assets/js/faq.js` | Accordion script | Prototype |
| `theme/styleguide.html` | Styleguide page | Prototype |
| `site/index.html`, `home.css`, `home.js` | High-fidelity homepage prototype (video hero, glass footer) | Prototype |
| `preview/index.html`, `visit.html` | Static copy of the homepage wireframe | Prototype |
| `media-from-site/` | Photos, video and logos pulled from the live site, web versions, catalogue page | Assets |
| `resves-media-web.zip`, `resves-media-originals.zip` | Zips of the above | Assets |

- No build tooling: no `package.json`, `composer.json`, bundler or tests.
- Git is initialised but has **no commits**; everything is untracked.
- No WordPress theme, no ACF field groups and no plugin code exist yet. The brief asks for WordPress + ACF so the client can edit everything.
- Fonts in production are meant to be self-hosted (`theme/assets/fonts/` is referenced) but the font files are **not in the repo**; the prototypes load them from Google Fonts.

## 3. Constraints and risks

| # | Risk | Why it matters | Mitigation |
| --- | --- | --- | --- |
| T1 | No WordPress, server or Search Console access yet | The current ranking keywords cannot be listed, so "keep what ranks" cannot be verified. No staging copy can be made | Get access before Phase 02 design sign-off |
| T2 | Elementor content is stored as builder data | Moving to a custom ACF theme means re-entering content, not importing it | Plan content migration page by page; keep Elementor off the new theme |
| T3 | The client's own server (unknown stack and limits) | The server rate-limited our downloads during this audit (blocked for about 17 minutes after parallel requests) | Agree hosting, PHP version, cache and staging with the client |
| T4 | Bilingual site with no translation plugin | The new site needs EN + PT pairs with hreflang and switchers that go to the matching page | Pick the approach in Phase 02 (Polylang or WPML free/pro, or a custom ACF pairing). **Business confirmation** on licence cost |
| T5 | Tracking tied to the old pages | GTM, GA4, the Meta Pixel and Calendly events point at the current thank-you pages and popups | Map every conversion before replacing anything |
| T6 | 37 MB autoplay video at 854×480 | Slow on phones and soft on large screens | Get the original file; serve a short compressed loop plus a poster |
| T7 | Nexudus not integrated | The brief says book-and-pay goes to Nexudus, but no Nexudus links or plans are known | Get the Nexudus product links per plan (questionnaire Q38) |
| T8 | Two booking tools in use (Elementor forms, Ninja Forms, Calendly) | Leads arrive in different places | Decide one path per service (see `UX_ISSUES.md` § Booking model) |
| T9 | Prototype design differs from the current brand colours | The live site uses the logo black plus a yellow `#F9BA24` and a dark blue `#183C51`; prototype v2 dropped the yellow and blue on request | Decision needed: see `PROJECT_AUDIT.md` § Decisions needed |
