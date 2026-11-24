# Page UX specifications

Phase 02, 18 November 2026. One specification per page in `PROPOSED_SITEMAP.md`. These define purpose, structure and actions, not final copy or layout. The Portuguese twin of each page has the same sections and actions.

Content status per section:

- **READY** — exists in client copy or confirmed answers
- **CONFLICT** — sources disagree
- **MISSING** — no source yet
- **REUSE** — existing site copy kept to protect rankings, with outdated facts corrected

Shared on every page: header with Book a visit, floating WhatsApp, the closing visit block ("Book a visit" + WhatsApp + phone/email), footer with legal details.

---

## 1. Private offices — `/private-offices/` · `/pt/escritorios-privados/`

**First commercial priority. Landing page for the January Google Ads.**

| | |
| --- | --- |
| Primary audience | Small local teams (J1), foreign companies (J2) |
| User intent | Find a private office for a team in central Lisbon, see price and availability, ask for a proposal |
| Main message | A furnished private office for your team in Campo de Ourique, with everything included and a community around it (client copy hero) |
| Primary CTA | **PENDING D2**: "Get your quote" (client copy; brief: quote button pinned on mobile) or "Book a visit" (site-wide primary) |
| Secondary CTA | The other of the two, plus WhatsApp |
| Conversion goal | `quote_request`; `visit_request` |
| SEO intent | Commercial: "private offices Lisbon", "office space for small teams Lisbon", "escritórios privados Lisboa", "private office Campo de Ourique" (candidates from client answers A/B; final list PENDING Q11 and Search Console) |
| Internal links | Memberships (if a desk suits better), The space, Contact, Privacy |

**Sections, in the order of the client's copy** (brief: their copy, word for word; anchor links only):

| # | Section | Content | Status |
| --- | --- | --- | --- |
| 0 | Page header | Anchor links: Private offices · What's included · Location · Get a quote (client copy) | READY. Whether the full site menu also shows: PENDING D1 |
| 1 | Hero | "Your next office in Lisbon", subline, paragraph, "From €1,100 / office / month + VAT", CTA | READY (EN + PT) |
| 2 | What's included | Four groups: your office, beyond your office, community, location | READY, but three items **CONFLICT** with client answers: fruit (B: coffee and tea only), "water and electricity" vs B "only electricity and portable heating", "daily cleaning" (answers say "cleaning"). Must be settled before publishing |
| 3 | The offices | Cards: Office 1 (17 m², €1,100), Office 3 (25 m², €1,450), Office 4 (€1,650), Offices 3 + 4 (70 m², €3,100); each with "Request a quote" | READY except **Office 4 area CONFLICT** (45 vs 55 m²): shown without an area until settled (brief). Desks per office (6/8/12/20) from client answers: READY to add if approved. Office photos: which photo is which Hub MISSING |
| 4 | Location | Address, 5 min to Rato, cafés, Estrela, market, parking nearby | READY |
| 5 | Community and reviews | Heading, two paragraphs, three Google reviews (Basak Feyzioglu, Anna L., Tiago Moura) | READY (review emoji to be cleaned; first review's emoji arrive corrupted in the doc) |
| 6 | FAQ | Six questions from the client copy | READY except "How many meeting room hours are included?" — answer exists in client answers (up to 3 h a day per office, subject to availability) but is **not in the client copy**; brief said leave it off. PENDING D5 |
| 7 | Quote form | Heading, intro, six fields, "Get my quote" | READY. Recipient and reply time MISSING |
| — | Pinned mobile bar | Starting price + quote button, always visible on phones (brief) | CONFIRMED by brief |
| — | Honest note on floor -1 | Not in the client copy. Teams hesitate over floor -1, daylight and no AC (CLIENT). Recommended: a short, true answer near the offices | **PENDING D4**: needs client wording and approval; not added without it |

Not shown on this page: Hub #2 (not free until July 2027, not in client copy), Cosy and Sunny rooms (PENDING), any offer or urgency (none exists).

---

## 2. Home — `/` · `/pt/`

| | |
| --- | --- |
| Primary audience | All groups, first visit; returning visitors looking for contact details |
| User intent | Understand what Resvés is, where it is, what it costs, and how to see it |
| Main message | A locally-owned coworking in Campo de Ourique, small enough to know each other |
| Primary CTA | Book a visit |
| Secondary CTA | WhatsApp; "See memberships and prices" |
| Conversion goal | `visit_request`; clicks to Private offices and Memberships |
| SEO intent | Navigational and broad commercial: "coworking Lisbon", "coworking space Lisbon", "coworking Campo de Ourique", "espaço de coworking Lisboa". Keeps today's H1 text "Your best coworking space in Lisbon" (now as a real H1) |
| Internal links | Private offices, Memberships (each plan anchor), The space, About, Contact, Blog |

| # | Section | Content | Status |
| --- | --- | --- | --- |
| 1 | Hero | H1, short intro, Book a visit, key facts (rating, since 2019, 84 desks, 5 min from Rato) | REUSE (H1, intro). Facts READY; review count CONFLICT (140 vs 143) |
| 2 | About in brief | Existing About paragraph | REUSE |
| 3 | Ways to work | Private offices (from €1,100) featured; passes, monthly hot desk, dedicated desks, team spaces, virtual office with "from" prices | READY (CLIENT prices) |
| 4 | The space in photos | 2025 photo set | READY (consent for faces MISSING, Q27) |
| 5 | Values and community | "Work independently, not alone", "It's all about the people", values paragraph, testimonials | REUSE; testimonial permission MISSING (Q29) |
| 6 | Location | Address, Rato, Estrela, market | READY |
| 7 | Clients and partners | Logos | **MISSING**: which logos are real (Q29); hidden until confirmed |
| 8 | Visit block | Book a visit, WhatsApp, phone, email | READY except WhatsApp number and visit hours |

Homepage priority order of plans: **MISSING** (Q19). Default: private offices first (brief priority), then the rest by price.

---

## 3. Memberships — `/membership/` · `/pt/planos/`

| | |
| --- | --- |
| Primary audience | Freelancers and remote workers (J3), visiting teams (J4), companies needing an address (J5), event hosts (J6) |
| User intent | Compare plans and prices, pick one, know how to start |
| Main message | Coworking is all about flexibility: every plan, its price and how to start, on one page |
| Primary CTA | Per plan: Book a visit (monthly plans), Buy online (passes, virtual office, when confirmed), Request a quote (team spaces, events) |
| Secondary CTA | WhatsApp |
| Conversion goal | `visit_request`, `nexudus_checkout_click`, `quote_request` |
| SEO intent | Commercial: "coworking Lisbon prices", "hot desk Lisbon", "dedicated desk Lisbon", "day pass coworking Lisbon", "virtual office Lisbon" (candidates; data PENDING) |
| Internal links | Private offices (for teams), The space, Contact |

| # | Section (anchor) | Content | Status |
| --- | --- | --- | --- |
| 1 | Intro | "Coworking is all about flexibility." + existing intro | REUSE |
| 2 | Compare | Short comparison: access hours, own desk or not, 24/7, price | READY from CLIENT data |
| 3 | `#passes` | Day €25, 4-day €88, 8-day €150; Mon–Fri 9–18 except national holidays | READY. Online purchase PENDING |
| 4 | `#hot-desk` | Monthly €205 | READY |
| 5 | `#dedicated-desks` | Cosy €255, Sunny €295; 24/7; own or rented monitor | READY. Difference between Cosy and Sunny: only promo-page copy ("quiet, light-filled") exists — PENDING confirmation. Monitor price MISSING |
| 6 | `#team-spaces` | On request | READY. Cosy/Sunny rooms PENDING |
| 7 | `#virtual-office` | €540 a year: address, mail, parcels | READY. Documents and mail process MISSING |
| 8 | `#meeting-room` | Non-members €20 / hour + VAT | READY. Capacity, hours, equipment MISSING |
| 9 | `#events` | Up to 20 people, projector, whiteboard, price on request | READY (note: Hub #3 has no whiteboard — B) |
| 10 | Plan FAQ | Questions from CLIENT B list that concern plans | Answers MISSING |
| 11 | VAT note | "Prices are shown without VAT." | READY |

---

## 4. The space — `/the-space/` · `/pt/o-espaco/`

| | |
| --- | --- |
| Primary audience | Anyone deciding between spaces (J1, J3, J6) |
| User intent | See what is physically there and judge if it suits them |
| Main message | Two floors on a quiet street, shown room by room with specifics |
| Primary CTA | Book a visit |
| Secondary CTA | See memberships; See private offices |
| Conversion goal | `visit_request`; onward clicks |
| SEO intent | Informational / commercial: "coworking with phone booths Lisbon", "pet friendly coworking Lisbon", "coworking with meeting room Lisbon" |
| Internal links | Memberships anchors, Private offices, About |

| # | Section | Content | Status |
| --- | --- | --- | --- |
| 1 | Intro and floor overview | Two floors: open floor and lounges on the ground floor; private offices on floor -1 | READY (floor plan MISSING, Q49) |
| 2 | Rooms | Phone booths, meeting room, kitchen, lounges, terrace, stairs | Photos READY; counts and details MISSING (Q31) |
| 3 | Practical details | Internet, desks and chairs, printing and mail, lockers, 24/7 access method, dogs, accessibility, heating/AC, bikes, parking | MISSING (Q31); listed only once confirmed |
| 4 | Art and local culture | What it means day to day | MISSING (Q24, Q31) |
| 5 | House rules | Calls, guests, dogs, quiet areas | MISSING (Q33) |

Risk: much of this page depends on questionnaire section 6. Launch with confirmed items only, or postpone the page (PENDING D7).

---

## 5. About and community — `/about/` · `/pt/sobre-nos/`

| | |
| --- | --- |
| Primary audience | Visitors who want to know who runs the place and what the community is like |
| User intent | Trust: who are these people, will I fit in |
| Main message | Locally owned since 2019, run by the people who opened it, for people who value collaboration |
| Primary CTA | Book a visit |
| Secondary CTA | Instagram; Blog |
| Conversion goal | `visit_request` |
| SEO intent | Brand and informational: "Resvés Cowork", "community coworking Lisbon" |
| Internal links | The space, Memberships, Blog |

| # | Section | Status |
| --- | --- | --- |
| 1 | Story (why it opened in 2019) | MISSING (Q22) |
| 2 | The name (1755 earthquake story) | MISSING approval (Q23) |
| 3 | Values | REUSE |
| 4 | Team | MISSING (Q25) |
| 5 | A normal week: events, lunches, rituals | MISSING (Q26); 2022 event photos READY |
| 6 | Member stories, testimonials | MISSING permissions (Q27–Q30) |

Most content is missing. PENDING D7: launch later or with a reduced version.

---

## 6. Contact — `/contact/` · `/pt/contacto/`

| | |
| --- | --- |
| Primary audience | Anyone ready to act; returning visitors looking for the address |
| User intent | Book a visit, ask a question, find the address |
| Main message | Come by for a coffee and we'll show you around |
| Primary CTA | Book a visit (form or calendar) |
| Secondary CTA | WhatsApp, phone, email, directions |
| Conversion goal | `visit_request`, `whatsapp_click` |
| SEO intent | Navigational: "Resvés Cowork address", "Resvés contact" |
| Internal links | Memberships, Private offices |

Sections: visit form or calendar (tool PENDING) · contact methods with hours (WhatsApp number and reply time MISSING) · address, map image linking to Google Maps, how to get there (Rato metro: READY; parking: "options nearby" READY, details MISSING).

---

## 7. Blog — `/blog/` · `/pt/blog/` and posts

| | |
| --- | --- |
| Primary audience | Members, neighbours, people researching the area |
| User intent | Stories about the space, the neighbourhood, events (brief) |
| Primary CTA | Book a visit (end of each post) |
| Conversion goal | Onward clicks; `visit_request` |
| SEO intent | Informational: neighbourhood and coworking-life topics |
| Status | No posts exist. RECOMMENDED: build the templates, keep the blog out of menus and `noindex` until at least three real posts are published (PENDING D8) |

---

## 8. Thank-you pages — `/thank-you/visit/`, `/thank-you/quote/` (+ PT)

| | |
| --- | --- |
| Purpose | Confirm the request, say what happens next, give a quick contact |
| Content | What happens next (CLIENT steps), reply time (MISSING), WhatsApp, address |
| CTA | WhatsApp for anything urgent; back to The space |
| Conversion goal | Fires `visit_request` / `quote_request` |
| SEO | `noindex, nofollow`; excluded from the sitemap |

## 9. Privacy policy, cookie policy

Privacy: existing EN and PT text kept (REUSE), the stray "(Prices do not include taxes)" removed, cross-linked between languages. Cookie policy: Cookiebot provides a declaration; whether a separate page is required is a legal question (PENDING). SEO: indexable, low priority.

## 10. 404

Plain message in the page's language, links to Home, Private offices, Memberships, Contact. `noindex`. Already returns a real 404 today (keep).

### Offices section v237 (23 Nov 2026) — replaces v235
Photos removed from the cards (which photo is which office is MISSING). The title has no picture or accent in it
(the flying photo fades into the title's centre and grows out of it into Location). Under it one line and the
"Free from January 2027" badge. Four soft floating cards (Papel on Linho, no outline, a light shadow, lift on hover):
name · area · desks · hairline · price · one line · "Request a quote" as a text link with the site's hover arrow.
Phones: 2 × 2. No scroll-driven states on the cards.

### Offices section v239 (23 Nov 2026) — replaces v237's floating grid
Back to the wide cards that slide one per scroll step (current one framed, the last — Offices 3 + 4 — green), on
request; no photos in them (still MISSING which is which). Inside: name across, area + desks on the left, price +
one line on the right, the call across the bottom. The title keeps its photo (the flight from What's included).

### Offices section v242 (23 Nov 2026) — replaces v239
The four offices side by side on one screen again (v237's soft floating cards), wider (84rem), the last card
(Offices 3 + 4) in Musgo with the price in sun. Title keeps its photo. Phones: 2 × 2.
- v256 (on request): the photo cards (v252, v255) are reverted — back to v242: four floating cards without photos,
  side by side on one screen, the last one Musgo; the pricing scene back to 730svh.

### What's included v260 (24 Nov 2026)
The 15 features in three groups of five (tools/features.py, after short_copy): 01 Your office (furnished, layout,
internet, water + electricity*, daily cleaning*), 02 Beyond your office (24/7, kitchen*, coworking areas, meeting room +
phone booths, print credits), 03 Support & community (on-site support, business address + mail, workshops + events,
network, partner perks). * = still "to confirm". Each item has a monoline icon (inline SVG, replacing the client's
raster icon family in this section) drawn stroke by stroke when its group is on stage, then a cream circle grows in
behind it (ref warszawskiul.com); hover swells the circle and lifts the icon. Groups change with the existing
pinned-stage wipe.
