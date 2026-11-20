# Resvés Cowork — Phase 01 audit

Date: 18 November 2026. Scope: the live site resvescowork.pt, this repository, and the project documents (START HERE v2, copywriting questionnaire, client answers A and B to sections 1–2, client copy for the offices page).

Companion files:
- `CURRENT_SITEMAP.md` — every live URL and how the site is organised
- `SERVICES_AND_CONTENT.md` — services, prices and content, each with its source
- `UX_ISSUES.md` — prioritised UX/UI issues and the proposed booking model per service
- `TECHNICAL_AUDIT.md` — stack, performance, SEO, accessibility, legal, repository state, risks

How to read sources: **SITE** = live website, **CLIENT** = client's own answers or copy, **CONFLICT** = they disagree, **MISSING** = no source yet. Nothing in these documents is invented. Where a value is unknown it is marked, not estimated.

## 1. Summary

Resvés is a locally-owned coworking space in Campo de Ourique, Lisbon, open since February 2019, with 84 seats on two floors. It sells day passes, monthly hot desks, two kinds of dedicated desk, four private offices, team spaces, a virtual office, meeting room hours and event hire.

The website is a WordPress + Elementor site built as **one long page per language**, plus five ad landing pages, two thank-you pages and WordPress leftovers. It has no pages for its individual services, out-of-date prices, expired "for life" discounts and free-trial pages that are still indexed, no H1s, no meta descriptions, no legal footer, and a 37 MB video autoplaying on every visit. Contact details are not on the homepage at all.

The business has moved on: the client's November answers change most prices, drop the free trial, and set private offices (for the January ads) as the first priority.

## 2. Architecture

**Live site** (details in `TECHNICAL_AUDIT.md`):
- **Platform:** WordPress 7.1.4 on PHP 8.4, behind nginx with LiteSpeed cache.
- **Theme and builder:** the Hello Biz theme with Elementor 4.4.1 and Elementor Pro. The builder provides the popups, forms and sticky header.
- **Forms:** Elementor Pro forms in two popups, plus Ninja Forms for the contact section, which is rendered by JavaScript.
- **Plugins:** Yoast SEO, Site Kit (GA4 `G-PYFVQBMCT4`, GTM `GTM-T43V7BQH`), PixelYourSite (Meta Pixel), Cookiebot.
- **Visit booking:** Calendly, used on the ad pages only.
- **Nexudus:** the membership system, per the brief and the client. It is not linked from the site.
- **Languages:** no translation plugin. Portuguese is a separate page, every page declares `lang="en-US"`, and there are no hreflang tags.

**This repository** holds design prototypes made during the brief: tokens and components CSS, a styleguide, a homepage prototype, a wireframe copy and the media pulled from the site. It is not a WordPress theme, has no build tooling, no ACF field groups and no commits. Nothing in it is deployed.

## 3. Inventory

**Pages** (13 live URLs + 404). Two homepages (EN, PT), two privacy pages, five ad landing pages, two thank-you pages, one sample post, one category archive. The main menu has five anchors into the homepage plus a PT/EN switch. Full list: `CURRENT_SITEMAP.md`.

**Services** (verified prices, CLIENT 16 Nov 2026, all + VAT):

| Service | Price |
| --- | --- |
| Day pass | €25 |
| 4-day pass | €88 |
| 8-day pass | €150 |
| Monthly hot desk | €205 |
| Dedicated desk, Cosy | €255 / month |
| Dedicated desk, Sunny | €295 / month |
| Private offices | from €1,100 / month (4 offices, teams of 6 to 20) |
| Team spaces | on request |
| Virtual office | €540 / year |
| Meeting room, non-members | €20 / hour |
| Events and workshops | up to 20 people, on request |

Office-by-office data, what's included, and every conflict: `SERVICES_AND_CONTENT.md`.

## 4. Customer groups

From the site copy and the client's answers (no member survey exists yet; questionnaire section 3 asks for one).

| Group | Evidence | What they need from the site | Likely path |
| --- | --- | --- | --- |
| Small local teams (4–12 people) | Hub #1 and #2 tenants: Portuguese marketing and finance companies, founders signed | Office sizes, photos, real monthly price, what's included, floor and light, contract terms, a quick visit | Quote request + visit |
| Foreign companies setting up in Lisbon | Hub #3+#4: tech company from the UAE, signed by a manager | Same as above in English, plus company address, invoicing, move-in steps | Quote request + visit |
| Freelancers and remote workers | Site copy (freelancers, digital nomads), testimonials (developer, PR, engineer) | Price per day/month, hours, wifi, community, how to start tomorrow | Day pass online; monthly after a visit |
| Remote or hybrid teams visiting Lisbon | "Team spaces" copy | Capacity, dates, price on request | Quote request |
| Companies needing a Lisbon address | Virtual office | What's included, price, documents | Online purchase |
| Event and workshop hosts | Workshops & events block | Capacity, equipment, price | Quote request |

## 5. Most important UX/UI problems

Full list with evidence: `UX_ISSUES.md`.

1. **Navigation:** the menu only scrolls the homepage. There are no service pages, so nothing can rank for "private offices Lisbon".
2. **Next step:** there is no single clear first action. Three different forms do similar jobs, and the ad pages still promise a free trial that no longer exists.
3. **Prices:** they are out of date and differ between pages. Offices are capped at "up to 12 people" while the client says up to 20.
4. **Fake urgency:** expired "20% for life" offers with countdowns, "limited desks" and a "TEST" page are still live and indexed. This breaks the project's "only true claims" rule.
5. **Contact details:** phone, email and address are missing from the homepage, and there is no WhatsApp.
6. **Legal footer:** there is no legal name, no NIF and no Livro de Reclamações link.
7. **Private offices:** they have one small card. The objection teams actually raise (floor -1, little daylight, no AC) is never addressed.
8. **Portuguese:** it is a second-class copy, with mixed forms of address, some Brazilian wording, and wrong language tags.

## 6. Technical risks and constraints

Details and mitigations: `TECHNICAL_AUDIT.md` § 3.

- **No access yet:** we have no WordPress admin, server, Search Console or ads account access. So the current ranking keywords cannot be listed, and no staging copy exists.
- **Content migration:** content lives in Elementor builder data. Moving to a WordPress + ACF theme means migrating it by hand, page by page.
- **Server limits:** the client's server rate-limits. Our parallel downloads were blocked for about 17 minutes during this audit.
- **Bilingual setup:** a bilingual EN/PT structure has to be chosen (plugin or custom) before page templates are built.
- **Conversion tracking:** GTM, GA4, the Meta Pixel and Calendly are tied to the current thank-you pages and popups. They must be remapped, not lost.
- **Video:** the video is 854×480 and 37 MB. The original is needed.
- **Nexudus:** there are no Nexudus links for any plan yet.
- **Speed baseline:** no PageSpeed numbers exist yet, because the API quota ran out during the audit. They must be measured before Phase 02 so there is a baseline.

## 7. Missing information (needs the client)

Grouped by what it blocks. Question numbers refer to the copywriting questionnaire.

**Blocks the offices page (January ads)**
- Office 4 area: 45 m² (answers A and B) or 55 m² (offices copy).
- Notice period: 1 month (A) or 2 months (B).
- Hub #2 price: €1,400 (A) or €1,200 (B). Hub #2 is not free until July 2027.
- Hub #3 light: "1 window" (A) or "no window, indirect light" (B).
- What's included:
  - electricity, heating and AC
  - fruit (the client copy says yes, B says no)
  - "daily" cleaning
  - logo on the door
- Main button: "Book a visit" (brief, B) or "Request a proposal" (A, offices copy).
- Who receives quote requests, and the usual reply time (Q39).
- Book-a-visit link (Calendly or other) and visit hours (Q39).
- WhatsApp number and who answers it (Q39).
- Ad keywords and headlines to match (Q11). A and B gave different lists, and the ads manager's final list is still to come.
- Which photo shows which Hub (two 2025 photos look like floor -1 offices).

**Blocks the rest of the site**
- Questionnaire sections 3–10:
  - members
  - competitors
  - homepage priorities
  - story
  - team
  - events
  - features detail
  - voice
  - booking per plan
  - tracking
  - footer details
  - urgency
  - files
- Nexudus links per plan, and which plans can be bought online (Q38).
- Legal company name, NIF, Livro de Reclamações link, LinkedIn, Facebook, Google Business Profile (Q42).
- Permission to keep the three homepage testimonials, and which of the 22 logos were real members, partners or press (Q29).
- Consent from people whose faces appear in photos (Q27).
- Original 2025 video file, logo in vector with the brand guide, and the floor plan (Q49).
- Retiring the old ad pages (Q41), and whether any current Google Ads still point at them.
- Google review count today: 140 or 143.

**Access**
- WordPress admin, hosting, Search Console, GA4, GTM, the Meta ads account, Calendly and Nexudus.

## 8. Decisions needed from the team before Phase 02

These conflict with a project rule or a previous instruction, so they are flagged here and not decided:

1. **Brand colours.** This phase's brief says "preserve the original brand's identity". The live brand uses the logo black, a sun yellow (`#F9BA24`) and a deep blue (`#183C51`), and the space itself has yellow ducts, chairs and cushions. The current prototype design system (v2) dropped the yellow and blue at the team's request (paper, oak, clay, sage). Should v2 stand, or should the brand yellow and blue come back? The brand guide from the client (still missing) may settle this.
2. **Prototypes made before the audit** (homepage, wireframe, design system) used the client's questionnaire values. They are still valid as direction but have not been checked against this audit's full issue list. Should they be treated as input to Phase 02, or should Phase 02 restart from this audit?

## 9. Recommended priorities for Phase 02

In order. Each needs approval before work starts.

1. **Access and baseline.** Get WordPress, hosting and Search Console access. Export current ranking queries and pages. Run PageSpeed for mobile and desktop. Make a staging copy (brief step 1).
2. **Settle the conflicts in § 7** that block the offices page. Without them the offices page cannot be published truthfully.
3. **New information architecture.** Agree the page list (the earlier content map proposes Home, Private offices, Memberships, The space, About + Community, Blog, Privacy, Thank you, 404, each in EN and PT). Agree the URL scheme, the language approach and the redirect map:

| Old URL | Proposed target | Status |
| --- | --- | --- |
| `/homepage-pt/` | `/pt/` | needs client OK |
| `/membership/`, `/membership-google/` | Memberships page | needs client OK (Q41) |
| `/promo-google-direct-discount/`, `/promo-meta-direct-discount/`, `/promo-google-3-for-2-test/` | Memberships page | needs client OK (Q41); check live ads first |
| `/thank-you-page-google-direct-discount/`, `/you-are-scheduled/` | New thank-you page | check GTM/Ads goals first |
| `/wordpress-resources-at-siteground/`, `/category/uncategorized/` | Blog, or 410 | team decision |
| `/`, `/privacy-policy/`, `/politica-de-privacidade/` | unchanged | — |

4. **Booking model per service** (`UX_ISSUES.md` § Booking model). Confirm with the client which plans are bought in Nexudus, which need a visit and which need a quote. Then design one visit flow and one quote flow.
5. **Design system decision** (§ 8.1), then the private offices page in EN and PT from the client's copy, word for word. It is the first deliverable, for the January ads.
6. **Tracking plan.** Map current conversions (Calendly bookings, form submissions) to the new visit, quote, WhatsApp and Nexudus events before launch.

Phase 01 stops here. No design or development changes were made; only this `/docs` folder was added.
