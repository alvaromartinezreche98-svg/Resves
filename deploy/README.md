# Launch kit (prepared 2026-12-08, v770)

Everything the launch needs that does not depend on the WordPress templates themselves. Each item says what is ready, where it lives, and what is still missing (and from whom).

## 0. One switch file

`content/integrations.json` on the prototype = **ACF → Site settings → Integrations** on WordPress. An empty value means the feature is off. Fill in the **English** settings only; PT pages fall back to them.

| Setting | Turns on | Still needed |
| --- | --- | --- |
| `gtm_id` | Consent Mode v2 defaults (all denied) + GTM container on every page | Decide: reuse the live container `GTM-T43V7BQH` or start a new one; access to it |
| `cookiebot_cbid` | Cookiebot banner (EN/PT), before GTM | The Cookiebot account's domain group ID |
| `form_endpoint` | Forms really send (see §2) | Set to `/wp-json/resves/v1/lead` on WordPress |
| `booking_url` | "Prefer to choose a time yourself? Open our calendar" under every visit form | Whether Calendly stays (live: `calendly.com/resvescowork/15min`) |
| `social.linkedin / facebook / google` | Footer pills + `sameAs` in LocalBusiness | The three URLs (not on the live site) |
| `nexudus.hot_desk` | Hot Desk card "Book now" | Ready (portal home, as on the live site) |
| `nexudus.virtual_office` | Virtual Office card → "Buy online" | The Nexudus product link |

Test a filled copy without touching the real file:
`RESVES_INTEGRATIONS=/path/filled.json LANDING_ONLY=0 python3 tools/stage.py /tmp/out`

## 1. Measurement (`pages/assets/track.js`, on every page)

Writes to `window.dataLayer` only; nothing leaves the browser until GTM is on and the visitor consents.

| dataLayer event | When | Suggested GTM use |
| --- | --- | --- |
| `visit_request` | Visit form really sent (or the visit thank-you page after a no-JS send) | Google Ads conversion + GA4 key event |
| `quote_request` | Quote form really sent | Google Ads conversion + GA4 key event |
| `whatsapp_click`, `phone_click`, `email_click` | Tap on those links (`link_location` = section) | GA4 events; secondary Ads conversions if wanted |
| `booking_click` | Calendly link | GA4 event |
| `nexudus_checkout_click` | Nexudus link (`product`) | GA4 event |

Every event carries `page_path` and `page_lang`. Which of them count as Google Ads conversions is the client's/ads manager's call (Q40).

Before the old thank-you pages are redirected, check the GTM / GA4 / Google Ads / Meta goals that fire on `/thank-you-page-google-direct-discount/` and `/you-are-scheduled/`. Switch those goals to the events above.

**Attribution:** every form also sends `utm_*`, `gclid`, `gbraid`, `wbraid`, `fbclid`, the first page and the referrer as hidden fields. So each enquiry shows which ad brought it, even without analytics consent. It is stored in sessionStorage only (no cookie).

## 2. Forms → `wp/mu-plugins/resves-leads.php`

Copy the file to `wp-content/mu-plugins/`. It provides:

- **The endpoint:** `POST /wp-json/resves/v1/lead`. JS forms get JSON and go to their thank-you page. Without JS, the browser is sent on with a 303 (`?sent=1`, which `track.js` counts once).
- **Storage:** every entry is saved first (admin → **Enquiries**: list, details, Source column, Export CSV). Then it is emailed to `form_recipient` with Reply-To set to the visitor.
- **Spam:** a hidden trap field (`website`) plus at most 6 sends per visitor per 10 minutes. The IP is hashed and never stored.
- **GDPR:**
  - Entries are deleted after `leads_retention_months` (default 24, nightly).
  - Tools → Export / Erase Personal Data find entries by email.
  - The consent checkbox is required server-side too.
- **Email delivery:** use SMTP with SPF/DKIM for resvescowork.pt (e.g. WP Mail SMTP). Plain `wp_mail()` on shared hosting often lands in spam.
- **Not yet run:** the file has not been executed or syntax-checked by PHP (none available here). Run `php -l` on it and send one test entry on staging before launch.

Front end: `design-system/components.js` sends only when the form has `data-endpoint`. If a send fails, the visitor sees the error line (EN/PT, crimson) and stays on the form with their text intact.

## 3. Redirects → `deploy/redirects/`

Generated from the single table in `tools/redirects.py` (= `docs/URL_REDIRECT_MAP.md`). Do not edit the output files by hand.

| File | Use |
| --- | --- |
| `htaccess.txt` | Apache / SiteGround: paste above `# BEGIN WordPress` |
| `nginx.conf` | nginx hosts |
| `redirection-import.csv` | Redirection plugin → Import (the rows that need no approval) |
| `redirection-import-after-approval.csv` | The 6 campaign / thank-you URLs, once the client confirms no live ad uses them (Q41) |

Rows that wait for approval are commented `#APPROVE` in the Apache / nginx files.

After switching them on: `python3 tools/redirects.py check https://resvescowork.pt` checks each status and that every redirect is a single hop to a 200 page.

The old one-page anchors (`/#memberships`, `/#features`, `/#about`, `/#community`, `/#contact-us`) are forwarded by `track.js` to the page that took that section.

## 4. Crawling and SEO

- **Preview build** (default): `robots.txt` = `Disallow: /`, plus an `X-Robots-Tag: noindex` header on Vercel.
- **Launch build:** `PROD=1 LANDING_ONLY=0 python3 tools/stage.py <out>`. This gives `Allow: /` plus the sitemap line, and no blanket noindex header. On WordPress, the SEO plugin does the same: untick "Discourage search engines" on launch day only.
- **Pre-launch check:** `python3 tools/check_seo.py <build>`. It checks title, description, one H1, canonical, hreflang return links, robots per page type, OG image, JSON-LD, image alt text, and that the sitemap matches the indexable pages. State on 2026-12-08: **0 errors**, 1 warning (PT offices title is 64 characters).
- The blog stays `noindex` and out of the sitemap until there are 3 real posts (the current 3 are samples).

## 5. Launch day, in order

1. Staging on the client server (noindex). Run `php -l` on `resves-leads.php`. Send one visit and one quote; check the inbox and Enquiries.
2. List the final URLs of all live Google Ads and Meta campaigns. Get approval for the six `#APPROVE` redirects (Q41).
3. GTM:
   - Consent Mode with Cookiebot.
   - GA4 config.
   - Ads conversions on `visit_request` / `quote_request`.
   - Meta Pixel through GTM (replaces the PixelYourSite plugin).
   - Preview mode: check each event.
4. Switch DNS / go live. Turn on the redirects. Run `tools/redirects.py check`.
5. Search Console:
   - Domain property.
   - Submit `sitemap.xml`.
   - URL inspection of `/`, `/pt/`, `/private-offices/`.
6. Four weeks: watch Coverage and the old URLs. Check that enquiries arrive with their ad source.

## 6. Known gaps (not ours to close)

- Hero videos ≈ 0.9–1.4 MB each (phones get 0.2 MB cuts). Re-encode when ffmpeg is available, or once the original 2025 video arrives.
- CSS ≈ 137 KB gzipped in one render-blocking file. The WordPress build should split it per template.
- Cookie policy page (`/cookie-policy/`, `/pt/politica-de-cookies/`): Cookiebot can generate it. The legal text comes from the client.
