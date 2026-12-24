"""Site chrome (every page): header, footer, dialogs, WhatsApp button, offices quote bar, skip link.
All content from Site settings (options, one copy per language) or translatable strings; per-page bits are template args."""
from engine import *
from spec_shared import *

E_T = __import__('engine').TSTRINGS
E_T.update({'Directions': 'Como chegar', 'Ask on WhatsApp': 'Fala connosco no WhatsApp', 'Chat on WhatsApp': 'Fala connosco no WhatsApp'})

import sys as _sys, pathlib as _pl
_sys.path.insert(0, str(_pl.Path(__file__).resolve().parents[1]))
import cta_pages as _cp
_CTA_SRC = {k: _cp.img_attrs(v[0])[0] for k, v in _cp.DATA.items()}
_CTA_SET = {k: _cp.img_attrs(v[0])[1] for k, v in _cp.DATA.items()}
_CTA_T = {k: v[1] for k, v in _cp.DATA.items()}
_CTA_D = {k: v[3][0] for k, v in _cp.DATA.items()}
for _k, _v in _cp.DATA.items():
    E_T.update({a: b for a, b in zip(_v[1], _v[2])})
    E_T[_v[3][0]] = _v[3][1]

STATIC_HEADER = ('privacy-policy', 'thank-you-quote', 'thank-you-visit', 'blog')
OFFICES = ('private-offices',)

header = [
    Arg(None, 'header_class', attr='class', default='lp-header',
        values={k: 'lp-header is-stuck is-veiled lp-header--static' for k in STATIC_HEADER}),
    LangSwitch('nav.lang'),
    Arg('a.lp-header__cta', 'cta_plan', attr='data-plan', default='coworking', values={k: 'private-office' for k in OFFICES}),
]

footer = [
    Arg('.fe__invite', 'invite_id', attr='id', whole=True, values={k: 'contact' for k in ('the-space', 'membership', 'about')}),
    # 2026-12-24 (user): the final call is per page (tools/cta_pages.py): line in three parts, text and photo
    Arg('.fe__photo img', 'ft_src', attr='src', default=_CTA_SRC['home'], values=_CTA_SRC),
    Arg('.fe__photo img', 'ft_srcset', attr='srcset', default=_CTA_SET['home'], values=_CTA_SET),
    Arg('h2.fe__title', 'ft_pre', default=_CTA_T['home'][0], values={k: v[0] for k, v in _CTA_T.items()}, translate=True),
    Arg('h2.fe__title > .tw-hl', 'ft_word', default=_CTA_T['home'][1], values={k: v[1] for k, v in _CTA_T.items()}, translate=True),
    Arg('h2.fe__title > .fe__t-post', 'ft_post', default=_CTA_T['home'][2], values={k: v[2] for k, v in _CTA_T.items()}, translate=True),
    Arg('p.fe__desc', 'ft_text', default=_CTA_D['home'], values=_CTA_D, translate=True),
    Opt(Eyebrow('footer_label', 'Footer · label', 'p.fe__label')),
    Opt(Marked('footer_tagline', 'Footer · tagline', 'p.fe__tag')),
    Opt(Url('maps_url', 'Google Maps link', 'a.fe__addr', attr='href')),
    Opt(Text('address_line_1', 'Address · street', 'a.fe__addr > span', node='first')),
    Opt(Text('address_line_2', 'Address · postcode and city', 'a.fe__addr > span', node='last')),
    Opt(Tpl('a.fe__addr', '{address_line_1}, {address_line_2} · {t:Directions}', attr='aria-label')),
    Opt(Tpl('a.fe__addr', '{address_line_1}, {address_line_2} · Directions', attr='aria-label')) if False else None,
    Opt(Text('team_hours_label', 'Team on site · label', '.fe__hours-l')),
    Opt(Text('team_hours', 'Team on site · hours', '.fe__hours-v')),
    Opt(Text('team_now', 'Team on site · now', '.fe__now')),
    Opt(Tpl('.fe__contact a.fe__big[href^="mailto:"]', 'mailto:{email}', attr='href')),
    Opt(Text('email', 'Email', '.fe__contact a.fe__big[href^="mailto:"]', node='last')),
    Opt(Tpl('.fe__contact a.fe__big[href^="tel:"]', 'tel:{phone|tel}', attr='href')),
    Opt(Text('phone', 'Phone (as shown)', '.fe__contact a.fe__big[href^="tel:"]', node='last')),
    Opt(Tpl('a.fe__wa:not(.fe__ig)', 'https://wa.me/{whatsapp}', attr='href')),
    Opt(Url('instagram_url', 'Instagram link', 'a.fe__ig', attr='href')),
    Opt(Text('company_name', 'Legal company name', '.fe__legal [data-acf="legal_company_name"]')),
    Opt(Text('nif', 'NIF', '.fe__legal [data-acf="legal_nif"]')),
    Opt(Html('map_credit', 'Map credit (OpenStreetMap)', '.fe__links li:nth-child(3) a')),
    Opt(Url('complaints_url', 'Livro de Reclamações link', '.fe__links li:nth-child(2) a', attr='href')),
]
footer = [b for b in footer if b]

fab = [
    Opt(Text('whatsapp', 'WhatsApp number (digits only, with country code)', None, attr='href', prefix='https://wa.me/')),
    Arg(None, 'wa_label', attr='aria-label', default='Ask on WhatsApp', values={k: 'Chat on WhatsApp' for k in OFFICES}, translate=True),
    Arg('span.fab-wa__label', 'wa_label', default='Ask on WhatsApp', values={k: 'Chat on WhatsApp' for k in OFFICES}, translate=True),
]

quote_bar = [
    Text('bar_label', 'Quote bar · label', 'span.label'),
    Html('bar_price', 'Quote bar · price', 'span.quote-bar__price'),
    Opt(Tpl('a.quote-bar__wa', 'https://wa.me/{whatsapp}', attr='href')),
]

visit = [Opt(Text('dialog_address', 'Form pop-ups · address line', '.modal__head p.label'))]
visit_offices = list(visit)
quote_dlg = list(visit)

# (name, selector, fields, pages where it appears, source page for the template)
ALL = tuple(PAGES)
PARTS = [
    ('skip-link', 'a.skip-link', [], ('home', 'private-offices', 'the-space', 'membership', 'about', 'contact'), 'home'),
    ('header', 'header.lp-header', header, ALL, 'home'),
    ('footer', 'footer.fe', footer, ALL, 'home'),
    ('quote-bar', 'div.quote-bar', quote_bar, OFFICES, 'private-offices'),
    ('whatsapp', 'a.fab-wa', fab, ('home', 'private-offices', 'the-space', 'membership', 'about', 'contact'), 'home'),
    ('dialog-quote', 'dialog#quote-dlg', quote_dlg, tuple(k for k in ALL if k not in OFFICES), 'home'),
    ('dialog-quote-offices', 'dialog#quote-dlg', quote_dlg, OFFICES, 'private-offices'),
    ('dialog-visit', 'dialog#visit', visit, ('home', 'the-space', 'membership', 'about', 'contact'), 'home'),
    ('dialog-visit-offices', 'dialog#visit', visit_offices, OFFICES, 'private-offices'),
]
