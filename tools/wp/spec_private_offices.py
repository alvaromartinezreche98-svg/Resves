"""Private offices (EN /private-offices/ · PT /pt/escritorios-privados/) — template page-private-offices.php."""
from engine import *
from spec_shared import *

TEMPLATE = ('private-offices', 'Private offices')

hero = [
    HeroSlides(),
    Marked('hero_title', 'Title', 'h1.uh__title',
           lines=['<span class="uh__l1"><span class="ln"><span>{}</span></span></span>',
                  '<span class="uh__l2"><span class="ln"><em>{}</em></span></span>'], hl='uh__hl',
           help='Two lines: “Private offices | _in the heart of_ *Lisbon*”'),
    Marked('hero_subtitle', 'Text under the title', 'p.hx__text', words='sw'),
    Link('hero_cta', 'Button 1 (opens the visit form)', '.hx__cta a.btn--primary', text='.btn__t'),
    Link('hero_cta_quote', 'Button 2', '.hx__cta a.btn--on-dark', text='.btn__t'),
    Html('hero_location', 'Location line', 'p.hx__loc', help='The pin icon stays.') if False else None,
    Text('hero_availability', 'Availability', 'p.hx__avail', inner_after='.hx__dot') if False else None,
]
hero = [b for b in hero if b]
hero += [
    TextAfter('hero_location', 'Location line', 'p.hx__loc'),
    TextAfter('hero_availability', 'Availability', 'p.hx__avail'),
    Text('hero_price_label', 'Price · label', '.hx__t-from'),
    Text('hero_price', 'Price', '.hx__t-num'),
    Text('hero_price_unit', 'Price · unit', '.hx__t-per'),
    Rep('hero_facts', 'Key facts', 'ul.hx__dfacts > li', [
        Icon('icon', 'Icon', 'span.hx__ic'),
        Text('title', 'Title', 'b'),
        Text('text', 'Text', 'small'),
    ]),
]

offices = [
    Text('offices_label', 'Label', 'p.ofx__label'),
    Marked('offices_title', 'Title', 'h2.ofx__title'),
    Text('offices_lead', 'Intro', 'p.ofx__lead', area=True),
    Rep('offices', 'Offices', 'article.ofx__card', [
        Tpl(None, 'hub-{number}', attr='id'),
        Tpl(None, 'ofx-o{i}', attr='aria-labelledby'),
        Flag('combined', 'Two offices joined (wider card)', None, 'ofx__card--combined'),
        Img('image', 'Photo', 'img'),
        Flag('combined', '', 'p.ofx__kick', 'ofx__kick--joined', same=True),
        Text('kicker', 'Small line above the name', 'p.ofx__kick'),
        Tpl('h3.ofx__nm', 'ofx-o{i}', attr='id'),
        Text('number', 'Hub number (name = “Hub” + number)', 'span.ofx__nm-n'),
        Text('area', 'Area (m²)', '.ofx__spec > span:nth-of-type(1) > b'),
        Text('people', 'People', '.ofx__spec > span:nth-of-type(2) > b'),
        Text('price', 'Price', 'p.ofx__price > b'),
        Text('price_unit', 'Price · unit', 'p.ofx__price > span'),
        TextAfter('availability', 'Availability', 'p.ofx__avail'),
        Html('text', 'Text (bold title line + description)', 'p.ofx__desc'),
        Tpl('a.ofx__visit', 'Hub {number}', attr='data-plan'),
        Tpl('a.ofx__visit', 'ofx-o{i}', attr='aria-describedby'),
        Tpl('a.ofx__quote', 'Hub {number}', attr='data-office'),
        Tpl('a.ofx__quote', 'ofx-o{i}', attr='aria-describedby'),
        Text('joined', 'Combined office? (class)', None, attr='class') if False else None,
    ]),
]
offices[-1].fields = [f for f in offices[-1].fields if f]
offices += [
    TextBefore('offices_more', 'Link under the cards', 'a.ofx__teaser'),
    Marked('team_divider', 'Divider line above the team space', 'p.ofx__div-t'),
    Rep('team_photos', 'Premium Team Space · photos', 'li.ofx__slide', [
        Tpl(None, '{i1} / {n}', attr='aria-label'),
        Img('image', 'Photo', 'img'),
    ]),
    Tpl('.ofx__sl-count', '<b data-ofx-now>1</b> / {#team_photos}', html=True),
    Rep('team_photos', 'Premium Team Space · photos', 'button.ofx__thumb', [
        Tpl(None, '{i}', attr='data-ofx-go'),
        Tpl(None, '{i1} / {n}: {image_alt}', attr='aria-label'),
        Tpl(None, 'true', attr='aria-current', when='i == 0'),
        Img('image', 'Photo', 'img', alt=False, keep_size=True),
    ], same=True),
    Text('team_hub', 'Team space · hub name', 'b.ofx__team-hub'),
    Rep('team_tags', 'Team space · tags', 'span.ofx__team-tag', [Text('tag', 'Tag', None, prefix=' · ')]),
    Marked('team_title', 'Team space · title', 'h3.ofx__team-title'),
    Html('team_text', 'Team space · text', 'p.ofx__team-text'),
    Rep('team_stats', 'Team space · figures', 'ul.ofx__stats > li', [
        Text('value', 'Figure', 'p > b'),
        Text('unit', 'Unit', 'p > span'),
        Text('text', 'Caption', 'small'),
    ]),
    Rep('team_points', 'Team space · points', 'ul.ofx__ticks > li', [Icon('icon', 'Icon', 'span.ofx__tick-ic'), Text('text', 'Point', 'span:not(.ic-mark)')]),
    Text('team_price_label', 'Team space · price label', 'p.ofx__team-price > span'),
    Text('team_price', 'Team space · price', 'p.ofx__team-price > b'),
    Text('team_price_unit', 'Team space · price unit', 'p.ofx__team-price > small'),
    Tpl('.ofx__team-actions a.btn--primary', '{team_title|plain}', attr='data-plan'),
    Tpl('.ofx__team-actions a.btn--outline', '{team_title|plain}', attr='data-office'),
]
offices[3].fields = [f for f in offices[3].fields if f] if isinstance(offices[3], Rep) else None
for b in offices:
    if isinstance(b, Rep):
        b.fields = [f for f in b.fields if f]

included = [
    Rep('included_images', 'Background photos (intro + one per group, in order)', 'img.ox__full', [
        Tpl(None, '{i}', attr='data-ox-full'),
        Tpl(None, '', attr='data-wi-last', when='i == n - 1'),
        Tpl(None, 'low', attr='fetchpriority', when='i >= 2'),
        Img('image', 'Photo', None, alt=False),
    ]),
    Eyebrow('included_label', 'Label', '.ox__intro p.eyebrow'),
    Marked('included_title', 'Title', 'h2.wi__title', lines=['<span class="ln wi__half wi__half--a"><span>{}</span></span>']),
    Text('included_lead', 'Intro', 'p.wi__lead', area=True),
    Rep('included_groups', 'Groups', 'article.ox__stage', [
        Tpl(None, '{i1}', attr='data-ox-stage'),
        Tpl(None, 'wi-g{i02}', attr='aria-labelledby'),
        Tpl('p.ox__num', '<span>{i02}</span> / {n02}', html=True),
        Tpl('.ixh', 'ixh ixh--{i1}', attr='class'),
        Tpl('.ixh__kicker > span', '{i02}'),
        Tpl('h3', 'wi-g{i02}', attr='id'),
        Text('title', 'Title', 'h3'),
        Rep('items', 'Items', 'ul.wi__list > li', [
            Tpl(None, '--k:{i}', attr='style'),
            Icon('icon', 'Icon', 'span.wi__icon'),
            Html('text', 'Text', 'span.wi__t'),
        ]),
    ]),
    Img('included_zoom', 'Last photo (zoom)', '.wi__zoom img'),
]
for b in included:
    if isinstance(b, Rep):
        b.fields = [f for f in b.fields if f]
# the group kicker is read from the markup by KickerAfter
included[4].fields.insert(5, TextAfter('kicker', 'Small label', '.ixh__kicker'))

community = [
    Eyebrow('reviews_label', 'Label', 'p.eyebrow'),
    Marked('reviews_title', 'Title', 'h2.rv__title'),
    Text('reviews_lead', 'Intro', 'p.rv__lead', area=True),
    Text('reviews_more', 'Button · label', 'a.rv2__more--in .btn__t'),
    Opt(Url('rating_url', 'Google reviews link', 'a.rv2__more--in', attr='href')),
    Tpl('.rv2__side > a.rv2__more', '{reviews_more}', html=False) if False else None,
    Opt(Text('rating', 'Google rating', '.rv2__score > b')),
]
community = [b for b in community if b]
community += [
    Tpl('.rv2__side > a.rv2__more .btn__t', '{reviews_more}'),
    OptTpl('.rv2__side > a.rv2__more', '{rating_url}', attr='href'),
    Opt(Rep('reviews', 'Google reviews', 'ul.rv2__reviews > li', REVIEW_FIELDS_RV2 + [LangAttr('blockquote')])),
]

life = [
    Marked('life_title', 'Title', 'h2.rv__tagline'),
    Text('life_lead', 'Text', 'p.rv__life-lead', area=True),
    Rep('life_photos', 'Photos', 'ul.rv__photos > li', [Img('image', 'Photo', 'img')]),
    Opt(Rep('logos', 'Company logos', 'ul.tl__logos[aria-label] > li', [Img('image', 'Logo', 'img')])),
    Opt(Rep('logos', '', 'ul.tl__logos[aria-hidden] > li', [Img('image', 'Logo', 'img', alt=False), Tpl('img', '{image_alt}', attr='data-alt')], same=True)),
]

location = [
    Rep('location_photos', 'Photos', 'figure.og__pic', [Tpl(None, '', attr='data-og-first', when='i == 0'), Img('image', 'Photo', 'img')]),
    Opt(Url('maps_url', 'Google Maps link', 'a.og__map', attr='href')),
    Text('location_find', 'Map card · title', 'span.og__find'),
    Opt(Html('address_html', 'Address (two lines, <br> between)', 'span.og__addr')),
    Eyebrow('location_label', 'Label', '.og__left p.eyebrow'),
    Marked('location_title', 'Title', 'h2.og__h',
           lines=['<span class="og__ln">{}</span>', '<span class="og__ln">{}</span>'],
           em_last=True, help='“Work _in the_ | heart _of_ *Lisbon*” (the last aside + highlight are kept together).'),
    Text('location_lead', 'Intro', 'p.og__lead', area=True),
    Eyebrow('location_label_2', 'Right column · label', '.og__right p.eyebrow'),
    Text('location_text', 'Right column · text', 'p.og__big', area=True),
    Rep('location_points', 'Points', 'ul.og__list > li', [
        Tpl(None, '--k:{i}', attr='style'),
        Icon('icon', 'Icon', 'span.wi__icon'),
        Text('text', 'Text', 'span.og__t'),
        Tpl('span.og__n', '{i02} / {n02}'),
    ]),
]

faq = [
    Eyebrow('faq_label', 'Label', 'p.eyebrow'),
    Marked('faq_title', 'Title', 'h2.fq__title', lines=SX_LINES),
    Html('faq_intro', 'Intro', 'p.fq__intro'),
    Rep('faq', 'Questions', 'details.faq__item', [
        TextBefore('question', 'Question', 'summary.faq__q'),
        Html('answer', 'Answer', '.faq__a-inner'),
    ]),
]

quote = [
    Img('quote_image', 'Photo', 'figure.qm__pic img'),
    Eyebrow('quote_label', 'Label', 'p.eyebrow'),
    Marked('quote_title', 'Title', 'h2.qm__title',
           lines=['<span class="qm__l1"><span>{}</span></span>', '<span class="qm__l2"><span>{}</span></span>']),
    Html('quote_lead', 'Lead', 'p.qm__lead'),
    Text('quote_text', 'Text', 'p.qm__text', area=True),
] + contact_ways()

SECTIONS = [
    ('hero', 'section.sf-hero', hero),
    ('offices', 'section#offices', offices),
    ('included', 'section#included', included),
    ('community', 'section#community', community),
    ('life', 'section#life', life),
    ('location', 'section#location', location),
    ('faq', 'section#faq', faq),
    ('quote', 'section#quote', quote),
]
