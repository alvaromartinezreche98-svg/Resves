# User journeys

Phase 02, 18 November 2026. One journey per customer group from `PROJECT_AUDIT.md` § 4, then a check that every service is covered. Entry channels come from the site and client answers (Google Ads, Meta Ads, Google Maps reviews, Instagram); their share of traffic is unknown until GA4 access (PENDING).

Each journey: **who** → **arrives from** → **needs to know** → **where they find it** → **action** → **conversion** → **what happens next**.

## J1. Small local team looking for an office (4–12 people)

Evidence: Hub #1 and Hub #2 tenants, Portuguese companies, founders signed (CLIENT).

1. **Arrives** from Google Ads ("private offices Lisbon", "office space for small teams" — candidate keywords from client answers A/B, final list PENDING Q11) or organic search, mostly in English or Portuguese, often on a phone.
2. **Needs to know**, in this order: is there an office for my team size and when is it free; what does it cost per month; what is included; where exactly is it; what is it like (photos, light); what are the terms.
3. **Finds it** on `/private-offices/`: the hero with the starting price, office cards (size, desks, price), the inclusions, the location, the FAQ.
4. **Hesitates** about floor -1 and daylight (CLIENT: the main reason teams say no). The page must show the offices honestly and what compensates; wording to agree with the client (PENDING D4).
5. **Acts**: request a quote (pinned button on mobile, per brief), or book a visit, or a quick WhatsApp question.
6. **Conversion**: `quote_request` or `visit_request`.
7. **Next**: the team replies by email, a visit, a proposal and contract, deposit, keys (CLIENT steps).

## J2. Foreign company setting up a Lisbon team

Evidence: Hub #3+#4 tenant, tech company from the UAE (CLIENT).

1. **Arrives** from search or a referral, in English, usually on desktop, often comparing several spaces.
2. **Needs**: same as J1, plus company address and mail handling, invoicing, how fast they can move in, whether 20 people fit, contract terms in English.
3. **Finds it** on `/private-offices/` (Offices 3 + 4 together, 70 m², 20 desks), the FAQ (terms, move-in), the inclusions (company address and mail).
4. **Acts**: request a quote; book a visit when someone is in Lisbon.
5. **Conversion**: `quote_request`.
6. **Gap**: notice period conflict (1 vs 2 months) must be settled before the FAQ can answer "what are the terms?" (PENDING).

## J3. Freelancer or remote worker (individual)

Evidence: site copy, testimonials (developer, PR, engineer), hot desk and dedicated desk plans.

1. **Arrives** from Google Maps reviews, search ("coworking Lisbon", "coworking Campo de Ourique"), Instagram or a friend.
2. **Needs**: price for a day and a month, hours, wifi, what the room looks like, whether people are friendly, how to start.
3. **Finds it** on Home (rating, plans summary, photos) → `/membership/` (all plans side by side) → `/the-space/` for details.
4. **Acts**:
   - Wants to try a day → buy a day pass online (PENDING Nexudus) or book a visit.
   - Wants a monthly desk → book a visit (CONFIRMED direction).
   - Has a question → WhatsApp.
5. **Conversion**: `nexudus_checkout_click`, `visit_request` or `whatsapp_click`.
6. **No free trial** is offered or implied anywhere (brief).

## J4. Remote or hybrid team visiting Lisbon for days or weeks

Evidence: "Team spaces" copy (SITE).

1. **Arrives** from search or a referral, in English.
2. **Needs**: can a group of N sit together, for which dates, at what price, with a meeting room.
3. **Finds it** on `/membership/#team-spaces`; Home links there.
4. **Acts**: request a quote with dates and team size.
5. **Conversion**: `quote_request` (service: team space).
6. **Gap**: whether the Cosy (24) and Sunny (26) rooms are sold as team spaces, with what prices and dates (PENDING).

## J5. Company that needs a Lisbon address

Evidence: virtual office product (SITE, CLIENT: €540 a year).

1. **Arrives** from search ("virtual office Lisbon", "morada fiscal Lisboa" — candidate terms, PENDING data).
2. **Needs**: what is included (registered address, mail, parcels), price, how mail is handled, documents required, how to start.
3. **Finds it** on `/membership/#virtual-office` (candidate for its own page later, see `PROPOSED_SITEMAP.md`).
4. **Acts**: buy online (PENDING) or enquire.
5. **Conversion**: `nexudus_checkout_click` or `whatsapp_click`.
6. **Gap**: how mail works and documents required (Q31) are MISSING.

## J6. Workshop or event host; meeting room guest

Evidence: Workshops & events block (SITE), meeting room for non-members €20/h (CLIENT).

1. **Arrives** from search, Instagram or a member's recommendation.
2. **Needs**: capacity, equipment, dates, price, location.
3. **Finds it** on `/membership/#events` and `#meeting-room`, plus photos on `/the-space/`.
4. **Acts**: request a quote (events) or WhatsApp / enquiry (meeting room).
5. **Conversion**: `quote_request` (service: event) or `whatsapp_click`.
6. **Gap**: meeting room capacity and booking method, event price list (PENDING).

## J7. Portuguese-speaking visitor (cross-cutting)

1. **Arrives** on a `/pt/` page from Portuguese search or ads.
2. Sees the same structure and the same actions in European Portuguese, with the language switch leading to the matching English page, not the English homepage (audit issue 13).
3. Forms, confirmation messages and thank-you pages are in Portuguese.
4. **Gap**: "tu" or "você" on the offices page, and whether English terms stay (Q35, PENDING). The client's PT offices copy uses the formal form ("o seu", "a sua"), while the current site uses "tu" (`PHASE_02_DECISIONS.md` K13).

## Coverage check: every service has a journey

| Service | Journey | Action | Pending |
| --- | --- | --- | --- |
| Day, 4-day, 8-day passes | J3 | Buy online → fallback visit / WhatsApp | Nexudus links |
| Monthly hot desk | J3 | Book a visit | Online sign-up allowed? |
| Dedicated desks (Cosy, Sunny) | J3 | Book a visit | Desk count, availability |
| Private offices | J1, J2 | Request a quote (+ visit) | D2 primary CTA; office conflicts |
| Team spaces | J4 | Request a quote | Cosy/Sunny rooms as team spaces |
| Virtual office | J5 | Buy online → fallback enquiry | Nexudus link, documents |
| Meeting room | J6 | Enquiry | Capacity, hours, booking method |
| Workshops and events | J6 | Request a quote | Price list, equipment |
