# ACF fields — Private offices page (EN · PT)

Generated from the `data-acf` attributes of the built page (`tools/stage.py` output), 2026-11-24, v283.
Every visible text on the page belongs to one of these fields; the PT page uses the same names.
`options.*` = site-wide ACF Options (one place for prices and contact details, pulled into every page).
Design-only parts (icons, circles, motion) are not fields. The short copy shown on the page lives in
`tools/short_copy.py` / `tools/features.py`; the client's full copy stays in the page source.

| Field | Element | Current text (start) |
|---|---|---|
| `nav_offices` | a | Private offices What's included Location EN PT Get a quote <button cla |
| `nav_included` | a | What's included Location EN PT Get a quote <span class=" |
| `nav_location` | a | Location EN PT Get a quote Open menu <i |
| `nav_quote` | a | Get a quote Open menu <!-- =========================================== |
| `hero_slides` | div | <video data-rate="0.85" data-len="3.7" data-start="0" muted playsinlin |
| `hero_label` | p | Private Offices · Lisbon Your next office in Lisbon <div class= |
| `hero_title` | h1 | Your next office in Lisbon A |
| `hero_subtitle` | p | A private space for your team. Everything else, taken care of. |
| `hero_cta` | a | Book a visit <button class="sf-hero__toggle" type="button" aria-presse |
| `intro_statement` | h2 | Private offices in the heart of Lisbon. <img src="/img/private-office- |
| `hero_note` | a | Find the right office for your team. <path pathLength="1" style="- |
| `intro_text` | p | Move in and get straight to work, with the flexibility of coworking an |
| `options.price_from` | p | From €1,100 / office / month + VAT Get your quote Book a visit <svg cl |
| `intro_cta_quote` | a | Get your quote Book a visit <!-- ===================================== |
| `intro_cta_visit` | a | Book a visit <!-- ============================================ 03 · Wh |
| `included_groups` | div |  |
| `included_label` | p | All-inclusive · Ready from day one Your office. Ready when you are. Ev |
| `included_title` | h2 | Your office. Ready when you are. Everything you need to work and grow. |
| `included_subtitle` | p | Everything you need to work and grow. The essentials are already in pl |
| `included_text` | p | The essentials are already in place, so you can focus on your business |
| `offices_label` | p | Find your fit · Different sizes The right space for your</sm |
| `offices_title` | h2 | The right space for your team <p class="po2__lead" data-acf="of |
| `offices_subtitle` | p | Room to focus. Space to grow. Free from January 2027 Office 1 17 m² 6  |
| `offices_available` | span | Free from January 2027 Office 1 17 m² 6 desks €1,100 / month + VAT For |
| `offices` | div | Office 1 17 m² 6 desks €1,100 / month + VAT For a small team. Request  |
| `offices_cta` | p | Let's find your space Request a quote Book a visit <!-- ============ L |
| `offices_cta_quote` | a | Request a quote Book a visit <!-- ============ Location: all copy on t |
| `offices_cta_visit` | a | Book a visit |
| `location` | div | <img src="/img/lounge-window-plants-1600.webp" srcset="/img/lounge-win |
| `location_map` | a | Campo de Ourique Market Jardim da Estrela <span aria-hidden="true" cla |
| `location_find_title` | span | Find us here Rua Saraiva de Carvalho, 1C Campo de Ourique, Lisbon Cent |
| `location_label` | p | Central Lisbon · Easy access Work in the heart of Lisbon A great locat |
| `location_title` | h2 | Work in the heart of Lisbon A great location makes all the difference. |
| `location_subtitle` | p | A great location makes all the difference. Campo de Ourique One of Lis |
| `location_text` | p | One of Lisbon's most welcoming neighbourhoods: central, with local cha |
| `location_find` | ul | <path pathLength=" |
| `community_label` | p | More than an office Your own space, a community <small c |
| `community_title` | h2 | Your own space, a community around you. <div class="tm__intro tm__in"  |
| `community_text` | div | Your own office, with an international community around you. 4.9 <svg  |
| `rating` | p | 4.9 <path fill="#34A853" d |
| `reviews_title` | h3 | What our members say “Amazing co-working space with lots of cool entre |
| `reviews` | div | “Amazing co-working space with lots of cool entrepreneurs, digital nom |
| `faq_label` | p | Good to know Everything you need to know Quick answers before your mov |
| `faq_title` | h2 | Everything you need to know Quick answers before your move . What offi |
| `faq_intro` | p | Quick answers before your move . What office sizes are available? From |
| `faq` | div | What office sizes are available? From 17 m² to 70 m², for teams of dif |
| `quote_label` | p | Your next chapter starts here Let's find your team a new home. Your ne |
| `quote_title` | h2 | Let's find your team a new home. Your next office in Lisbon is closer  |
| `quote_subtitle` | p | Your next office in Lisbon is closer than you think . Tell us about yo |
| `quote_text` | p | Tell us about your team. We'll reply with the best options and a tailo |
| `options.contact` | ul | WhatsApp +351 932 034 939 hello@resvescowork.pt <p class="qm__sign qm_ |
| `quote_sign` | p | Looking forward to welcoming you to Resvés. Name <sp |
| `quote_form` | form | Name Please add your name. Work email <input class="field__input" id=" |
| `quote_form.team_sizes` | div | 1–2 3–5 6–10 11–20 <spa |
| `hours` | p | Team on site Monday to Friday, 9:00–18:00 Directions Contact Email hel |
| `legal_company_name` | span | Nomad Pyramid Unipessoal Lda · NIF 515137146 Privacy policy Livro de R |
| `legal_nif` | span | 515137146 Privacy policy Livro de Reclamações Map data © OpenStreetMap |

Notes
- `quote_form`: labels, error messages, success message and button of the quote form; `quote_form.team_sizes` is a
  repeater of options (now 1–2, 3–5, 6–10, 11–20, 20+; decision 2026-11-24, see BOOKING_ARCHITECTURE.md).
- `location_find`: repeater (icon key + text). Icon keys: wi-metro, wi-coffee, wi-pin, wi-parking (line drawings in tools/features.py).
- What's included: 15 items in three groups of five; each group title is a field, each item = icon key + text.
- `options.contact`: WhatsApp, phone, email (also used by the footer).

- `hours` (footer): one text field ("Team on site Monday to Friday, 9:00–18:00"); the build splits it into the label ("Team on site" / "Equipa no local") and the days + hours, and adds a live "Team in now" pill (Mon–Fri 9:00–18:00 Lisbon time, landing.js v323). In WordPress: keep the field, render label + value with the same markup (.fe__hours).
