# SEO architecture (EN + PT)

Phase 02, 18 November 2026. Requirements for the new site. The current ranking keywords are **unknown** until Search Console access (PENDING), so every keyword below is a candidate from the client's answers and the site copy, not a measured target.

## 1. Language structure

| Item | Requirement |
| --- | --- |
| Languages | English (`en`), European Portuguese (`pt-PT`) |
| URL pattern | EN at the root (`/…`), PT in a subfolder (`/pt/…`). Subfolders keep one domain's authority and are simple for WordPress |
| `<html lang>` | `en` on EN pages, `pt-PT` on PT pages (today every page says `en-US`) |
| Page pairs | Every indexable page has exactly one twin (`PROPOSED_SITEMAP.md` § 3). A page without a twin gets no hreflang until the twin exists |
| Language switch | Goes to the twin of the current page, never to the other homepage. Shows "EN / PT" as text, not flags |
| Automatic redirection by browser language | **No.** Visitors and crawlers see the URL they asked for; the switch is always visible |
| Slugs | EN slugs in English, PT slugs in European Portuguese (`escritorios-privados`, `o-espaco`, `sobre-nos`, `contacto`). The Memberships PT slug depends on Q35 (keep English terms or translate) |
| Implementation | Polylang, WPML or a custom ACF pairing field: choice and licence cost PENDING (team + client) |

## 2. hreflang

On every indexable page, in the `<head>` and in the XML sitemap:

```
<link rel="alternate" hreflang="en" href="https://resvescowork.pt/private-offices/">
<link rel="alternate" hreflang="pt-PT" href="https://resvescowork.pt/pt/escritorios-privados/">
<link rel="alternate" hreflang="x-default" href="https://resvescowork.pt/private-offices/">
```

- Both pages list both versions, including themselves (return links).
- `x-default` points to the English page (international audience; the current default).
- Not on `noindex` pages (thank-you, blog while hidden, 404).

## 3. Canonicals

- Every indexable page canonicalises to itself, in its own language. A PT page never canonicalises to the EN page.
- UTM and ad click parameters (`gclid`, `fbclid`, `utm_*`) do not create new canonicals; the canonical is always the clean URL.
- If an ads-only variant of the Private offices page is approved (PENDING D1), it is `noindex` and canonicalises to `/private-offices/`.

## 4. Indexing rules

| Page type | robots | In XML sitemap |
| --- | --- | --- |
| Home, Private offices, Memberships, The space, About, Contact, Privacy | `index, follow` | Yes |
| Blog index and posts | `noindex, follow` until ≥ 3 posts, then `index` | Only when indexed |
| Thank-you pages | `noindex, nofollow` | No |
| 404 | `noindex` | No |
| Old URLs | 301 / 410 per `URL_REDIRECT_MAP.md` | No |
| Search results, archives by date/author/tag, attachment pages | `noindex` | No |

## 5. Metadata per page

| Element | Requirement |
| --- | --- |
| Title | Unique, written per language, about 50–60 characters, page topic first, "Resvés Cowork" last. No internal names ("Homepage EN") |
| Meta description | Unique per page and language, about 140–160 characters, states the offer and the action. Only confirmed facts and prices |
| H1 | Exactly one per page. Home keeps "Your best coworking space in Lisbon" / "O teu espaço de coworking em Lisboa" (current H2 text, now as H1). Private offices uses the client's hero line |
| Headings | Logical H2/H3 outline; prices and labels are not headings |
| Open Graph / social | `og:title`, `og:description`, `og:image` (a 2025 photo, 1200×630), `og:locale` `en_GB` / `pt_PT`, `og:locale:alternate` |
| Image alt text | Describes the space, written per language; logos named by company |
| Editable in WordPress | All of the above editable per page and per language by the client (brief: they edit everything) |

### Candidate topics per page (to validate with Search Console data)

| Page | EN candidates | PT candidates |
| --- | --- | --- |
| Home | coworking Lisbon, coworking space Lisbon, coworking Campo de Ourique | coworking Lisboa, espaço de coworking Lisboa, coworking Campo de Ourique |
| Private offices | private offices Lisbon, office space for small teams Lisbon, team office Lisbon, serviced offices Lisbon, private office Campo de Ourique (client answers A/B) | escritórios privados Lisboa, escritório para equipas Lisboa |
| Memberships | hot desk Lisbon, dedicated desk Lisbon, coworking day pass Lisbon, virtual office Lisbon | hot desk Lisboa, secretária dedicada Lisboa, escritório virtual Lisboa, morada fiscal Lisboa |
| The space | coworking with meeting room Lisbon, pet friendly coworking Lisbon | sala de reuniões Lisboa, coworking pet friendly Lisboa |

Ad headline matching (Quality Score) for the Private offices page depends on the final ads list (Q11, PENDING).

## 6. Structured data (JSON-LD)

| Type | Where | Content | Status |
| --- | --- | --- | --- |
| `LocalBusiness` | Site-wide (Home) | Name, address, phone, email, geo, opening hours of the team (Mon–Fri 9:00–18:00), url, image, `sameAs` social links | Hours READY; social links MISSING; legal name MISSING |
| `Offer` / `OfferCatalog` | Memberships, Private offices | Confirmed plans with price in EUR and a note that VAT is excluded | Only after price conflicts are settled |
| `AggregateRating` | Not recommended | Self-served review markup for one's own business is not eligible for review stars in Google; showing the rating as text is enough | RECOMMENDED: omit |
| `FAQPage` | Private offices, Memberships | Questions and answers shown on the page | Optional: Google shows FAQ rich results only for a few site types; the markup still helps describe the content |
| `BreadcrumbList` | All inner pages | Home › Page | — |
| `WebSite` | Home | Name, url, `inLanguage` per language | — |

Each language version carries its own JSON-LD in its own language.

## 7. Technical requirements

| Area | Requirement | Audit link |
| --- | --- | --- |
| Speed | Measure a PageSpeed baseline before work starts (not possible in Phase 01). Targets for the new site: LCP ≤ 2.5 s and CLS ≤ 0.1 on mobile | `TECHNICAL_AUDIT.md` |
| Images | WebP/AVIF with responsive sizes; 2025 photos resized (originals are 6000×4000, 4–11 MB) | |
| Video | No 37 MB autoplay. A short compressed loop with a poster, only if the original file arrives; never required to read the page | |
| Fonts | Two families, self-hosted, `font-display: swap`, subset to Latin + Portuguese accents | |
| Map | Static image linking to Google Maps instead of an iframe on every page | |
| Caching | Fix the session cookie on plain page views so full-page cache works | |
| Sitemaps | One XML sitemap index with EN and PT URLs and hreflang, generated by the SEO plugin | |
| robots.txt | Allow all; link the sitemap index; no blocking of CSS/JS | |
| Consent | Cookiebot (or replacement) blocks analytics and ads tags before consent; consent banner in both languages | |
| Search Console | Both language sections verified (domain property); sitemap submitted; old URLs monitored for 4 weeks after launch | |

## 8. Local search (outside the website, for the client)

- Google Business Profile: same name, address, phone, hours and categories as the site; link to the EN homepage; posts and photos from 2025. Profile link MISSING.
- Keep NAP (name, address, phone) identical across the site, listings (LiquidSpace, Coworker and others) and social profiles.
