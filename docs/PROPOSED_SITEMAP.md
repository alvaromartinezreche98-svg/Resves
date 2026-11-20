# Proposed sitemap (EN + PT)

Phase 02, 18 November 2026. Sources: Phase 01 audit (`PROJECT_AUDIT.md`, `CURRENT_SITEMAP.md`, `SERVICES_AND_CONTENT.md`, `UX_ISSUES.md`) and the project brief (START HERE v2).

Labels used: **CONFIRMED** (brief or client), **RECOMMENDED** (our proposal), **PENDING** (needs a decision; listed in `PHASE_02_DECISIONS.md`).

## 1. Principles

1. **One page per buying decision, not per product.** Resvés sells a small catalogue. Visitors compare plans side by side, so passes, monthly desks, dedicated desks, team spaces, the virtual office and room hire live on one Memberships page with anchors. Private offices get their own page because they are a different decision (a team, a contract, a deposit, a quote), the highest-value product, and the target of the January ads (brief: "Offices landing pages first").
2. **Everything a visitor needs to act is two clicks away.** Book a visit and WhatsApp sit in the header, the footer and the end of every page.
3. **Every page has a Portuguese twin** with the same purpose and sections, written in European Portuguese, not translated word for word (brief).
4. **English stays at the root.** The current homepage `/` is English and is the URL that ranks today, so it keeps its address. Portuguese moves under `/pt/`.
5. **Fewer pages, each with a reason to exist.** No separate pages for features, team or FAQ when they belong inside a page people already visit.

## 2. Main navigation

**Header (desktop)**: logo · Private offices · Memberships · The space · About · Blog* · EN/PT · **Book a visit** (button)

**Header (mobile)**: logo · **Book a visit** · Menu (the menu holds the same links plus WhatsApp, phone and email)

**Footer**: address and hours · email, phone, WhatsApp · page links · Instagram and other social links (PENDING: links missing) · Privacy policy · Cookie policy (PENDING) · Livro de Reclamações · legal name and NIF (PENDING: missing) · EN/PT

\* Blog appears in the menu only once it has at least three real posts (RECOMMENDED; brief lists a blog page, no posts exist).

**Floating WhatsApp button** on every page (CONFIRMED in the brief). On the Private offices page on phones it sits above the pinned quote bar.

## 3. Page tree

```
EN (root)                                   PT (/pt/)
/                     Home                  /pt/                         Início
/private-offices/     Private offices       /pt/escritorios-privados/    Escritórios privados
/membership/          Memberships           /pt/planos/                  Planos  (slug PENDING, Q35)
   #passes            Day and multi-day     #passes
   #hot-desk          Monthly hot desk      #hot-desk
   #dedicated-desks   Cosy and Sunny        #secretarias-dedicadas
   #team-spaces       Team spaces           #espacos-para-equipas
   #virtual-office    Virtual office        #escritorio-virtual
   #meeting-room      Meeting room hire     #sala-de-reunioes
   #events            Workshops and events  #eventos
/the-space/           The space             /pt/o-espaco/
/about/               About and community   /pt/sobre-nos/
/contact/             Book a visit, contact /pt/contacto/
/blog/                Blog (when ready)     /pt/blog/
/blog/<post>/         Post                  /pt/blog/<artigo>/
/thank-you/visit/     After a visit request /pt/obrigado/visita/       noindex
/thank-you/quote/     After a quote request /pt/obrigado/proposta/     noindex
/privacy-policy/      Privacy policy        /pt/politica-de-privacidade/
/cookie-policy/       Cookie policy         /pt/politica-de-cookies/   PENDING (legal)
404                   Not found             404 (PT)                   noindex
```

Twelve page types, each in two languages. Overlays (not pages): the **Book a visit** form opens as a modal from any page and falls back to `/contact/` without JavaScript.

## 4. Why this structure

| Page | Why it exists | What it replaces |
| --- | --- | --- |
| Home | Brand entry point, keeps today's ranking URL and keywords (brief) | `/`, `/homepage-pt/` |
| Private offices | First commercial priority; ads landing; quote flow; enough content (4 offices, inclusions, FAQ, location) to stand alone | One card on the homepage |
| Memberships | Every other plan side by side with prices, so people can compare and pick; one place to keep prices current | Homepage memberships block, `/membership/`, `/membership-google/`, the three promo pages |
| The space | The brief's "Features" page: what is physically there, room by room, with specifics | 14-icon Features grid |
| About and community | The brief's "About + Community": story, team, values, members, events | About and Community blocks |
| Contact | One place to book a visit, message on WhatsApp, call, email, get directions | Contact Us form, two popups, the Calendly pages |
| Blog | Brief: posts about the space, the neighbourhood and events | Default sample post and category |
| Thank-you pages | Clear next steps after a request; a stable URL for conversion tracking | `/thank-you-page-google-direct-discount/`, `/you-are-scheduled/` |
| Privacy, cookies | Legal | Existing privacy pages |

### Considered and not proposed

| Idea | Decision | Reason |
| --- | --- | --- |
| One page per plan (hot desk, dedicated desk, passes) | Not now | Thin pages, same audience, prices are compared together. Revisit if Search Console shows separate demand |
| Separate Virtual office page | Not now, **candidate** | Different audience (companies needing an address) and possibly separate search demand ("virtual office Lisbon"). Decide once Search Console data is available (PENDING access) |
| Separate Meeting rooms / Events page | Not now | Capacity, hours and prices are still missing (Q31, Q47); a section is enough until they are known |
| FAQ page | No | FAQs answer questions where they arise: offices FAQ on the offices page, plan FAQ on Memberships |
| Separate Community page | No | Merged with About, as in the brief |
| Separate ad landing pages per campaign | Not by default | The offices page is the ads landing page. See the open decision on a reduced-header variant (`PHASE_02_DECISIONS.md` D1) |

## 5. How pages connect to pricing, contact and booking

```
                    ┌──────────── Book a visit (modal / /contact/) ◀── every page, header + end block
Home ──────────────┤
  │                 └──────────── WhatsApp ◀── floating on every page
  ├── Private offices ──► Quote request (on page, pinned on mobile) ──► /thank-you/quote/
  │                      └► Book a visit ──► /thank-you/visit/
  ├── Memberships ──► Passes, virtual office ──► Nexudus checkout (PENDING links)
  │                 └► Monthly plans, dedicated desks ──► Book a visit, then membership (PENDING)
  │                 └► Team spaces, events, meeting room ──► Enquiry / quote (PENDING)
  ├── The space ──► Memberships, Private offices, Book a visit
  └── About ──► The space, Book a visit, Instagram
```

Prices live in one place (ACF options) and are pulled into Home, Memberships and Private offices, so they cannot drift apart again (audit issue 3).
