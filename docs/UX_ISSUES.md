# UX and UI issues

Audited 18 Nov 2026. Priorities:

- **P1** blocks enquiries, misleads visitors or breaks a project rule
- **P2** slows people down or hurts trust
- **P3** polish

Method: every page's HTML, the copy, the forms and the link targets were read on the live site. The site could not be rendered in a browser from this environment, so visual and mobile findings come from the page structure (Elementor's desktop/tablet/mobile variants, layout code), not from screenshots. Items that need a real-device check are marked **check on device**.

## P1 — fix in the redesign, no question

| # | Issue | Evidence | Effect | Direction |
| --- | --- | --- | --- | --- |
| 1 | The main menu only scrolls one page | Every menu item is an anchor on the homepage. On privacy, thank-you and other pages the same anchors go nowhere | Visitors outside the homepage cannot navigate; nothing can rank for "private offices Lisbon" because there is no page for it | Real pages per service (offices, memberships, the space, about), as already agreed in the brief |
| 2 | No clear first step | The homepage offers "Book Now" (popup form), "Request Proposal" (another popup), "Contact Us" (a third form) and no "Book a visit". The ad pages push a free trial day through Calendly | Three forms ask similar questions and lead to the same manual reply. The free trial is no longer offered (brief), so the ad pages promise something that does not exist | One primary action: **Book a visit**. One secondary: WhatsApp. Quote form only on the offices page (brief) |
| 3 | Prices are out of date and inconsistent | Monthly hot desk shows €230 (home), €200 (`/membership/`), €250→200 (promos); the client says €205. Dedicated desks "from 290€"; client says €255/€295. Offices "from 1200€, up to 12 people"; client says from €1,100, teams up to 20 | Visitors see different prices in ads and on the site; teams of 13–20 think they don't fit | One price source in ACF, used everywhere |
| 4 | Expired promotions still live and indexable | "Save 20% for life", countdown timer, "Limited desks available", "Offer available only until September 30th", "TEST" in a page title | Breaks the project rule "only true claims"; risks a complaint about misleading offers | Retire all promo pages with 301s (needs the client's OK, Q41) |
| 5 | Contact details hidden | The homepage text has no phone, email or address. They appear only on the ad pages and in the privacy policy. Instagram is mentioned but not linked. No WhatsApp | People ready to ask a question have no direct way to reach the team | Phone, email, WhatsApp and address in the header/footer and on the visit block |
| 6 | Legal footer missing | No Livro de Reclamações link, no legal name or NIF | Legal requirement in Portugal | Footer with all three (data **MISSING**, Q42) |
| 7 | Long booking form for a first contact | "Book Your Membership" has 11 fields, including invoice information, job title and a plain-text date "DD/MM/YY" | Heavy for someone who only wants to see the space; a date typed as text fails on phones | Short visit form (name, email, what you need, team size, preferred day); invoicing comes later from Nexudus |

## P2 — trust, clarity and findability

| # | Issue | Evidence | Direction |
| --- | --- | --- | --- |
| 8 | Private offices barely explained | One card: "Up to 12 people. From 1200€". No sizes, photos per office, availability or what's included | Dedicated offices page from the client's copy doc (brief priority 1) |
| 9 | The objection teams raise is never answered | The client says teams hesitate because offices are on floor -1 with little daylight and no AC. The site says the space "celebrates the natural light" | Be honest on the offices page about floor -1, and show what compensates (ground floor and terrace access, meeting room). Wording to agree with the client |
| 10 | Features are a wall of 14 icons with no detail | "High Speed Internet", "Wellbeing Program", "Locker" with no numbers or explanation | Fewer items with specifics (speed, number of booths, rules), once Q31 is answered |
| 11 | Social proof is weak and dated | Three short quotes with no photo of the space around them; the rating appears only on ad pages; the logo wall has 22 logos with no context (members? press?) | Rating near the top; real Google reviews; logos only once confirmed (Q29) |
| 12 | The 2025 photos are not on the homepage | 17 professional 2025 photos exist but the homepage uses small 2022 photos and illustrated icons | Use the 2025 set; see `media-from-site/index.html` |
| 13 | Portuguese experience is second-class | PT homepage only; mixed "tu" and formal/Brazilian forms in the second form ("Nome e Sobrenome", "entraremos em contato", "você"); `lang="en-US"`; no hreflang; the PT switch on any page always goes to the PT homepage | Full PT page pairs in European Portuguese; the switcher goes to the matching page |
| 14 | No FAQ | Teams ask the same questions (CLIENT B list) | FAQ on the offices page from the client's copy, plus CLIENT B questions once answered |
| 15 | Map and video slow the page down | A 37 MB autoplay video and a Google Maps iframe load for every visitor | Compressed short loop with a poster; a static map image that links to Google Maps |
| 16 | Headings carry no structure | No H1; prices and card names are H2 | Correct heading outline per page |
| 17 | Thank-you pages are dead ends | Emoji-led text and nothing to do next | Clear next steps (what happens, when we'll reply, WhatsApp, address) |

## P3 — visual consistency

| # | Issue | Evidence | Direction |
| --- | --- | --- | --- |
| 18 | Six typefaces | PT Sans, Ubuntu, Ubuntu Sans, Work Sans, Roboto and Roboto Slab all load | Two families, self-hosted |
| 19 | Mixed caps and tone | "HOT DESK", "DEDICATED DESK" in caps; "submit ⟶"; emoji and "😉" on promo pages; "Copywritin" truncated | One voice, sentence case (brief § voice) |
| 20 | Duplicate sections for desktop and mobile | Features and other blocks exist twice, hidden per breakpoint | One responsive component per block |
| 21 | Logo PNGs at 1024 px | Client and press logos far larger than their slot | SVG or right-sized images |
| 22 | Mobile layout | Cards, popups and the 11-field form on a phone — **check on device** | Real-device review of the current site before Phase 02 |

## Booking model by service (proposal, needs business confirmation)

The live site sends every service through a manual form. The brief says book-and-pay links go to Nexudus, people book a visit before monthly plans, and there is no free trial. The table below is a proposal based on that and on questionnaire Q38's advice. **None of the Nexudus links exist yet**, and the client has not answered Q38.

| Service | Proposed path | Why | Needs confirmation |
| --- | --- | --- | --- |
| Day pass, 4-day, 8-day | **Direct online purchase** in Nexudus | Low price, no visit needed | Nexudus product links; whether passes can be bought by non-members |
| Virtual office | **Direct online purchase** in Nexudus | Paperwork product, no visit needed | Nexudus link; what ID/company documents are required |
| Monthly hot desk | **Membership application** after a visit | Ongoing contract | Whether online sign-up is allowed without a visit |
| Dedicated desk (Cosy, Sunny) | **Membership application** after a visit | Limited desks, 24/7 access | Number of Cosy and Sunny desks; current availability |
| Private offices | **Quote request** + visit | Price depends on office and team; deposit and contract | Quote form recipient; reply time; which offices to show |
| Team spaces (incl. Cosy 24 / Sunny 26) | **Quote request** | Custom dates and sizes | Whether Cosy/Sunny rooms are shown as team spaces |
| Meeting room (non-members) | **Quote or enquiry** for now | Hours and availability unknown | Whether Nexudus can sell hourly bookings to non-members |
| Workshops and events | **Quote request** | Custom | Price list, capacity per room |
| A visit (any plan) | **Visit booking** (Calendly exists) | The brief's main action | Keep Calendly or move visits into Nexudus; visit hours; reply time (Q39) |
