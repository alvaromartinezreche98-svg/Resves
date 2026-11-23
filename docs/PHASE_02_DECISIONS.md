# Phase 02 decisions

Phase 02, 18 November 2026. What is settled, what is open, and what needs the client. Read with `PROPOSED_SITEMAP.md`, `BOOKING_ARCHITECTURE.md` and `URL_REDIRECT_MAP.md`.

## 1. Confirmed decisions

From the project brief (START HERE v2), the client's answers and the team's instructions. Not reopened here.

| # | Decision | Source |
| --- | --- | --- |
| C1 | Full redesign in WordPress + ACF; the client edits everything | Brief |
| C2 | English (British, plain) and European Portuguese (never Brazilian) | Brief |
| C3 | Private offices page first, for the January ads, using the client's copy word for word | Brief |
| C4 | Primary site action: Book a visit. Secondary: WhatsApp | Brief, Phase 02 brief |
| C5 | No free trial; no invented offers, numbers or "last spots" | Brief |
| C6 | Book-and-pay links go to Nexudus | Brief |
| C7 | Keep today's keywords and themes; a redirect for every old page | Brief |
| C8 | Office 4 area and meeting room hours stay off the page until settled | Brief |
| C9 | On mobile, the quote button stays pinned on the offices page | Brief |
| C10 | Animations: smooth reveals and hover states, never flashy or slow | Brief |
| C11 | Prices from the client's 16 Nov answers replace the site's prices | Client A + B (agree) |
| C12 | English at the root, Portuguese under `/pt/` | This phase (recommended, no conflict found) |

## 2. Open decisions for the team (D)

Each has a recommendation; none is implemented until approved.

| # | Decision | Options | Recommendation | Why it is open |
| --- | --- | --- | --- | --- |
| **D1** | How the offices page works as an ads landing page | (a) one indexable page with the full site header plus the in-page anchor bar; (b) the same page plus a `noindex` ads variant with only the anchor bar | (a) for launch; (b) only if the ads team asks | The brief says "One page each, same design, anchor links only", which suggests a stripped landing page. The site also needs this page in its menu for SEO. **Conflict between the brief and the IA** |
| **D2** | Primary button on the offices page | (a) "Get a quote" primary, "Book a visit" secondary; (b) "Book a visit" primary everywhere | (a) on this page only | The brief makes Book a visit the site's main action, but also pins a **quote** button on mobile on this page. The client's copy uses "Get your quote". Client answer A chose "Request a proposal", answer B chose Book a visit + proposal + WhatsApp. **Conflict** |
| **D3** | Memberships URL | Reuse `/membership/` vs a new `/memberships/` | Reuse `/membership/` | It is an indexed URL and an active ads landing page; reusing it avoids a redirect. Needs client OK because its content changes completely (free trial removed) |
| **D4** | Answering the floor -1 objection on the offices page | Add a short honest note vs leave the client copy as it is | Add, in the client's words, only if they approve | Not in the client's copy (word for word rule). The client named it as the main reason teams say no. **Needs client approval** |
| **D5** | Meeting room hours in the offices FAQ | Answer with "up to 3 h a day per office, subject to availability" vs leave the question out | Leave out until the client confirms it for the page | The brief says leave it off; both client answers now give the same figure. Brief predates the answers |
| **D6** | Language plugin | Polylang, WPML, custom ACF pairing | Decide in Phase 03 with the developer | Licence cost and editing workflow for the client |
| **D7** | The space and About pages at launch | Launch with confirmed content only vs wait for questionnaire sections 3–10 | Wait; launch offices, Home, Memberships, Contact first | Most of their content is MISSING |
| **D8** | Blog at launch | Hidden and `noindex` until three real posts vs launch with fewer | Hidden until three posts | No posts exist |
| **D9** | Virtual office as its own page | Section on Memberships vs separate page | Section now; decide with Search Console data | Possible separate demand, no data yet |

## 3. Conflicts between sources (not resolved here)

| # | Topic | Source A | Source B | Blocks |
| --- | --- | --- | --- | --- |
| K1 | Office 4 area | 45 m² (answers A and B) | 55 m² (client offices copy) | Offices page |
| K2 | Notice period | 1 month (A) | 2 months (B) | Offices FAQ, quote follow-up |
| K3 | Hub #2 price | €1,400 (A) | €1,200 (B) | Nothing at launch (Hub #2 free July 2027) |
| K4 | Hub #3 light | 1 window (A) | No window, indirect light from #4 (B) | Office descriptions |
| K5 | Electricity, heating, AC included | Not ticked (A) | Only electricity and portable heating (B); client copy: "water and electricity included" | Offices "What's included" |
| K6 | Fruit | Ticked (A), client copy | Coffee and tea only (B) | Offices "What's included", kitchen description |
| K7 | Cleaning frequency | "Cleaning" (A, B) | "Daily cleaning" (client copy) | Offices "What's included" |
| K8 | Logo on the door | No (A) | Yes (B) | Offices "What's included" |
| K9 | Offices-page main action | Request a proposal (A) | Book a visit + proposal + WhatsApp (B) | D2 |
| K10 | Prices shown | "From" price + on request (A) | Each office's price (B); client copy shows each price | Offices cards |
| K11 | Google review count | 143 (A) | 140 (B, site) | Every "4.9" mention |
| K12 | Hub #3+#4 tenant start | January 2026 (A) | December 2025 (B) | Nothing public |
| K13 | PT form of address | Current site: "tu" | Client offices copy: formal ("o seu", "a sua") | All PT copy (Q35) |

## 4. Missing information (blocks launch or a page)

**Offices page (January)**
- Who receives quote and visit requests.
- Usual reply time.
- Visit hours and visit tool (Calendly or another).
- WhatsApp number and who answers it.
- Which photo shows which Hub.
- Final ad keywords and headlines (Q11).

**Booking**
- Nexudus product links for passes and the virtual office, and which products non-members can buy (Q38).
- Whether monthly plans can be started online.
- Cosy and Sunny desk counts and availability.

**Footer and legal**
- Legal company name, NIF and the Livro de Reclamações link (Q42).
- Social profile links and the Google Business Profile link.
- Whether a cookie policy page is required.

**Content**
- Questionnaire sections 3–10.
- Testimonial and logo permissions (Q27, Q29).
- Consent from people shown in photos.
- Original 2025 video, logo in vector with the brand guide, and the floor plan (Q49).

**Access**
- WordPress admin, hosting, Search Console, GA4, GTM, Google and Meta Ads, Calendly and Nexudus.

## 5. Client approvals required

1. Retire the five ad pages (`/membership-google/` and the three promo pages by 301; `/membership/` reused). Confirm no live campaign depends on them, or give the new final URLs to the ads team first (Q41).
2. Redirect the two thank-you pages once conversion goals and Calendly redirects are moved.
3. Settle K1–K11 for anything shown on the offices page.
4. D2 (main action on the offices page) and D4 (floor -1 note).
5. PT form of address and English terms (Q35).
6. Brand guide and colour direction (§ 6).

## 6. Brand and prototype direction

### Colour (not final until the brand guide arrives)

The current brand, from the live site and the logo, is ink `#1D1D1B`, a sun yellow `#F9BA24` and a deep blue `#183C51`. The space itself is full of yellow: ducts, chairs and cushions in the 2025 photos. Prototype v2 uses warm neutrals (paper, linen, oak), clay `#9C4A2C` as the only action colour, and moss green for dark bands.

Measured contrast (WCAG):

| Pair | Ratio | Use |
| --- | --- | --- |
| Ink on yellow | 9.7 : 1 | Yellow works as a **button fill** with ink text |
| Yellow on paper (text or edge) | 1.5 : 1 | Yellow **never as text or as the only edge** on light grounds |
| Paper on blue | 9.8 : 1 | Blue works for **dark bands and the footer**, and as text on paper |
| Yellow on blue | 6.7 : 1 | Yellow works as an accent inside blue bands |
| Paper on clay | 5.7 : 1 | Clay stays valid for buttons |

**Recommendation (to confirm against the brand guide):**
- Keep v2's neutrals, type pairing, spacing and soft shapes. They read as professional and fit the 2025 photos.
- Replace v2's moss green with the brand blue `#183C51` for dark bands and the footer. It is the client's own colour, and the contrast is the same or better.
- Use the brand yellow as the one controlled accent: the primary button (ink text), the pinned mobile quote bar, and small highlights inside blue bands. It is never text on paper.
- Clay and yellow should not both be action colours. If yellow returns, clay becomes optional (for example, a hover or illustration tone), or is retired.

The alternative is to keep v2 as it is (clay action, moss bands). It is defensible visually, but it moves away from the brand. Because the Phase 02 brief asks to preserve the brand identity, this needs an explicit team decision.

### Prototypes: what to keep

| Element (prototype) | Keep? | Reason |
| --- | --- | --- |
| Office card with area as the headline and a dimension line (styleguide, homepage) | **Keep** | Specific to the product; supports the offices page and the area-pending state |
| Pinned mobile quote bar (styleguide) | **Keep** | Required by the brief |
| Arched photo frames | Keep, sparingly | Tied to Lisbon doorways; one or two per page |
| Soft ton-sur-ton cards, no borders | Keep | Clean, matches the neutrals |
| Accordion FAQ with smooth height | Keep | Needed on offices and memberships pages |
| Visit modal with short form | Keep, re-specify | Fields now defined in `BOOKING_ARCHITECTURE.md` |
| Plans grid with "from" prices (homepage) | Keep, update | Prices now from client answers; actions per `BOOKING_ARCHITECTURE.md` |
| Full-screen video hero with glass cards (homepage) | **Reconsider** | Source video is 854×480 and 37 MB. Only viable with the original file; poster-first otherwise |
| Pinned video with glass footer sliding over it (homepage end) | **Drop or simplify** | Heavy, and decorative rather than useful. Shows a second autoplay video. The footer needs legal details more than effects |
| Giant blurred "Resvés" word behind the footer | **Drop** | Decoration with no information |
| "Drag" cursor badge on the gallery | Optional | Fine on desktop, adds nothing on phones; low priority |
| 13-section homepage wireframe | **Revise** | Shorter now that offices, memberships, the space and about have their own pages. Home becomes a summary that routes to them |
| Persian annotations and placeholder data in prototypes | Remove in Phase 03 | Working notes only |

## Short copy on the offices page (2026-11-23)

On request, the offices page (EN + PT) shows a shortened version of the client's copy. The client's text stays word for word in the sources (C3); `tools/short_copy.py` swaps the short lines in at build, offices page only. `SHORT = False` returns to the client's copy. Kept as they were: H1, SEO title and meta description, prices, office names, areas and desks, review quotes, form text. Unconfirmed items keep their "to confirm" mark. The FAQ JSON-LD follows the visible answers. **Needs the client's approval before launch.**
