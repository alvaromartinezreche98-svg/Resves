"""Contact (EN /contact/ · PT /pt/contacto/) — template page-contact.php."""
from engine import *
from spec_shared import *

TEMPLATE = ('contact', 'Contact')

contact = [
    Img('map_image', 'Map image', '.nm__canvas--map > img'),
    Opt(Url('maps_url', 'Google Maps link', 'a.nm__card', attr='href')),
    Text('map_find', 'Map card · title', 'a.nm__card span.og__find'),
    Opt(Html('address_html', 'Address (two lines, <br> between)', 'a.nm__card span.og__addr')),
    Eyebrow('hero_label', 'Label', 'p.fu__kicker'),
    Text('hero_title_1', 'Title · line 1', 'h1.fu__title > span:nth-of-type(1)'),
    Marked('hero_title_2', 'Title · line 2', 'h1.fu__title > span:nth-of-type(2)', hl='fh__acc'),
    Text('hero_lead', 'Intro (visit days and hours)', 'p.fu__lead', area=True),
    Text('status_now', 'Status · team on site now', 'p.fu__status > span[data-on]'),
    Text('status_hours', 'Status · team hours', 'p.fu__status > span[data-off]'),
    Html('street', 'Street (as shown, <b> for the number)', 'span.fu__street'),
    Text('hero_cta', 'Button · label', '.fu__actions a.btn .btn__t'),
    OptTpl('.fu__actions a.fu__link', '{maps_url}', attr='href'),
    TextBefore('directions', 'Directions link · label', '.fu__actions a.fu__link'),
    Text('address_copy', 'Address copied by the “Copy address” button', 'button.fu__copybtn', attr='data-copy'),
    Text('how_foot_title', 'Getting here · on foot · title', '.fu__how > .fu__row:nth-of-type(1) > dt'),
    Text('how_foot_text', 'Getting here · on foot · text', '.fu__how > .fu__row:nth-of-type(1) > dd > p'),
    Rep('walks', 'Walking times', 'ul.wl__list > li', [
        Tpl(None, '--k:{i}', attr='style'),
        Text('route', 'Route key on the map (rato / estrela / market)', 'button.wl__row', attr='data-walk'),
        Icon('icon', 'Icon', 'span.wl__icon'),
        Text('name', 'Place', 'span.wl__name'),
        Text('time', 'Time', 'span.wl__time'),
    ]),
    Text('how_metro_title', 'Getting here · metro · title', '.fu__how > .fu__row:nth-of-type(2) > dt'),
    Text('how_metro_text', 'Getting here · metro · text', '.fu__how > .fu__row:nth-of-type(2) > dd > p'),
    Text('how_car_title', 'Getting here · car · title', '.fu__how > .fu__row:nth-of-type(3) > dt'),
    Text('how_car_text', 'Getting here · car · text', '.fu__how > .fu__row:nth-of-type(3) > dd > p'),
] + contact_ways('ul.fu__foot') + [
    Eyebrow('book_label', 'Visit form · label', 'p.fu__blabel'),
    Marked('book_title', 'Visit form · title', 'h2.fu__btitle'),
    Text('book_lead', 'Visit form · intro', 'p.fu__blead', area=True),
    Opt(Text('visit_days', 'Visits · days (form hint)', '#b-date-h')),
    Opt(Text('visit_morning', 'Visits · morning slot', '.pills > label.pill:nth-of-type(1) > span')),
    Opt(Text('visit_afternoon', 'Visits · afternoon slot', '.pills > label.pill:nth-of-type(2) > span')),
    Html('contact_more', 'Line under the form', 'p.fu__more'),
]

SECTIONS = [('contact', 'section#contact', contact)]
