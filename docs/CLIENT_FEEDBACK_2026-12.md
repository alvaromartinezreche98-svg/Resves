# Client feedback on landing page v1 (December 2026)

Source: the client's email to Hossey and Álvaro (12 points). The pasted text held the same email three times, with no differences.
EN + FA copy: https://claude.ai/artifact/9j5G27jYoMxqEt6nFUiDNq

## Content applied (2026-12-13)

| Item | Where |
| --- | --- |
| Office 3 = 30 m², Office 4 = 40 m² (was 25 m² and "to be confirmed"); capacity shown as people (6 / 8 / 12 / 20) | Offices cards, JSON-LD on every page, form options, ACF help |
| Premium Team Space: about 90 m², 24 people, three eight-person tables, upper floor near the entrance, natural light, open plan, dedicated to one team without a full physical separation, shared amenities, €6,000 / month + VAT shown as "Indicative price" | New dark card after the four offices (photo IMG_7988), EN + PT, ACF group `team_space` |
| Hero H1 "Private offices in the heart of Lisbon"; price back in the hero, with facts (Campo de Ourique, offices up to 20 people, team space for 24, fully equipped / move-in ready / services included) | Hero (EN + PT) |
| The intro no longer repeats the H1: it carries the tagline "Work independently, not alone." / "Trabalho independente, não sozinho." | tools/short_copy.py |
| CTAs: "Book a visit" is the primary button, "Request a quote" the secondary one, with the same wording everywhere (PT: "Marque uma visita" / "Peça uma proposta") | Hero, intro, offices, quote bar |
| Campaign forms: the landing visit pop-up asks which space, team size, move-in date and contact details (no day pass / desk / virtual office). The quote form asks which space, prefilled from the card clicked | make_site.campaign_selects, content_fix, quote form |

## Open: needs a decision or data from the client

- PT tone: the client now wants informal "tu". PHASE_02_DECISIONS K13 and the 2026-12-01 decision say formal. Not changed.
- Naming the offices "Hub 6 / Hub 8…": suggested as an idea only. A proposal is now on the office cards (see "Hub naming proposal" below); the client should say yes or no.
- Team-space photo: IMG_7988 looks like the upper-floor open area near the entrance. The client should confirm it.
- €6,000 is indicative, subject to final confirmation.
- FAQ: the client listed the topics (availability, contract terms, minimum commitment, deposit, included services, access, meeting room use). The answers must come from the client.
- Included services and their terms of use: the client will confirm them before go-live.
- Office testimonials and client logos: we need the client to send them.

## Not content (next design round)

These points are about design and structure, not content, and are not applied yet: fewer animations, less spacing, smaller headings, offices placed straight after the hero, photo cards per office, a more compact amenities section, a new video cut showing the offices, the mobile bars and WhatsApp overlap, the final banner, tracking and consent, and SEO.

## Redesign preview (2026-12-13)

`tools/landing_v2.py` rebuilds the two offices landings on a staged site in the client's order: hero → offices → Premium Team Space → included → identity / community / reviews → location → FAQ → quote form and footer. It has no scroll or entrance animation, no preloader and no final footer banner. Headings are smaller, spacing is tighter, and each office card has its own photo. On phones there is one bottom bar holding WhatsApp and the quote button. Styles are in `pages/assets/landing-v2.css` and the hero film is in `pages/assets/landing-v2.js`.

How to build: `LANDING_ONLY=0 python3 tools/stage.py <dir> && python3 tools/landing_v2.py <dir>`. The script works on a fresh stage only, so always run stage.py first.

Still open: which photo shows which office (Offices 3 + 4 uses a video still), client logos, and office-team testimonials.

## Main build: hero merged (2026-12-13)

On port 8100 (the main design), the hero and section 02 (the introduction) are now one hero, done by `tools/hero_merge.py` in stage.py, which runs after features.

- The hero style stays: office film, stair title.
- The bottom band shows description + intro text · price + facts · Book a visit / Request a quote, under one hairline. On phones it is stacked.
- The hero is static (`data-hero-static`), so it no longer folds into the intro frame.
- The offices block (cards + Premium Team Space) comes straight after the hero, followed by What's included, Location, reviews, FAQ and the quote form.
- The tagline "Work independently, not alone." is now only in the footer.

## Hero v2 layout (2026-12-13, from the user's reference image)

The hero copy was rebuilt in `tools/hero_merge.py` (TXT, EN + PT formal). Order: location pill, then the H1 "Private offices in the heart of Lisbon.", one paragraph, and a status row (Free from January 2027 · offices up to 20 / team space 24 · 24/7 access). Below that is a frosted band with the price from €1,100, three facts with line icons (Up to 24 people / Move-in ready / Services included) and the Book a visit and Request a quote buttons. The pause button sits top right; on smaller screens it sits just above the band. Styles are in landing.css under the `.sf-hero--hx` rules.

The reference image used copy the client's documents do not back, so it was replaced with confirmed facts:
- "Suites available now" became the availability we have (Free from January 2027).
- "Teams of 2 to 24" became offices up to 20 and a team space for 24.
- "Flexible monthly terms" was left out, because the notice period is still open.
- "Daily cleaning, reception, meeting room credits, utilities" was cut back to the confirmed items: furnished, high-speed internet, 24/7 access, meeting room, phone booths and the on-site team.

## Offices block v2 (2026-12-13, from the user's reference images)

Built by `offices_v2()` in `tools/hero_merge.py`, styled by the `.ofx` rules in landing.css.

- **Office cards:** a photo with a name chip (plus a "Combined" tag on Offices 3 + 4), a row with area and people icons, the price, the client's line, a full-width Book a visit button and a Request a quote link. Both buttons prefill the forms.
- **Divider:** a line with "Need a whole area for your team?".
- **Premium Team Space panel:** dark ink background, the photo with a chip, yellow tags (Open plan · Near the entrance · One company or team), the title, the text, three stat boxes (~90 m² · 24 people · 3 eight-person tables), two ticks, the indicative €6,000 price and the two buttons.
- **Copy choices:** the reference badge said "All utilities & coworking access included". Utilities are still unconfirmed, so it became "coworking areas included". The reference card lines ("tailored", "sunlit", "flagship suite") were replaced with the client's own copy.
- **Still open:** which photo shows which office. Offices 3 + 4 uses a video still.

## Icons and spacing (2026-12-13)

- **One icon family:** the hero facts, the location pill, the office card specs (area, people) and the team-panel ticks now use the site's own monoline icons (`tools/features.py` ICONS, the same set as What's included and Location). They share a 48-unit grid, round caps and a ~1.5px line, and each sits on the small offset circle behind its lower right, as in What's included. The boxed yellow tiles and the separate 24px icon set are gone. The code is `line()` / `mark()` in `tools/hero_merge.py` plus the `.ic-mark` rules in landing.css.
- **Spacing:** the gap between sections is now `clamp(3.5rem, 1.5rem + 4.5vw, 6.5rem)` (round 1 was 24–56px, the original was ≈205px). Hero → offices is 2.5–4.5rem.
- **Icons, round 2 (same day):** the user asked for the original Resvés icon family instead. The hero facts, the pill pin and the office card specs now use the client's icon language from resvescowork.pt: a black line drawing over a slanted colour block (`tools/make_icons.py` ICONS, the same drawings the site uses where the client has no icon), with one non-scaling stroke (`--icon-stroke`). On the dark hero the line is light, and the colour blocks stay. The circles are gone. The team-panel ticks are plain yellow ticks.
- **Hero icons:** line only. The colour blocks are hidden in the hero (`.sf-hero--hx .rv-ic path[stroke="none"]`) but stay in the office cards.
- **What's included title:** both lines are now centred ("Your office." / "Ready when you are.").
- **FAQ spacing:** the gap above and below the FAQ is now the same (89px at 1440). The section-gap equaliser in landing.js now counts the quote form's white card (`.qm__form`) as content. Before, it measured from the hidden eyebrow, so the form sat about 25px under the FAQ. The quote section's own larger `--sec-gap` was removed.
- **Reviews (Community) spacing:** more air above and below, 1.6 × the page gap (142px at 1440, 159px at 1680), equal on both sides. This is set by a CSS margin on `#community` and on the section after it, which the equaliser respects. It includes a 42px correction for the top.
- **Quote form spacing:** 1.6 × the page gap above (from the FAQ) and below (to the footer banner photo), equal on both sides: 131px at 1280, 142px at 1440, 159px at 1680. Above, it is a CSS margin on `#quote`. Below, it is the footer's top margin, `calc(var(--sec-gap) * 1.6 - 72px)`, measured against the banner photo.

## Hero video: offices first (2026-12-15)

The client likes the cut but wants it to show more offices and work areas, less lounge. The hero on the offices landing (EN + PT) still plays four short clips from `media-from-site/video/RESVES-LastVersion.mp4`, now all work spaces:

1. Office door → private office table (kept)
2. **New** `hero-workspace`: open-plan desks, source 17.2–20.5 s (replaces the reception/lounge clip)
3. Office desks (kept)
4. **New** `hero-office-rooms`: the numbered private offices (3, 2) and an office through the door, source 39.26–42.6 s (replaces the building entrance)

Files are in `pages/img/hero/` (1280×720 mp4, 640 mp4 for phones, webp poster), cut with ffmpeg 6 (`~/.cache/headless-libs/ff/ffmpeg`). The reception and entrance clips are still used elsewhere on the site (home, location), so they were not deleted.

## Office card photos (2026-12-15)

All four office cards now use photos from the client's 2025 professional shoot (`media-from-site/photos-2025`), cropped 3:2 and given the same light grade (a touch more contrast, colour and brightness, light sharpening). The files are `pages/img/office-card-{1,3,4,34}-{800,1600,2400}.webp`, and they are set in `tools/landing_v2.py` (EN + PT alt text).

| Card | Photo | Before |
| --- | --- | --- |
| Office 1 | IMG_8038 (whiteboard office) | same photo, older export |
| Office 3 | IMG_6678 (member at a desk, plants, artwork) | blurry video still (a man's back) |
| Office 4 | IMG_8035 (wooden door, desks with lamps) | same photo, older export |
| Offices 3 + 4 | IMG_6440 (team at long desks, lamps) | blurry video still |

Still open: the client has not confirmed which room is which office. Office 3 and Offices 3 + 4 show the same room from two angles.

## Location layout (2026-12-15)

On screens 900px and wider, the section is three equal columns, with the arched photo exactly in the middle of the page and the map on the right (copy · photo · map). This is a CSS override at the end of landing.css. Phones keep their stacked order.

## Hero text trimmed (2026-12-15)

The status row under the hero description is gone, so the hero copy is just pill, H1 and one paragraph. Its three items now live in the frosted band: "Free from January 2027" sits under the price with the live dot (`.hx__avail`), "offices up to 20 · team space for 24" is the line under "Up to 24 people", and "24/7 access" was already in "Services included". EN + PT, in `tools/hero_merge.py`.

## Hub naming proposal (2026-12-15)

The client floated naming the offices by capacity ("Hub 6, Hub 8…"). The office cards now show it as a proposal. Each photo chip leads with **Hub + capacity**, with the number in the accent colour, and the office number stays small beside it as a reference: Hub 6 · Office 1, Hub 8 · Office 3, Hub 12 · Office 4, Hub 20 · Offices 3 + 4, and Hub 24 for the Premium Team Space. EN + PT.

- Why keep the office number: it matches the numbers on the real doors and what the team says on a visit, and the forms, JSON-LD and ACF still use "Office 1…". If the client says yes, those can switch to Hub names in one pass.
- The code is the chip in `offices_v2()` in `tools/hero_merge.py`, plus the `.ofx__name--hub` rules at the end of landing.css. To undo it, revert that chip.

## Hero: availability line removed, copy centred (2026-12-15)

"Free from January 2027" under the hero price was removed, because the offices badge right after the hero already says it. The hero copy (pill, H1, paragraph) is centred again on every width. The rule is at the end of landing.css.

## Hero band redesign: the deck (2026-12-15)

The frosted band at the bottom of the hero was rebuilt as one composed bar in three parts:

- **Price ticket:** a cream card, the only light object in the hero, with a short yellow rule, "Starting from", the price in the display face and "per office / month + VAT".
- **Facts:** three equal columns divided by hairlines, each with a yellow line icon on top, a title in the display face and one muted line.
- **Calls:** Book a visit and Request a quote stacked at the same width.

At 700 to 1099px the ticket and the calls share the top row and the facts run below. Under 700px everything stacks, with the facts as rows. The markup is `.hx__deck` / `.hx__ticket` / `.hx__dfacts` / `.hx__dcta` in `tools/hero_merge.py`, and the CSS is the "Hero deck" block at the end of landing.css. EN + PT.

## Hero v3: calls up, docked info strip (2026-12-15)

From the user's idea, the two calls (Book a visit · Request a quote) now sit right under the hero description. The price and the three facts moved into a light strip docked to the bottom edge of the hero. The strip uses the page ground, has rounded top corners and no gap, so it reads as the start of the page. Its icons get their colour blocks back, the same icon language as the office cards right below. The strip sits flush on the hero edge at every width (checked at 1680, 1280, 1024, 768, 390 and 360). To make that work, `.sf-hero__top` is a flex column and the copy layer fills it. The CSS is the "Hero v3" block at the end of landing.css.

## Descriptions 18px (2026-12-15)

Every description paragraph on the landing is now 18px with line height 1.55, at every width. That covers the hero text, the offices lead, the office card lines, the team-space text, the What's included lead, the location lead and text, the community intro, the FAQ intro and answers, and the quote lead and text. Before, they ranged from 15 to 20px. Labels, captions, list items, fact lines, prices and testimonials are unchanged. The rule is at the end of landing.css.

## Hero strip v4: dark (2026-12-15)

The user found the light strip bad (a big white block under the film). The strip stays docked to the bottom edge of the hero, with the calls still under the description, but it is now a slim dark frosted bar. It has cream text, yellow line icons with no colour blocks, hairline dividers and a smaller price. The CSS is the "Hero strip v4" block at the end of landing.css.

## Hero facts centred, one line (2026-12-15)

Each fact in the hero strip is centred in its column, with the icon centred on its two lines. The "Services included" line was shortened so it fits on one line: EN "24/7 access · meeting room · phone booths", PT "Acesso 24/7 · sala de reunião · cabines". The on-site team is still mentioned in What's included. From 1000px up the line never wraps; below that it can wrap.

## Location: hairline removed (2026-12-15)

The hairline above "Campo de Ourique" in the location copy is gone. On desktop, the space from the lead ("A great location makes all the difference.") to that block is now 40px; it was about 76px with the line. On phones the map sits between them, as before.

## Location: equal space above and below (2026-12-15)

The Location section now has the same space above (from the What's included cards) as below (to the reviews section): 220px at 1680, 192px at 1280, 173px at 1024. Before, the space above was about 100px. This is set by a CSS margin on `#location`, `calc(var(--sec-gap) * 1.6 + 61px)`, measured so the two match. Phones are unchanged.

## Premium Team Space v2: tried, reverted (2026-12-15)

A photo-led dark redesign of the Team Space panel (two photos, big figures) was built and then reverted at the user's request. The panel is back to its previous green style, with the Hub 24 chip kept.

## Premium Team Space: photo slider (2026-12-15)

The Team Space photo is now a slider of five bright photos from the 2025 shoot (`team-space-1…5-*.webp`, same crop and grade as the office cards): IMG_7988, IMG_7998 (the window wall), IMG_6440, IMG_7991 and IMG_6678.

- **How it works:** native swipe (scroll-snap), plus a frosted pill with previous / next and a counter (1 / 5). The arrow keys work on the track. The buttons are 44px, and it respects reduced motion. The JS is at the end of landing.js.
- **Office cards changed:** IMG_6440, IMG_6678 and IMG_7991 show the same artwork wall as the Team Space photo, so they are very likely the Team Space area, not offices. Office 3 now uses the 2022 private-office photo (two people at a table, 260A9688), and Offices 3 + 4 uses the glass-walled office photo (glass-team-room). The alt text was updated in EN + PT.
- **To confirm with the client:** which photos show the Team Space and which show each office.

## Community: team quotes and client logos (2026-12-15)

The Community section on both offices landings (EN + PT), built by `hero_merge.community_v2`:

1. The Google rating card (4.9) stays at the top, next to the title, unchanged.
2. **Teams in our private offices:** a dark panel with a slider (arrows, counter, swipe, keyboard) for quotes from companies that use or have used the offices. It has three slots: two current teams and one former team. **Each slot currently holds a marked placeholder ("to confirm").** No quote has been invented. For each one the client must send the quote text, name, role, company, logo, and office/team size or years.
3. **Reviews on Google:** the same three Google reviews, now under their own label.
4. **Companies and teams who have worked from Resvés:** a grey row of 10 logos taken from the live site's "Clients & partners" strip. It includes only companies: MoonPay, Todoist, Studio Graphene, Vaimo, Equitybee, Hubble, Melon Optics, Welink, Photoweb and Sonder. Press (Time Out, NiT), events (TEDx, CreativeMornings, Made of Lisboa, Startup Guide) and cafés were left out. **To confirm (Q29):** that each of these companies really worked from Resvés and agrees to its logo being shown.

## FAQ for companies (2026-12-15)

The FAQ on both offices landings is rewritten for companies looking for an office, built by `hero_merge.faq_v2`. The accordion design is unchanged. There are 9 questions, in this order:
1. Availability and from when.
2. Contract terms.
3. Minimum commitment.
4. Deposit.
5. What's included.
6. Access.
7. Meeting room.
8. Move-in.
9. Visit first.

The intro now reads "Availability, terms and what's included: the answers teams ask for first."

All answers come from the client's two questionnaires and the offices table:
- Offices free from January 2027.
- No minimum stay.
- A deposit of two months' rent.
- Monthly payment, prices + VAT.
- 24/7 access.
- The included list confirmed by both A and B.
- Move-in after payment, when the office is free.

Office 4 is listed without its area because A and B disagree on it (45 vs 55 m²). Hub 2 is left out because its price is still open.

**To confirm** (marked on the page and left out of the FAQPage structured data):
- Notice period: 1 month (A) or 2 months (B). The page says one month.
- Electricity and heating in the included list: A and B differ.
- Meeting room "up to 3 hours a day per office, subject to availability" (Q8): both questionnaires say so, but the client hasn't cleared it for the page.

The FAQPage JSON-LD carries only the six confirmed answers.

## One name per office: Hub + capacity (2026-12-15)

The Hub naming proposal is now the only name on both offices landings. "Office 1 / 3 / 4 / 3 + 4" is gone from the cards, the FAQ, the visit and quote forms, the alt texts and the JSON-LD. The renaming is done by `hero_merge.hub_names`, which runs again just before each page is written.

| Name on the page | Office | Area | People |
| --- | --- | --- | --- |
| Hub 6 | Office 1 | 17 m² | 6 |
| Hub 8 | Office 3 | 30 m² | 8 |
| Hub 12 | Office 4 | 40 m² | 12 |
| Hub 20 | Offices 3 + 4 | 70 m² | 20 |
| Hub 24 | Premium Team Space | ~90 m² | 24 |

The chip on the photo is smaller and holds only "Hub 6" etc. Form requests now arrive with the Hub name, so Resvés needs this table to know which office was asked for. The FAQ availability answer is corrected to the client's final areas (30 and 40 m²; it had said 25 m²).

## Section heads enter as one wave (2026-12-15)

The user asked for one rule across the whole site. In every section the top title, the main title and the description now load in that order: a short beat apart, each with a soft fade and rise, the title moving the most. Before, each section had its own entrance, or none (offices, Location), and some heads had several entrances stacked. Details are in docs/MOTION_SYSTEM.md (v900).

### Correction (2026-12-15, user): team quotes and logos are their own section

- **Community** is back to how it was: title, Google rating card, and the three Google reviews.
- **New section "In good company"** (`#teams`, linen tone) sits right after Community.
  - It has the standard centred head: eyebrow "Teams in our private offices", title, and the description "Companies and teams who work, or have worked, from their own office at Resvés." In PT: "Em boa companhia".
  - Below the head is one light quote card in the style of the review cards (`--color-raised`, 24px radius, the same shadow and yellow quote mark), with the site's round outline nav buttons and a counter.
  - Below that is the logo grid: 5 columns, 2 on phones.
- **No dark panel.** The placeholders and "to confirm" notes from the earlier entry still apply.
- (later, same day) The logos are now a carousel that plays on its own: one row loops slowly, the edges fade, it pauses on hover, and with reduced motion it becomes a still wrapped row. The "Companies and teams who have worked from Resvés" line above the logos is gone (it is kept as the list's accessible name). The row sits closer to the quote card, so card, arrows and logos fit on one screen.
- (later, same day, user) The FAQ is cut to fit one screen: 5 questions + "visit first". Minimum stay and deposit now live in "What are the contract terms, minimum stay and deposit?"; move-in is in the availability answer. Nothing was lost, and the to-confirm marks stay as they were.
- (later, same day, user) The team quotes are no longer a slider. All three show at once in an editorial layout: a large featured card on the left (current team), two cards stacked on the right (second team, former team), stacked in one column below 900px. Same light card family as the reviews, with a hover lift. On phones and tablets, the gap between the What's included lead and its first box is smaller (~150 → ~85–95px).

### Reviews: one section (2026-12-15, user)

Community and "In good company" are merged into one section (`#community`, sage tone), built by `hero_merge.community_v2`.

- **Head:** eyebrow "Reviews · Members and teams" and title "What our members and **teams** say". The description reads "Reviews from our members on Google, and from companies who work, or have worked, from their own office at Resvés." The Google rating card (4.9, stars, G) sits beside it, and on phones it becomes a row under the copy. PT is formal: "O que dizem os nossos membros e equipas".
- **One slider of 6 cards:** the 3 Google reviews and the 3 company-quote slots, alternating, all in the same light card. It shows 3 cards on desktop, 2 on tablet and one plus a peek on phones. It moves on by itself (one card every 5 s, back to the start after the last) and pauses on hover, on focus, off screen and in a hidden tab. It also has prev/next buttons, swipe and the arrow keys. With reduced motion it doesn't autoplay.
- **The logo strip** runs under the slider.
- The company quotes are still placeholders marked "to confirm".

## §9 CTAs, forms and conversion (2026-12-15)

The changes below are built by `tools/cta_v2.py`, which runs last in stage.py on the two offices landings, plus landing.css and landing.js.

**One CTA system**
- **Book a visit** is the primary action: the yellow filled button everywhere (header, hero, every office card, Hub 24, the FAQ, the phone bar and the visit form's submit). The office cards' button was green before; the FAQ had a text link.
- **Request a quote** is the secondary action: the outline button everywhere (hero, every office card, Hub 24). The cards had a text link before. Its own form's submit is the filled button.
- The submit labels now use the same words: "Book a visit" and "Request a quote". Before, they were "Book my visit" and "Get my quote". PT: "Marque uma visita" and "Peça uma proposta".

**Campaign forms**, the same in the visit pop-up, the quote pop-up and the quote section:
- Field order: which space (the Hub options with capacity and area, plus "Hub 24 · Premium Team Space" and "Not sure yet"), then team size (ranges matched to the Hubs), then move-in.
- Move-in is a range (as soon as possible, within a month, in 1–3 months, in 3–6 months, just exploring), not a date picker.
- The visit form adds the visit day and time; the quote form adds company (optional).
- Then name, email and phone (optional).
- The free-text box is gone.
- No Day Pass, virtual office or desk options.
- A card's button opens the pop-up with that Hub already chosen.

**Phones**
- One bottom bar: the price, a WhatsApp button and Book a visit.
- The floating WhatsApp button is gone on phones, so nothing floats over the content. It stays on desktop.
- The header slides away while scrolling down and comes back on scroll up (never with the menu open).
- At most one bar plus the bottom bar is on screen.

**Footer banner**: the "Your next chapter starts here" invitation is removed on the offices landings only, because it repeated the quote section above it. The footer itself stays, and the main site keeps the banner.
- (later, same day, user) The reviews section is more compact. Cards have smaller padding and text, and the stars sit on the name row; the gaps and the nav are tighter, and the logos are a little smaller. Head, cards, nav and logos now fit one screen: 663px at 1680×880, 687px at 1440×900 and 648px at 1366×768.

## EN/PT and desktop/mobile consistency, PT "tu", final copy (2026-12-15)

- **PT register:** the offices landing now addresses the reader as "tu", in the friendly and informal tone of the live site (a tua equipa, Marca uma visita, Pede uma proposta, Fala connosco, Indica/Escolhe/Aceita in the forms). This replaces the 2026-12-01 formal decision for this landing only. The other PT pages are still formal; extending "tu" to them is the next decision.
- **Natural European Portuguese:** literal phrasings are rewritten. Examples: "Encontremos um novo espaço para a sua equipa" → "Vamos encontrar a nova casa da tua equipa"; "Layout adaptável" → "Disposição flexível"; "sala de reunião" → "sala de reuniões"; "Lisboa central · Fácil acesso" → "Centro de Lisboa · Bons acessos". The brand is always "o Resvés" (before, "a Resvés" was mixed in).
- **Shorter EN + PT:** the hero paragraph, office card lines, team-space text, FAQ answers, the reviews line and the form messages are shorter.
- **Parity:** EN and PT have the same structure: 248 text elements, in the same order. Desktop and mobile now carry the same content. Two lines appeared on only one width, the "Looking forward to welcoming you" sign-off (desktop) and the extra "What's included" line (phones); both are gone.
- **For review:** docs/COPY_OFFICES_2026-12.md is the full final copy, EN | PT side by side and section by section, for working through the text together.
- **Mechanics:** the generator dictionaries (hero_merge, landing_v2, cta_v2) hold their own copy. `tools/copy_v3.py` covers the older steps; each replacement must hit, or the build stops.

## Final call, new: "Visit before you decide" (2026-12-15)

The landing has a final CTA again (`#visit-us`, built by `cta_v2.visit_cta`, last section before the footer). It doesn't repeat the quote form above it. It sells the in-person visit, which is the campaign's goal.

- **Photo:** the 2025 reception photo (IMG_6530: the team at the front desk, with the "First time" poster), 4:5 crop, same grading as the other photos, in the site's box with rounded corners (no full bleed). It is not used anywhere else on the page.
- **Copy:** eyebrow "Visit before you decide"; title "Come and **see it** for yourself."; then one line on walking the offices, the light and the shared spaces with the team.
- **Three practical rows:**
  - **When:** Monday to Friday, 10:00–13:00 or 14:00–17:00 (the visit form's slots).
  - **Where:** Rua Saraiva de Carvalho 1C, Campo de Ourique.
  - **Getting here:** 5 min walk from Rato metro, parking nearby.
- **Buttons:** Book a visit (primary, opens the visit pop-up) and Get directions (Google Maps).
- **PT ("tu"):** "Visita antes de decidir · Vem conhecer o espaço."
- **Layout:** photo beside the copy on desktop; photo above on phones (4:3).
- **Build fix:** stage.py now also collects the files that the late steps add, so new images are published.

## Google Ads readiness (2026-12-15)

The tracking now separates real leads from the rest: every event carries `interaction_type` (lead · contact · engagement), and a lead also fires GA4's `generate_lead`. New events: `cta_click`, `form_start` and `form_error`. The latest ad click in a session is also stored. The whole lead path was tested end to end on a test build with a mock endpoint (EN visit pop-up and PT quote section), along with the consent order. Speed fixes landed for phones. Setup guide and launch checklist: docs/ADS_LAUNCH.md.

### Correction (2026-12-15, user): the final CTA is the footer banner, re-themed

The user meant the site's footer banner ("Your next chapter starts here"), not a new section. On the offices landings the banner is back, in the same design, with the landing's own photo and content (`cta_v2.fe_invite`). The separate `#visit-us` section and its styles are removed.

- **Photo:** the 2025 reception photo (IMG_6530), as a wide 3:2 crop with the same grading, at 800/1600/2400px. It replaces the lounge photo.
- **Content:**
  - Eyebrow: "Visit before you decide · Campo de Ourique, Lisbon".
  - Title: "Come and **see it** for yourself."
  - Line: "Visits Monday to Friday, mornings or afternoons. Rua Saraiva de Carvalho 1C, a 5-minute walk from Rato."
  - Buttons: Book a visit (primary) and Get directions.
  - PT ("tu"): "Visita antes de decidir · Vem conhecer o espaço", with Marca uma visita and Ver o caminho.
- **The rest of the site** keeps the original banner.
- (later, same day, user) The Premium Team Space photo slider now plays on its own: one photo every 4.5 s, back to the first after the last. It pauses on hover, on focus, off screen and in a hidden tab; a click or swipe restarts the timer; no autoplay with reduced motion.
- (later, same day, user) The office cards' two buttons sit on one line when the card has room (container query: card content ≥ 320px, compact padding). That covers 1680px and wider, and the two-column tablet layout, in EN and PT alike. Narrower cards (1366–1440px with four columns, and phones) keep them stacked, because they don't fit there.

### Polish round (2026-12-15, user)

- **Office card icons** (area, people): the same sage circle behind them as the What's included icons, replacing the slanted colour block.
- **Review card hover:** fixed. The generic entrance system (`m-auto`) had attached to the review cards and the rating card and fought the hover; the Reviews section is now excluded from it. The row also has room for the lift and the shadow, which were clipped before.
- **Quote title:** "Let's find your team / **a new home.**", with the second line on its own line. PT: "Vamos encontrar a nova casa / da tua equipa."
- **One white box:**
  - These match the What's included box: the office cards (the Combined card loses its green border), the review cards and rating card (were cream), the map card and the quote form. All are white, with 28px corners, no border and the same two-layer soft shadow.
  - Cards lift 4px with the deeper shadow on hover.
  - Three exceptions: the form stays still, the map card stays still (it is positioned with a transform) and the FAQ rows keep their pill shape.
- **Section titles:** every one now has a keyword in the accent colour. The offices title was the only one without: "The right **space** for your team" / "O **espaço** certo para a tua equipa".
- (later, same day, user) The office cards have more air. Text now sits 24px from the card edge on every side (was 20px, and 12px at the bottom), with 12px between rows (was 8px). The line under the price is 16px (was 18px). Button text on the one-line row is 12px, so EN and PT still fit side by side at 1680px and wider and on tablets.
- (2026-12-16, user) Hub 24 · Premium Team Space is no longer a big green slab. It is now the site's white box: the same 28px corners and shadow as every card, with ink text. Colour stays in small accents: grey tag pills, "Team **Space**" in the accent colour, soft stat tiles, ticks with a sage circle, Book a visit in yellow and Request a quote as an outline button. The What's included description also sits closer to its boxes on wide screens (68 → 32px).

## Full check against the client's 12 points, then fixes (2026-12-16)

- **Section order (brief §2):** Reviews/community now come before Location: hero → offices + Hub 24 → What's included → reviews and community → Location → FAQ → quote form → banner.
- **Nothing to wait for (§1):** no intro preloader on the offices landings.
- **More compact (§1):** the gap between sections is now 48px on desktop and 40px on phones. landing.js evens out the visible gap from `--sec-gap`; it was ≈88px. The desktop page is ~300px shorter.
- **One included list (§6, §8):** the What's included boxes now match the FAQ and hold confirmed items only:
  - "Electricity and heating" (to confirm, same as the FAQ), "Cleaning", "Free coffee and tea", "Printing".
  - "Free to decorate your way" replaces "Flexible layout"; "No supplier contracts" replaces "Local partner perks"; "An international community" replaces "An international network".
  - The FAQ answer adds coffee and tea.
  - The What's included description is now the all-inclusive line: "One monthly price, nothing to set up or manage." (PT: "Um único preço mensal, nada para montar ou gerir.")
- **Identity and community (§7):** the reviews section has a community strip: the tagline "Work independently, **not alone.**" with one line on events, workshops and the international community, and four real photos (a 2022 workshop, the street lunch, a member at the desks, an evening event). On phones the photos scroll sideways.
- **Quote title:** the descenders are no longer clipped.
- (later, 2026-12-16, user: "too tight") Section rhythm back up to 72px on desktop and 56px on phones (between the old ≈88px and the 48px of the compact pass).
- (2026-12-16, user) Location is back to copy · map · photo: the arched photo on the right again, three equal columns kept. Phones are unchanged.
- (2026-12-16, user) Hero title a little larger: 84 → 96px at 1680, 77 → 88px at 1440, 31 → 36px on phones. EN and PT fit at every width.
- (2026-12-16, user) The hero title is no longer a rectangle: line 2 runs longer than line 1. "in the heart of" is at 0.55em and "Lisbon" at 1.14em (EN, +21%); PT has its own proportions ("Escritórios privados" 0.82em, "no coração de" 0.6em, "Lisboa" 1.24em, +14%).

### Hero, UI pass (2026-12-16, user; the Google rating in the hero was not wanted)
- **The space in colour:** the video slides lost their `grayscale(0.85)` filter, which had made the space grey and muddy. The shade now darkens only behind the copy (a soft oval) and under the band. Phones use a top-to-bottom shade.
- **Availability next to the location pill:** "● Available from January 2027" (PT "Disponível a partir de janeiro de 2027").
- **Band readability:** the small lines went from 12px to 14px and are brighter. The first fact is now "Teams of 6 to 24 · Offices for 6–20 · team space for 24" (PT "Equipas de 6 a 24 · Escritórios para 6–20 · espaço de equipa para 24").
- **Copy position:** the copy sits lower, nearer the band, on desktop (≥900px wide and ≥700px tall), so more of the space shows above the title.
- **Pause button:** the video's pause button is visible again (it was `display: none`; WCAG 2.2.2). It sits bottom right above the band on desktop and top right on phones.
- **Title:** centred line by line. The text column is a little wider (60rem), so the PT title stays centred.

### Hero v5 — tried, then reverted (2026-12-16, user preferred the version before)
- **Price:** the dark price box is gone. The price is now a yellow round **sticker** (dashed inner ring, tilted 9°) pinned to the open corner beside the end of "Private offices", like a price tag on a shop window: "Starting from €1,100 per office / month + VAT". It pops in once (reduced motion: no motion). On phones it sits centred under the title, smaller.
- **Facts:** the three facts float in an **open row** on the video, under one hairline, with icons in small frosted circles and white text (no box, no blur panel). On phones they form a short list.
- **Pause button:** removed, on request. Accessibility note: WCAG 2.2.2 asks for a pause control on video that plays longer than 5 s.
- Reverted on request: the price box at the bottom is back with the earlier UI-pass improvements (colour video, availability chip, 14px lines, copy lower, pause button visible). The sticker and the open row are removed.
- (2026-12-16, user) The two pills above the title (location, availability) moved into the price box as a thin header row, like a listing card: pin + "Campo de Ourique, Lisbon · 5 min from Rato" on the left, the yellow dot + "Available from January 2027" on the right, a hairline under it. On phones they stack. The pause button is hidden again, on request.
- (2026-12-16, user) Hero title a little smaller: 96 → 80px at 1680, 88 → 75px at 1440, 36 → 32px on phones. The stepped shape is kept (line 2 still longer).
- (2026-12-16, user) The community strip is its own section (`#life`, right after the reviews, the normal section gap above it). The tagline is its title (h2), the photos sit level (no stagger), and the client-logo strip runs right under the photos, in the same column and at the same width. Phones keep the order: tagline, photos, logos.

### Reviews v3: one clear split (2026-12-16, user: "messy, two styles mixed")
Instead of Google reviews and company quotes alternating in one slider (two card styles, plus a rating card floating in the head), the section now has two zones, both the page's white box (28px, the same shadow) and the same height:
- **Left (7/12), "Teams in our private offices":** one big company quote at a time (slider: arrows, swipe, keys, autoplay), with the company logo, name and role and the office tag underneath.
- **Right (5/12), the Google proof:** the 4.9 with the stars and "Google rating" on top, then the three member reviews as one list (stars, the text cut at 3 lines, the name), separated by hairlines.
- Stacked on tablets and phones: companies first, then Google.
- (2026-12-16, user) The hero price block is wider and lower: two lines, "STARTING FROM" on top and "€1,100" with "per office / month + VAT" beside it (on one line from 1200px). Height 89 → about 60px.
- (2026-12-16, user) Reviews v3 made compact: smaller padding and quote size, Google reviews cut at 2 lines, a smaller score. The whole section (head + both boxes) is 646px, so it fits one screen even at 1366×768 (was 800px). Home hero: the "4.9 on Google" fact no longer shows a stray bullet dot.
- (2026-12-16, user) Reviews: the Google box is now on the left and the companies on the right, on the same 4/12 · 8/12 columns and gap as the community section below, so both line up exactly. Spacing a little looser again: section 709px, still one screen.
- (2026-12-16, user) Hero copy (title, line, buttons) sits exactly in the middle of the hero on desktops with room (width ≥1200px, height ≥760px). Shorter screens and tablets keep the earlier layout, so it never meets the price box.
- (2026-12-16, user) Hero price box polished: all four corners round (it floats above the hero edge), the price lines up with the header row, all columns are the same height so the dividers match, the space either side of each divider is even, the location is no longer bold, and the feature lines stay on one line from 1500px (PT from 1600px).

### Hub 24, signposted and redesigned (2026-12-16, user)
- **A signpost in the offices section:** next to the "Free from January 2027" badge, a pill link "UP TO 24 · Premium Team Space below ↓" (PT "ATÉ 24 · Premium Team Space mais abaixo") scrolls to the box (`#team-space`). A visitor looking at the four offices sees straight away that a bigger option exists.
- **The Hub 24 box, v2.** It keeps the same white box family, but is cleaner and more distinctive:
  - A bigger photo (7/12), with a yellow "Premium" chip beside "Hub 24".
  - A **gallery strip** of the five photos under it. Clicking a thumbnail shows that photo, and the active one has a yellow ring. It replaces the dark arrow pill on the photo; autoplay is kept.
  - One eyebrow line, "● Upper floor · By the entrance · One company or team", in place of three grey pills.
  - One clean **spec row** with hairline dividers (~90 m² | 24 people | 3 tables) in place of three beige tiles.
  - The ticks, then the price and the two buttons.
- (2026-12-16, user) Less space between the reviews and the community section (~64px; landing.js lets a section ask for the small gap with data-gap="small"). The four community photos now come in one after another (120ms apart) as the row reaches the screen: each rises, unmasks from below and settles from a slight zoom. It plays once; with reduced motion nothing is hidden.
- (2026-12-16, user) The FAQ sits in a box with a soft linen ground (not dark), at the page container width, so it lines up with the boxes above. Inside it uses the same 4/12 · 8/12 columns: the head on the left, which stays in view while answers open, and the accordion with its white pill rows on the right. Under the head: "Still have a question? Chat with us on WhatsApp →" (PT "Ainda tens dúvidas? Fala connosco no WhatsApp"). Stacked on phones.
- (2026-12-16, user) Hub 24 box: the photo column is 50% (box ~750 → 601px tall). The line above it is now a mini-heading: a yellow "UP TO 24 PEOPLE" tag on a full-width hairline, then the display title "Need a **whole area** for your team?" (PT "Precisas de uma **área inteira** para a tua equipa?").
- (2026-12-16, user) The FAQ is out of the box again (no ground, no inset). Its two columns run edge to edge of the page container, level with the header: the head starts at the logo and the list ends at the Book a visit button.
- (2026-12-16, user) Hub 24 divider chip ("Up to 24 people" / "Até 24 pessoas") is now the brand green with white text instead of yellow. It uses the darker green (brand green mixed 70% with ink, the same mix the site uses elsewhere) because white on the plain brand green is too low-contrast at this size.
- (2026-12-16, user) Offices head: the status ("Free from January 2027 · coworking areas included") and the Team Space link no longer share a style or a row. The status stays a quiet pill. The link sits on its own line below as a text link: "UP TO 24" in green, then "Premium Team Space below ↓", with a yellow underline. On phones, landing.js now counts .ofx__teaser as one block, so the first office card no longer slides up over the link.
- (2026-12-16, user) The hero key-facts box (price, location, availability, 3 facts) has moved OUT of the hero video. It now hangs from the hero bottom edge as a light ticket: flush top, rounded bottom, a linen price stub with a dashed perforation and a notch, a white body with a green availability chip and three facts with linen icon tiles. It is built by tools/hero_deck.py (fresh hk__* classes, the same data-acf fields) and hooked in stage.py after copy_v3. Tablet: the stub runs as one row above the facts. Phone: everything stacks. Checked at 390 / 1024 / 1440 / 1680, EN + PT, with no horizontal scroll.
- (2026-12-16, user) The "Up to 24 · Premium Team Space below ↓" link moved from the offices head to under the office cards (p.ofx__more, centred, 32px below the cards). The head now has only the status pill.

## Content & UX pass, whole offices page (2026-12-16, user brief)

The brief: work through the whole page as one journey (content, structure, conversion), without visual redesign.

- **Hero video.** Three of the four clips showed private offices. `hero-workspace` showed open-plan coworking desks. It is replaced by the new `hero-office-team`, cut from `media-from-site/video/RESVES-LastVersion.mp4` at 37.28–39.20 s: a team at work inside a private office (headset, desks), then a wide view of an occupied office through its door. The clip is 1280×720 plus a 640 version for phones and a webp poster, slowed to 0.85. The clip order is now door → office team → office desks → numbered offices. `hero-workspace` is kept in `pages/img/hero` (unused on this page).
- **Offices head.** The lead "Room to focus. Space to grow." is replaced with facts: "Four options, all free from January 2027. The price covers your office, the shared spaces and the services." (PT "Quatro opções, todas livres…").
- **Terms row.** The head pill now shows the contract terms that were only inside the FAQ: "Paid monthly · No minimum stay · 2 months' deposit · 1 month's notice". The notice period keeps its "to confirm" mark. "Coworking areas included" is no longer repeated here; the lead covers it.
- **Team Space link.** It reads "Hub 24 · Premium Team Space below", no longer "Up to 24", which the divider right under it repeated.
- **Location.** The lead "A great location makes all the difference." became "A neighbourhood your team will enjoy coming to every day." (PT "Um bairro aonde a tua equipa vai gostar de vir todos os dias."). The paragraph no longer repeats "cafés, restaurants and green spaces", which the points below already list.
- **Kept on purpose.** The section order is the client's (hero → offices → Team Space → included → reviews → community → location → FAQ → quote). The company-quote slots stay marked "to confirm" until the client sends real quotes.
- **Checked.** Office-specific CTAs keep their office: card quote → quote form, card visit → visit pop-up, Team Space quote → Hub 24 (EN + PT). The new clip loads in the hero rotation. There are no formal PT forms addressing the reader. There is no horizontal scroll at 390 / 1024 / 1440.
- (2026-12-16, user) The footer visit-invite title ("Come and see it for yourself.") is now the same size as the hero title, clamp(2rem, 0.9rem + 4.2vw, 5rem), with line-height 0.98: 80px at 1680, 57px at 1024 and 32px on phones, EN + PT.

## Hero motion, title size, content check against the client's email (2026-12-16, user)

- **Hero motion = homepage, quicker.** The hero copy now enters the way it does on the homepage: the title rises (hr-rise), the description comes in word by word (span.sw, sw-in), and the calls rise last (fx-rise). Every timing is ~35–50% shorter. Measured from is-ready:
  - title fully in by ~0.3 s (home ~0.5 s);
  - description words 0.25–1.0 s (home 0.7–2.0 s);
  - buttons by ~0.7 s (home ~1.0 s).

  The words are split in tools/hero_deck.py. Reduced motion: nothing is hidden.
- **Hero title.** Slightly bigger, clamp(2.125rem, 0.95rem + 4.45vw, 5.3rem): 85px at 1680 (was 80), 76 at 1366, 34 on phones. The footer invite title follows the same size, as the user asked earlier.
- **PT hero clip fix.** The PT page has its own hero markup (pages/pt/escritorios-privados.html). It still played hero-workspace; it now plays hero-office-team too. EN and PT now use the same four clips.
- **Content check against the client's 12-point email.**
  - The office table matches exactly: 17/6/€1,100 · 30/8/€1,450 · 40/12/€1,650 · 70/20/€3,100.
  - The Premium Team Space matches every listed feature.
  - The hero covers the six "immediately understand" items.
  - The FAQ covers all seven requested topics.
  - CTAs are Book a visit (primary) and Request a quote (secondary).
  - The tagline is kept. The PT landing uses "tu".
  - EN and PT have the same elements (sections, cards, FAQ, included list, reviews, forms).
- **Fix from the check.** §4 asks each office card to show its availability. Every card now has "Available from January 2027" (PT "Disponível a partir de janeiro de 2027"). The head lead no longer repeats it: it is now "Four options to compare. The price covers your office, the shared spaces and the services."
- **Still differs from the email, by user decision.** The final banner after the form: the client called it slightly redundant on the landing, but the user kept it as a visit invitation.

## Visual pass: hero + info panel as one composition, placeholder quotes removed (2026-12-16, user brief)

- **Hero film height.** The film is now 100svh − 76px on desktop (min 560px) and 100svh − 120px on phones. The info panel floats over its bottom edge: 64px over on desktop, 56 on tablet, 40 on phones. The whole panel sits in the first viewport at 1280×720 (580–709), 1366×768 (628–758), 1440×900 (760–891) and 1920×1080 (940–1073). On phones, the price and availability show in the first screen.
- **Hero copy.** The copy is centred in the visible film between the header and the panel. The shade is retuned: lighter at the bottom now that the panel covers it, with the same top and centre darkening for the header and the title.
- **Info panel (tools/hero_deck.py, .hq).** It replaces the beige/white ticket (.hk, no longer built). It is one white surface with a 20px radius and a soft shadow.
  - The price leads on a faint linen tint: "Starting from", €1,100 in the display face, "per office / month + VAT", then availability in green.
  - Four secondary facts sit in quiet columns with hairline separators and small muted line icons (no tiles, no colour fills): team sizes, move-in ready, services included, and location (Campo de Ourique, Lisbon · 5 min from Rato).
  - Tablet: the price is one row and the facts are 2×2. Phone: the price is stacked and the facts are 2×2, at smaller sizes.
- **Testimonials.**
  - The placeholder company quotes are no longer built. `TEAM_QUOTES_LIVE = False` in hero_merge.py; set it to True when real quotes (with consent) arrive.
  - The head now speaks of members only: "Reviews · Google / What our members say / Reviews from people who work at Resvés, on Google."
  - The Google box takes the full row: the score on the left and the three reviews side by side.
- **Checked.** There are no JS errors (EN/PT, 1440 and 390) and no horizontal scroll at 1280 / 390 / 360. Anchor jumps (#team-space, #quote, #faq, #community, #location) land with the heading clear of the sticky header.
- (2026-12-16, user) Three changes:
  - The footer invite title is a bit smaller and no longer tied to the hero size: clamp(1.875rem, 0.9rem + 3.4vw, 4.25rem), 68px at 1680 (was 85).
  - The terms pill in the offices head ("Paid monthly · No minimum stay · 2 months' deposit · 1 month's notice") is removed. It was not essential: the same terms stay in the FAQ answer on contract terms.
  - The "Up to 24 people" divider chip now uses the plain brand green (--color-brand-green) with white text, the same pairing as the green combined column elsewhere on the site.
- (2026-12-16, user: "the panel's design is poor") **Hero key-facts panel v3.**
  - **Availability and location** moved out of the panel into two small cream tabs that sit on the film, just above the panel. They are status, not specs.
  - **The panel** is a single calm white row, about 108px tall on desktop (was ~130 with empty space under the facts):
    - the price leads: green eyebrow, display figure, per-month line;
    - after a hairline come three facts (team sizes, move-in ready, services) with the site's own tinted line icons;
    - everything is centred on one axis, with short separators instead of full-height column borders;
    - there is no tinted price block and no equal "spreadsheet" columns.
  - **Tablet:** the price is one row above the three facts. **Phone:** a stacked list.
  - **Checked:**
    - the panel sits in the first viewport at 1280×720 (588–695), 1366×768 (636–743), 1440×900 (768–876) and 1920×1080 (948–1060);
    - the hero copy never meets the tabs (it gets bottom padding on tablet and short screens);
    - EN + PT, no JS errors, no horizontal scroll.
- (2026-12-16, user) Availability and location moved from the tabs above the panel into the hero copy, as a two-item list under the description.
  - It is text on the film, not pills: a green live dot with "Available from January 2027", a short hairline, then a yellow pin with "Campo de Ourique, Lisbon · 5 min from Rato".
  - The two items stack on phones.
  - In the entrance motion it comes in after the description words and before the buttons (380 ms; buttons now 480 ms).
  - The panel and the copy centre no longer reserve room for the tabs.
  - The panel is still in the first viewport at 1280×720 → 1920×1080. No collisions at 1024 / 390 / 360; EN + PT.
- (2026-12-16, user) The hero key-facts panel now speaks the All-inclusive boxes' language:
  - the same white card, 28px radius (24 on phones) and the same soft shadow, plus one deeper layer for the film edge;
  - the same small letter-spaced kicker in the muted text colour, with a yellow dot (like the boxes' header dots);
  - the same 44px line icons with the tinted circle behind (c1 yellow / c3 green / c2 sand, as boxes 1–3);
  - the same hairline colour (green-950 at 13%).

  The panel is still in the first viewport at 1280×720 (588–709), 1366×768 (636–757) and 1440×900 (768–890); EN + PT; no horizontal scroll.
- (2026-12-16, user: "I don't like the card naming and labels") The office cards no longer have chips on the photo ("HUB 6" pill, green "COMBINED" pill). The photos are clean. The card body opens with:
  - a kicker in the site's eyebrow style, saying what the space is: "Private office" with a yellow dot, or, on the combined card, "Hubs 8 + 12 joined" with a green dot (PT "Escritório privado" / "Hubs 8 + 12 juntos");
  - the name as a real h3 in the site's title language: "Hub" in ink and the number in the terracotta highlight (like "The right space").

  The form and CTA hooks (data-plan / data-office) are unchanged.
- (2026-12-16, user: "still jumbled") The hero panel was calmed:
  - **Price:** stacked, the figure over its per-month line; no dot on the kicker.
  - **Facts:** an even 3-column grid instead of space-around. Each cell is left-aligned with the same inset, the titles sit on one line, and the same hairline runs between every column.
  - **Icons:** smaller (34px, tint circle 20px), so the text leads.
  - **Fit:** the film is shortened a little more on desktop (--hq-below 96px), so the slightly taller panel still fits the first viewport: 1280×720 → 564–705, 1366×768 → 612–754, 1440×900 → 744–886, 1920×1080 → 924–1071; EN + PT.
- (2026-12-16, user) Two layout changes:
  - **Community strip (#life):** the columns are swapped on desktop. The photos and the logo marquee are on the left (2/3) and the "Work independently, not alone." tagline is on the right (1/3). Phones keep text first.
  - **FAQ:** centred again, as before. The head (eyebrow, title on one line, intro, WhatsApp line) is centred on top, no longer sticky, and the questions sit below in one centred 60rem column.
- (2026-12-16, user: "I wanted it bigger, at the page's scale, with less empty space, not smaller") The hero panel was scaled up to the page's own type:
  - price figure: clamp(2.5rem, …, 3.5rem), about 52px at 1440;
  - fact titles: about 21px (the All-inclusive box-title scale);
  - sub-lines: 15px (body size);
  - kicker: 12px;
  - icons: back to the boxes' 44px with a 27px tint;
  - tighter, even inner padding.

  The film is a touch shorter at ≥1600px so the panel still fits: 1280×720 → 564–710, 1366×768 → 612–759, 1440×900 → 744–892, 1920×1080 → 908–1064; EN + PT.
- (2026-12-16, user) The "Up to 24 people" chip and its full-width rule above the Team Space heading are removed. "Need a whole area for your team?" now stands on its own, 28px below the Team Space link on phones.
- (2026-12-16, user) Hero panel price column is wider (~350px at 1440) and reads on two lines: the kicker, then the figure with "per office / month + VAT" beside it on its baseline. The panel is now 125px tall and fits the first viewport at 1280×720 → 1920×1080; EN + PT.
- (2026-12-16, user) Office cards: the name ("Hub 20") and the kicker ("Hubs 8 + 12 joined" / "Private office") now share one row, the name left and the kicker right, on one baseline. The Team Space link drops "Hub 24" and now reads "Premium Team Space below ↓". It jumps to the "Need a whole area for your team?" heading (#whole-area, scroll-margin 110px), which lands just under the sticky header (tested at 1440 and 390).
- (2026-12-16, user) Premium Team Space: the "Hub 24" and "Premium" chips are removed from the photo. The name moves into the eyebrow ("HUB 24 · Upper floor · By the entrance · One company or team", with Hub 24 in terracotta), so it still matches the "Hub 24" option in the forms; "Premium" stays in the title.
- (2026-12-16, user) The FAQ "Still have a question? Chat with us on WhatsApp" line is removed (cta_v2.py). The floating WhatsApp button and the WhatsApp contacts in the quote section remain.
- (2026-12-16, user) Community strip (#life): the "Work independently, not alone." heading and its line now use exactly the reviews head sizes above (title var(--fs-hm): 51px at 1440, 44 at 1024, 32 on phones; lead 18px / 1.55); EN + PT.
- (2026-12-16, user) The hero is a little taller: --hq-below is 86px at ≥1200 and 80px at ≥1600 (was 96/112). The panel now ends 12–22px above the viewport bottom: 1680×880 → 16, 1440×900 → 21, 1366×768 → 22, 1920×1080 → 12 (PT 1280×720 → 1, its facts wrap to 3 lines); EN + PT.
- (2026-12-16, user) Office card spec row (m² · people): it now has the same hairline above as below (12px inset), and the people figure is pushed flush to the card's right edge; EN + PT, desktop + phone.
- (2026-12-16, user) Office card name a touch smaller (clamp 1.375–1.625rem, about 26px at 1440 and 22 on phones, was ~28) and vertically centred with the kicker on one axis.
- (2026-12-16, user) Office cards: price, availability and description now sit at one even visible step (about 22px of white between the letters of each line, measured on the rendered page). The one-line rows have line-height 1 and small margins, so the space is not set by the line boxes. EN + PT, desktop + phone; accents and descenders move it by ±2px.
- (2026-12-16, user: "much more creative and better") **Reviews v4**, with no outer box.
  - **Left:** the rating as an editorial figure: a display "4.9" (~100px at 1440), larger stars, the Google mark, and a new link "See all reviews on Google ↗" (PT "Ver todas as avaliações no Google"). The link points to the Resvés Google Maps listing already used on the site.
  - **Right:** three quote cards in the page's card language (white, 28px radius, the boxes' shadow).
    - Each card opens with a large terracotta quote mark; the inline quote characters are stripped from the text.
    - The words get room: 6 lines at 16px / 1.6.
    - Stars and "Google review" follow, and the reviewer sits at the foot over a hairline, with an initials disc tinted c1 / c3 / c2.
    - The middle card sits 32px lower, so the row reads as notes, not a table.
  - **Below 1000px:** the rating sits in a row, the cards scroll sideways with snap (~82% width each), and the link comes last. No horizontal page scroll; EN + PT.
- (2026-12-16, user) Quote section contacts (WhatsApp, phone, email) are stacked one under another at one width: 17rem (272px) on desktop and full width on phones. Contents are left-aligned; EN + PT.
- (2026-12-16, user) **Reviews v5.**
  - The cards stand level (no stagger).
  - Everything that is not a review moved into the left column: eyebrow, title, line, the rating and the Google button (the section's top head is no longer built while TEAM_QUOTES_LIVE is False).
  - The rating has its own linen box: the big 4.9, a hairline, then the stars and the Google mark.
  - "See all reviews on Google ↗" is now a real outline button like the page's other secondary buttons; it is an external link that opens in a new tab.
  - Below 1200px the head runs full width, the rating box and button share a row, and the three cards sit in a row. Below 768px everything stacks and the cards swipe.
  - No overflow at 1440 / 1024 / 768 / 390 / 360; EN + PT.
- (2026-12-16, user) Quote contacts: the width is now the longest button's (the email, 222px at 1440) instead of 17rem, with more inner air (24px right / 14px left, 12px icon gap, 48px tall). Phones stay full width.
- (2026-12-16, user) Footer (all lp pages, home included): from 1100px it has four equal columns (was 2.2 / 1.3 / 1.6 / 3). The Explore links run in two columns (32px apart, 14px between rows; 12px rows below 1100). The footer invite "SEE IT" uses the site yellow --color-accent #F9BA24 (it was a paler #FCD877). No overflow at 1600 / 1280 / 1100 / 1024 / 390; EN + PT.
- (2026-12-16, user) The ↗ arrow icon is removed from the "See all reviews on Google" button.
- (2026-12-16, user) Reviews: the rating box is exactly as wide as the line above it: at 1440 the lead and the box both run 60–473 (PT 60–456). The left column now sizes to the lead (fit-content; the eyebrow and title do not set the width), so the cards gain the freed width. At 1280 the lead wraps and the box keeps its own minimum (~370px).
- (2026-12-16, user) Community strip (#life):
  - **Logos:** the marquee now runs from landing.js instead of the CSS loop, so it can be dragged with the mouse or swiped. It keeps the same pace (~45px/s at 1440), pauses on hover and off screen, and carries on from wherever it is dropped. Images are not draggable, clicks inside are ignored, and with reduced motion it stays the still, wrapped row.
  - **Tagline and line:** they are now centred on the photos, not on photos + logos. The media box dissolves into the grid: "photos | copy" on one row, the logos under the photos. Measured: photo centre = copy centre at 1440 and 1024. Phones are unchanged.
- (2026-12-16, user) Footer bottom bar: the copyright line ("© 2026 Resvés Cowork · Nomad Pyramid Unipessoal Lda · NIF 515137146") is back on one line from 1200px. It had wrapped since the footer went to four equal columns. Below 1200 it wraps so it never meets the Back to top button.
- (2026-12-16, user) Quote section in three columns from 1200px, mirroring the Location layout: photo · form · copy. The photo is office-glass-team (a team at work in a glass-fronted private office, from the client's 2025 shoot; it was unused on this page), lazy, with an arched top like the Location photo (999px 999px 28px 28px), the same height as the form. The form sits in the middle and the head + contacts on the right. Below 1200 the old two-column layout stays, with no photo. Added in tools/hero_deck.py (EN/PT alt); no overflow at 1440 / 1280 / 1024 / 390.
- (2026-12-16, user: "a bit more space above and below the quote section, and the same gap between every section") **One section gap for the whole offices page.**
  - The value is --sec-gap: clamp(80px, 2.5rem + 5.5vw, 136px), which is 132px at 1680, 119 at 1440 and 96 at 1024; phones are 64 (was 72 / 56).
  - The old per-section extras are cancelled: reviews, location, quote and footer at ×1.6, and the small gap plus 36px padding above #life (its data-gap="small" is removed in hero_merge).
  - A final pass in landing.js (offices landings only) measures each section's real content in layout boxes, so entrance transforms don't skew it, and corrects every margin, including the one before the footer invite, so the visible white space is exactly --sec-gap.
  - Measured content to content, EN + PT, all eight gaps are equal: 1680 → 132, 1440 → 119, 1024 → 96, 390 → 64. Above and below the quote section that is about 15–20px more than before.
- (2026-12-16, user) Exception: reviews and the community strip (#life) read as one section, so the gap between them is small again: half the section gap on desktop (66px at 1680, 60 at 1440) and 0.6 on phones (38px). Every other gap keeps the single value.
- (2026-12-16, user: "one size for titles and descriptions across the page; fix responsive")
  - **Headings:** every section title is on one scale, clamp(1.75rem, 1.15rem + 1.7vw, 2.75rem) / 1.08: offices, "Need a whole area", included, reviews, "Work independently", location, FAQ and quote. That is 43px at 1440, 36 at 1024 and 28 on phones. The reviews and community titles were 54, now 43.
  - **Descriptions:** every section description is 18px / 1.55 in the body text colour, max 40rem (they had three different colours and measures from 240 to 736px).
  - **Responsive pass** (14 widths from 320 to 1920, EN + PT, scripted check for page overflow, elements past the viewport, clipped text and buttons):
    - Fixed the 320px hero panel, whose price line and fact titles pushed out of the card; below 420 they now wrap.
    - Fixed the tablet footer (600–1199, home page too): "back to top" sat on grid row 99, so the row gaps stacked ~3,000px of empty green under the links. It now sits in the footer's own bottom row, and the footer is ~840px tall at 768 instead of 3,800.
    - The only items beyond the viewport now are the community photos, which are an intentional swipe row.
- (2026-12-16, user) Three changes:
  - **Contact buttons in the contact page's style.** Each is an icon disc (WhatsApp in a green disc), a small uppercase label and the value: "WhatsApp · Message us" (PT "Envia-nos uma mensagem"), "Call · number" (PT "Ligar"), "Email · address". They are used for the quote section's three (stacked, one width) and for the footer's WhatsApp and Instagram (@resvescowork) pills, as white pills on the green with an ink label. Built in tools/hero_deck.py; offices landings only for now.
  - **Premium Team Space card has its own ground.** It is a soft sage made from the brand green (13% on the page cream, not dark), with a fine green hairline, a deeper soft shadow, stat dividers and eyebrow in the green family, white rings on the thumbnails and a white outline button. It reads as the premium sibling of the white office cards.
  - **Quote photo entrance.** It now enters exactly like the Location photo: armed until it reaches the screen, then the arch wipes up from the bottom (1.3s, ease-in-out, 0.25s delay) while the image settles from 1.12 to 1 (1.8s). With reduced motion it is shown at once.
- (2026-12-16, user) Three changes:
  - **What's included boxes:** the "01 · Workspace" kicker and the colour dot are gone, and so are the hairlines between items. One line stays, under each box title.
  - **Review cards:** a little less inner padding (22px instead of 28).
  - **Section top titles (eyebrows):** they now share one style: ink, 13px, bold, 0.12em tracking, upper case. This covers offices (was green 12px), Team Space (was green), included, reviews, location ×2, FAQ and quote (was grey). EN + PT, desktop + phone.
- (2026-12-16, user) **Footer socials** are now two round icon buttons side by side (52px), replacing the two wide pills; this lowers the footer (381px at 1440). They are cream discs on the green with a dark icon. On hover the disc fills from the bottom with the brand yellow (WhatsApp) or a soft terracotta (Instagram), the button lifts 3px and the icon tilts and grows a touch. Focus shows a yellow ring; reduced motion disables the effects. Each button has an aria-label (EN/PT) and a title.
- (2026-12-16, user) **Floating WhatsApp button:** it fades out and steps aside (and stops taking clicks) once the footer is on screen, and comes back when scrolling up. Tested: mid page opacity 1, at the footer 0 / hidden, back up 1. The phone bottom bar is unchanged.
- (2026-12-16, user: "a hover is broken; check every button") **One button system on the offices page.**
  - **The bug:** the Team Space "Request a quote" went white on white on hover. Its white ground came from an id rule (#team-space) that outranked the hover.
  - **Fix:** the states are now set once, with selector weight that beats the old id rules (`:is(main, header, footer, dialog, #_btn)`):
    - primary yellow → a deeper yellow, ink text;
    - outline on light → ink fill, cream text;
    - outline on a photo (hero, footer invite) → cream fill, ink text;
    - keyboard focus shows the same state plus a visible ring;
    - the inner label and arrow follow the text colour.
  - **Tested with a real pointer hover** in headless Chrome. Its (hover: hover) media is off, so those blocks were unwrapped for the test. Checked: hero ×2, office card ×2, Team Space ×2, the Google button, the quote submit, footer invite ×2, the header button, the contact channels and the footer socials (both lift).
- (2026-12-16, user) Fixes:
  - **Footer contact:** email, phone and the social buttons sit at one even step (18px between each), and the social discs are smaller (42px, icons 19px).
  - **Team Space points:** the generic tick circles are replaced by the site's own line icons from tools/make_icons.py: "users" for the team's own area and "coffee" for the shared spaces and amenities.
  - **Phones and tablets (below 900px):** the What's included boxes had no side gutter and touched the screen edges. They now keep the page gutter (20px at 393, 32 at 768).
  - **Phones:** the "See all reviews on Google" label is centred in its button (it sat at the top).
  - **Check:** a scripted pass at 393 found no other content within 12px of the screen edge (photos, sliders, maps and full-bleed bands are excluded on purpose); EN + PT.
- (2026-12-16, user) Three changes:
  - **Offices section** sits on a lighter full-width band (cream-50, extending half a section gap above and below its content), so the sage Team Space card stands out from its ground.
  - **Team Space icons:** the tint behind each line icon is a circle, as in the What's included boxes (sand for the team icon, yellow for coffee; the sage tint was invisible on the sage card).
  - **Quote section:** 1.25 × the section gap above and below (149px at 1440, 80 on phones). Every other gap is unchanged.
- (2026-12-16, user) **Phones:**
  - The What's included boxes have no photos below 900px, as on desktop.
  - The quote section head and its lines are centred (title lines included, balanced wraps), and the three contact buttons are hidden.
  - The sticky bottom bar no longer shows the WhatsApp button and has even, standard padding (12px top and bottom, the page gutter at the sides, plus the safe area).
  - Section gaps are a bit larger and equal: 80px everywhere (was 64, and 80 above and below the quote). Reviews → community keeps its small gap (48). The quote's extra air applies from 768px up.
- (2026-12-16, user) Section grounds: the hard-edged lighter band behind #offices is gone. The page tone system in landing.js now lists the sections in their real order (hero paper → offices light #FCFAF6 → included paper → reviews/community sage → location and FAQ paper → quote linen → footer deep). The ground fades from one tone to the next as you scroll, with no seams, and the offices section still sits on the lightest cream so the sage Team Space card stands out.
- (2026-12-16, user) **Phones:**
  - The two hero calls sit side by side (two equal columns, a slightly smaller label; they stack only below 350px).
  - The hero key-facts panel is calmer: one even 20px inset, 14px rows, full-width hairlines, 32px icons with a 20px tint, 15/13px text.
  - The "Premium Team Space below" link is hidden (the Team Space follows right after).
  - The What's included boxes have the same 24px inset on every side (measured after the entrance plays).
  - EN + PT at 393 / 360 / 320.
- (2026-12-16, user) **Grounds and contrast:**
  - The offices section's scroll tone is linen (#EFE6D7), not the lightest cream, so the white office cards read clearly again and the sage Team Space card still stands apart.
  - The Google rating box is white with the cards' soft shadow, so it reads on the sage reviews ground (it was linen).
  - On phones, "Need a whole area for your team?" sits 56px below the last office card (was 28; the link above it is hidden there).

## Client review link (2026-12-16)

The current landing is published for the client next to the live site. The old offices page stays where it was.
- EN: https://resves.vercel.app/private-offices-v2/
- PT: https://resves.vercel.app/pt/escritorios-privados-v2/

Built with the landing-only mode (`python3 tools/stage.py <dir>`). The header menu jumps to the page's own sections (Offices · What's included · Reviews · Location · FAQ). The logo is not a link. The footer's Explore column holds the same anchors. Every link that pointed to a page that isn't part of this preview (contact fallbacks of the visit buttons, the quote bar, the header call) now goes to #quote. The privacy links and the EN/PT switch stay.

How it was added to the deploy clone (commit 3c28f01, as Alvaro):
- copied the two pages to the -v2 paths, with every own-path link rewritten;
- added only the assets the live site didn't already have;
- gave the two scripts their own names (landing-v2 / track-v2), because the live pages load landing.js and track.js unstamped. Nothing existing was overwritten.

tools/landing_only.py gained `anchors()`, which stage.py now runs after the late steps.
- (2026-12-16, user) Phones: the floating WhatsApp button is back (52px, right gutter). It sits 12px above the sticky price bar while the bar shows and drops to 16px from the bottom where there is no bar (it glides between the two); the old bar lift is cancelled so there is one offset only. It hides at the footer and when the menu is open. EN + PT tested at the top, mid page and footer.
- (2026-12-16) Client review link refreshed with the phone WhatsApp button (deploy commit 7d0baa2, stamp 202612161708); checked live on EN + PT; the old /private-offices/ is unchanged.
- (2026-12-16, user) Phones: the Team Space card is shorter and calmer (about 1032 → 880–950px). The thumbnail strip is hidden (the photo still swipes), the eyebrow is one line ("Hub 24 · Upper floor"), the stats keep figure and unit on one line with one short label, the two points are a touch smaller, and the calls are full width. Published to the review link (deploy 695bfac) with the new tools/publish_v2.sh.
- (2026-12-16, user) Phones:
  - The "See all reviews on Google" button comes after the review cards. The phone rhythm script now leaves the re-ordered reviews alone; it had pulled the button up over the cards.
  - Reviews and the community strip are two sections again on phones, with the full 80px gap (desktop keeps the small gap).
  - The office cards show "Book a visit" and "Request a quote" on one line. They stack only where the labels cannot fit: below 370px, and below 392px in PT.
  - Published (deploy d6a9ab6).
- (2026-12-16, user) Phones:
  - The hero is taller (100svh − 76px), so the first screen shows the film and only the price part of the white panel: 112px visible, 136px below 375px where the price line wraps.
  - Every section description is 16px / 1.55 (was 18).
  - On the first screen, the floating WhatsApp sits above the panel, not over the price.
  - Published to the review link.
- (2026-12-16, user) **No motion on the client-review link (client email §1).**
  - The preview pages get `<html class="no-motion">` from tools/landing_only.py. Under that class (landing.css, a selector weight above every reveal rule), everything that used to rise, fade, wipe, draw or count in is in its final state from the first paint: hero title, words, list and buttons; the key-facts panel; section heads; cards; boxes; review cards; community photos; the Location and quote photos; icon line-draws; the footer invite.
  - The wheel-glide smooth scroll is off (native scrolling).
  - Kept: the hero film, the draggable logo strip, the Team Space photo slider and hover / focus feedback.
  - Checked on the live link, EN + PT at 1440 and 393, while scrolling the whole page: 0 elements not in their final state, no JS errors.
  - The live site and the old /private-offices/ are unchanged (deploy fb2df85).
- (2026-12-16, user) The community strip is parked for now: the "Work independently, not alone." tagline, its line and the four photos are hidden; the tagline stays in the footer. The client-logo strip keeps its look and sits right under the three review cards: from 1200px it starts at the cards' left edge, it spans the full width below that, and it sits 36px under the cards at 1440 and 24px under the Google button on phones. The final gap pass in landing.js now measures resting boxes by their rectangle (exact for flex-reordered items) and uses layout offsets only while an entrance transform is pending; on no-motion pages it always uses the rectangle. Published to the review link.
- (2026-12-16, user, trial on 8100 only) **Hero facts back inside a full-screen hero.** The dark frosted box sits on the film with white text, as in the earlier version: location and availability on top, then price and the three facts. The hero is full screen again (100svh), and the title block centres in the film above the box (the box height is measured by JS). Phones: the box sits at the bottom of the hero with the page gutter. Build with `HERO_DECK=in LANDING_ONLY=0 python3 tools/stage.py …`; the review link (v2) still has the white panel below the hero.
- (2026-12-16, user) Approved: the full-screen hero with the dark facts box is now the default build (HERO_DECK=out brings back the white panel below the hero) and is published to the review link (deploy 526d0be). On phones, WhatsApp sits at its own place on the first screen.
- (2026-12-16, user) Footer invite motion is back on the review link. The no-motion switch no longer touches the footer, so the photo settles (scales in) as the footer arrives and the "Visits Monday to Friday…" line fades as it collapses, as before. The rest of the page stays without entrance motion. Published.
- (2026-12-16, user) The hero secondary call ("Request a quote" / "Pede uma proposta") now matches the homepage's "Memberships" button: clear, a 1px cream ring, a 6px blur of the film behind it, 52px tall (the primary is 52 too). On hover it fills cream with ink text and the arrow slides in, as on home. On 8100; not yet on the review link.
- (2026-12-16, user) Changes, all published to the review link (deploy 09ef785, with the homepage-style hero call):
  - **Logos:** closer to the review cards (0.15 × the section gap: 18px at 1440, 12 on phones; was 36 / 24).
  - **Section heads:** one spacing inside every head. Eyebrow → title → description are always 14px apart (visible gap), set by a small pass in landing.js. This covers Offices, included, reviews, Location (and its "Campo de Ourique" sub-head), FAQ, quote and the Team Space head; before, each varied between 8 and 24.
  - **FAQ:** answers run the full width of their box.
  - **Checked:** EN + PT at 1440 and 393; section gaps unchanged (119 / 149, phones 80).
- (2026-12-16, user) The What's included title is shorter and says the benefit, without echoing the eyebrow: "Just bring your **team**." (PT "Só falta a tua **equipa**."; one line everywhere; replaces "Your office. Ready when you are."). The space between "Need a whole area for your team?" and the Team Space card is now 48px (32 on phones; was 32 / 24). On 8100; not yet on the review link.
- (2026-12-16, user) Section grounds swapped: Offices on paper, What's included on linen (page tone list in landing.js). The included description now sits 56px above the boxes on desktop and 40px on phones (was ~31); on phones this is set through the phone rhythm, because the margins collapse. On 8100 only; not yet on the review link.
- (2026-12-16, user) **Reviews v6 (desktop ≥1200):**
  - The review cards are wider: their column grows from ~836 to ~947px at 1440 (each card ~302px).
  - The rating box is smaller (4.9 at 52px, tighter inset) and sits at the top right, above the cards.
  - The head (eyebrow, title, line) is on the left in a 300px column, with the Google button under it, level with the top of the cards.
  - The logos still start at the cards' left edge.
  - The space above the reviews section is 1.25 × the section gap (149px at 1440, 100 on phones).
  - On 8100; not yet on the review link.
- (2026-12-16, user) Every description on the page is 18px / 1.55 on desktop and tablet and 16px / 1.55 on phones. This covers the hero line, section leads, office-card lines, the Team Space text, the Location paragraph, the quote lines and the footer invite line (the cards were 16, the Team Space text 17 and the footer line 20).

### 2026-12-16 · Reviews copy centred + Location head spacing
- Reviews (≥1200px): eyebrow, title, description and "See all reviews on Google" now sit together as one group, centred vertically in the left column beside the score + review cards (a copy of the button lives inside the copy column; below 1200px the original button under the reviews is used, unchanged).
- Location head: the old cap/baseline `text-box` trim on the eyebrow, title and description is removed, so they get the same 14px spacing as every other section head (before, they read stuck together). Checked EN/PT at 1920, 1440, 1024 and 393.
- Follow-up (same day): the copy group is now centred on the review cards row only (not on score + cards).
- Gap "What's included" → Reviews: the section-gap pass now counts the Google score box as part of the reviews section, so the space above it is the reviews' full gap (1.25 × section gap: 163px at 1632, 149 at 1440, 120 at 1024, 100 on phones); before, it measured from the cards and the score sat only ~60px under the boxes.
- Google score box: no longer white like the review cards — brand green deepened with ink (color-mix 70%), white number and label (~5:1 contrast), yellow stars, the Google G on a small white disc. All widths, EN/PT.
- Offices → What's included: the gap is now 1.25 × section gap, like the reviews (e.g. 113px at 1440 vs 83 before, 153 at 1680).
- Location: photo (and the map beside it) ~14% shorter on ≥900px (704 → 608px at 1680×1000; cap 38rem).
- Phones: hero facts box made compact — 18px padding, location + availability as two short lines, price with "per office / month + VAT" on one line, the three facts as one row (icon + title; sub-lines hidden on phones only); room left below it so the WhatsApp button no longer covers it. Desktop unchanged.
- Phones: Premium Team Space buttons side by side, like the office cards.
- Section heads, whole page, all widths: the cap/baseline text-box trim removed everywhere (phones still had it in reviews, FAQ and the quote section), so eyebrow → title → description are 14px apart in every section; the quote's second line ("Tell us about your team…") joins the same 14px rhythm (was 36px on phones). Published to v2 on Vercel together with the phone hero box + Team Space buttons.
- Phones, hero (user feedback): back to "price on the first screen" — the facts box flows at the hero's foot with the price first (then location/availability, then the three facts); landing.js pushes it down so only the price shows above the fold, clear of the WhatsApp button; the rest comes on scroll. The hero now holds the whole box (before, on short phones it spilled into the offices section).
- Section-gap pass: the gap after the hero is measured from the hero's edge (its dark ground), not its content — fixes the offices head sitting ~9px under the hero on short phones; on desktop the offices head is now one full gap below the hero.
- Phones, Location map: the address card stays inside the map (it ran off the right edge): top-left of the visible map, clear of the pin and Rato.
- Phones, menu opened at the top of the page (over the hero): the header no longer turns into a cream bar (read as a white strip above the dimmed page); it stays transparent with the on-dark logo/burger, the dim covers the screen evenly.
- Phones, hero v3 (user): the hero is exactly one screen (video no longer stretched) with title/description/buttons dead centre; the facts box hangs from the hero's foot (price on the first screen, the rest below the hero over the page), solid dark so it doesn't turn grey off the video; the location/availability lines share one icon slot (one left edge); the three facts are a list, one line each; WhatsApp sits above the box on the first screen; the next section starts one gap below the box.
- QA pass (phone 360–393, tablet 768/820/1024, desktop 1440; EN + PT): no JS errors, no horizontal scroll, no broken images. Fixed: on tablets the hero facts box sat flush on the hero's bottom edge (now a 24px foot inside the hero), and the map's address card ran off the right edge at 768–899px (now kept inside). Redeployed (fresh Vercel deployment = CDN cache cleared).

### 2026-12-17
- Location map card: placed by landing.js at every width — above-left of the Resvés pin, its tail exactly on the pin, inside the visible map, clear of the Rato label (before: on desktop it hung below-right over the photo, its tail pointing away; on phones it sat in a corner). Checked 1440, 1024, 820, 393, 360.
- Location: more air above and below on desktop (≥1024px) — 1.25 × section gap, like reviews/included (≈149px at 1440, was 119). Tablet portrait and phones unchanged.
- Homepage hero (EN + PT): the first scroll now plays the whole 01 → 02 scene by itself (~1.7s: the film shrinks into its arch frame, section 02 arrives complete, its paragraph fully lit) instead of following the wheel; one scroll up from the scene glides back to the top. Wheel, trackpad (momentum held while it plays), touch and keyboard. Only where the hero is a pinned scene (wide/tall screens); reduced motion keeps native scrolling.
- Homepage, less scrolling (client): the held scenes now go in steps — each scroll gesture glides to the next stop and its motion plays complete: hero → section 02 complete → About intro centred → story 01 → 02 → 03; after the last story the page scrolls normally (same in reverse). 7 wheel ticks instead of ~5 screens of scrolling for this stretch. Wide screens with motion only; phones unchanged.
- The Space (EN + PT), features scene: in steps too — the room as it arrives → one scroll: the room comes apart and the first six features land in the ring (complete) → set 02 → set 03; then normal scrolling (same in reverse). The stepper is now one shared script with a group per held scene; a group only takes over once its scene is nearly on screen.
- About (EN + PT), hero: like the homepage — one scroll plays the whole flight (the photo leaves the slider box, shrinks into the arch and lands as the "Who we are" photo, mid-screen); one scroll up glides back to the top. Same shared stepper, wide screens with motion only.
- Entrances on every page: quicker but softer — motion tokens ~⅓ shorter (text 650ms, headings 750ms, labels 480ms, images 1000ms, settle 1400ms; phones a little shorter still), siblings 55ms apart (was 90), less travel (16px, was 24), ease-out-quint instead of the steep expo; the hero/heading word rise (data-hr) 480–680ms; components with their own timings (About rows, final call, homepage dome, drawn objects) brought in line; entrances start a little earlier (observer −3%, was −8%). Reduced motion unchanged.
- Fix: the offices landing's one-style eyebrow rule (ink, 13px) was not scoped and turned labels on dark photos black on other pages (e.g. homepage "Community" over the photo). Now offices-landing only; other pages have their own label colours back (white on dark). Scanned all main EN/PT pages: no dark label left on a dark ground.
- Whole site = the offices type scale (client: smaller headings): section titles clamp(28px → 44px) (were 68px desktop / 36px phones), descriptions 18px desktop / 16px phones (were 20px), top labels 13px bold 0.12em on phones too (were 11px). All 27 EN/PT pages scanned at 1440 and 393: nothing above the scale. Kept their own size: page heroes (h1), the dark "Work independently, not alone" banner, card and article titles.
- Memberships, plan cards: photos taller where the screen has the height (≥821px tall, ≥1024 wide): 17% of the screen height, 112 → 150px at 880, 153 at 900, 180 at 1080; cards still fit above the 01/04 counter. Shorter screens and phones unchanged.
- PT, whole site in the informal "tu" (client point 10): home, planos, o espaço, sobre nós, contacto, blog, thank-you pages, privacy policy, footer, forms and their errors, visit/quote dialogs, buttons, meta descriptions — one late build step, tools/pt_tu.py (phrase list + split-heading rules). Third-person "seu/sua/si" kept where it is not the reader. Published (deploy 39d3f46); the archived /pt/escritorios-privados-v1/ stays formal on purpose, v2 untouched.
- About · The space ("Natural light… COMMUNITY" + numbers): entrance starts as soon as the section arrives (was once 30% in / the title 30% up the screen) and the sequence takes ≈1.5s instead of ≈3s — same top-to-bottom order (label → line → COMMUNITY letters → line → numbers → their drawings).
- No dead scroll anywhere (user): every held scene is now in steps — one scroll = one complete step. Added to the shared stepper: Memberships hero (one scroll, film opens), plan cards (one stop per card), The Space statement (one scroll; its zoom 2.2s, was 3.4s), About panels (one stop per panel), the footer call on every page (in full → one scroll: the green panel rises). Home features: its 170svh hold did nothing, removed. Phones (touch) checked: home hero, Memberships hero and The Space statement each take one swipe; The Space statement line now has a margin inside its frame. Walked every page tick by tick on desktop and with touch on phones; published (deploy 600d10b), v1/v2 untouched.
- Scroll bugs fixed site-wide (deploy bc1b13f): one gesture = one step (a trackpad's long stream / momentum tail no longer runs several steps; a new step needs a new gesture: 220 ms gap or a fresh push), the smooth wheel glide yields to step glides (no two scripts moving the page) and stops exactly on the edge of a held scene instead of flying into its middle; The Space statement clip is downloaded once (was streamed + fetched = 1.4 MB twice on desktop). Tested: fast flick, long trackpad swipe, tick-by-tick walks on every page (desktop) and touch swipes (phones).

### 2026-12-18
- Home (EN + PT) and offices page: the intro preloader no longer runs by default (it locked the page for several seconds on a first visit — client: no waiting); `?intro=1` still plays it. Source flag in pages/home.html, pages/pt/home.html, pages/private-offices.html, pages/pt/escritorios-privados.html.
- Step glides faster and smoother: hero 1.15s (was 1.7), About/other steps 0.8–0.95s, The Space features first step 1.2s.
- Phones: once a swipe starts a step, the whole swipe belongs to it until the finger lifts (the rest of the swipe used to fall back to native scrolling and fight the glide — the "stuck" feel).
- WhatsApp button on phones: 20px off the bottom on every page without the offices price bar (it floated 124px up). Published (deploy 125fcc5); v1/v2 untouched.
- Client review copy /private-offices-v2/ (+ PT): ONLY the Location map-card fix added (card above the pin, tail on the pin, inside the map), via its own patched assets assets/landing-v2.202612181200.js + assets/app-v2.202612181200.css (old v2 files + the fix). Nothing else of the newer site changes was brought into v2. Deploy 57f52c2.
- Desktop scroll "catches then lets go" (user): causes found and fixed on 8100 (not yet on Vercel) — the footer was a step on every page (the glide stopped on its edge, then a forced glide + swallowed wheel); the swallowed tail had no limit for a mouse wheel; per-frame forced layouts in the scroll profile (header frost hit-test every frame, smooth-scroll reading scrollHeight after every scrollTo, WhatsApp class rewritten every frame, About photo flight reading two rects + rewriting styles every frame even when settled), ground tone rewritten every frame. Now: footer scrolls normally; trackpad tails swallowed until the hand lifts, mouse-wheel tails .6 s max; header check ≤ every 250 ms and never during a glide; cached page height; writes only on change; tone written in 2-level steps (38 → 13 writes on the measured stretch). Long tasks while scrolling: home 8 → 2, offices 4 → 0, Memberships 3 → 0, contact 4 → 1.
- Copy EN + PT (client point 10, whole site except the offices landing, whose copy is copy_v3): tools/copy_site.py (late build step after pt_tu) — one format per language (EN €25 · 9:00–18:00; PT 25 € · 9h00–18h00 · "Desde" for prices only, "disponível a partir de janeiro" untouched), Portuguese labels (Planos, Comodidades), sentence-case amenity titles like the offices page, long or repeated lines shortened and saying the same in EN and PT (purpose, "it's the people", design line, desks line, plans lead, desk line, virtual office, team spaces). No claims added or removed. Meta descriptions follow the same formats. Published with the desktop scroll fixes (deploy 71a1cce).
- Rhythm, every page (client point 1): the offices landing's section gap everywhere (--sec-gap ≈119px at 1440 / 80px phones; the other pages had ≈234 / 96); held scenes shorter with the same steps (home concept run 440→260svh, The Space features 420→280, About panels 330→230, Memberships hero 200→150, The Space statement 200→150). Page heights at 1440: home 12,829 → 10,642; The Space 9,115 → 7,024; About 8,243 → 6,804; Memberships 7,002 → 6,322.
- Home concept: no centred-title step — arriving from section 02 it is already in three columns (title · photo · story 01); counter 01 / 03; one scroll less.
- Raster sprite icons (What's included and others) are plain <img> now (tools/speed.py): iOS Safari often drew nothing for an <image> inside a <symbol> via <use> — the client saw the features' icons missing on a phone. Applied to the site and, as a targeted patch (only this), to the v2 review copy. Deploy 0350064.

- (2026-12-18, user) **Phones: The Space features list ran into the final CTA.** The shorter-scenes rule (fz 280svh, apn 230svh) applied at every width, while on phones those scenes are not held and their content is taller. Both heights are now scoped to where the scene is held (fz ≥900px, apn ≥768px, motion on); phones get height:auto again. Also fixes About's values section on phones. Desktop unchanged. Preview 8100 only (not yet on Vercel).

- (2026-12-18, user + client) **One title / description / button scale on every page = the offices landing.** H1 heroes use the offices clamp (79px at 1440, 34px at 375; was 126 home, 88 The Space/About, 68 contact). Display titles (home banner, The Space statement) at the H2 size (43 / 28px). Leads 18px, phones 16px (home banner and About intro were 20px). Buttons: 52px tall, 32px sides, 13px on desktop; buttons inside plan cards 44px (like the office cards); phones 44px, 24px sides (were 41–49px, 16–48px sides). Offices page, v1 and v2 untouched. Live: deploy 5f21947, stamp 202612181218 (also carries the phone overlap fix above).

- (2026-12-18, user) **The Space · section 2 on phones: no RESVÉS motion.** ≤767px the wordmark/zoom and the scroll hold are skipped (`fv--still`, landing.js + landing.css): straight after the hero the film plays in the page's box (gutters, rounded, min(78svh, 600px)) with the line over it; the words rise in when the box comes into view. Desktop/tablet unchanged. Preview 8100 only (not yet on Vercel).

- (2026-12-18, user + client "key data up front") **Home · section 2 left column: the four ways to work with prices.** The single "From €1,100" line is replaced by a short list (`.un__plans`, EN + PT): Hot desk (Mon–Fri 9:00–18:00, from €25 / day), Dedicated desk (24/7 access, from €255 / month), Private office (24/7 access · up to 20 people, from €1,100 / month), Team spaces (a few days or weeks, upon request) + "Prices shown without VAT." Every figure is the one already on the plan cards; each row links to its plan (/membership/#…, /private-offices/; PT /pt/planos/#…, /pt/escritorios-privados/). Phones: one line per row (no detail line) and the general line "For those who value…" hidden so the block still fits one screen (checked 360×640, 375×667, 390×844). Preview 8100 only (not yet on Vercel).

- (2026-12-18, user) **Home · section 2 → 3 without the fast jump.** The hero stops (top → end of the 01 → 02 scene) and the concept stories are now two separate step groups: after section 2 the page scrolls normally; when the concept reaches the top it locks (story 01, short snap ≤12% of the screen), then one scroll per story (01 → 02 → 03, two scrolls) and normal scrolling again; same in reverse. Checked with mouse-wheel notches down and up and trackpad gestures at 1440×900. Preview 8100 only (not yet on Vercel).

- (2026-12-18, user + client "nobody waits for a section") **Entrance speed, one tempo site-wide.** landing.js: every entrance (CSS transition/animation of opacity, transform, clip, filter) completes within 0.9 s of being created, delay included — longer ones are sped up as a whole (order, stagger, easing kept); when one starts, the waiting ones of the same section are fitted too. Not touched: hover-length motion, loops, ambient (> 4 s), the heroes timed to a glide. Line-by-line text: checked every 200 ms (was 500) and, outside the held scenes, rises with its block's fade instead of after it. Section heads: one timing on every page and width — eyebrow 480 ms → title 640 ms → description 560 ms, 0 / 90 / 180 ms apart (≈ 0.75 s); head_reveal.py also gives labelled blocks inside a section their own head wave (contact "Book a visit"). Measured: sections settle in ≈ 0.9–1.5 s after entering (was up to 2.6 s); e.g. home amenity descriptions 1.0 s (live 2.2 s). Offices page follows the same budget.

- (2026-12-18, user, review points 6 · 7 · 10)
  - **Tap targets (WCAG 2.2 · 2.5.8).** Footer menu 21 → 33px, contact lines 20 → 42px, address 44px, legal links 14 → 24px; the inline links "See the features", "All features", "Compare all plans" get a 32px hit area through an invisible ::before. Nothing moves (padding + equal negative margin, or the pseudo-element).
  - **CSS: shorter specificity chains (tools/slim_css.mjs, run by optimize.mjs).** Finding: Chrome and Safari cap the class-level part of specificity at 255 (tested: 300 vs 299 + a tag → the tag decides); our chains reached 420, so where two chains were above 255 the winner was decided by tags/source order in Chrome but by chain length in Firefox (example: home plan-card buttons 44px in Chrome, 52px expected in Firefox). The build now relabels every effective value (min(N + rest, 255)) in the same order per property family, all under 255: same cascade as Chrome today in every browser. ":root" 162k → 114k, app.css 1.83 MB → 1.59 MB (gzip 177 → 175 KB). Verified: computed styles of every element identical to before on 10 pages × 2 widths (only live animation values differ). FCP on a 4×-throttled phone ≈ 975 → 850 ms (noisy). Open: style recalculation ≈ 5 s of main-thread time in the first 7 s at 4× throttle — class changes during load/scroll, a separate, larger task.
  - **The Space · every feature in sentence case** (copy_site.py, EN + PT): "High speed internet", "Art & local culture", "Cadeira e mesa ergonómicas"…
  Preview 8100 only (not yet on Vercel).

### 2026-12-18 · Memberships, plan-card photos cut too much (user, screenshot)
- Cause: on desktop the card has to fit the screen height, so the photo is a wide strip (510×150 at 1665×880), and the
  sideways parallax (landing.js, plan carousel) zoomed every photo 1.12× on top of that, so about 40% of each photo showed, centred.
- Fix: zoom 1.12 → 1.045 and drift 28 → 10px (landing.js + the matching CSS fallback in landing.css); each photo framed on
  its subject with object-position (Hot desk: the people at the desks; Dedicated: desk + iMac; Team spaces: the yellow
  chairs instead of a white wall; Private office: the desks). Frame size and layout unchanged; ≥1024px only.
- Checked 1665×880 and 1440×760 on the 8100 preview. Not on Vercel yet.

### 2026-12-18 · Memberships head, VAT note (user: "the style of this line isn't right")
- The note sat at the lead's size with a dot floating ~7px above the line, so it read as a second sentence.
- Now (desktop) a small tag in the card-chip language: uppercase, bold, pill on the surface colour with the line ring,
  centred on the lead line, no dot. Text shortened for a tag: "Prices shown without VAT" / "Preços sem IVA" (same
  wording as the home page's VAT line). Phones keep their own layout (note on its own line).

### 2026-12-18 · Contact title vs the other page titles (user question)
- Checked: the Contact H1 already uses the unified size (84.8px at 1665px, same as Home, Private offices, The space,
  About). Only difference found: letter-spacing −0.02em vs −0.03em elsewhere; the unified H1 rule now sets −0.03em too.

### 2026-12-18 · Blog head matched to the other pages (user)
- Label / title / description already had the shared styles (13px label, 84.8px H1, 18px lead); the spacing was off:
  ~56px between them on desktop because the drawing beside them spans their grid rows and its height was shared out.
- Now: desktop 20px label → title → description (as Contact), text centred beside the drawing, lead measure 36rem
  (one line, like Private offices); phones 12px (as The space), 24px under the drawing. EN + PT.

### 2026-12-18 · Blog article page: sizes and spacing (user)
- Head: title already the shared H1 (84.8px at 1665). Description 20px → 1.125rem (the shared lead size); desktop
  spacing 12 → 20px between back link, labels, title and description (as Contact); phones unchanged (12px, = others).
- Body: paragraphs were 20px with two line heights (31 / 35px) and the list 17px → paragraphs + list 1.125rem / 1.75
  (1rem / 1.7 on phones); pull quote 1.25–1.5rem / 1.3. All 3 articles, EN + PT.

### 2026-12-18 · Portuguese site check (user: content, tone, style, responsive, same images as EN)
- Checked all 13 PT pages against EN: same images (all srcs identical), same sections/classes, no missing pages;
  English left on PT pages = names, customer quotes (real reviews, kept as written) and the usual loanwords
  (hot desk, phone booths, pet-friendly).
- Tone fixes (formal → tu): privacy headings "as Tuas Informações" / "Os Teus Direitos" (pt_tu.py); The space
  "O que vais encontrar nos dois pisos."; form messages for when the forms go live: "Tenta novamente… escreve-nos",
  "Preferes escolher a hora? Abre…", "Deixa este campo vazio" (integrations.py).
- Layout at 360/390/768/1024/1440/1665: no horizontal overflow anywhere. Fixed: blog-card meta cut on phones
  ("1 MIN DE LEITURA") → wraps; The space feature text clamped to 2 lines lost its end in PT at 1024 → 3 lines.
  Longer PT lines elsewhere wrap cleanly (chips, footer line, team tags), checked by screenshot.

## 2026-12-19 · Homepage concept section (#about) in one screen — PREVIEW ONLY (branch preview-concept)
- The pinned 3-scroll scene (intro + 3 stories) is replaced by one section: head + the 3 stories as an accordion (one open) on the left, one arch with the 3 photos on the right; the open story picks the photo, a small "next photo" tile on the arch opens the next story; chip "01 / 03 · Natural light".
- Same texts and photos as before, EN and PT (taken from the built page). No autoplay, no scroll lock; reduced motion = no zoom.
- Desktop height ≈ 640px (one screen), was three scrolls. Phones: head → photo → list.
- Files: tools/concept_v2.py (new, hooked last in tools/stage.py), pages/assets/landing.css (`.cs` block), pages/assets/landing.js (`cs` block; `.cs` added to the spacing-script skip list).
- Not on resves.vercel.app yet: waiting for the user's OK.

## 2026-12-19 · Homepage intro (second screen): arch with the video on the left, copy on the right
- Desktop (≥900px) only, EN + PT: `.un__frame` left: var(--un-g); `.un__copy` from the arch's right edge + gap to the page gutter. The hero video still shrinks into the arch (now on the left). Phones unchanged (one column).
- File: pages/assets/landing.css (last block). Local preview only (port 8100), not on Vercel.
- Same day, follow-up: sections 2 (intro) and 3 (concept) are now two equal halves with one gap (`--duo-gap: clamp(48px, 5vw, 96px)`), and both media boxes have the same size: width = half the content, height `--duo-h` = 100svh − header − space-7 − space-8 (720×716 at 1680×900). Concept goes two-column from 900px (as the intro).
- Same day: the concept title/lead (`.cs__title`, `.cs__lead`) added to the unified section-title and description rules (they had been left out: 54px → 44px desktop, 32px → 28px phones; lead 18px / 16px like the others).
- Same day: both media narrower — `--duo-w: 0.78` (78% of their half, against the page edge; 720 → 562px at 1680, height unchanged 716); the text columns stay where they were.

## 2026-12-20 · Homepage: own Private offices section + concept with nothing hidden (user: the offices are the business's most important part)
- New section #offices-home right after the intro (EN + PT): the offices page's own four cards (Hub 6/8/12/20: photo, m², people, price, availability, Book a visit / Request a quote — the quote opens the homepage's quote pop-up), split head (offices page eyebrow/title/description + "See all offices"), and a Premium Team Space strip (~90 m² · 24 people → /private-offices/#team-space). Cards copied from the built offices page (tools/stage.py now builds the homepages last), so names and prices can't drift.
- Desktop: four cards in one row. Phones/tablets: the cards swipe sideways (snap, next card peeking), buttons stacked on phones. Section ≈ 930px on a phone instead of ≈ 2,450px stacked.
- Concept (#about): accordion removed — the three stories are always visible, each with its own photo; the arch shows a fourth real photo (members-at-desk-art). Same 50/50 grid and arch size as the intro.
- Files: tools/concept_v2.py, tools/stage.py (page order), pages/assets/landing.css (`.ho` + `.cs` blocks; `.ho__title/.ho__lead` in the unified title rules), pages/assets/landing.js (accordion script removed; `.ho` in the spacing-script skip list).
- Same day, revised (user: on the homepage only a short general introduction with a link to the offices landing, not the offices page's section again): #offices-home is now head (eyebrow + title + one line), the four office photos (no names/prices), four figures for all offices together (4 private offices · 6–20 people per office · 17–70 m² · from €1,100 / month + VAT — read from the offices page), "Explore the offices" (→ landing), "Request a quote" (pop-up) and a "Need a whole area? Premium Team Space" link. Phones: photos 2 × 2, figures 2 × 2. The copied cards and their CSS are gone.
- Same day: homepage order (user): the Community block — "Work independently. Not alone." (#connection) + "Our members, in their words" (#community) — now comes right before Features: hero → offices → concept → community film → reviews → features → memberships → other solutions → partners (EN + PT; concept_v2.community_first).
- Same day, fix: the footers of the inner pages had fallen back to the old film footer (no fe--clean) because stage.py had been changed to build the homepages last, and chrome.py takes the shared header/footer from the homepage. Page order restored; the homepage changes now run in concept_v2.finish() after all pages are built. All 27 pages' footers checked identical to the live site.
- Same day, v3 of #offices-home (user: "not professional/creative enough"): a row of five arched doorways (the site's arch + oak surround) — Hub 6, Hub 8, Hub 12, Hub 20, Premium Team Space — each door's width grows with its area (square root, so Hub 6 stays a door), all standing on one floor line; under each only the name and "people · m²"; every door links to the offices page (#offices / #team-space); "Whole area" tag on the Team Space. Foot: from €1,100 / month + VAT · 24/7 access · Furnished · Meeting room, phone booths, coffee & tea · Explore the offices / Request a quote. Phones: the doors swipe (the third peeks in), price + calls below. Data read from the built offices page (names, m², people, from-price, team stats, photos).
- Same day: homepage order corrected (user meant only the film): only "Work independently. Not alone." (#connection) moves before Features; the members' reviews (#community) are back in their place before the partners. Order: hero → offices → concept → community film → features → memberships → other solutions → reviews → partners.
- Same day, footer (all pages): email and phone lines were too far apart — the links' 11px tap padding had lost its −11px margin to a later `margin: 0 0 14px !important`. Restored (`margin: -11px 0 3px`): text-to-text gap 40px → 18px on desktop, line distance 64px → 42px on phones; tap area unchanged. The live site had the same gap (not a regression).
- Same day, v4 of #offices-home (user: head centred and stacked; the offices as a thought-through slider): centred head (eyebrow → title → description, like Features); "How big is your team? 6 · 8 · 12 · 20 · 24 people" — each size jumps to its office; a scroll-snap slider (photo, the next office peeking; white card on the photo: kind, name, people · m², one line, "See the details" → offices page); below: arrows + 01 / 05 counter + progress bar, from €1,100 / month + VAT, Explore the offices / Request a quote. No autoplay; swipe/trackpad/keyboard (← →); reduced motion = no zoom/slide animation. Phones: card under the photo, 86% slides. Desktop height 772px. Script: the "homepage offices slider" block at the end of landing.js.
- Same day: intro price list (section 2, user: "too plain") restyled: one light card (inset line + soft shadow); each plan with the site's drawn icon in a round tile (hot desk → internet, dedicated desk → desk & chair, private office → lock, team spaces → community); inset hairlines; the arrow in a ring that fills sun-yellow on hover; the private office row marked with a sun bar (key product); VAT note 12px under the card. Phones: smaller icons, one line per plan, card 217px. Files: landing.css (intro price-list block replaced), concept_v2.plan_icons.
- Same day, fix (user: the offices slider stuck the scroll; the bar under it didn't appear but its links worked): overflow-x:auto had made the track vertically scrollable (the inactive cards' 10px entrance offset), so the site's wheel glide handed the wheel to the track and the page stopped; track now overflow-y:hidden. The bar's text waited for the generic auto-reveal (only fires above the bottom 12% of the screen, which the stuck page never passed); #offices-home is now outside the auto-reveal. Tested: the wheel over the slider moves the page ~100px per notch at 1680 and 1090; nothing hidden except the disabled "previous" arrow on slide 1.
- Same day: intro (section 2): VAT line removed (the plans and offices already say it); its button now goes to all the plans — "Compare all plans" → /membership/ (PT "Comparar todos os planos" → /pt/planos/) — instead of "Private offices", since the list covers all four ways to work (concept_v2.intro_tidy).
- Same day, homepage review — quick fixes approved by the user (items 1, 5, 6, 7, 11), EN + PT:
  1. Closing invitation (footer, homepage only had it reversed): Book a visit is now the primary button, Request a quote the secondary (email §9).
  5. Offices section eyebrow: "6 to 24 people" / "6 a 24 pessoas" (the range now includes the Team Space; computed from the slides).
  6. Memberships, Private Offices card: "Request a proposal" → "Request a quote" (PT already "Pede uma proposta"), and it opens the quote pop-up like every other quote button.
  7. Reviews eyebrow: "Community" → "Reviews · Google" / "Avaliações · Google" (as on the offices page; the film keeps "Community").
  11. Each office card on the offices page has its own anchor (#hub-6, #hub-8, #hub-12, #hub-20; Team Space #team-space); the homepage slider's "See the details" goes to that office (scroll-margin under the header). v1/v2 copies not built, untouched.
- Same day, homepage shorter (user approved review items 1–3 of "fewer sections"), EN + PT (concept_v2.shorter):
  1. Memberships section removed from the homepage (the intro's price list shows the same four plans, each row → its plan; all content stays on /membership/). The hero's second button ("Memberships"/"Planos") pointed at #memberships → now the plans page.
  2. Other solutions section removed; it is now one line under the intro's price list: "Also: Virtual Office €540 / year · Workshops & Events Upon request" (two pills → /membership/#virtual-office and #events; PT /pt/planos/#escritorio-virtual, #eventos).
  3. Client logos moved into the reviews section (one trust section: Google rating, reviews, then "Clients & partners · As seen on" and the two logo rows); the separate partners section is gone.
  Result: desktop 9,853 → 8,186 px (−1,667, −17%); phone 10,236 → 7,745 px (−2,491, −24%). Order: hero → offices → concept → community film → features → reviews + logos → footer. No horizontal overflow.
- Same day: Memberships restored on the homepage exactly as it was, after Features (user: "we removed an important section" — it carries the online hot-desk booking, the plan options and who each plan is for); the hero's second button points at it again. Kept: the "Also" line (other solutions) and reviews + logos in one section. Desktop 9,088 px / phone 9,352 px (were 9,853 / 10,236). Order: hero → offices → concept → community film → features → memberships → reviews + logos → footer.
- Same day, section 2 rebuilt as "Who we are" (user: the hero says what we are, section 2 should say who we are — not jump to prices), EN + PT (concept_v2.about_intro): eyebrow "Who we are"/"Quem somos" → title + "For those who value…" (unchanged) → the purpose line from the About page ("A space where people feel welcome and safe…") → four numbers from the About page (2019 open since · 4.9 Google rating · 84 seats · 4 private offices) → Book a visit (visit pop-up) + More about us. The price list left section 2 (prices live in Memberships); the "Also: Virtual Office · Workshops & Events" line moved under the Memberships cards. The concept section's label "The concept · About Resvés" → "The space"/"O espaço" (the About page's label), so "about" is said once. Copy and numbers are read from the built About page.
- Same day, fix: the four numbers row removed from section 2 — the hero's facts box already shows them (4.9 on Google · opened 2019 · 84 seats · 5 min from Rato); section 2 keeps: Who we are → title → for whom → purpose → Book a visit / More about us. No text shared with the hero now.
- Same day: section 2 "Who we are" — (a) bug: the "Who we are" label showed over the hero video; it now stays hidden until the panel turns on (with the title). (b) more about Resvés (user: "too empty"), all About-page copy that appears nowhere else on the homepage: what we offer ("Rent a desk for one, or a group of desks for your company. Teams who want privacy can take one of four private offices."), the six values as pills (Collaboration · Respect · Honesty · Creativity · Growth · A good laugh) and "If these are your values, you will be welcomed here!" (PT the same from /pt/sobre-nos/). The concept section's lead ("Desks for one or for your whole team…") removed — it said the same as the new offer line.
- Same day: homepage order (user, UX): "The space" (#about) now comes third, before the offices — hero → who we are → the space → offices → community film → features → memberships → reviews + logos. EN + PT; gaps unchanged; the offices slider still scrolls the page with the wheel.
- Same day: homepage order (user): the offices section (#offices-home) now comes right under Memberships — hero → who we are → the space → community film → features → memberships → offices → reviews + logos → footer (concept_v2.offices_after_plans). EN + PT; desktop 9,156 / phone 9,369 px; visible gaps normal (phone offices → reviews 84 px); slider wheel scroll re-tested.
- Same day, Memberships (user: the two small "Also" pills were too small and lost the content): the other solutions are two centred cards side by side under the plan cards — "Other Solutions" label; each card: name, price, the original line ("Use our address for your company and get your mail and parcels here." / "Host your workshop at Resvés: whiteboard, coffee, water, wifi and a projector."), the note ("One payment, valid for 12 months" / "Up to 20 people.") and Contact us (EN + PT from the built section). Phones: one under the other. The plan cards' staggered entrance removed (they were caught mid-rise in a screenshot; email §1). Wrapper class mb__xtra (mb__other was an old card class and framed both cards).
- Same day, fix (user: the hero title looked cut on the right): the line-reveal mask (.ln, overflow hidden) was narrower than its letters — negative tracking + max-width:100% with border-box ate the side room — so ~5 px of "Coworking"/"Lisbon"'s last letter was cut. Mask side room 0.16em (given back by a negative margin) and max-width 100% + 0.32em on the hero title; 0.12em on every other .ln. Checked EN/PT homepage + offices page at 1680/1440/1024/390: no letter cut, title position unchanged, no overflow.
- Same day, UX-writing pass on the homepage (user: improve items 1–9 with own judgement), EN + PT (concept_v2.ux_copy):
  1. Film: its line was the same sentence as "Who we are" → the About page's "A clean, warm space, activities that bring people together, and simply doing good."; button "More about us" (twice on the page) → "Meet the community" → /about/#community.
  2. "Team Spaces" (short-term) vs "Premium Team Space" (whole area): the Memberships card is now "Short-term team spaces" / "Espaços de equipa temporários"; the Team Space slide's kicker "Whole area · monthly" / "Área inteira · mensal". (Plans page names unchanged — to align with the client.)
  3. Hero: label "Coworking · Campo de Ourique, Lisbon" → "Independent & locally-owned" / "Independente e local" (what sets Resvés apart); line under the title → "Desks and private offices in Campo de Ourique. Everything included, from coffee to the meeting room." (Rato stays in the facts box). The title "Coworking in Lisbon" (SEO keyword) unchanged. Section 2's title "Locally-owned coworking in Lisbon." (repeated the hero) → "More than a place to work." / "Mais do que um sítio para trabalhar."
  4. Hero second button "Memberships" → "Plans & prices" / "Planos e preços"; The space's "See the features" removed (Features follows); Contact us ×3 → "Ask about team spaces", "Ask about the virtual office", "Plan your event" (PT "Pergunta por espaços de equipa", "Pergunta pelo escritório virtual", "Planeia o teu evento").
  5. "5 minutes from Rato" 4× → 3× (hero line dropped it; facts box, features, footer keep it).
  6. Tagline written one way: "Work independently, not alone." / "Trabalho independente, não sozinho." (film was "…independently. Not alone."); Memberships names in sentence case (Hot desk, Dedicated desk, Private offices, Virtual office, Workshops & events); "Other Solutions" → "Beyond the desk" / "Para além da secretária". VAT: Memberships keeps its "Prices are shown without VAT" note; offices "+ VAT" (own section).
  7. Features: "Everything you need." → "Everything included." + "Just bring your laptop." / "Tudo incluído." + "Só tens de trazer o portátil." (email §6, all-inclusive).
  8. The space: story 1 "…quirky art: a calm place to focus." (no second "small details"); story 3 "Members tell us the energy here feels special." (no second "people"); PT title "pequenos detalhes" → "detalhes pensados" (the About page's words; "pequenos detalhes" is story 2's title).
  9. Order kept (user's choice); the Private offices card in Memberships links to the offices section: "See the four offices" / "Ver os quatro escritórios".
- Same day: the Community film (#connection) moved to right after the private offices (user) — hero → who we are → the space → features → memberships → offices → community film → reviews + logos → footer (concept_v2.film_after_offices). EN + PT; the film still plays; the offices slider wheel scroll re-tested.

## 2026-12-20 · Whole-site check: content, motion, PT, responsive (user)
- Motion, every page (landing.css + landing.js; reduced motion still zero): entrances ~30% quicker with the same soft curve — text 800→560 ms, images 1000→720, image settle 1400→950, cards/lists 650→460, headings 750→520, labels 480→340, words 650→480, stagger 55→40 ms, panel swaps 850→600, page tone 1200→800; phones a step shorter again. Section heads: eyebrow 480→340, title 640→480, description 560→420; beat 0/90/180 → 0/60/120 ms. Auto-reveal siblings 90→50 ms apart. 14 reveal triggers that waited until 15–30% into the screen now fire at 12%. Measured (scroll → section head and first row fully in): home The space 1.26→0.92 s, Features 1.43→0.97 s, Memberships 1.47→1.25 s, Plans page 0.81→0.63 s.
- Responsive / bugs: all 27 pages × 360/390/768/1024/1440 — no horizontal overflow, no broken images, no JS/console errors, every image with alt, no unlabelled links/buttons, one h1 per page (404: the PT h1 is hidden), 26 internal links, none broken. A one-off "/sign-in/" link in the first crawl could not be reproduced in two full re-crawls (not in any site file).
- PT copy review (pt-PT editor pass, concept_v2.PT_FIX, counted per build: 61 of 62 applied): privacy policy addressed formally → tu everywhere ("concordas", "te registas", "entra em contacto", "Revê esta política…"), "No Resvés Cowork", sentence-case headings, "Oposição", address order; calques → "O que conta são as pessoas", "Coworking é flexibilidade acima de tudo", "Passa o cursor", "Todas as comodidades", "Equipa simpática", "e ainda a sala de reuniões", "Os passes são para quem tem semanas flexíveis", "Um guia rápido sobre os planos", "coworking" (not "cowork"); grammar → "aos preços acresce IVA", "Um bairro onde", "…e a vontade de fazer o bem", "…que te ajudam a concentrar-te", "…e o primeiro pagamento estiver feito", "Tens de aceitar para enviar.", "vais sentir-te em casa!", "Hot desk: seg–sex, 9h00–18h00", "Não membros: 20 € + IVA / hora"; one name per thing → "phone booths", "secretária dedicada", "Sala de reuniões ou evento", "Café e chá", "Luz natural, detalhes pensados e uma comunidade", sentence-case plan names on /pt/planos/. EN to match: plan names in sentence case on /membership/, "Hot desks: Mon–Fri, 9:00–18:00." on /the-space/.
- Open, need the client (facts, not changed): (1) "four private offices" (site-wide, About numbers) vs three rooms + the 3+4 combination (Hub 6/8/12 + Hub 20) — "four options" or "three offices"? (2) meeting-room hours: blog "included", offices FAQ "up to 3 h a day", home "included for members"; (3) Campo de Ourique market: contact "~12 min walk" vs blog "right there"; (4) Premium Team Space: offices page "upper floor, by the entrance" (client email) but the floor plan on The space shows only ground floor and −1; (5) the three blog posts are visible placeholders ("Artigo de exemplo"/"Sample article", 1-min stubs) and the footer links to the blog — write real posts or hide the link before launch; (6) PT plans page h1 still "Coworking é tudo sobre flexibilidade" (word-animated title, left for the copy round).

## 2026-12-20 · One system for heads and cards, every page and width (user)
Measured on all 27 pages at 1440 and 390 (section heads: top title, title, description; h1; every white card), then fixed the outliers (landing.css, "ONE SYSTEM" blocks):
- Top titles: 13 px bold uppercase, ink, on every light ground (the reviews' label was grey on Home and About); one motion (head reveal) — the About "Who we are" label/title also took the generic auto-reveal (double), now only the head reveal.
- Section titles: already one size (42.9 px desktop / 28 px phones) and one motion everywhere; alignment (centred vs left) follows each layout and stays.
- Descriptions: one size and colour — 18 px / 16 px, body colour (#4A4742-family); the Plans lead was 17 px ink, Home "Who we are", About and The space leads were ink.
- Page titles (h1): uppercase on every main and utility page (Contact, 404 and the Plans hero joined Home, About, Offices, The space, thank-you); blog and privacy policy (reading titles) stay sentence case; one size (79 px / 34 px).
- Cards: one radius (--radius-card 28 px) and one resting shadow (hairline + --shadow-rest), hover = hairline + --shadow-card-hover — was 18/20/24/28/32/38 px and four different shadows (Memberships, Plans, blog, About numbers, The space, offices reviews, contact rows and form box, features list on phones). Result: 114 of 128 white cards on desktop and 141 of 145 on phones on the standard; the rest are deliberate (offices-slider card over the photo, nested radius; Hub 20 and the featured plan with their accent ring; the privacy policy contents box).
- Re-checked after: no overflow, no JS errors, no broken links (all pages at 360/768/1440).

## 2026-12-20 · Memberships as a horizontal rail; reviews head (user)
- Memberships (homepage, EN + PT): the four plans and the two "beyond the desk" cards (each with a small "Beyond the desk" kicker) in one row. Desktop: the section holds (sticky, under the header) while the row slides sideways; the whole slide takes at most ~1.1 screens of scroll (2–3 scrolls), then the page goes on; counter 01 / 06 + progress bar under the row. It only holds when the whole section fits the screen (checked: holds at 1280×800, 1366×768, 1440×900, 1920×1080; swipes at 1024×768, tablets, phones). Phones/tablets: native swipe with snap. Head centred as before. The held part is the section's grandchild and the bar is counted, so the page-gap script keeps the standard gap (phones 80, desktop 119). concept_v2.plans_rail + "plans rail" (landing.js) + "PLANS RAIL" (landing.css).
- Reviews head (Home, About): the 4.9 rating is a horizontal green pill (number | stars over "Google rating"), like the offices page; label + title centred against it in their column; phones: centred stack. Home reviews section 874 → 804 px tall on desktop.
- Checked: no overflow / JS errors at 360–1440 on /, /pt/, /about/, /pt/sobre-nos/.

## 2026-12-20 · Section 2 in three columns; offices slider in the site's language; The space as cards (user)
- Section 2 "Who we are" (≥900): three columns again — the video arch in the middle (the hero's video still lands in it), top left: label, title, for whom, purpose; bottom right: what we offer, the values, the calls. Columns 32% / even gaps (--duo-gap), measured even at 1680/1440/1280/1024, no text over the arch in EN or PT. Phones (held scene with fixed slots): title above the arch, purpose + the rest under it ("for whom" and the label hidden on phones, as before; one copy of the purpose is always display:none). concept_v2.about_intro + landing.css "THREE COLUMNS" + landing.js mobile fit counts the label only when shown.
- Offices slider: team sizes as the header's EN|PT pill toggle (ink when chosen); "How big is your team? … people" as labels; the card's kicker as an eyebrow; people and m² as the Plans chips; arrows as the reviews' ring buttons; phones: the slide is one card (photo + text), no empty band.
- The space: the three stories are standard cards (photo filling the left edge, number as a small badge on it, hover lift) instead of rows split by lines.
- Checked: no overflow / JS errors on / and /pt/ at 360–1440.

## 2026-12-20 · Other solutions back as its own section; plan cards restyled (user)
- The two services (virtual office, workshops & events) left the plans rail: their own section right after the offices — centred head: "Other solutions" / "Solutions for your business & growth." (the homepage's earlier title) + "Not ready for a membership? Use our address or host a workshop." (the Plans page's line without the meeting room; PT "Ainda sem plano? Usa a nossa morada ou organiza um workshop."), two standard cards side by side (name + price over a hairline, line, note, call), one under the other on phones; long PT call wraps inside the card. Order: … memberships → offices → other solutions → community film → reviews.
- Plan cards (rail, four now): one structure — name, line, text on top; the access note as a chip; the price list (hairlines, ink prices, like the Plans page) and the price + call always at the bottom, so the rows line up across the cards; price in the display face. The rail is now one grid row, so every card has the tallest card's height (phones 509, tablet 547, desktop 504 px — the first card was 16 px taller). Counter counts by slide progress (01→04).
- Checked: no overflow / JS errors on / and /pt/ at 360–1440; card content stays inside its padding at 360/390/768/1440.
- Same day: section 2 — the middle column (the arch) 32% → 38% of the content width and exactly centred (centre 832/833 at 1680), the left column a little lower (7svh top room). Offices slider on desktop: each slide is one horizontal card — the photo at its own 3:2 on the left, the text on the right (no card floating over a wide panorama crop); inactive slides dimmed; phones unchanged (photo over text). Offices section 1680: 767 px.

## 2026-12-20 · Memberships static, plan cards, image motion, one image radius (user)
- Memberships (home): no longer a held slider. ≥1280 four cards side by side; 1024–1279 two by two; below 1024 the swipe stays (saves height on phones).
- Plan cards: the hairline separators are gone. Price rows use dotted leaders (name …… price) on every row; the foot is the price over the call, no rule above it; the price never wraps.
- The space (section 3): the arch image now enters with the site's image motion (clip from the bottom up, `data-m="image"`).
- One radius for images site-wide: a photo on its own = 28px (card radius); a photo inside a card = 20px; every arch ends in 28px bottom corners (incl. the hero image flying into the section-2 frame, JS end value 20/25 → 28). Full-bleed heroes and the map stay square.

## 2026-12-20 · Offices slider two-up, logos, footer pills, The space cards (user)
- Home offices slider: two cards per screen from 900px (one per view on phones). Each card now speaks the offices-page card language: photo set inside the card (8px inset, 20px corners, 16:9), label, name, chips, one line, "See the details". No dimmed neighbour, soft lift on hover.
- Reviews section: the "Clients & partners · As seen on" title removed (kept as the logo group's aria-label); the logos sit closer under the reviews.
- Footer (every page): WhatsApp + Instagram side by side, smaller pills.
- The space cards: photo inset with 20px corners (was flush to the card edge), the number moved from a badge on the photo to a small label with a dot over the title — same card system as the other pages.

## 2026-12-20 · Frame bugs fixed + About "Who we are" rebuilt (user)
- FIX (site-wide card pass): four things that are not cards had been given a card frame — The space features on desktop (two frames on top of each other while the sets swap), the offices page intro head, the quote section on the offices page (frame wider than the page, form card inside it) and the contact/quote forms (frame inside their own card). All four back to how the live site draws them; a live-vs-new check over all 27 pages at 390/1440 shows no other new frames (the reviews rating pill is the intended one).
- FIX: the English About page showed "…thoughtful details e a community" — the pt-PT "&" → "e" correction ran on the EN page too; now PT only.
- About · Who we are: same three columns as the homepage — top left "Who we are" + "Independent, locally owned." + one line (Campo de Ourique; collaboration, authenticity, creativity); the arch in the middle (the hero photo flies into it, centred); bottom right our purpose, the three values as numbered pills, "Book a visit" + "See the space". The rainbow-coloured values are gone (one accent). Desktop: both blocks come in with the flight, like the homepage; phones: claim → arch → purpose, one calm entrance.
- To confirm with the client: the new About claim "Independent, locally owned." / "Independente, de gestão local." (taken from the homepage kicker "Independent & locally-owned").

## 2026-12-20 · Round 4 (user)
- Home · The space: numbers removed from the three cards; the photo on the right has the same shape as the "Who we are" frame (round top, 28px bottom corners; first done as a capsule by mistake, corrected) and rises from the bottom (clip opens + photo settles, 1.2 s) once a third of it is on screen — the generic image entrance had already finished below the fold.
- Home · offices slider: horizontal cards again (photo left, text right), two per screen from 1200px, one with the next peeking 900–1199, stacked on phones — about half the height of the vertical version.
- Home · Other solutions: two wide cards across the page width on their own grounds (sage · linen, not the white plan cards), a photo in each, a kicker, the price, what's included (from resvescowork.pt and our own copy: registration + mail, 12 months, prices without VAT; whiteboard, projector, coffee, water, wifi, up to 20 people), the call. NOTE: resvescowork.pt says workshops "up to 15 people", our site says 20 — to confirm with the client.
- Google rating boxes (home, About, offices): the footer's green (--color-brand-green) instead of a darker mix.
- Home hero speed: the hero copy waited for all deferred scripts (~1.6 s: a 1.8 MB stylesheet + 195 KB script). A tiny inline script at the end of <body> now starts the hero and the heads already on screen right after the first paint (~0.5 s); the sub line and stats delays were shortened too. Same on every page with hidden heads.
- FIX (arches, site-wide): a 999px top radius made the browser scale every corner of the arch down (the radii overflow the box), so the 28px bottom corners rendered ~7px and looked square. Each arch now gets its exact top radius (half its width, landing.js → --arch-r): home "The space" photo, About arches, 404, quote/visit photos — all with real 28px bottom corners, like the "Who we are" frame. The space photo on phones = 25px top / 28px bottom, like that frame there.
- Other solutions: its own lighter ground (--cream-50 #FCFAF6, an existing token — not pure white) with the same soft fades as every section, so the two boxes stand out.
- FIX home load: the intro inside the hero ("Who we are") could show on the left for a moment before landing.js laid the hero out and the film covered it (more visible now that the hero starts earlier). It stays hidden until the layout is decided (hero.is-set); the stats row no longer flashes in the first frame.
- FIX home offices slider: the hover shadow was cut at the bottom (the scroll track clips) — 72px of room inside the track, taken back with negative margins (layout unchanged).
- Phones: the sticky header is 56px instead of 72px (--header-h 3.5rem ≤767px; everything that reads --header-h follows).

## 2026-12-20 · Homepage review fixes (user picked items 1, 2, 5, 6, 7, 8, 9)
- The space photo: no empty beige box before it rises (frame background now transparent).
- Other solutions kicker ("For your company / For your event"): label ink instead of orange — readable on the sage / linen grounds (was 2.5:1).
- Phones: text links (See the details, All features, See the four offices…) are 24px tall (were ~20px) — the minimum touch size.
- Features: the cards span the same content width as every other section (were capped at 1216px and centred).
- Offices slider on phones: each card is as tall as its own content (no gap above "See the details").
- Memberships: each plan card enters as one piece (the price rows no longer appear one by one).
- Speed: the build writes the stylesheet's specificity chains ':root:root…' as '.r.r…' (same specificity per step; every page's <html> has class "r"). 1.8 MB → 1.36 MB; first paint ~700 → ~430 ms, scripts done ~1.56 → ~1.26 s on the homepage. Verified: computed styles of all 42,540 elements on 27 pages × 2 widths identical before/after (only running loop animations differ by timing).
- Not changed (needs approval — contrast): white on the footer green; "All features" green link; orange words in headings.
- Home · Features: horizontal cards on every width (icon left, name + note right, centred); two columns 768–1199, three from 1200, one on phones.
- Home · The space cards on phones (<600px): stacked — photo across the top (inset, 20px corners, 2:1), title + text below at the phone body size (the thumbnail-left layout squeezed the text into ~210px).

## 2026-12-20 · Published (user)
- Every page now carries the homepage's footer (EN/PT): build step concept_v2.footers_like_home() — keeps a page's id="contact" anchor and marks its own Explore link aria-current.
- Deployed: Resves main 04bc0e5 → resves.vercel.app (Vercel READY, production), stamp 202612201351 (new stylesheet name = browser/CDN cache reset). Source: master → origin/source 28a92d2. /private-offices-v1/ and -v2/ (+ PT) untouched: 12 files md5-checked before/after; v2 still loads its own app-v2/landing-v2 files.
- (2026-12-20, user) Home: Features moved right under the private offices (order: hero → The space → Memberships → Private offices → Features → Other solutions → Community → Reviews), EN + PT; concept_v2.features_after_offices.
- (2026-12-20, user) Home offices slider: team-size numbers removed; autoplay every 6 s (back to the first after the last; waits on hover, keyboard focus, off screen, hidden tab, with the pause button; none with reduced motion); the nav is an office timeline under the cards — each office's name over a thin line that fills while its slide is on, click = go there; prev · pause · next under it; phones: the lines + the active name by the arrows. Deployed.
- (2026-12-20, user) The space page, "RESVÉS" wordmark → film statement: faster and smoother, same look. The clip streams and plays at once (it was downloaded whole into memory first) and starts loading 1.5 screens early; the letters are open from the start and the film fades in behind them (no 1.3 s letter-by-letter mask rewrite); the zoom scales + fades the whole wordmark as one composited layer (was the huge masked rect re-rendered at up to 60× per frame), 1.1 s instead of 2.2 s. Frame time during the zoom: median 33 → 17 ms.
- (2026-12-20, user) Homepage intro (preloader) back — homepage only (EN + PT), on the first load of a visit (sessionStorage; ?intro=1 always plays it), never with reduced motion; desktop timeline ~25% shorter, waits at most 1.5 s for the clip (was 5 s). ≈4.9 s on desktop.
- (2026-12-20, user) Home section 2: the purpose line ("A space where people feel welcome…") flashed in the hero for ~1 s on load (an observer marked the intro "on" before the hero had pinned) — fixed; its words now rise in one after another when section 2 arrives, then light up with the scroll as before.
- (2026-12-20, user) Home on PHONES: The space cards show an icon (the Features line icons: art · coffee · conversation) instead of the photo (<600px); Memberships: the plan names as pills under the swipe (no "01 / 04"), plan cards tighter (20/18px padding, closer rows); Private offices: the office names as pills (active dark, its line fills during autoplay; the pause sits by the price), cards of one height, "Explore the offices" + "Request a quote" side by side; Reviews: the card in front large, the two others peeking at the sides (tap or swipe brings them forward), a segment per review between the arrows, the Google rating under the reviews; Features: icons 58px (were 42); footer: the copyright and the legal links apart, links 32px tall and underlined. The spacing script (landing.js) leaves the pills and the re-ordered phone reviews alone. Desktop unchanged.
- (2026-12-20, user, correction) The space statement: the original motion is back (letters open one by one when the section arrives, the first scroll zooms through them into the film) — quicker: letters 70 ms apart / 380 ms each (was 140 / 600), zoom 1.3 s (was 2.2 s), the line over the film from 70 % of the zoom and ≈1.2 s for all its words (was 86 % and ≈2.7 s). The clip still streams at once and loads early. RESVÉS is centred in the visible area under the header (measured: word centre = visible centre at 1440×900, 1680×880, 1280×720).
- (2026-12-20, user) Scroll "jumps" on The space, Memberships and About: the held scenes took over the wheel 0.6 of a screen before their top, so one wheel glided a long way down by itself. They now take over only when the scene's top reaches the top of the screen (lead 0); the steps inside are unchanged. Homepage untouched.
- (2026-12-20, user) Memberships page: the homepage's lighter Other-solutions ground also applied there (same section id, and the page body carries "hp") — a light band with soft edges read as a shadow, most visible on phones. Now homepage only.
- (2026-12-20, user) Memberships hero: the entrance sequence (lines → film → sticker word → TO A YEAR → sub → calls) compressed: 0.75 s per line, delays 0.05–0.72 s (were 0.15–2.15 s, 1.1 s each). Measured: rotating word ≈1.0 s (was ≈2.0), calls ≈1.4 s (was ≈3.0), desktop and phone.

- 2026-12-20 · Homepage Private offices slider nav simplified (user): the office-name timeline row and the pause button are gone; the nav is now the common ← dots → (active dot = short pill with a quiet autoplay fill). Autoplay still waits on hover/keyboard focus/off-screen and stops for good after the first arrow, dot, key or swipe. Desktop: nav left, price + calls right; phone: nav centred above the price.
- 2026-12-20 · One type family (user): PT Sans everywhere (headings, text, labels, buttons, menu); Ubuntu no longer loaded (fonts.css), buttons PT Sans bold.
- 2026-12-20 · One icon family (user): plain line icons on a 48 grid (the homepage Features set). The client's raster icons (img/icons/*.webp) are replaced by line drawings of the same thing (concept_v2.icons_all, all pages except the v1/v2 copies); coloured blocks/dots behind icons removed; every line icon drawn at the same on-screen stroke (landing.js: 1.6px, 1.4px/1.25px for small icons).
- 2026-12-20 · The space: RESVÉS letters now enter one by one (rise + fill, 110 ms apart, 700 ms each) as soon as the visitor scrolls out of the hero (desktop/tablet; phones keep the plain statement box).
- 2026-12-20 · Membership hero: the small film is a full capsule again (site-wide card radius had overridden it); the opened film's copy ("Every plan…") is centred over an even shade, desktop and phone.
- 2026-12-20 · Membership Other solutions: the cards now sit on the page container's edges like every other section (were held to 1420px); the coloured dots behind its icons removed.
- 2026-12-20 · Reviews on phones: fixed the front card drifting off screen after a swipe (the old row slide `translate` still ran); the three reviews loop in place; the peeking side cards show as clean edges (their text only on the front card).
- 2026-12-20 · Footer on phones: copyright line and legal links closer (−12px).
- 2026-12-20 · About on phones: the photos (aw__pic, apn__pic) are plain rounded boxes, no arch tops.
- 2026-12-20 · Homepage Memberships: the hours/access note is a compact chip (16px icon, 13px text, 26px high; phones 12px, one line, wraps only under 360px).
- 2026-12-20 · Speed pass (user): layout read/write interleaving removed in landing.js (heading line split, hero number counters, arch radii, icon strokes) — fewer forced style/layout recalculations on load.
