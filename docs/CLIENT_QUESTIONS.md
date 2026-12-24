# Open questions for Resvés (consolidated 2026-12-08)

Everything the site still waits for from the client, in one list. Q-numbers refer to the copywriting questionnaire. Sources: project brief, content map, `PHASE_02_DECISIONS.md`, `BOOKING_ARCHITECTURE.md`, `URL_REDIRECT_MAP.md`, `deploy/README.md`. Post to Notion (Resvés Cowork page, tag Sina).

## A. Facts that conflict (the site hides or softens these until answered)

1. Office 4 (Hub #4): 45 m² or 55 m²? (Size not shown until then. 25 + 45 = 70 m² for Offices 3 + 4.)
2. Notice period for offices: 1 or 2 months?
3. Is fruit included, or only coffee and tea?
4. Is cleaning daily, or on another schedule?
5. Hub #3: one window, or no window (light from #4)?
6. Hub #2 price: €1,200 or €1,400 (available from July 2027)?
7. Google rating to show: 4.9 from how many reviews today?
8. Meeting-room hours for office tenants: can the FAQ say "up to 3 hours a day, subject to availability"?

## B. Decisions

9. The main button on the offices page: Book a visit or Get a quote? (We show both; which leads?)
10. Portuguese: formal "o seu" across the whole site (as now), and who proofreads the PT copy? (Q35)
11. Team spaces Cosy (24 desks) and Sunny (26 desks): show them, with or without prices?
12. Partner logos and the three homepage reviews: which logos are real members or partners, and may the reviews stay? (Q29)
13. Which past ads URLs are still live? Six old campaign / thank-you pages will redirect to the new pages. (Q41)
14. Blog: three real posts for launch. Until then the blog stays hidden from Google. (D8)
15. Legal name and NIF on the footer are "Nomad Pyramid Unipessoal Lda · NIF 515137146". Confirm.

## C. Links, accounts and access

16. WordPress admin, hosting/server and Search Console access.
17. WhatsApp: is +351 932 034 939 the WhatsApp number? What reply time can we promise? (Q39)
18. Visit booking: keep Calendly (`calendly.com/resvescowork/15min`) or the site form only? (Q39)
19. Which email should receive the form entries? (Q39)
20. Nexudus: the direct link for the virtual office (and day / 4-day / 8-day passes if they can be bought online). (Q38)
21. LinkedIn, Facebook and Google Business Profile URLs. (Q42)
22. Tracking:
    - Access to GTM `GTM-T43V7BQH`, GA4 `G-PYFVQBMCT4`, Google Ads and the Meta Pixel. Keep these or start fresh?
    - Which actions count as conversions? (Q40)
23. Cookiebot account access (domain group ID). Cookie policy text.
24. How long to keep form entries: we suggest 24 months, then automatic deletion.
25. Final ad keywords and headlines from the ads manager, to match the offices page title. (Q11)

## D. Files (Q49)

26. Vector logo and brand guide.
27. A photo of each office, a team photo, the floor plan.
28. The original 2025 video file (the site copy is 854×480), and consent for the people in it. (Q27)

## E. Questionnaire sections 3–10 (still unanswered)

29. About:
    - Founder story (Q22)
    - Origin of the name (Q23)
    - Artists and designer credits (Q24)
    - Team: names, roles, photos (Q25)
    - Which weekly activities still run (Q26)
    - Member stories (Q27–30)
30. The space: exact details per feature (internet speed, lockers, bikes, step-free access, cooling) (Q31) and house rules (Q33).
31. Brand voice words allowed / not allowed (Q34–37). "Why Resvés, why now": real numbers and real urgency (Q43–48).

## 2026-12-22 · Content audit: still waiting for the client

Applied without client data: tools/content_audit.py (the last build step). Open, needs the client:

1. Included services and their terms for the offices (email §6): electricity, water, heating, cleaning frequency. Electricity/heating were taken off the page (A and B differ).
2. Notice period: 1 month (A) or 2 months (B). Taken off the FAQ.
3. Client logos (22 on Home + About): which were real clients, which are press ("As seen on"), permission to show them. Agah Q29: "Those companies left long time ago."
4. Basak Feyzioglu's Google review mentions meditation and Portuguese classes, which no longer run (Agah Q26). Keep, shorten, or swap?
5. Virtual office (€540/yr): can a company be legally registered (sede) at the address, or is it a mailing address only? The site now says "a business address".
6. Privacy policy: date, controller (Nomad Pyramid Unipessoal Lda, NIF 515137146), retention period, processors (Nexudus, Google, WhatsApp, form service), cookie consent; the text promises newsletters but no form has an opt-in.
7. Hub 6/8/12/20/24 naming: yes or no (client called it "just an idea").
8. Which photo shows which office; Hub 20 has no photo of its own. Office 3: one window or none?
9. Testimonials from office teams (email §7).
10. English terms (Q35: Agah "translate", Eliza "keep"): hot desk, phone booths (PT uses both "phone booths" and "cabines").
11. "No supplier contracts" on the offices page: our wording of email §6. OK?
12. Premium Team Space: is €6,000 final (priceRange in JSON-LD stops at €3,100 until then)? "Upper floor by the entrance" = ground floor?
13. Facebook, LinkedIn (Eliza Q42), Google Business Profile URLs; the specific Livro de Reclamações link.
14. Real blog posts (the three are samples; the footer link is hidden until there are three real ones).

## 2026-12-24 · Client answers (email) → applied by tools/client_answers.py
- Testimonials: two office teams asked; texts, company details, logos + permission expected in January. **Open.**
- Client logos: keep the existing ones (past clients/partners); current teams' logos added after approval.
- Notice: dedicated desks 30 days; private offices 90 days' notice for non-renewal, negotiable. **Applied** (offices FAQ, membership cards).
- Bills (offices): electricity + water, fibre + Ethernet, weekly cleaning, shared facilities, portable heater; no extra charge. **Applied.**
- Meeting room: included, shared with dedicated desk members, subject to availability; no daily limit on the site. **Applied** (3 h/day removed everywhere).
- Premium Team Space: €6,000 + VAT confirmed ("Indicative" dropped); availability TBC; ground floor by the entrance, natural light. Once rented, Cosy Dedicated Desks end (only Sunny stay) — nothing on the site yet. **Applied.**
- Office texts: client's titles + descriptions for Hubs 6/8/12/20 and the Team Space (PT translated, "tu"). Hubs = lower ground floor, small windows: not stressed. **Applied.**
- Photos: client checks which photos belong to which office and may send more. **Open.**
- Still unanswered from 2026-12-22: services list, virtual office seat, privacy, EN terms, "No supplier contracts", social URLs, real blog posts.
