# URL redirect map

Phase 02, 18 November 2026. Every URL found in Phase 01 (`CURRENT_SITEMAP.md`) with a proposed disposition. **Nothing here has been executed.** Redirects are set up only at launch, on the new site, after the approvals below.

**2026-12-08 (v770):** the table is now code: `tools/redirects.py` writes `deploy/redirects/` (.htaccess, nginx, Redirection-plugin CSV) and the preview's vercel.json, and `tools/redirects.py check <site>` verifies it after launch. Rows that need client approval are switched off (`#APPROVE`). See `deploy/README.md`.

Dispositions: **Keep** (same URL, same purpose), **Update** (same URL, new content), **301** (permanent redirect), **Noindex** (stays reachable, out of search), **410** (gone).

## 1. Existing URLs

| # | Current URL | Disposition | Destination | Why | Approval / dependency |
| --- | --- | --- | --- | --- | --- |
| 1 | `/` | **Update** | `/` (new Home, EN) | The URL that ranks today; content rebuilt with the same H1 text and core copy | Search Console check of current queries (access PENDING) |
| 2 | `/homepage-pt/` | **301** | `/pt/` | Consistent `/pt/` structure; a 301 passes its signals | Client OK |
| 3 | `/membership/` | **Update** | `/membership/` (new Memberships page) | Keeps an existing, indexed URL for the page with the same topic; the free-trial content is removed | **Client approval**: this page is an active ads landing page today (title "Free Trial Day"). Check Google Ads final URLs before changing |
| 4 | `/membership-google/` | **301** | `/membership/` | Duplicate of #3 for Google Ads | **Client approval** (Q41); check live Google Ads |
| 5 | `/promo-google-direct-discount/` | **301** | `/membership/` | Expired "20% for life" offer; breaks "only true claims" | **Client approval** (Q41); check live Google Ads |
| 6 | `/promo-google-3-for-2-test/` | **301** | `/membership/` | Test page of an expired offer | **Client approval** (Q41); check live Google Ads |
| 7 | `/promo-meta-direct-discount/` | **301** | `/membership/` | Expired offer, Meta Ads version | **Client approval** (Q41); check live Meta Ads |
| 8 | `/thank-you-page-google-direct-discount/` | **Noindex now → 301 at launch** | `/thank-you/visit/` | Conversion page; should never be in search | **Check GTM / GA4 / Google Ads goals** that fire on this URL before redirecting |
| 9 | `/you-are-scheduled/` | **Noindex now → 301 at launch** | `/thank-you/visit/` | Calendly redirect target for free-day bookings | **Check the Calendly event redirect settings** and conversion goals |
| 10 | `/privacy-policy/` | **Keep** (content cleaned) | `/privacy-policy/` | Legal; URL is fine | — |
| 11 | `/politica-de-privacidade/` | **301** | `/pt/politica-de-privacidade/` | Consistent `/pt/` structure | Team OK |
| 12 | `/wordpress-resources-at-siteground/` | **410** | — | 2018 sample post with a sample comment, no value to visitors | Team OK |
| 13 | `/category/uncategorized/` | **410** (or 301 to `/blog/` once the blog is live) | — | Default archive, no content | Team OK |
| 14 | Unknown URLs | **Keep 404** | Branded 404 | Already returns a proper 404 | — |

"Noindex now" items are recommendations for the current site only if the client wants to clean up search before launch. Otherwise they are handled at launch.

## 2. Things that are not URLs but carry traffic or tracking

| Item | Current behaviour | New behaviour | Dependency |
| --- | --- | --- | --- |
| Popup "Book Your Membership" (Elementor 50385) | Opens on the homepage via `#elementor-action…` links | Replaced by the visit form | Check if any ad or email links to the popup hash |
| Popup "Request Your Proposal" (Elementor 50408) | Same | Replaced by the quote form on Private offices | Same |
| Anchors `#about`, `#memberships`, `#features`, `#community`, `#contact-us` | Scroll the old homepage | Old anchors land on the new Home; optional small script maps `#memberships` → `/membership/`, `#contact-us` → `/contact/` | Only worth it if external links use them (check backlinks) |
| Calendly events `15min`, `claim-your-free-day-pass`, `promo-google-direct-discount`, `promo-meta-direct-discount` | Free-day and promo bookings | Retire or rename; a single "Visit Resvés" event if Calendly is kept | **Client**: Calendly access and decision (PENDING) |
| Ninja Forms contact form (id 1) and Elementor forms | Send enquiries to an unknown inbox | Replaced by two forms (visit, quote) | Find the current recipients so nothing is lost |

## 3. New URLs (for reference)

| EN | PT | Indexed |
| --- | --- | --- |
| `/` | `/pt/` | Yes |
| `/private-offices/` | `/pt/escritorios-privados/` | Yes |
| `/membership/` | `/pt/planos/` (slug PENDING Q35) | Yes |
| `/the-space/` | `/pt/o-espaco/` | Yes |
| `/about/` | `/pt/sobre-nos/` | Yes |
| `/contact/` | `/pt/contacto/` | Yes |
| `/blog/` | `/pt/blog/` | No until 3 posts (PENDING D8) |
| `/thank-you/visit/`, `/thank-you/quote/` | `/pt/obrigado/visita/`, `/pt/obrigado/proposta/` | No |
| `/privacy-policy/` | `/pt/politica-de-privacidade/` | Yes |
| `/cookie-policy/` | `/pt/politica-de-cookies/` | Yes (if created, PENDING legal) |

## 4. Launch checklist for redirects

1. Export every URL Search Console has seen, plus the top linked pages (access PENDING). Add any URL not listed above to this map before launch.
2. List the final URLs of all active Google Ads and Meta Ads campaigns. No campaign may point at a URL that will 301 without the ads team knowing.
3. Check GTM, GA4 and Google Ads conversion actions for URL-based goals on the thank-you pages.
4. Implement 301s as single hops (no chains), server-side or with a redirect plugin.
5. After launch: crawl the old URL list, confirm each returns its planned status, and watch Search Console coverage for four weeks.
