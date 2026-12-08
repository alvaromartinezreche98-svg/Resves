# Booking architecture

Phase 02, 18 November 2026. Defines which action each service offers, where it leads and what happens next. Nothing here assumes how Nexudus, Calendly or payments are configured: every tool behaviour is **PENDING** until the client confirms it.

## 1. The four action types

| Action | What the visitor does | What the site collects | Where it goes | Status |
| --- | --- | --- | --- | --- |
| **Book a visit** (primary, site-wide) | Picks a day and time to see the space | Name, email, what they need (plan), team size, preferred day/time, optional message | Calendly or a site form → team inbox; confirmation by email | CONFIRMED as primary action (brief). Tool and hours PENDING (Q39) |
| **Message on WhatsApp** (secondary, site-wide) | Asks a quick question | Nothing on the site; opens WhatsApp with a prefilled line naming the page | The team's WhatsApp | CONFIRMED as secondary (brief). Number and hours PENDING |
| **Request a quote** | Asks for a proposal for a private office or a custom space | Name, work email, company (optional), team size, move-in date, message (fields from the client's offices copy) | Team inbox; the team replies with a proposal and contract by email (client answer A) | CONFIRMED fields (client copy). Recipient and reply time PENDING |
| **Buy online** | Pays for a product directly | Handled by the booking system, not the site | Nexudus checkout | PENDING: no Nexudus product links exist; which products can be sold online is not confirmed (Q38) |
| **Apply for a membership** | Starts a monthly plan after (or without) a visit | Handled by the booking system | Nexudus sign-up, or by the team after the visit | PENDING: process not confirmed |

There is **no free trial** (brief). No action, page or confirmation may mention one.

## 2. Action per service

| Service | Price (CLIENT, + VAT) | Primary action | Secondary | Conversion recorded | Status |
| --- | --- | --- | --- | --- | --- |
| Day pass | €25 | Buy online | WhatsApp | Nexudus purchase | **PENDING** Nexudus link and whether non-members can buy. Until confirmed: Book a visit / WhatsApp |
| 4-day pass | €88 | Buy online | WhatsApp | Nexudus purchase | **PENDING** as above |
| 8-day pass | €150 | Buy online | WhatsApp | Nexudus purchase | **PENDING** as above |
| Monthly hot desk | €205 | Book a visit | Buy online / apply (if allowed) | Visit booked | **PENDING** whether sign-up without a visit is allowed |
| Dedicated desk, Cosy | €255 / month | Book a visit | WhatsApp | Visit booked | **PENDING** number of desks and current availability |
| Dedicated desk, Sunny | €295 / month | Book a visit | WhatsApp | Visit booked | **PENDING** as above |
| Private offices | from €1,100 / month | Request a quote | Book a visit, WhatsApp | Quote sent; visit booked | **PENDING** which is primary on this page (see `PHASE_02_DECISIONS.md` D2) |
| Team spaces (incl. Cosy 24 desks, Sunny 26 desks rooms) | on request | Request a quote | Book a visit | Quote sent | **PENDING** whether the Cosy and Sunny rooms are offered as team spaces and shown with prices |
| Virtual office | €540 / year | Buy online | WhatsApp, email | Nexudus purchase | **PENDING** Nexudus link and documents required. Until confirmed: enquiry |
| Meeting room (non-members) | €20 / hour | Enquiry (WhatsApp or form) | — | Enquiry sent | **PENDING** hours, capacity, whether bookable online |
| Workshops and events | on request, up to 20 people | Request a quote | WhatsApp | Quote sent | **PENDING** price list, equipment per room |

**Fallback rule (RECOMMENDED):** any service whose online path is not confirmed at launch shows Book a visit and WhatsApp only. A "Buy online" button is added when its Nexudus link is confirmed and tested.

## 3. Forms

Two forms replace today's three (Book Your Membership, Request Your Proposal, Ninja Forms contact).

**Visit form** (modal on every page, full page at `/contact/`)

| Field | Required | Notes |
| --- | --- | --- |
| Name | Yes | |
| Email | Yes | |
| What are you looking for? | Yes | Day pass, monthly desk, dedicated desk, private office, team space, virtual office, meeting room or event, not sure yet |
| Team size | No | Number |
| Preferred day and time | Yes if no calendar tool | Replaced by the calendar if Calendly is kept |
| Message | No | |
| Privacy consent | Yes | Link to privacy policy |

The plan field is prefilled from the page the visitor came from.

**Quote form** (Private offices page; reused for team spaces and events with a hidden "service" field). Fields as in the client's offices copy: name, work email, company (optional), team size, move-in date, message (optional), plus privacy consent. **Team size is five pills with ranges (1–2, 3–5, 6–10, 11–20, 20+), not a number** — decided 2026-11-24 (form redesign v273); the team receives a range. Order on the form: name, email / company, move-in date / team size / message.

Date inputs use the device date picker, not free text "DD/MM/YY" (audit issue 7).

## 4. After the form: what happens (CLIENT, answers A and B)

1. Enquiries are handled by two named team members.
2. A visit is scheduled in person.
3. A personalised proposal and contract are sent by email.
4. Payment goes through the Nexudus portal (card or direct debit) or in person (card or cash).
5. After payment, a welcome email with access, keys, booking of call spaces, printing, benefits, app access and terms.
6. First day: welcomed into the space.

Office terms (CLIENT): 2-month deposit, no minimum stay, notice period **CONFLICT** (1 or 2 months). Move-in after payment, subject to availability.

The thank-you pages describe steps 1–3 only, with the reply time once confirmed (Q39).

## 5. Conversion tracking (RECOMMENDED; needs GTM/GA4/Ads access)

**2026-12-08 (v770):** implemented in `pages/assets/track.js` (dataLayer events below + ad attribution as hidden form fields) and `wp/mu-plugins/resves-leads.php` (endpoint, storage, email). Switched on per setting in `content/integrations.json` / ACF Integrations. See `deploy/README.md`.

| Event | Fires when | Replaces |
| --- | --- | --- |
| `visit_request` | Visit form sent or Calendly booking confirmed → `/thank-you/visit/` | `/you-are-scheduled/`, Book Your Membership popup |
| `quote_request` | Quote form sent → `/thank-you/quote/` | Request Your Proposal popup |
| `whatsapp_click` | WhatsApp link clicked (with page name) | — (new) |
| `phone_click`, `email_click` | Tap on phone or email | — (new) |
| `nexudus_checkout_click` | Buy online clicked (with product) | — (new) |

Which of these count as Google Ads conversions is **PENDING** (Q40). The current GA4, GTM and Meta Pixel goals must be checked before old thank-you pages are retired (`URL_REDIRECT_MAP.md`).
