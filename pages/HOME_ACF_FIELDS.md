# Home — ACF field map

Every editable block in `pages/index.html` carries a `data-acf` attribute with its field name. PT uses the same fields on the `/pt/` page.

| Section | Field | Type | Notes |
| --- | --- | --- | --- |
| Hero | `hero_eyebrow` | Text | |
| | `hero_title` | Text | One accent phrase wrapped in `<em>` (lighter weight). Keep "coworking space in Lisbon" for SEO |
| | `hero_intro` | Textarea | New short line (live hero has none); factual only |
| | `hero_cta_primary` | Link | Opens the visit modal; falls back to `/contact/` |
| | `hero_cta_secondary` | Link | |
| | `hero_image` | Image | 3:2, no identifiable people until consent (Q27) |
| | `hero_facts` | Repeater: value, label | Rating, since, seats, walk time |
| Brand statement | `statement` | Text | Live About sentence; inline photo slots are part of the template, not the field |
| Location (editorial) | `place_label`, `place_statement`, `location` | Text / Text / Group | Live location sentence, word for word; accent phrase in `<em>` |
| Private offices | `po_title`, `po_intro`, `po_text` | Text / Textarea | Live site copy |
| | `po_image` | Image | 4:5 |
| | `po_offices` | Repeater: name, area_m2 (number, optional), price (number) | Empty area = pending state (Office 4). Scale bar = area ÷ largest area |
| Memberships | `plans_title`, `plans_intro` | Text | |
| | `plans` | Repeater: name, description, from (bool), price, unit, note, anchor | Links to `/membership/#anchor`; Meeting room card opens the visit form (meeting-event) |
| | `plans_also` | Repeater: label, anchor | |
| The space | `space_title`, `space_text` | Text / Textarea | |
| | `space_image_1` (arch), `space_image_2` | Image | |
| | `space_features` | Repeater: label | |
| Community | `community_title`, `community_quote`, `community_text` | Text | |
| | `rating` | Group: value | Review count left out until K11 is settled |
| Closing | `closing_title`, `closing_text` | Text | |
| Options page | phone, email, whatsapp_url, instagram_url, hours, legal_company_name, legal_nif, livro_reclamacoes_url | Text / URL | Footer, drawer and closing band read these |

Prices are shared with Memberships and Private offices from one source (options or a Prices CPT), so they cannot drift apart.
