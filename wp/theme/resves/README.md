# Resvés Cowork — WordPress theme

The finished static site (`/home/coder/resves`, staged with `tools/stage.py`) turned into a WordPress theme: every page
is a page template, every piece of content is an ACF field (EN and PT), and the markup, classes, motion and scripts are
the same as the static build.

## What you need

- WordPress 6.4+, PHP 8.0+
- **ACF Pro** (or the free **Secure Custom Fields**, which has repeaters and options pages)
- **Polylang** (free) for the Portuguese pages — languages `en` (default, English UK) and `pt` (Português, pt_PT),
  “hide the language code for the default language”, URLs `/pt/…`
- WP-CLI, to fill the site in one go (`wp resves seed`)

No page builder, no form plugin (the forms post to the theme's own endpoint), no SEO plugin needed (the theme prints
the title, description, canonical, hreflang, Open Graph and JSON-LD; with Yoast or Rank Math active it leaves those to
the plugin and keeps hreflang + JSON-LD).

## Install

1. Copy this folder to `wp-content/themes/resves/` and activate **Resvés Cowork**.
2. Activate ACF Pro (or SCF) and Polylang; in Languages add English (default) and Português (`pt`).
3. `wp resves seed` — creates the pages in both languages with their templates, links the translations, imports the
   photos and clips into the Media Library, fills every field and Site settings, sets Home as the front page and Blog
   as the posts page, and adds the three sample stories. Safe to run again (it updates instead of duplicating).
   `--dry-run` lists what it would do; `--only=pages|options|posts` runs one part.
4. Settings → Permalinks: “Post name”. Old URLs → `docs/URL_REDIRECT_MAP.md` (Redirection plugin or the server).
5. Site settings → Integrations: GTM ID, Cookiebot ID, booking link, form recipient. Empty = off.

## Where things are edited

| What | Where |
|---|---|
| A page's texts, photos, lists | the page itself (Pages → …), one tab per section; the PT page has its own copy |
| Phone, email, WhatsApp, address, hours, legal, reviews, logos, footer, pop-up forms | Site settings → English / Português |
| SEO title, description, share image, JSON-LD | the page → SEO tab |
| Small interface texts (form labels, buttons, aria labels) | Languages → Translations, group “Resvés” (defaults in `inc/strings.php`) |
| Blog stories | Posts (cover = featured image; “Sample post” tick on the right) |
| Form entries | Enquiries (kept for the period set in Site settings, then deleted) |

Title fields use a small markup so the design's highlights stay editable: `*words*` = highlighted, `_words_` = smaller
connecting words, `|` = the title continues on its next line (where the design has two lines). Example:
`Private offices | _in the heart of_ *Lisbon*`.

## How it is built (for developers)

Do not edit the generated files by hand: change the static site or the specs and build again.

```
LANDING_ONLY=0 python3 tools/stage.py /home/coder/resves-preview   # the static site (source of truth)
python3 tools/wp/build.py /home/coder/resves-preview                # → wp/theme/resves/ (stops if any check fails)
python3 tools/wp/verify_pages.py                                    # whole pages, EN + PT, vs the static site
```

- `tools/wp/spec_*.py` say which element of which section is which field (`Text`, `Marked` titles, `Img`, `Link`,
  `Rep` repeaters, `Opt` = Site settings, `Tpl` = values built from other fields …). `spec_chrome.py` covers the
  header, footer, pop-ups, WhatsApp button and quote bar.
- `tools/wp/engine.py` turns the specs + the staged HTML into template parts, ACF JSON, the seed content and the UI
  strings, and **proves every part**: rendering it with the extracted EN and PT values must give back the static page.
  Every PHP helper the templates call (`inc/render.php`) has a Python twin there.
- Hand-written parts of the theme live in `tools/wp/theme_static/` (this README, `functions.php`, `inc/*.php`,
  `header.php`, `footer.php`, blog templates) and are copied over on each build.

| Generated | From |
|---|---|
| `templates/*.php` (Template Name …), `home.php`, `single.php`, `404.php` | page shells of the static build |
| `template-parts/<page>/<section>.php`, `template-parts/chrome/*.php` | specs + static HTML |
| `acf-json/*.json` | specs (ACF Local JSON: Custom Fields → Sync if the admin asks) |
| `inc/strings.php`, `inc/icons.php`, `inc/shells.php` | EN/PT differences, icon SVGs, sprite + font faces |
| `seed/content.json` | the current content, EN and PT, read back from the static pages |
| `static/` | CSS, JS, fonts, images and clips of the static build |
