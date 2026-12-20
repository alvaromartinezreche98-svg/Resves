# Offices landing · Google Ads launch: tracking, consent and checklist

This is for the person who sets up GTM, GA4 and Google Ads for the private-offices campaign (written 2026-12-15).

## What the page already does

These work as soon as the IDs are entered. Nothing below needs a code change.

- **Consent Mode v2.** Before anything else loads, every storage type is set to `denied` (`ad_storage`, `ad_user_data`, `ad_personalization`, `analytics_storage`). Two settings are also on: `ads_data_redaction` and `url_passthrough`. The Cookiebot banner (EN/PT) loads before GTM. Set the IDs in `content/integrations.json` (`gtm_id`, `cookiebot_cbid`), or in WordPress under ACF Site settings → Integrations.
- **Forms.**
  - The visit pop-up, the quote pop-up and the quote section each POST to `form_endpoint`, then go to their thank-you page:
    - EN: `/thank-you/visit/`, `/thank-you/quote/`
    - PT: `/pt/obrigado/visita/`, `/pt/obrigado/proposta/`
  - Each form has a spam-trap field and a failure message (EN/PT).
- **Attribution in every lead.** Each submission carries the following as hidden fields: `utm_source`, `utm_medium`, `utm_campaign`, `utm_term`, `utm_content`, `gclid`, `gbraid`, `wbraid`, `fbclid`, `landing_page`, `referrer`, `page` and `lang`. If a second ad click happens in the same session, the latest one is also sent, as `last_*`. This works with or without analytics consent, so every lead in the inbox shows which ad brought it.
- **dataLayer events** (`pages/assets/track.js`). Every event has an `interaction_type`:

| Event | interaction_type | When | Useful parameters |
|---|---|---|---|
| `generate_lead` | **lead** | A form really sent (the server answered OK) | `lead_type` (visit / quote), `form_office`, `team_size`, `move_in`, `utm_*` |
| `visit_request` · `quote_request` | lead | The same moment, split by form | as above |
| `whatsapp_click` · `phone_click` · `email_click` | contact | Tap on WhatsApp, phone or email | `link_location` |
| `cta_click` | engagement | Book a visit / Request a quote pressed | `cta`, `cta_office`, `link_location` |
| `form_start` | engagement | First field touched in a form | `form_service` |
| `form_error` | engagement | Send blocked by missing fields | `error_fields` |

A lead counts once only. If JavaScript is off, the thank-you page counts it instead, and only when the JS path didn't.

## GTM setup

1. Add a **GA4 Configuration** tag (Google tag) and a **Conversion Linker**, both on all pages, following consent.
2. Create a GA4 event tag for each event above, with a Custom Event trigger on the event name. Pass `interaction_type`, `lead_type`, `form_office`, `team_size`, `move_in`, `cta`, `link_location` and `error_fields` as event parameters, and register them as custom dimensions in GA4.
3. In GA4, mark **only `generate_lead` as a key event**. Optionally also mark `whatsapp_click`, as a separate, secondary key event.
4. Add a **Google Ads Conversion tag** on the `generate_lead` trigger. One option is a single conversion with `lead_type` as a label. The other is two conversions: Visit as primary, Quote as secondary. Turn on Enhanced Conversions only once consent is in place.
5. Contact taps (`whatsapp_click`, `phone_click`) can be a **secondary** Ads conversion. Don't optimise bids on them.
6. In reports, filter by `interaction_type = lead` to see real leads; `engagement` and `contact` are the rest.

## Tested (2026-12-15, a test build with a dummy GTM ID and a mock endpoint)

- **EN visit pop-up, opened from the Hub 8 card:** Hub 8 was pre-selected. An empty send was blocked and fired `form_error`. The full send reached the server with every field, plus UTM and gclid, then redirected to `/thank-you/visit/`. Events fired in order: `cta_click` → `form_start` → `form_error` → `visit_request` + `generate_lead`. Nothing was counted twice on the thank-you page.
- **PT quote section, opened from the Hub 6 card:** Hub 6 was pre-selected and the send redirected to `/pt/obrigado/proposta/`. WhatsApp, phone and email taps were each logged as `contact`.
- **Consent:** the `default denied` block comes before the GTM script, and the noscript iframe is present.

## Speed (phone, 390px)

- LCP is ~0.4 s locally and CLS is 0.
- Images are WebP in three sizes and load lazily. The hero clips have a 640px version for phones and load one at a time.
- Fixed today:
  - The Team Space slider's first photo is now lazy.
  - The What's included zoom photo now has an 800px size (phones were downloading the 1600px one, ~200 KB).
  - The build now publishes images that the late steps add.
- To check after go-live: PageSpeed Insights on the real domain (CDN, caching and compression come from the host).

## Still needed from the client before ads go live

- Publication on the main domain. Canonicals and hreflang already point to `resvescowork.pt/private-offices/` and `/pt/escritorios-privados/`; DNS and hosting are the client's.
- The GTM container ID, GA4 property, Google Ads conversion IDs, and the Cookiebot CBID with its cookie categories.
- The live form endpoint and the inbox or CRM for leads, plus one real test lead per form on the live domain.
- Final decision on what counts as a conversion in Ads (recommended: Visit as primary).
