"""v609 ACF structure for the WordPress build (ACF Pro, Local JSON). Run: python3 tools/make_acf.py

Writes wp/acf-json/group_resves_*.json (drop the folder into the theme as acf-json/ — ACF loads and syncs it) and
docs/ACF_FIELDS.md (the same structure as a table, with where each field shows on the prototype).

How it is cut:
  • Site settings (Options page `resves-site`): everything shared by several pages — contact/NAP, hours, legal, prices
    and plans, other solutions, features, reviews, partner logos, the closing block, footer, forms, 404. Edit once,
    every page (EN and PT) updates. With Polylang each language gets its own options (pll_register_string / options
    per language), so the PT values live next to the EN ones.
  • One field group per page template (page-home.php, page-private-offices.php, …). The same group serves the EN page
    and its PT translation; Polylang links them.
  • Blog posts: the body is the normal editor; ACF adds standfirst, card image, category label and "sample" flag.
Field names follow the prototype's data-acf attributes where they exist (hero_title, intro_text, plans_title …), so
the markup in pages/*.html maps 1:1 to get_field() calls. Design-only parts (drawings, icons, motion) are not fields.
"""
import hashlib
import time
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'wp' / 'acf-json'
DOC = ROOT / 'docs' / 'ACF_FIELDS.md'


def key(*p):
    return 'field_' + hashlib.md5('/'.join(p).encode()).hexdigest()[:13]


def F(p, name, label, typ, **kw):
    d = {'key': key(*p, name), 'label': label, 'name': name, 'type': typ, 'instructions': kw.pop('help', '')}
    d.update(kw)
    return d


def text(p, n, l, req=0, **kw): return F(p, n, l, 'text', required=req, **kw)
def area(p, n, l, **kw): return F(p, n, l, 'textarea', rows=3, new_lines='br', **kw)
def rich(p, n, l, **kw): return F(p, n, l, 'wysiwyg', tabs='visual', toolbar='basic', media_upload=0, **kw)
def link(p, n, l, **kw): return F(p, n, l, 'link', return_format='array', **kw)
def img(p, n, l, **kw): return F(p, n, l, 'image', return_format='id', preview_size='medium', **kw)
def video(p, n, l, **kw): return F(p, n, l, 'file', return_format='url', mime_types='mp4,webm', **kw)
def num(p, n, l, **kw): return F(p, n, l, 'number', **kw)
def yes(p, n, l, d=0, **kw): return F(p, n, l, 'true_false', ui=1, default_value=d, **kw)
def url(p, n, l, **kw): return F(p, n, l, 'url', **kw)
def email(p, n, l, **kw): return F(p, n, l, 'email', **kw)
def sel(p, n, l, ch, d=None, **kw): return F(p, n, l, 'select', choices=ch, default_value=d, return_format='value', **kw)
def tab(p, l): return F(p, 'tab_' + l.lower().replace(' ', '_').replace('·', ''), l, 'tab', placement='top')
def group(p, n, l, subs): return F(p, n, l, 'group', layout='block', sub_fields=subs)
def rep(p, n, l, subs, mn=0, mx=0, btn='Add', **kw):
    return F(p, n, l, 'repeater', layout='block', min=mn, max=mx, button_label=btn, sub_fields=subs, **kw)


def head(p, pre, title_req=1):
    """eyebrow + title (the coloured last part is its own field, as on every section title) + lead, named <pre>_…"""
    return [text(p, f'{pre}_eyebrow', 'Eyebrow (small label above the title)'),
            text(p, f'{pre}_title', 'Title', title_req), text(p, f'{pre}_title_accent', 'Title · coloured part (clay, shown after the title)'),
            area(p, f'{pre}_lead', 'Lead / description')]


ICONS = {k: k for k in ('location', 'hours', 'meeting-room', 'phone-booth', 'coffee', 'lounge', 'terrace', 'art-culture', 'internet',
                        'table-chair', 'locker', 'print', 'mail', 'wellbeing', 'pet', 'cleaning', 'staff', 'community', 'kitchen', 'desk')}

# ------------------------------------------------------------------------------------------------------ Site settings
o = ('opt',)
options = [
    tab(o, 'Contact'),
    text(o, 'address_line_1', 'Address · line 1', 1, default_value='Rua Saraiva de Carvalho 1C', help='Exactly the same everywhere (NAP for local SEO).'),
    text(o, 'address_line_2', 'Address · line 2', 1, default_value='1250-240 Lisboa'),
    text(o, 'neighbourhood', 'Neighbourhood', default_value='Campo de Ourique, Lisbon'),
    url(o, 'maps_url', 'Google Maps link (footer address, map buttons)', default_value='https://maps.google.com/?q=Rua+Saraiva+de+Carvalho+1C,+1250-240+Lisboa'),
    text(o, 'phone', 'Phone', 1, default_value='+351 932 034 939'),
    text(o, 'whatsapp', 'WhatsApp number (digits only, for wa.me)', default_value='351932034939', help='PENDING: confirm the WhatsApp number (SERVICES_AND_CONTENT).'),
    email(o, 'email', 'Email', required=1, default_value='hello@resvescowork.pt'),
    rep(o, 'social', 'Social links', [sel(o + ('social',), 'network', 'Network', {'instagram': 'Instagram', 'linkedin': 'LinkedIn', 'facebook': 'Facebook', 'google': 'Google Business Profile'}),
                                     url(o + ('social',), 'url', 'Link', required=1)], 0, 6, 'Add link'),
    text(o, 'team_hours', 'Team on site · hours', default_value='Monday to Friday, 9:00–18:00'),
    text(o, 'visit_hours', 'Visits · hours', default_value='Monday to Friday, 10:00–17:00', help='Questionnaire A Q39 (Mon–Fri 10h–17h); B says “every work day, from 10 am”.'),
    rep(o, 'walk_times', 'Walking times (contact page, location)', [text(o + ('walk_times',), 'place', 'Place', 1), text(o + ('walk_times',), 'time', 'Time (e.g. 5 min walk)'),
        text(o + ('walk_times',), 'map_name', 'Name on the map (short)'), url(o + ('walk_times',), 'route_url', 'Route link (Google Maps)')], 0, 6, 'Add place'),

    tab(o, 'Header'),
    link(o, 'header_cta', 'Header button', help='Default: Book a visit → /contact/. The menu itself is Appearance → Menus (primary, footer).'),
    yes(o, 'show_whatsapp', 'Floating WhatsApp button on every page', 1),

    tab(o, 'Legal'),
    text(o, 'company_name', 'Legal company name', default_value='Nomad Pyramid Unipessoal Lda'),
    text(o, 'nif', 'NIF', default_value='515137146'),
    url(o, 'complaints_url', 'Livro de Reclamações link', default_value='https://www.livroreclamacoes.pt/'),
    link(o, 'privacy_page', 'Privacy policy page'),
    link(o, 'cookie_page', 'Cookie policy page (optional)', help='PENDING legal: only if a separate page is needed.'),

    tab(o, 'Numbers'),
    text(o, 'rating', 'Google rating', default_value='4.9'), url(o, 'rating_url', 'Google reviews link'),
    text(o, 'since', 'Open since', default_value='2019', help='February 2019 (client answers A + B).'), text(o, 'seats', 'Seats', default_value='84'),
    text(o, 'offices_count', 'Private offices', default_value='4'), text(o, 'metro_walk', 'Walk from Rato metro', default_value='5 min'),
    text(o, 'price_from', 'Private offices · from (price)', default_value='€1,100', help='Shown on Home, Private offices and Memberships.'),
    text(o, 'price_from_unit', 'Private offices · unit', default_value='/ office / month + VAT'),
    text(o, 'vat_note', 'VAT note', default_value='Prices are shown without VAT.'),

    tab(o, 'Plans'),
    rep(o, 'plans', 'Plans (Home cards + Memberships cards, same order)', [
        text(o + ('plans',), 'name', 'Name', 1), text(o + ('plans',), 'anchor', 'Anchor (e.g. hot-desk)', 1, help='Keep the current anchors: hot-desk, dedicated-desks, team-spaces, private-offices.'),
        text(o + ('plans',), 'line', 'Who it is for (bold line)'), area(o + ('plans',), 'text', 'Text'),
        text(o + ('plans',), 'note', 'Note (hours / access)'),
        rep(o + ('plans',), 'chips', 'Tags', [text(o + ('plans', 'chips'), 'tag', 'Tag', 1)], 0, 4, 'Add tag'),
        img(o + ('plans',), 'image', 'Photo (Memberships card)'),
        text(o + ('plans',), 'price_label', 'Price · label (e.g. Day Pass, From)'), text(o + ('plans',), 'price', 'Price (e.g. €25 · empty = upon request)'),
        text(o + ('plans',), 'unit', 'Price · unit (e.g. / day)'), text(o + ('plans',), 'on_request', 'Text when there is no price', default_value='Upon request'),
        rep(o + ('plans',), 'rows', 'Price list', [text(o + ('plans', 'rows'), 'label', 'Item', 1), text(o + ('plans', 'rows'), 'price', 'Price', 1)], 0, 8, 'Add price'),
        text(o + ('plans',), 'footnote', 'Footnote (e.g. Except national holidays.)'),
        link(o + ('plans',), 'cta', 'Button', help='PENDING: Nexudus product links (BOOKING_ARCHITECTURE §2); until then Book a visit.'),
        yes(o + ('plans',), 'featured', 'Highlight this card')], 1, 6, 'Add plan'),

    tab(o, 'Other solutions'),
    rep(o, 'other_solutions', 'Other solutions (Home list + Memberships cards)', [
        text(o + ('other_solutions',), 'name', 'Name', 1), text(o + ('other_solutions',), 'price', 'Price'), text(o + ('other_solutions',), 'unit', 'Unit (e.g. / year)'),
        area(o + ('other_solutions',), 'text', 'Text'), rep(o + ('other_solutions',), 'points', 'Points', [text(o + ('other_solutions', 'points'), 'point', 'Point', 1)], 0, 6, 'Add point'),
        text(o + ('other_solutions',), 'note', 'Note under the price (e.g. One time payment …)'),
        text(o + ('other_solutions',), 'on_request', 'Text when there is no price', default_value='Upon request'),
        sel(o + ('other_solutions',), 'drawing', 'Drawing', {'mail': 'Mail / address', 'meeting': 'Meeting room', 'together': 'Workshop / event'}),
        link(o + ('other_solutions',), 'cta', 'Button'), yes(o + ('other_solutions',), 'on_home', 'Show on Home', 1)], 0, 6, 'Add solution'),

    tab(o, 'Features'),
    rep(o, 'features', 'Features (Home row + The space list)', [
        sel(o + ('features',), 'icon', 'Icon', ICONS), text(o + ('features',), 'name', 'Name', 1),
        text(o + ('features',), 'name_accent', 'Name · coloured word (The space list)'),
        text(o + ('features',), 'note_home', 'Short line (Home)'), text(o + ('features',), 'note', 'Line (The space)'),
        yes(o + ('features',), 'on_home', 'Show on Home (six)')], 1, 24, 'Add feature'),

    tab(o, 'Reviews'),
    text(o, 'reviews_title', 'Reviews · card title', default_value='Google reviews'),
    rep(o, 'reviews', 'Reviews (Home, Private offices, About)', [
        text(o + ('reviews',), 'name', 'Name', 1), text(o + ('reviews',), 'role', 'Source line', default_value='Google review'), area(o + ('reviews',), 'quote', 'Quote', required=1),
        num(o + ('reviews',), 'stars', 'Stars', default_value=5, min=1, max=5)], 0, 12, 'Add review'),

    tab(o, 'Partners'),
    yes(o, 'partners_show', 'Show the logo band', 1, help='PAGE_UX §2 row 7: hide until the client confirms the logos (Q29).'),
    text(o, 'partners_eyebrow', 'Eyebrow', default_value='Clients & partners · As seen on'),
    rep(o, 'partners', 'Logos', [img(o + ('partners',), 'logo', 'Logo (SVG/PNG, transparent)', required=1), text(o + ('partners',), 'name', 'Name (alt text)', 1), url(o + ('partners',), 'url', 'Link (optional)')], 0, 40, 'Add logo'),

    tab(o, 'Closing block'),
    text(o, 'close_eyebrow', 'Eyebrow', default_value='Resvés Cowork · Campo de Ourique, Lisbon'),
    text(o, 'close_title', 'Title', default_value='Your next chapter starts here.'), area(o, 'close_text', 'Text'),
    img(o, 'close_image', 'Photo'), link(o, 'close_primary', 'Primary button'), link(o, 'close_secondary', 'Secondary button'),

    tab(o, 'Footer'),
    text(o, 'tagline', 'Tagline', default_value='Work independently, not alone.'),
    rep(o, 'footer_links', 'Explore links', [link(o + ('footer_links',), 'link', 'Link', required=1)], 0, 10, 'Add link'),

    tab(o, 'Forms'),
    email(o, 'form_recipient', 'Send form entries to', help='PENDING: recipient + reply time (BOOKING_ARCHITECTURE §1).'),
    rep(o, 'visit_needs', 'Visit form · "I\'m looking for"', [text(o + ('visit_needs',), 'label', 'Option', 1)], 1, 8, 'Add option'),
    rep(o, 'visit_slots', 'Visit form · time slots', [text(o + ('visit_slots',), 'label', 'Slot (e.g. Morning · 9:00–13:00)', 1)], 1, 4, 'Add slot'),
    rep(o, 'team_sizes', 'Team sizes (visit + quote forms)', [text(o + ('team_sizes',), 'label', 'Range (e.g. 1–2)', 1)], 1, 6, 'Add range'),
    text(o, 'consent', 'Consent line (the words “privacy policy” link to the policy)', default_value='I agree to the privacy policy.'),
    text(o, 'form_kicker', 'Pop-up · small line above the title', default_value='Rua Saraiva de Carvalho 1C · Lisboa'),
    text(o, 'visit_title', 'Visit form · title', default_value='Book a visit'), text(o, 'visit_submit', 'Visit form · button', default_value='Book my visit'),
    area(o, 'visit_success', 'Visit form · thank-you message', default_value='Thank you. We will confirm your visit by email.'),
    text(o, 'visit_days_note', 'Visit form · day hint', default_value='Visits Monday to Friday.'),
    text(o, 'quote_title', 'Quote form · title', default_value='Request a quote'), text(o, 'quote_submit', 'Quote form · button', default_value='Get my quote'),
    area(o, 'quote_success', 'Quote form · thank-you message', default_value='Thank you. We\'ll get back to you with the best available options and a tailored quote.'),
    F(o, 'forms_strings', 'Field labels and errors', 'message', message='Field labels, “(optional)” and the error lines are theme strings: Languages → Translations (Polylang).'),
    link(o, 'thanks_visit', 'Thank-you page · visit'), link(o, 'thanks_quote', 'Thank-you page · quote'),

    tab(o, 'Integrations'),   # v770 launch switches (content/integrations.json on the prototype; read with resves_opt)
    F(o, 'integrations_note', 'How these work', 'message', message='Fill these in the English settings only; Portuguese pages use the English value when theirs is empty. An empty field switches that feature off.'),
    text(o, 'gtm_id', 'Google Tag Manager container ID', placeholder='GTM-XXXXXXX', help='GA4, Google Ads conversions and the Meta Pixel are set up inside GTM. The live site today uses GTM-T43V7BQH (PENDING: reuse it or start a new container).'),
    text(o, 'cookiebot_cbid', 'Cookiebot domain group ID', help='From the Cookiebot account (the live site uses the Cookiebot plugin). Loaded before GTM; consent mode starts with everything denied.'),
    url(o, 'booking_url', 'Visit calendar link (Calendly)', help='When set, every visit form shows “Prefer to choose a time yourself? Open our calendar”. Today: calendly.com/resvescowork/15min (PENDING Q39).'),
    url(o, 'nexudus_hot_desk', 'Nexudus · Hot Desk “Book now” link', default_value='https://portal.resvescowork.pt/home?&v=latest'),
    url(o, 'nexudus_virtual_office', 'Nexudus · Virtual Office “Buy online” link', help='When set, the Virtual Office card’s “Contact us” becomes “Buy online” (PENDING Q38).'),
    num(o, 'leads_retention_months', 'Keep form entries for (months)', default_value=24, min=1, max=120, help='Older entries are deleted automatically each night (GDPR: keep personal data only as long as needed). PENDING: the client’s retention period.'),
    tab(o, '404'),
    text(o, 'nf_title', 'Title', default_value='This page has moved'), text(o, 'nf_title_accent', 'Title · coloured part', default_value='or no longer exists.'),
    area(o, 'nf_text', 'Text', default_value='The link may be old or mistyped. Let’s get you back on track.'),
    rep(o, 'nf_links', 'Quick links', [link(o + ('nf_links',), 'link', 'Link', required=1)], 0, 6, 'Add link'),
]

# ---------------------------------------------------------------------------------------------------------- Pages
# v730: every page group re-cut to the site as it is now (one tab per section, in page order). Names that already
# existed keep their names (and so their keys), so a Sync updates the groups in place.
def title3(p, pre, l='Title', req=0):
    """section title: plain part + coloured part (clay, the highlighted words), named <pre>_title / <pre>_title_accent"""
    return [text(p, f'{pre}_title', l, req), text(p, f'{pre}_title_accent', f'{l} · coloured part')]


def sec(p, pre, lead=True, req=0):
    """eyebrow + title + coloured part (+ lead) — the head every section shares"""
    return [text(p, f'{pre}_eyebrow', 'Eyebrow (small label above the title)'), *title3(p, pre, 'Title', req)] + \
           ([area(p, f'{pre}_lead', 'Lead / description')] if lead else [])


def hero_slides(p, n='hero_slides', l='Hero · slides'):
    return rep(p, n, l, [video(p + (n,), 'video', 'Video (mp4, muted loop · optional)'), img(p + (n,), 'poster', 'Photo / poster', required=1),
                         text(p + (n,), 'name', 'Name (slide nav / screen readers)'), text(p + (n,), 'caption', 'Caption')], 1, 6, 'Add slide',
               help='PENDING Q27: clips with members’ faces only after the client confirms consent.')


def stats(p, n, l, mx=4):
    return rep(p, n, l, [text(p + (n,), 'value', 'Value (e.g. 4.9, 2019, 84, 5 min)', 1), text(p + (n,), 'label', 'Label', 1)], 0, mx, 'Add figure',
               help='Only confirmed numbers (Site settings → Numbers).')


def rotating(p, n, l):
    return rep(p, n, l, [text(p + (n,), 'word', 'Word(s)', 1)], 0, 8, 'Add word')


def reviews_head(p, pre='community'):
    """the reviews section — head only; the rating, the cards and the card title come from Site settings → Reviews"""
    return [tab(p, 'Reviews'), text(p, f'{pre}_label', 'Eyebrow'), *title3(p, pre), area(p, f'{pre}_text', 'Text'),
            img(p, f'{pre}_title_image', 'Small photo inside the title (optional)'),
            text(p, 'reviews_label', 'Label above the cards', default_value='What our members say', help='The rating and the reviews come from Site settings → Reviews.')]


def partners_head(p):
    return [tab(p, 'Partners'), yes(p, 'partners_on', 'Show the logo band on this page', 1), text(p, 'partners_eyebrow', 'Eyebrow'),
            *title3(p, 'partners'), F(p, 'partners_note', 'Logos', 'message', message='The logos come from Site settings → Partners.')]


h = ('home',)
home = [
    tab(h, 'Hero'), text(h, 'hero_label', 'Eyebrow (kicker)'),
    text(h, 'hero_title', 'H1 · first line', 1, default_value='Coworking'), text(h, 'hero_title_line2', 'H1 · second line', default_value='in'),
    text(h, 'hero_title_accent', 'H1 · coloured word', default_value='Lisbon', help='Keep the H1 keyword “Coworking in Lisbon” (SEO_ARCHITECTURE).'),
    area(h, 'hero_subtitle', 'Subtitle (one line per row)'), link(h, 'hero_cta', 'Button'), link(h, 'hero_cta_2', 'Second button'),
    stats(h, 'hero_stats', 'Figures under the buttons'), hero_slides(h),
    tab(h, 'Intro'), text(h, 'intro_statement', 'Statement · first line'), text(h, 'intro_statement_accent', 'Statement · coloured word'),
    text(h, 'intro_statement_end', 'Statement · last words (italic)'), area(h, 'intro_sub', 'Lead'), area(h, 'intro_text', 'Text'),
    img(h, 'intro_image', 'Photo (the hero photo lands here)'), yes(h, 'intro_price', 'Show the private-office “from” price', 1), link(h, 'intro_cta', 'Button'),
    tab(h, 'Concept'), *sec(h, 'concept'),
    rep(h, 'concept_panels', 'Panels (photo + step)', [text(h + ('concept_panels',), 'step', 'Step label (e.g. Natural light)'),
        img(h + ('concept_panels',), 'image', 'Photo', required=1), text(h + ('concept_panels',), 'title', 'Title', 1),
        text(h + ('concept_panels',), 'title_accent', 'Title · coloured words'), area(h + ('concept_panels',), 'text', 'Text'),
        link(h + ('concept_panels',), 'link', 'Link (optional)')], 1, 4, 'Add panel'),
    tab(h, 'Features'), *sec(h, 'features', False), link(h, 'features_link', 'Link (All features)'),
    F(h, 'features_note', 'Cards', 'message', message='The six cards are the features marked “Show on Home” in Site settings → Features.'),
    tab(h, 'Memberships'), *sec(h, 'memberships'), link(h, 'memberships_link', 'Link (Compare all plans)'),
    F(h, 'memberships_note', 'Cards', 'message', message='The cards and prices come from Site settings → Plans.'),
    tab(h, 'Other solutions'), *sec(h, 'other', False),
    F(h, 'other_note', 'Rows', 'message', message='The rows are the solutions marked “Show on Home” in Site settings → Other solutions.'),
    tab(h, 'Community film'), text(h, 'connection_eyebrow', 'Eyebrow'), *title3(h, 'connection'), area(h, 'connection_lead', 'Text'),
    video(h, 'connection_video', 'Film (mp4, muted loop)'), img(h, 'connection_image', 'Poster / photo', required=1), link(h, 'connection_cta', 'Button'),
    *reviews_head(h),
    *partners_head(h),
]

po = ('offices',)
offices = [
    tab(po, 'Hero'), text(po, 'hero_label', 'Eyebrow (kicker)'), text(po, 'hero_title', 'H1 · first line', 1, default_value='Private offices'),
    text(po, 'hero_title_line2', 'H1 · second line', default_value='in the heart of'), text(po, 'hero_title_accent', 'H1 · coloured word', default_value='Lisbon'),
    area(po, 'hero_subtitle', 'Subtitle'), rep(po, 'hero_facts', 'Facts under the price', [text(po + ('hero_facts',), 'text', 'Fact', 1)], 0, 4, 'Add fact'), link(po, 'hero_cta', 'Button'), text(po, 'hero_note', 'Note link text'), hero_slides(po),
    tab(po, 'Intro'), text(po, 'intro_statement', 'Statement · first words'), text(po, 'intro_statement_accent', 'Statement · coloured words'),
    text(po, 'intro_statement_end', 'Statement · last words'), text(po, 'intro_link', 'Link under the photos (to What’s included)'), area(po, 'intro_text', 'Text'),
    img(po, 'intro_image', 'Photo (the hero photo lands here)'), img(po, 'intro_image_2', 'Second photo'),
    link(po, 'intro_cta_quote', 'Button · quote'), link(po, 'intro_cta_visit', 'Button · visit'),
    tab(po, 'Included'), text(po, 'included_label', 'Eyebrow'), text(po, 'included_title', 'Title'), text(po, 'included_title_accent', 'Title · coloured word'),
    text(po, 'included_title_line2', 'Title · second line'), text(po, 'included_subtitle', 'Lead'), area(po, 'included_text', 'Text'),
    rep(po, 'included_groups', 'Boxes (three)', [text(po + ('included_groups',), 'title', 'Box title', 1), img(po + ('included_groups',), 'image', 'Photo (scene behind)'),
        rep(po + ('included_groups',), 'items', 'Items', [sel(po + ('included_groups', 'items'), 'icon', 'Icon', ICONS), text(po + ('included_groups', 'items'), 'text', 'Text', 1),
            yes(po + ('included_groups', 'items'), 'tbc', 'To be confirmed (shows the tbc mark)', help='PENDING: water/electricity, daily cleaning, fruit (brief conflicts).')], 1, 8, 'Add item')],
        1, 4, 'Add box'),
    tab(po, 'Offices'), text(po, 'offices_label', 'Eyebrow'), text(po, 'offices_title', 'Title · first words'), text(po, 'offices_title_accent', 'Title · coloured word'),
    text(po, 'offices_title_end', 'Title · last words'), img(po, 'offices_title_image', 'Small photo inside the title'),
    text(po, 'offices_subtitle', 'Lead'), text(po, 'offices_available', 'Badge (availability)', help='PENDING: “Free from January 2027” needs the client’s OK.'),
    rep(po, 'offices', 'Offices', [text(po + ('offices',), 'name', 'Name', 1),
        text(po + ('offices',), 'area', 'Area (m²) — empty = “Area to be confirmed”', help='Client, Dec 2026: Office 1 17 · Office 3 30 · Office 4 40 · Offices 3 + 4 70.'),
        num(po + ('offices',), 'desks', 'Capacity (people)'), text(po + ('offices',), 'price', 'Price / month (e.g. €1,100)'), text(po + ('offices',), 'fit', 'For whom (e.g. For a small team.)'),
        sel(po + ('offices',), 'status', 'Status', {'available': 'Available', 'soon': 'Available soon', 'taken': 'Taken'}, 'available'), text(po + ('offices',), 'available_from', 'Available from'),
        F(po + ('offices',), 'gallery', 'Photos', 'gallery', return_format='id', preview_size='medium', min=0, max=8, instructions='PENDING: which photo shows which office.'),
        link(po + ('offices',), 'cta', 'Button (default: Request a quote)')], 1, 8, 'Add office'),
    group(po, 'team_space', 'Premium Team Space (client, Dec 2026)', [text(po + ('team_space',), 'label', 'Eyebrow'), text(po + ('team_space',), 'name', 'Name', 1, default_value='Premium Team Space'),
        area(po + ('team_space',), 'text', 'Text'), img(po + ('team_space',), 'image', 'Photo'), text(po + ('team_space',), 'area', 'Area (m², approx.)', default_value='90'),
        num(po + ('team_space',), 'people', 'Capacity (people)'), text(po + ('team_space',), 'tables', 'Tables line', default_value='large eight-person tables'),
        rep(po + ('team_space',), 'features', 'Features', [text(po + ('team_space', 'features'), 'text', 'Feature', 1)], 0, 8, 'Add feature'),
        text(po + ('team_space',), 'price', 'Price / month', help='Indicative (€6,000 + VAT) until the client confirms.'), text(po + ('team_space',), 'price_label', 'Price label', default_value='Indicative price'),
        link(po + ('team_space',), 'cta_visit', 'Button · visit'), link(po + ('team_space',), 'cta_quote', 'Button · quote')]),
    text(po, 'offices_cta', 'Call line'), link(po, 'offices_cta_quote', 'Button · quote'), link(po, 'offices_cta_visit', 'Button · visit'),
    tab(po, 'Location'), text(po, 'location_label', 'Eyebrow'), text(po, 'location_title', 'Title'), text(po, 'location_title_accent', 'Title · coloured word'),
    text(po, 'location_subtitle', 'Lead'), text(po, 'location_area_label', 'Neighbourhood · label', default_value='Campo de Ourique'),
    text(po, 'location_big', 'Neighbourhood · big line'), area(po, 'location_text', 'Neighbourhood · text'),
    F(po, 'location_images', 'Photos (three, they move in turn)', 'gallery', return_format='id', preview_size='medium', min=0, max=3),
    img(po, 'location_image', 'Map image (SVG)', help='Map data © OpenStreetMap contributors — keep the credit in the footer.'),
    rep(po, 'location_find', 'Points (icon + line)', [sel(po + ('location_find',), 'icon', 'Icon', ICONS), text(po + ('location_find',), 'place', 'Line', 1),
        text(po + ('location_find',), 'time', 'Walk time (optional)')], 0, 6, 'Add point'),
    text(po, 'location_find_title', 'Map card · label', default_value='Find us here'),
    *reviews_head(po),
    tab(po, 'FAQ'), text(po, 'faq_label', 'Eyebrow'), text(po, 'faq_title', 'Title'), text(po, 'faq_title_accent', 'Title · coloured word'), area(po, 'faq_intro', 'Intro'),
    rep(po, 'faq', 'Questions', [text(po + ('faq',), 'question', 'Question', 1), rich(po + ('faq',), 'answer', 'Answer', required=1),
        yes(po + ('faq',), 'schema', 'Add to FAQ rich results (only confirmed answers)', 1)], 1, 12, 'Add question'),
    link(po, 'faq_cta', 'Button under the questions'),
    tab(po, 'Quote'), text(po, 'quote_label', 'Eyebrow'), text(po, 'quote_title', 'Title'), text(po, 'quote_title_accent', 'Title · coloured word'),
    text(po, 'quote_subtitle', 'Lead'), area(po, 'quote_text', 'Text'), text(po, 'quote_sign', 'Sign-off'),
    F(po, 'quote_note', 'Form', 'message', message='Form labels, team sizes, recipient and the thank-you message: Site settings → Forms.'),
]

m = ('membership',)
membership = [
    tab(m, 'Hero'), text(m, 'hero_title', 'H1 · first words', 1, default_value='Coworking is all about'), text(m, 'hero_title_accent', 'H1 · coloured word', default_value='flexibility'),
    text(m, 'hero_title_from', 'H1 · “from a day”'), text(m, 'hero_title_to', 'H1 · “to a year.”'),
    rotating(m, 'hero_words', 'Words that turn in the middle (passes, hot desk …)'), area(m, 'hero_subtitle', 'Subtitle'),
    link(m, 'hero_cta', 'Button'), text(m, 'hero_jump', 'Jump link text (to the plans)'),
    video(m, 'hero_video', 'Film (mp4, muted loop)'), img(m, 'hero_poster', 'Film · poster', required=1),
    text(m, 'intro_title', 'Text over the film · title'), text(m, 'intro_title_accent', 'Text over the film · coloured part'), area(m, 'intro_text', 'Text over the film'),
    stats(m, 'intro_figures', 'Figures over the film (e.g. Day pass 25€)', 4),
    tab(m, 'Plans'), text(m, 'plans_eyebrow', 'Eyebrow'), *title3(m, 'plans'), area(m, 'plans_subtitle', 'Lead'),
    F(m, 'plans_note', 'Cards', 'message', message='The cards, tags, photos and price lists come from Site settings → Plans.'),
    tab(m, 'Other solutions'), text(m, 'other_eyebrow', 'Eyebrow'), *title3(m, 'other'), area(m, 'other_subtitle', 'Lead'),
    F(m, 'other_note', 'Cards', 'message', message='The three cards come from Site settings → Other solutions.'),
]

s = ('space',)
space = [
    tab(s, 'Hero'), text(s, 'hero_kicker', 'Eyebrow'), text(s, 'hero_title', 'H1 · first line', 1), text(s, 'hero_title_line2', 'H1 · second line'),
    text(s, 'hero_title_accent', 'H1 · coloured words'), rotating(s, 'hero_words', 'Words that turn after the title (optional)'),
    area(s, 'hero_subtitle', 'Subtitle (one line per row)'), link(s, 'hero_cta', 'Button'), link(s, 'hero_more', 'Second link'),
    tab(s, 'Statement'), text(s, 'space_label', 'Eyebrow'), area(s, 'space_statement', 'Statement', help='Wrap words in <em> to colour them.'),
    video(s, 'space_video', 'Film (mp4, muted loop)'), img(s, 'space_poster', 'Film · poster'),
    tab(s, 'Floors'), text(s, 'floors_eyebrow', 'Eyebrow'), *title3(s, 'floors'), area(s, 'floors_subtitle', 'Lead'),
    rep(s, 'floors', 'Floors', [text(s + ('floors',), 'name', 'Name', 1), text(s + ('floors',), 'tags', 'Tags (separate with ·)'), area(s + ('floors',), 'text', 'Text'),
        img(s + ('floors',), 'image', 'Photo', required=1), video(s + ('floors',), 'video', 'Clip (plays on hover / tap)'), sel(s + ('floors',), 'icon', 'Icon', ICONS),
        link(s + ('floors',), 'link', 'Link (whole card)')], 1, 4, 'Add floor', help='PENDING D4: the note about floor −1 (no windows?) waits on the client.'),
    tab(s, 'Features'), text(s, 'features_eyebrow', 'Eyebrow'), *title3(s, 'features'),
    area(s, 'features_subtitle', 'Lead', help='The features come from Site settings → Features (name, coloured word, line).'),
]

a = ('about',)
about = [
    tab(a, 'Hero'), text(a, 'hero_kicker', 'Eyebrow'), text(a, 'hero_title', 'H1', 1, default_value='It’s all about the'), text(a, 'hero_title_accent', 'H1 · coloured word', default_value='people.'),
    area(a, 'hero_subtitle', 'Subtitle'), link(a, 'hero_cta', 'Button'), link(a, 'hero_more', 'Second button'), hero_slides(a),
    tab(a, 'Who we are'), text(a, 'intro_eyebrow', 'Eyebrow'), text(a, 'intro_claim', 'Claim', 1),
    rep(a, 'intro_values', 'Underlined words in the claim', [text(a + ('intro_values',), 'word', 'Word', 1)], 0, 4, 'Add word'),
    text(a, 'purpose_label', 'Purpose · label'), area(a, 'intro_text', 'Purpose · text'), img(a, 'intro_image', 'Photo'),
    tab(a, 'Numbers'), text(a, 'space_eyebrow', 'Eyebrow'), text(a, 'space_title', 'Title (before the big word)'),
    text(a, 'space_title_accent', 'Big word (letters fill with the photo)', default_value='COMMUNITY'), img(a, 'space_title_image', 'Photo inside the big word'),
    area(a, 'space_lead', 'Lead'),
    rep(a, 'about_numbers', 'Number cards', [sel(a + ('about_numbers',), 'icon', 'Drawing', {'shopfront': 'Shopfront (open since)', 'laptop': 'Laptop + star (rating)',
        'desk': 'Desk + chair (seats)', 'door': 'Office door (private offices)'}), text(a + ('about_numbers',), 'value', 'Value', 1),
        text(a + ('about_numbers',), 'label', 'Label', 1), yes(a + ('about_numbers',), 'stars', 'Show stars (rating card)')], 1, 4, 'Add card',
        help='Only confirmed numbers (Site settings → Numbers).'),
    tab(a, 'What we offer'), text(a, 'values_label', 'Label after the count', default_value='What we offer'),
    rep(a, 'values', 'Panels', [text(a + ('values',), 'title', 'Title', 1), area(a + ('values',), 'tag', 'Text'),
        rep(a + ('values',), 'points', 'Points', [text(a + ('values', 'points'), 'point', 'Point', 1)], 0, 6, 'Add point'),
        img(a + ('values',), 'image', 'Photo', required=1), sel(a + ('values',), 'icon', 'Icon', ICONS)], 1, 4, 'Add panel'),
    area(a, 'values_close', 'Closing line (optional)'),
    *reviews_head(a),
    *partners_head(a),
]

c = ('contact',)
contact = [
    tab(c, 'Hero'), text(c, 'hero_eyebrow', 'Eyebrow'), text(c, 'hero_title', 'H1', 1, default_value='Come by for'), text(c, 'hero_title_accent', 'H1 · coloured part', default_value='a coffee.'),
    area(c, 'hero_subtitle', 'Lead', help='Address, phone, email, WhatsApp, hours and walk times come from Site settings → Contact.'),
    link(c, 'hero_cta', 'Button', help='Default: Book a visit (#book).'),
    tab(c, 'Getting here'), img(c, 'map_image', 'Map image (SVG)'), text(c, 'walk_title', 'On foot · title', default_value='On foot'),
    text(c, 'walk_hint', 'On foot · hint', default_value='Tap a place to see the route.'),
    rep(c, 'ways', 'Other ways (metro, car …)', [sel(c + ('ways',), 'icon', 'Icon', {'metro': 'Metro', 'car': 'Car', 'bus': 'Bus', 'bike': 'Bike'}),
        text(c + ('ways',), 'title', 'Title', 1), text(c + ('ways',), 'text', 'Text')], 0, 4, 'Add way'),
    tab(c, 'Book a visit'), text(c, 'book_label', 'Eyebrow'), text(c, 'book_title', 'Title'), text(c, 'book_title_accent', 'Title · coloured word'),
    area(c, 'book_subtitle', 'Lead'), area(c, 'contact_more', 'Line under the form'),
    F(c, 'book_note', 'Form', 'message', message='Form options, slots, recipient and the thank-you message: Site settings → Forms.'),
]

pr = ('privacy',)
privacy = [
    text(pr, 'title', 'H1', 1, default_value='Privacy Policy'), rich(pr, 'intro', 'Intro'), F(pr, 'updated', 'Last updated', 'date_picker', display_format='d/m/Y', return_format='j F Y'),
    text(pr, 'applies_to', 'Applies to'), email(pr, 'questions_email', 'Questions · email'),
    rep(pr, 'sections', 'Sections (numbered, listed in the contents card)', [text(pr + ('sections',), 'title', 'Title', 1),
        sel(pr + ('sections',), 'icon', 'Icon', {'collect': 'Collect', 'use': 'Use', 'share': 'Share', 'security': 'Security', 'rights': 'Rights', 'links': 'Links', 'updates': 'Updates', 'contact': 'Contact'}),
        rich(pr + ('sections',), 'body', 'Text', required=1)], 1, 12, 'Add section'),
]

b = ('blog',)
blog_page = [text(b, 'title', 'H1', 1, default_value='Stories from'), text(b, 'title_accent', 'H1 · coloured part', default_value='Campo de Ourique'), area(b, 'lead', 'Lead')]
bp = ('post',)
post = [area(bp, 'standfirst', 'Standfirst (under the title, and the card text)', required=1), text(bp, 'kicker', 'Category label (e.g. Neighbourhood)'),
        img(bp, 'card_image', 'Card / hero photo', required=1, help='Use the featured image if empty.'),
        yes(bp, 'sample', 'Sample post (shows the "Sample post" label)', 0)]

t = ('thanks',)
thanks = [sel(t, 'kind', 'For', {'visit': 'Visit booked', 'quote': 'Quote requested'}, 'visit'), text(t, 'title', 'H1', 1), area(t, 'text', 'Text'),
          rep(t, 'steps', 'What happens next', [text(t + ('steps',), 'step', 'Step', 1)], 0, 4, 'Add step', help='PENDING: the client’s next steps + reply time (PAGE_UX §8).'),
          link(t, 'cta', 'Button')]

GROUPS = [
    ('options', 'Site settings', options, [[{'param': 'options_page', 'operator': '==', 'value': 'resves-site-en'}],
                                           [{'param': 'options_page', 'operator': '==', 'value': 'resves-site-pt'}]],
     'Shared by every page. One copy per language: Site settings → English / Português (read with resves_opt()).'),
    ('home', 'Home', home, [[{'param': 'page_template', 'operator': '==', 'value': 'page-home.php'}], [{'param': 'page_type', 'operator': '==', 'value': 'front_page'}]], '/ · /pt/'),
    ('private_offices', 'Private offices', offices, [[{'param': 'page_template', 'operator': '==', 'value': 'page-private-offices.php'}]], '/private-offices/ · /pt/escritorios-privados/'),
    ('membership', 'Memberships', membership, [[{'param': 'page_template', 'operator': '==', 'value': 'page-membership.php'}]], '/membership/ · /pt/planos/'),
    ('the_space', 'The space', space, [[{'param': 'page_template', 'operator': '==', 'value': 'page-the-space.php'}]], '/the-space/ · /pt/o-espaco/'),
    ('about', 'About', about, [[{'param': 'page_template', 'operator': '==', 'value': 'page-about.php'}]], '/about/ · /pt/sobre-nos/'),
    ('contact', 'Contact', contact, [[{'param': 'page_template', 'operator': '==', 'value': 'page-contact.php'}]], '/contact/ · /pt/contacto/'),
    ('privacy', 'Privacy policy', privacy, [[{'param': 'page_template', 'operator': '==', 'value': 'page-privacy.php'}]], '/privacy-policy/ · /pt/politica-de-privacidade/'),
    ('blog', 'Blog page', blog_page, [[{'param': 'page_type', 'operator': '==', 'value': 'posts_page'}]], '/blog/ · /pt/blog/'),
    ('post', 'Blog post', post, [[{'param': 'post_type', 'operator': '==', 'value': 'post'}]], '/blog/<slug>/'),
    ('thanks', 'Thank-you page', thanks, [[{'param': 'page_template', 'operator': '==', 'value': 'page-thanks.php'}]], '/thank-you/visit|quote/ · /pt/obrigado/visita|proposta/'),
]


def walk(fields, depth=0):
    for f in fields:
        if f['type'] == 'tab':
            yield depth, f, True
            continue
        yield depth, f, False
        for k in ('sub_fields',):
            if f.get(k):
                yield from walk(f[k], depth + 1)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    md = ['# ACF fields — all pages (EN · PT)', '',
          'Generated by `tools/make_acf.py`. The JSON files in `wp/acf-json/` are ACF Local JSON: copy the folder into the theme as',
          '`acf-json/` and ACF shows every group under Custom Fields → Sync. One group per page template serves the EN page and its PT',
          'translation (Polylang). Shared data (contact, prices, plans, features, reviews, logos, footer, forms, 404) lives once in',
          '**Site settings** (options page `resves-site`, registered with `acf_add_options_page`). Items marked PENDING wait on the client.',
          'Private offices also has the older per-element map in `ACF_FIELDS_PRIVATE_OFFICES.md`; the names here match it.', '']
    for slug, title, fields, loc, where in GROUPS:
        g = {'key': f'group_resves_{slug}', 'title': title, 'fields': fields, 'location': loc, 'menu_order': 0, 'position': 'acf_after_title',
             'style': 'default', 'label_placement': 'top', 'instruction_placement': 'label', 'hide_on_screen': ['the_content'] if slug not in ('post', 'privacy') else [],
             'active': True, 'description': where, 'show_in_rest': 1}
        if slug == 'privacy':
            g['hide_on_screen'] = ['the_content']
        # 'modified' tells ACF a newer JSON is there (Sync available); it only moves when the group really changed
        f = OUT / f'group_resves_{slug}.json'
        old = json.loads(f.read_text()) if f.exists() else {}
        g['modified'] = old.get('modified', 0) if {k: v for k, v in old.items() if k != 'modified'} == g else int(time.time())
        f.write_text(json.dumps(g, indent=2, ensure_ascii=False) + '\n')
        md += [f'## {title}', '', f'Location: {where}', '', '| Field | Type | Label / note |', '|---|---|---|']
        for d, f, is_tab in walk(fields):
            if is_tab:
                md.append(f'| **{f["label"]}** | tab | |')
                continue
            note = f['label'] + (f' — {f["instructions"]}' if f.get('instructions') else '') + (' *(required)*' if f.get('required') else '')
            md.append(f'| {"&nbsp;&nbsp;" * 2 * d}{"↳ " if d else ""}`{f["name"]}` | {f["type"]} | {note.replace("|", "/")} |')
        md.append('')
    md += ['## Registration', '',
           '`wp/resves-acf.php` (copy into the theme as `inc/resves-acf.php` and `require` it from functions.php) registers:',
           '- **Site settings** (top-level menu) with one sub-page per language — `resves-site-en` / `resves-site-pt` — each saving to its',
           '  own post_id (`resves_en`, `resves_pt`). Read shared values with `resves_opt(\'phone\')`; it picks the current Polylang language',
           '  and falls back to English when a PT value is empty.',
           '- ACF Local JSON load/save path `acf-json/` in the theme (copy `wp/acf-json/` there; Custom Fields → Sync).',
           '- Menus `primary` (header) and `footer` (Explore column); the header button is Site settings → Header.', '',
           'Templates: `page-home.php` (+ front page), `page-private-offices.php`, `page-membership.php`, `page-the-space.php`, `page-about.php`,',
           '`page-contact.php`, `page-privacy.php`, `page-thanks.php`, `home.php` (blog index), `single.php`, `404.php`. One template part per',
           'section (`template-parts/<page>/<section>.php`, tab order = page order) reads its own fields; shared parts (reviews, logos, closing',
           'block, footer, the two form pop-ups, features, plans) read `resves_opt()`. Field labels and form errors are Polylang strings.', '']
    DOC.write_text('\n'.join(md))
    n = sum(1 for _, _, fs, _, _ in GROUPS for d, f, t in walk(fs) if not t)
    print(f'{len(GROUPS)} groups, {n} fields → {OUT.relative_to(ROOT)} + {DOC.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
