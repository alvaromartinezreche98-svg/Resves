from engine import *
from spec_shared import *
import hashlib
import html as H
import re
import engine as E

TEMPLATE = ('home', 'Home')
E.TSTRINGS.update({'of': 'de'})


def _svg_key(n, prefix):
    outer = re.sub(r'\s+', ' ', n.outer).strip()
    k = prefix + hashlib.md5(outer.encode()).hexdigest()[:6]
    E.ICONS[k] = outer
    return k


def _t(n):
    return E.clean_text(n.inner) if n is not None else ''


def _link(a, text_sel='.btn__t'):
    if a is None:
        return None
    t = a.one(text_sel) if text_sel else a
    return {'url': H.unescape(a.get('href', '')), 'title': _t(t), 'target': ''}


ARROW = '<svg class="btn__icon btn__icon--arrow" aria-hidden="true"><use href="#i-arrow"/></svg>'


class PlanCards(E.Custom):
    """Home · membership cards (Site settings `plans`): every card from one repeater; rows, the “see” link and the
    price label / unit only when filled; the featured card gets the yellow button."""

    def __init__(self, name='plans', label='Plans (Home cards + Memberships page)'):
        super().__init__(name, label, 'ol.mb__rail')

    def acf_field(self, path):
        p = path + [self.name]
        fb = E.field_base
        d = fb(path, self.name, self.label, 'repeater', 'One card per plan, in this order on the Home page.', 0)
        d.update({'layout': 'block', 'button_label': 'Add plan', 'min': 0, 'max': 0, 'sub_fields': [
            fb(p, 'name', 'Name', 'text', '', 1),
            fb(p, 'line', 'Who it is for (bold line)', 'text', '', 0),
            dict(fb(p, 'text', 'Text', 'textarea', '', 0), rows=2, new_lines=''),
            dict(fb(p, 'note_icon', 'Note · icon', 'select', '', 0), choices={}, return_format='value', ui=1),
            fb(p, 'note', 'Note (hours / access)', 'text', '', 0),
            dict(fb(p, 'rows', 'Price list', 'repeater', 'Optional.', 0), layout='table', button_label='Add row', sub_fields=[
                fb(p + ['rows'], 'label', 'Item', 'text', '', 1), fb(p + ['rows'], 'price', 'Price', 'text', '', 1)]),
            dict(fb(p, 'see', 'Extra link above the price (optional)', 'link', '', 0), return_format='array'),
            fb(p, 'price_label', 'Price · label (e.g. From)', 'text', 'Empty = the price shows alone (e.g. Upon request).', 0),
            fb(p, 'price', 'Price (e.g. €25 / Upon request)', 'text', '', 0),
            fb(p, 'unit', 'Price · unit (e.g. / day)', 'text', '', 0),
            dict(fb(p, 'cta', 'Button', 'link', '', 0), return_format='array'),
            dict(fb(p, 'cta_action', 'Button opens', 'select', '', 0), choices={'': 'The link', 'visit': 'Visit form', 'quote-dlg': 'Quote form'}, default_value=''),
            fb(p, 'cta_ref', 'Button · plan / product code', 'text', 'Visit form: pre-selected plan (data-plan). Link: booking product (data-product).', 0),
            dict(fb(p, 'featured', 'Highlight this card', 'true_false', '', 0), ui=1),
        ]})
        return d

    def region(self, n):
        el = n.one(self.sel)
        return el.se, el.es

    def covered(self, n):
        return n.one(self.sel).elements()

    def extra_ops(self, n, sc):
        sp = n.one('.mb__bar > span')
        return [(sp.se, sp.es, E.Out('custom', sc, self.name, obj=self, part='count'))]

    def extract(self, n):
        out = []
        for a in n.select('article.mb__card'):
            price = a.one('p.mb__price')
            spans = [c for c in price.elements() if c.tag == 'span']
            b = price.one('b')
            lab = spans[0] if spans and spans[0].s < b.s else None
            unit = spans[-1] if spans and spans[-1].s > b.s else None
            cta = a.one('.mb__foot a.btn')
            act = cta.get('data-open-dialog', '')
            out.append({
                'name': _t(a.one('h3.mb__name')), 'line': _t(a.one('p.mb__line')), 'text': _t(a.one('p.mb__text')),
                'note_icon': _svg_key(a.one('p.mb__note > svg'), 'mb-'), 'note': _t(a.one('p.mb__note > span')),
                'rows': [{'label': _t(li.one('span')), 'price': _t(li.one('b'))} for li in a.select('ul.mb__rows > li')],
                'see': _link(a.one('a.mb__see')),
                'price_label': _t(lab), 'price': _t(b), 'unit': _t(unit),
                'cta': _link(cta), 'cta_action': act,
                'cta_ref': cta.get('data-plan') or cta.get('data-product') or '',
                'featured': 'mb__card--featured' in a.classes,
            })
        return out

    def render(self, v, part=None, lang=None):
        v = v or []
        if part == 'count':
            return '/ %02d' % len(v)
        e, ea = E.esc, E.esca
        out = []
        for i, p in enumerate(v):
            h = '<li class="mb__slot" data-mb-slot><article data-m="text" data-m-k="%d" class="mb__card%s">' % (i, ' mb__card--featured' if p.get('featured') else '')
            h += '<h3 class="mb__name">%s</h3><p class="mb__line">%s</p><p class="mb__text">%s</p>' % (e(p.get('name')), e(p.get('line')), e(p.get('text')))
            h += '<p class="mb__note">%s<span>%s</span></p>' % (E.ICONS.get(p.get('note_icon'), ''), e(p.get('note')))
            if p.get('rows'):
                h += '<ul class="mb__rows">' + ''.join('<li><span>%s</span><b>%s</b></li>' % (e(r['label']), e(r['price'])) for r in p['rows']) + '</ul>'
            if p.get('see'):
                h += '<a class="link mb__see" href="%s"><span class="btn__t">%s</span>%s</a>' % (ea(p['see']['url']), e(p['see']['title']), ARROW)
            pr = ('<span>%s</span> ' % e(p['price_label']) if p.get('price_label') else '') + '<b>%s</b>' % e(p.get('price')) + (' <span>%s</span>' % e(p['unit']) if p.get('unit') else '')
            c = p.get('cta') or {}
            attrs = ' href="%s"' % ea(c.get('url'))
            if p.get('cta_action'):
                attrs += ' data-open-dialog="%s"' % ea(p['cta_action'])
                if p['cta_action'] == 'visit' and p.get('cta_ref'):
                    attrs += ' data-plan="%s"' % ea(p['cta_ref'])
            elif p.get('cta_ref'):
                attrs += ' data-product="%s" rel="noopener"' % ea(p['cta_ref'])
            h += '<div class="mb__foot"><p class="mb__price">%s</p><a class="btn %s"%s><span class="btn__t">%s</span>%s</a></div>' % (
                pr, 'btn--primary' if p.get('featured') else 'btn--outline', attrs, e(c.get('title')), ARROW)
            out.append(h + '</article></li>')
        return ''.join(out)

    def php(self, ref, part=None):
        if part == 'count':
            return "<?php echo esc_html( sprintf( '/ %%02d', count( resves_rows( %s ) ) ) ); ?>" % ref
        return '<?php resves_home_plan_cards( %s ); ?>' % ref



hero = [
    HeroSlides(),
    Eyebrow('hero_label', 'Label', 'p.uh__kicker'),
    Marked('hero_title', 'Title', 'h1.uh__title', hl='uh__hl',
           lines=['<span class="uh__l1 sf-hero__half sf-hero__half--a"><span class="ln"><span>{}</span></span></span>',
                  '<span class="uh__l2 sf-hero__half sf-hero__half--b"><span class="ln"><em>{}</em></span></span>'],
           sep=' <span class="uh__rule" aria-hidden="true"></span> ',
           help='Two lines: “Coworking | _in_ *Lisbon*”'),
    Marked('hero_subtitle', 'Text under the title', 'p.uh__sub', words='sw',
           lines=['<span class="uh__sl uh__sl--1">{}</span>', '<span class="uh__sl uh__sl--2">{}</span>']),
    Link('hero_cta', 'Button 1 (opens the visit form)', '.uh__actions a.btn--primary', text='.btn__t'),
    Link('hero_cta_2', 'Button 2', '.uh__actions a.btn--on-dark', text='.btn__t'),
    Rep('hero_facts', 'Key facts', 'ul.uh__facts > li', [Html('text', 'Fact (<b> = bold figure)', None)]),
    Img('intro_image', 'Intro · photo in the frame (first hero frame)', 'figure.un__frame img', alt=False),
    Eyebrow('intro_label', 'Intro · label', 'p.un__eyebrow'),
    Marked('intro_title', 'Intro · title', 'h2.un__title', words='w',
           lines=['<span class="un__t1">{}</span>', '<span class="un__t2">{}</span>'],
           help='“More than | *a place to work.*”'),
    Text('intro_lead', 'Intro · lead', 'p.un__lead', area=True),
    Text('intro_text', 'Intro · text', 'p.un__fade.un__text', area=True),
    Text('intro_text', '', 'p.un__mob', area=True, same=True),
    Text('intro_offer', 'Intro · offer text', 'p.un__offer', area=True),
    Rep('intro_values', 'Intro · values', 'ul.un__vals > li', [Text('text', 'Value', None)]),
    Text('intro_values_note', 'Intro · values note', 'p.un__vals-note', area=True),
    Link('intro_cta', 'Intro · button 1', '.un__side .actions a.btn--primary', text='.btn__t'),
    Link('intro_cta_2', 'Intro · button 2', '.un__side .actions a.btn--outline', text='.btn__t'),
]

about = [
    Eyebrow('about_label', 'Label', '.cs__head p.eyebrow'),
    Marked('about_title', 'Title', 'h2.cs__title'),
    Rep('about_rows', 'Rows', 'ol.cs__list > li', [
        Icon('icon', 'Icon', 'span.cs__ic'),
        Img('image', 'Photo', 'figure.cs__thumb img'),
        Marked('title', 'Title', 'h3.cs__h', lines=['<span class="cs__ht">{}</span>']),
        Html('text', 'Text', 'p.cs__text'),
    ]),
    Img('about_image', 'Large photo (arch)', 'figure.cs__arch img'),
]

memberships = [
    Eyebrow('plans_label', 'Label', '.mb__hmain p.eyebrow'),
    Marked('plans_title', 'Title', 'h2.mb__title'),
    Text('plans_lead', 'Intro', 'p.mb__lead', area=True),
    Text('plans_vat', 'VAT note', 'p.mb__vat'),
    Link('plans_more', 'Link to all plans', '.mb__hside a.link', text='.btn__t'),
    Tpl('ol.mb__rail', '{plans_title|plain}', attr='aria-label'),
    PlanCards(),
]

offices = [
    Eyebrow('offices_label', 'Label', '.ho__head p.eyebrow'),
    Marked('offices_title', 'Title', 'h2.ho__title'),
    Text('offices_lead', 'Intro', 'p.ho__lead', area=True),
    Rep('offices', 'Offices (slides)', 'li.ho__slide', [
        Tpl(None, 'ho-s{i}', attr='id'),
        Tpl(None, '{i1} / {n}: {name|plain}', attr='aria-label'),
        Img('image', 'Photo', 'figure.ho__pic img'),
        Text('kicker', 'Small line above the name', 'p.ho__kick'),
        Marked('name', 'Name', 'h3.ho__nm'),
        Rep('chips', 'Tags', 'ul.ho__chips > li', [Text('text', 'Tag', None)]),
        Text('text', 'Short text', 'p.ho__desc', area=True),
        Link('link', 'Link', 'a.ho__more', text='.btn__t'),
    ]),
    Rep('offices', '', 'ul.ho__dots > li', [
        Tpl('button', '{i}', attr='data-ho-go'),
        Tpl('button', 'ho-s{i}', attr='aria-controls'),
        Tpl('button', '{name|plain}', attr='aria-label'),
        Tpl('button', 'true', attr='aria-current', when='i == 0'),
    ], same=True),
    Text('offices_price_label', 'Price · label', 'p.ho__price > small'),
    Text('offices_price', 'Price', 'p.ho__price > b'),
    Text('offices_price_unit', 'Price · unit', 'p.ho__price > span'),
    Link('offices_cta', 'Button 1', '.ho__acts a.btn--primary', text='.btn__t'),
    Link('offices_cta_2', 'Button 2 (opens the quote form)', '.ho__acts a.btn--outline', text='.btn__t .btn__t'),
]

class OptionalTail(E.Custom):
    """Optional element at the end of a container (after `after`): shown only when the field is filled.
    tmpl: markup with {} for the (escaped) value, e.g. ' <span>{}</span>'."""

    def __init__(self, name, label, container, after, tmpl, help=''):
        super().__init__(name, label, container, help=help)
        self.container, self.after, self.tmpl = container, after, tmpl

    def acf_field(self, path):
        return E.field_base(path, self.name, self.label, 'text', self.help or 'Optional.', 0)

    def _parts(self, n):
        c = n.one(self.container)
        a = c.one(self.after)
        tail = [x for x in c.elements() if x.s >= a.e]
        return c, a, tail

    def region(self, n):
        c, a, tail = self._parts(n)
        return a.e, c.es

    def covered(self, n):
        return self._parts(n)[2]

    def extra_ops(self, n, sc):
        return []

    def extract(self, n):
        tail = self._parts(n)[2]
        return E.clean_text(tail[0].inner) if tail else ''

    def render(self, v, part=None, lang=None):
        return self.tmpl.replace('{}', E.esc(v)) if v else ''

    def php(self, ref, part=None):
        a, b = self.tmpl.split('{}')
        return "<?php $v = (string) %s; if ( '' !== $v ) { echo %s . esc_html( $v ) . %s; } ?>" % (ref, E.php_str(a), E.php_str(b))


features = [
    Eyebrow('features_label', 'Label', '.ftr__head p.eyebrow'),
    Marked('features_title', 'Title', 'h2.ftr__title'),
    Text('features_lead', 'Intro', 'p.ftr__lead', area=True),
    Link('features_more', 'Link to all features', 'a.ftr__all', text='.btn__t'),
    Rep('features', 'Features', 'ul.ftr__row > li', [
        Text('key', 'Style key (location, hours, meeting-room, coffee, lounge, art-culture)', None, attr='class', prefix='fr fr--'),
        Tpl(None, '--k:{i}', attr='style'),
        Icon('icon', 'Icon', 'span.fr__icon'),
        Text('name', 'Name', 'h3.fr__name'),
        Html('text', 'Text', 'p.fr__note'),
    ]),
]

other = [
    Eyebrow('other_label', 'Label', '.os2__head p.eyebrow'),
    Marked('other_title', 'Title', 'h2.os__title'),
    Text('other_lead', 'Intro', 'p.os__lead', area=True),
    Rep('other_solutions', 'Other solutions', 'article.os3__card', [
        Tpl(None, 'os3__card os3__card--{i1}', attr='class'),
        Img('image', 'Photo', 'figure.os3__pic img'),
        Text('kicker', 'Small line above the name', 'p.os3__kick'),
        Text('name', 'Name', 'h3.os3__name'),
        Text('price', 'Price (e.g. €540 / Upon request)', 'p.os3__price > b'),
        OptionalTail('unit', 'Price · unit (e.g. / year)', 'p.os3__price', 'b', ' <span>{}</span>'),
        Text('text', 'Text', 'p.os3__text', area=True),
        Rep('points', 'Points', 'ul.os3__inc > li', [TextAfter('point', 'Point', None)]),
        Link('cta', 'Button', 'a.os3__go', text='.btn__t'),
        OptionalTail('note', 'Note under the button (e.g. Prices do not include VAT.)', '.os3__foot', 'a.os3__go', '<p class="os3__note">{}</p>'),
    ]),
]

class QuotedText(E.Custom):
    """Review text shown inside curly quotes (“…”); the field holds the text without them."""

    def __init__(self, name, label, sel):
        super().__init__(name, label, sel)

    def acf_field(self, path):
        return dict(E.field_base(path, self.name, self.label, 'textarea', '', 0), rows=4, new_lines='')

    def region(self, n):
        el = n.one(self.sel)
        return el.se, el.es

    def covered(self, n):
        return [n.one(self.sel)]

    def extra_ops(self, n, sc):
        return []

    def extract(self, n):
        return E.clean_text(n.one(self.sel).inner).strip('“”')

    def render(self, v, part=None, lang=None):
        return '“%s”' % E.esc(v)

    def php(self, ref, part=None):
        return "<?php echo '“' . esc_html( %s ) . '”'; ?>" % ref


class CountOf(E.Custom):
    """'<b data-x>01</b> / 03' counter: total = number of items in a repeater (two digits)."""

    def __init__(self, sel, rep, head):
        super().__init__('__count_' + rep, '', sel)
        self.rep, self.head = rep, head

    def acf_field(self, path):
        return None

    def region(self, n):
        el = n.one(self.sel)
        return el.se, el.es

    def covered(self, n):
        return [n.one(self.sel)]

    def extra_ops(self, n, sc):
        return []

    def extract(self, n):
        return None

    def render(self, v, part=None, lang=None):
        return '%s / %02d' % (self.head, len(E.OPTS[lang or 'en'].get(self.rep) or []))

    def php(self, ref, part=None):
        return "<?php echo %s . esc_html( sprintf( ' / %%02d', count( resves_rows( resves_opt( %s ) ) ) ) ); ?>" % (E.php_str(self.head), E.php_str(self.rep))


connection = [
    File('connection_video', 'Video (MP4)', '.cv__media video', attr='data-src'),
    File('connection_video_small', 'Video for phones (MP4, 640 px)', '.cv__media video', attr='data-src-sm'),
    File('connection_poster', 'Poster (first frame)', '.cv__media video', attr='data-poster', image=True),
    Eyebrow('connection_label', 'Label', 'p.cv__kicker'),
    Marked('connection_title', 'Title', 'h2.cv__title', words='mw'),
    Text('connection_text', 'Text', 'p.cv__text', area=True),
    Link('connection_cta', 'Button', '.cv__actions a', text='.btn__t'),
]

community = [
    Eyebrow('reviews_label', 'Label', '.tm__main p.eyebrow'),
    Marked('reviews_title', 'Title', 'h2.tm__title', lines=SX_LINES),
    Opt(Text('rating', 'Google rating', 'p.tm__rating > b')),
    Text('reviews_card_title', 'Reviews card · title', 'h3.tm__label'),
    Opt(Rep('reviews', 'Google reviews', 'figure.tc', [
        Tpl(None, '{i1} {t:of} {n}', attr='aria-label'),
        QuotedText('text', 'Review', 'blockquote > p'),
        LangAttr('blockquote'),
        Tpl('span.tc__avatar', '{name|initials}'),
        Text('name', 'Name', '.tc__who > b'),
    ])),
    Opt(CountOf('p.tm__count', 'reviews', '<b data-tm-count>01</b>')),
    Opt(Rep('partner_logos_1', 'Partner logos · row 1', '.lgs__mq:not(.lgs__mq--rev) ul.lgs__set:not([aria-hidden]) > li', [Img('image', 'Logo', 'img')])),
    Opt(Rep('partner_logos_1', '', '.lgs__mq:not(.lgs__mq--rev) ul.lgs__set[aria-hidden] > li', [Img('image', 'Logo', 'img', alt=False)], same=True)),
    Opt(Rep('partner_logos_2', 'Partner logos · row 2', '.lgs__mq--rev ul.lgs__set:not([aria-hidden]) > li', [Img('image', 'Logo', 'img')])),
    Opt(Rep('partner_logos_2', '', '.lgs__mq--rev ul.lgs__set[aria-hidden] > li', [Img('image', 'Logo', 'img', alt=False)], same=True)),
]

SECTIONS = [
  ('hero', 'section.sf-hero', hero),
  ('about', 'section#about', about),
  ('memberships', 'section#memberships', memberships),
  ('offices', 'section#offices-home', offices),
  ('features', 'section#features', features),
  ('other', 'section#other-solutions', other),
  ('connection', 'section#connection', connection),
  ('community', 'section#community', community),
]
