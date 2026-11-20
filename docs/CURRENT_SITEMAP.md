# Current sitemap — resvescowork.pt

Audited 18 Nov 2026 from the live site, `sitemap_index.xml` (Yoast), the WordPress REST API and each page's HTML. Every URL below returned HTTP 200 unless noted.

## How the site is organised today

The public site is effectively **one long page per language**. The main menu does not link to other pages: every item is an anchor (`#about`, `#memberships`, …) that scrolls inside the homepage. Everything else in the sitemap is either a legal page, a paid-ads landing page, a thank-you page or WordPress leftovers.

```
resvescowork.pt
├── /                                   Homepage EN (one page, anchor sections)
│   ├── #about           About
│   ├── #memberships     Memberships & Offices
│   ├── #features        Features
│   ├── #community       Community
│   ├── #contact-us      Contact Us (Ninja Forms form, JS-rendered)
│   ├── popup 50385      "Book Your Membership" form (Elementor popup)
│   └── popup 50408      "Request Your Proposal" form (Elementor popup)
├── /homepage-pt/                       Homepage PT (same structure, Portuguese)
├── /privacy-policy/                    Privacy policy EN
├── /politica-de-privacidade/           Privacy policy PT
│
├── Ad landing pages (not in the menu, indexable)
│   ├── /membership/                    "Free Trial Day" page → Calendly
│   ├── /membership-google/             Same, Google Ads version → Calendly
│   ├── /promo-google-direct-discount/  "Late summer deal: save 20% for life" → Calendly
│   ├── /promo-google-3-for-2-test/     "September deal" (title says TEST) → Calendly
│   └── /promo-meta-direct-discount/    Same offer, Meta Ads version → Calendly
│
├── Thank-you pages (indexable)
│   ├── /thank-you-page-google-direct-discount/   "Your Free Day is Booked!"
│   └── /you-are-scheduled/                        "You are scheduled" (free day)
│
└── WordPress leftovers (indexable)
    ├── /wordpress-resources-at-siteground/   Default SiteGround sample post (2018) with a sample comment
    └── /category/uncategorized/              Default category archive
```

Not found page: any unknown URL returns a proper **404** with `noindex` ("We can't find that page"). `http://` and `www.` both 301 to `https://resvescowork.pt/`.

## Page inventory

| URL | Title tag | Purpose | In menu | Primary action |
| --- | --- | --- | --- | --- |
| `/` | Homepage EN - Resvés | Main site, EN | — | Book Now (popup), Request Proposal (popup), Contact Us (anchor) |
| `/homepage-pt/` | Homepage PT - Resvés | Main site, PT | via PT/EN switch | Same, in Portuguese |
| `/privacy-policy/` | Privacy Policy - Resvés | Legal | No | — |
| `/politica-de-privacidade/` | Política de Privacidade - Resvés | Legal | No | — |
| `/membership/` | Free Trial Day at Resvés Coworking | Ads landing | No | Claim Your Free Day Pass → `calendly.com/resvescowork/15min` |
| `/membership-google/` | Membership Google - Resvés | Ads landing | No | → `calendly.com/resvescowork/claim-your-free-day-pass` |
| `/promo-google-direct-discount/` | Promo Google Direct Discount - Resvés | Ads landing (expired offer) | No | → `calendly.com/resvescowork/promo-google-direct-discount` |
| `/promo-google-3-for-2-test/` | Promo Google 3 For 2 - TEST - Resvés | Ads landing (expired offer, test) | No | → same Calendly |
| `/promo-meta-direct-discount/` | Promo Meta Direct Discount - Resvés | Ads landing (expired offer) | No | → `calendly.com/resvescowork/promo-meta-direct-discount` |
| `/thank-you-page-google-direct-discount/` | Thank You Page Google Direct Discount - Resvés | Conversion page | No | — |
| `/you-are-scheduled/` | Thank You Page 1ª Promo Google - Resvés | Conversion page | No | — |
| `/wordpress-resources-at-siteground/` | WordPress Resources at SiteGround - Resvés | Default sample post | No | — |
| `/category/uncategorized/` | Uncategorized Archives - Resvés | Default archive | No | — |

## Main navigation (identical on every page)

`About · Memberships & Offices · Features · Community · Contact Us · PT · EN`

- On the homepages the anchors work.
- On every other page (privacy, thank-you, the sample post, the 404) the same menu is shown with the **same relative anchors** (`#about`, …). Those pages have no such sections, so the menu does nothing there.
- PT points to `/homepage-pt/`, EN to `/`. There is no PT equivalent for any other page except the privacy policy, and the privacy pages are not linked to each other.

## Indexing

- `robots.txt` (Yoast): allows everything, points to `sitemap_index.xml`.
- All 13 pages above are `index, follow`, including the expired promos, the TEST page, the thank-you pages and the SiteGround sample post.
- Sitemaps: `page-sitemap.xml` (11 pages), `post-sitemap.xml` (1 post), `category-sitemap.xml` (1 category).

## Redirects the redesign will need

Every URL above needs either a new home or a 301. The proposed targets are in `PROJECT_AUDIT.md` § Next phase and must be confirmed by the client (questionnaire question 41 asks exactly this and is still unanswered).
