"""Memberships (EN /membership/ · PT /pt/planos/) — template page-membership.php.
Plans and other solutions live in Site settings (`plans`, `other_solutions`) and are shared with the homepage."""
import re
from engine import *
from spec_shared import *
import engine as E

TEMPLATE = ('membership', 'Memberships')


def _mw_text(n):
    return E.clean_text(n.text_content())


class MjTitle(Custom):
    """Hero title: “Coworking _is all about_ / flexibility / from a day / [rotating words] / to a year.” — one word wave."""

    def __init__(self, name='hero_title', label='Title'):
        super().__init__(name, label, 'h1.mj__title')

    def acf_field(self, path):
        p = path + [self.name]
        d = field_base(path, self.name, self.label, 'group', 'Big title with rotating words. The full sentence is read by screen readers.', 0)
        d['layout'] = 'block'
        d['sub_fields'] = [
            field_base(p, 'sentence', 'Full sentence (screen readers)', 'text', '', 1),
            field_base(p, 'first', 'Line 1 · first word', 'text', '', 0),
            field_base(p, 'aside', 'Line 1 · small words', 'text', '', 0),
            field_base(p, 'accent', 'Line 2 · coloured word', 'text', '', 0),
            field_base(p, 'from', 'Line 3', 'text', 'e.g. from a day', 0),
            dict(field_base(p, 'words', 'Rotating words', 'repeater', '', 0), layout='table', button_label='Add word',
                 sub_fields=[field_base(p + ['words'], 'word', 'Word', 'text', '', 1)]),
            field_base(p, 'to', 'Last line', 'text', 'e.g. to a year.', 0),
        ]
        return d

    def region(self, n):
        h = n.one(self.sel)
        return h.se, h.es

    def covered(self, n):
        return [n.one(self.sel)]

    def extra_ops(self, n, sc):
        return []

    def extract(self, n):
        h = n.one(self.sel)
        s1 = h.one('.mj__s1')
        bigs = h.select('.mj__big')
        return {'sentence': E.clean_text(h.one('.visually-hidden').inner),
                'first': _mw_text(s1.elements()[0]), 'aside': _mw_text(s1.one('small')),
                'accent': _mw_text(h.one('.mj__s2')), 'from': _mw_text(bigs[0]),
                'words': [{'word': _mw_text(w)} for w in h.select('.mj__w')], 'to': _mw_text(bigs[1])}

    def render(self, v, part=None, lang=None):
        v = v or {}
        e = E.esc
        rot = ''.join('<span class="mj__w%s" data-t="%s">%s</span>' % (' is-on' if i == 0 else '', E.esca(w.get('word')), e(w.get('word')))
                      for i, w in enumerate(v.get('words') or []))
        h = ('<span class="visually-hidden">%s</span>\n'
             '<span class="mj__s1" aria-hidden="true">%s<small class="heading-aside">%s</small></span>\n'
             '<span class="mj__s2" aria-hidden="true"><span class="fh__acc">%s</span></span>\n'
             '<span class="mj__big" aria-hidden="true">%s</span>\n'
             '<span class="mj__mid" aria-hidden="true"><span class="mj__slot" data-mj-slot></span><span class="mj__stk"><span class="mj__rot" data-mj-rot>%s</span></span></span>\n'
             '<span class="mj__big" aria-hidden="true">%s</span>\n') % (
            e(v.get('sentence')), e(v.get('first')), e(v.get('aside')), e(v.get('accent')), e(v.get('from')), rot, e(v.get('to')))
        return E.split_words(h, 'mw')

    def php(self, ref, part=None):
        return ("<?php $t = (array) %s; $rot = ''; foreach ( array_values( resves_rows( $t['words'] ?? array() ) ) as $wi => $w ) {"
                " $rot .= '<span class=\"mj__w' . ( 0 === $wi ? ' is-on' : '' ) . '\" data-t=\"' . esc_attr( $w['word'] ?? '' ) . '\">' . esc_html( $w['word'] ?? '' ) . '</span>'; }"
                " echo resves_split_words( '<span class=\"visually-hidden\">' . esc_html( $t['sentence'] ?? '' ) . '</span>\n'"
                " . '<span class=\"mj__s1\" aria-hidden=\"true\">' . esc_html( $t['first'] ?? '' ) . '<small class=\"heading-aside\">' . esc_html( $t['aside'] ?? '' ) . '</small></span>\n'"
                " . '<span class=\"mj__s2\" aria-hidden=\"true\"><span class=\"fh__acc\">' . esc_html( $t['accent'] ?? '' ) . '</span></span>\n'"
                " . '<span class=\"mj__big\" aria-hidden=\"true\">' . esc_html( $t['from'] ?? '' ) . '</span>\n'"
                " . '<span class=\"mj__mid\" aria-hidden=\"true\"><span class=\"mj__slot\" data-mj-slot></span><span class=\"mj__stk\"><span class=\"mj__rot\" data-mj-rot>' . $rot . '</span></span></span>\n'"
                " . '<span class=\"mj__big\" aria-hidden=\"true\">' . esc_html( $t['to'] ?? '' ) . '</span>\n', 'mw' ); ?>") % ref


ARROW = '<svg class="btn__icon btn__icon--arrow" aria-hidden="true"><use href="#i-arrow"/></svg>'


def _cta(a):
    return {'url': E.H.unescape(a.get('href', '')), 'title': E.clean_text(a.one('.btn__t').inner),
            'dialog_plan': a.get('data-plan', '') if a.get('data-open-dialog') else '', 'product': a.get('data-product', '')}


class PlanCards(Custom):
    """Membership plan cards (Site settings → plans)."""

    def __init__(self, name='plans', label='Plans (Memberships + Home, same order)'):
        super().__init__(name, label, None)

    def acf_field(self, path):
        p = path + [self.name]
        d = field_base(path, self.name, self.label, 'repeater', '', 0)
        d.update({'layout': 'block', 'button_label': 'Add plan', 'sub_fields': [
            field_base(p, 'anchor', 'Anchor (#link name)', 'text', 'Keep the current anchors (hot-desk, dedicated-desks, team-spaces, private-offices; PT in Portuguese).', 1),
            field_base(p, 'extra_anchor', 'Extra anchor', 'text', 'Optional second anchor at the card top (e.g. passes).', 0),
            dict(field_base(p, 'featured', 'Highlight this card', 'true_false', '', 0), ui=1),
            field_base(p, 'name', 'Name', 'text', '', 1),
            dict(field_base(p, 'chips', 'Tags', 'repeater', '', 0), layout='table', button_label='Add tag',
                 sub_fields=[field_base(p + ['chips'], 'tag', 'Tag (HTML allowed)', 'text', '', 1)]),
            field_base(p, 'line', 'Who it is for', 'text', '', 0),
            dict(field_base(p, 'text', 'Text', 'textarea', '', 0), rows=2, new_lines=''),
            dict(field_base(p, 'image', 'Photo', 'image', '', 0), return_format='array', preview_size='medium'),
            field_base(p, 'price_label', 'Price · label (e.g. From, Day Pass)', 'text', '', 0),
            field_base(p, 'price', 'Price (or e.g. Upon request)', 'text', '', 0),
            field_base(p, 'unit', 'Price · unit (e.g. / month)', 'text', '', 0),
            dict(field_base(p, 'cta', 'Button', 'link', '', 0), return_format='array'),
            field_base(p, 'cta_dialog_plan', 'Button opens the visit form for (plan code)', 'text', 'Empty = normal link.', 0),
            field_base(p, 'cta_product', 'Booking portal product', 'text', 'Set for links to the booking portal (e.g. hot-desk).', 0),
            dict(field_base(p, 'rows', 'Price list', 'repeater', '', 0), layout='table', button_label='Add price', sub_fields=[
                field_base(p + ['rows'], 'label', 'Item', 'text', '', 1), field_base(p + ['rows'], 'price', 'Price', 'text', '', 1)]),
            field_base(p, 'note', 'Footnote', 'text', '', 0),
        ]})
        return d

    def region(self, n):
        a = n.select('article.pk__card')
        return a[0].s, a[-1].e

    def covered(self, n):
        return n.select('article.pk__card')

    def extra_ops(self, n, sc):
        return []

    def extract(self, n):
        out = []
        for a in n.select('article.pk__card'):
            img = a.one('img.pk__img')
            pr = a.one('p.pk__price')
            spans = [c for c in pr.elements() if c.tag == 'span']
            anc = a.one('span.mb__anchor')
            out.append({
                'anchor': a.get('id'), 'extra_anchor': anc.get('id') if anc else '', 'featured': 'pk__card--featured' in a.classes,
                'name': E.clean_text(a.one('h3.pk__name').inner),
                'chips': [{'tag': re.sub(r'\s+', ' ', li.inner).strip()} for li in a.select('ul.pk__chips > li')],
                'line': E.H.unescape(a.get('data-line', '')), 'text': E.H.unescape(a.get('data-text', '')),
                'image': {'file': img.get('srcset').split(',')[-1].strip().split(' ')[0], 'width': img.get('width'), 'height': img.get('height')},
                'price_label': E.clean_text(spans[0].inner) if len(spans) > 1 else '',
                'price': E.clean_text(pr.one('b').inner), 'unit': E.clean_text(spans[-1].inner) if len(spans) > 1 else '',
                'cta': _cta(a.one('.pk__buy a.btn')),
                'rows': [{'label': E.clean_text(li.one('span').inner), 'price': E.clean_text(li.one('b').inner)} for li in a.select('ul.pk__rows > li')],
                'note': E.clean_text(a.one('p.pk__note').inner) if a.one('p.pk__note') else ''})
        for o in out:
            c = o.pop('cta')
            o['cta'] = {'url': c['url'], 'title': c['title'], 'target': ''}
            o['cta_dialog_plan'], o['cta_product'] = c['dialog_plan'], c['product']
        return out

    def render(self, v, part=None, lang=None):
        e, a = E.esc, E.esca
        cards = []
        for i, p in enumerate(v or []):
            img = p.get('image') or {}
            price = ('<span>%s</span> <b>%s</b> <span>%s</span>' % (e(p['price_label']), e(p['price']), e(p['unit']))) if p.get('unit') else '<b>%s</b>' % e(p['price'])
            cta = p.get('cta') or {}
            extra = ''
            if p.get('cta_dialog_plan'):
                extra = ' data-open-dialog="visit" data-plan="%s"' % a(p['cta_dialog_plan'])
            elif p.get('cta_product'):
                extra = ' data-product="%s" rel="noopener"' % a(p['cta_product'])
            rows = ('<ul class="pk__rows">%s</ul>' % ''.join('<li><span>%s</span><b>%s</b></li>' % (e(r['label']), e(r['price'])) for r in p['rows'])) if p.get('rows') else ''
            note = '<p class="pk__note">%s</p>' % e(p['note']) if p.get('note') else ''
            cards.append(
                '<article class="pk__card%s" id="%s" style="--k:%d" data-pk-card data-line="%s" data-text="%s">%s'
                '<div class="pk__top"><div><h3 class="pk__name">%s</h3><ul class="pk__chips">%s</ul></div><span class="pk__go" aria-hidden="true"><svg><use href="#i-arrow"/></svg></span></div>'
                '<p class="pk__line">%s</p><p class="pk__text">%s</p>'
                '<figure class="pk__pic" aria-hidden="true"><img class="pk__img" src="%s" srcset="%s" sizes="(min-width: 1024px) 46vw, 100vw" width="%s" height="%s" alt="" loading="lazy" decoding="async"><span class="pk__num">%02d</span></figure>'
                '<div class="pk__foot"><div class="pk__buy"><p class="pk__price">%s</p><a class="btn btn--%s" href="%s"%s><span class="btn__t">%s</span>%s</a></div>%s%s</div></article>' % (
                    ' pk__card--featured' if p.get('featured') else '', a(p['anchor']), i, a(p.get('line')), a(p.get('text')),
                    ('<span id="%s" class="mb__anchor" aria-hidden="true"></span>' % a(p['extra_anchor'])) if p.get('extra_anchor') else '',
                    e(p['name']), ''.join('<li>%s</li>' % c['tag'] for c in p.get('chips') or []), e(p.get('line')), e(p.get('text')),
                    a(img.get('file')), a(img.get('file')), a(img.get('width')), a(img.get('height')), i + 1,
                    price, 'primary' if p.get('featured') else 'outline', a(cta.get('url')), extra, e(cta.get('title')), ARROW, rows, note))
        return '\n'.join(cards)

    def php(self, ref, part=None):
        return '<?php resves_plan_cards( %s ); ?>' % ref


class OtherSolutions(Custom):
    """Other solutions cards (Site settings → other_solutions)."""

    def __init__(self, name='other_solutions', label='Other solutions'):
        super().__init__(name, label, None)

    def acf_field(self, path):
        p = path + [self.name]
        d = field_base(path, self.name, self.label, 'repeater', '', 0)
        d.update({'layout': 'block', 'button_label': 'Add solution', 'sub_fields': [
            field_base(p, 'anchor', 'Anchor (#link name)', 'text', '', 1),
            dict(field_base(p, 'icon', 'Icon', 'select', '', 0), choices={}, return_format='value', ui=1),
            field_base(p, 'name', 'Name', 'text', '', 1),
            dict(field_base(p, 'text', 'Text', 'textarea', '', 0), rows=2, new_lines=''),
            field_base(p, 'price', 'Price (or e.g. Upon request)', 'text', '', 0),
            field_base(p, 'unit', 'Price · unit (e.g. / year)', 'text', '', 0),
            field_base(p, 'note', 'Note under the price', 'text', '', 0),
            dict(field_base(p, 'cta', 'Button', 'link', '', 0), return_format='array'),
        ]})
        return d

    def region(self, n):
        a = n.select('article.osx__card')
        return a[0].s, a[-1].e

    def covered(self, n):
        return n.select('article.osx__card')

    def extra_ops(self, n, sc):
        return []

    def extract(self, n):
        out = []
        for a in n.select('article.osx__card'):
            pr = a.one('p.osx__price')
            sp = pr.one('span')
            btn = a.one('a.btn')
            out.append({'anchor': a.get('id'), 'icon': E.icon_key(a.one('span.osx__arrow')),
                        'name': E.clean_text(a.one('h3.osx__name').inner), 'text': E.clean_text(a.one('p.osx__text').inner),
                        'price': E.clean_text(pr.one('b').inner), 'unit': E.clean_text(sp.inner) if sp else '',
                        'note': E.clean_text(pr.one('small').inner) if pr.one('small') else '',
                        'cta': {'url': E.H.unescape(btn.get('href', '')), 'title': E.clean_text(btn.one('.btn__t').inner), 'target': ''}})
        return out

    def render(self, v, part=None, lang=None):
        e, a = E.esc, E.esca
        out = []
        for i, s in enumerate(v or []):
            cta = s.get('cta') or {}
            out.append(
                '<article class="osx__card" id="%s" style="--k:%d">\n<span class="osx__arrow" aria-hidden="true">%s</span>\n'
                '<div class="osx__body"><h3 class="osx__name">%s</h3>\n<div data-m="text" class="osx__more"><div class="osx__in"><p class="osx__text">%s</p>\n'
                '<div class="osx__foot"><p class="osx__price"><b>%s</b>%s%s</p>\n'
                '<a class="btn btn--outline" href="%s"><span class="btn__t">%s</span>%s</a></div></div></div></div>\n</article>' % (
                    a(s['anchor']), i, E.ICONS.get(s.get('icon'), ''), e(s['name']), e(s['text']), e(s['price']),
                    (' <span>%s</span>' % e(s['unit'])) if s.get('unit') else '', ('<small>%s</small>' % e(s['note'])) if s.get('note') else '',
                    a(cta.get('url')), e(cta.get('title')), ARROW))
        return '\n'.join(out)

    def php(self, ref, part=None):
        return '<?php resves_other_solutions( %s ); ?>' % ref


hero = [
    MjTitle(),
    Text('hero_subtitle', 'Text under the title', 'p.mj__sub', area=True),
    Link('hero_cta', 'Button (opens the visit form)', '.mj__actions a.btn', text='.btn__t'),
    File('hero_video', 'Film (MP4, 640 px)', 'figure.mj__film video source', attr='src'),
    File('hero_poster', 'Film poster', 'figure.mj__film video', attr='poster', image=True),
    Marked('intro_title', 'Film caption · title', 'h2.mj__otitle'),
    Text('intro_text', 'Film caption · text', 'p.mj__otext', area=True),
    Rep('hero_prices_sr', 'Price summary (screen readers only)', 'ul.visually-hidden > li', [Html('text', 'Line', None)]),
]

plans = [
    Eyebrow('plans_label', 'Label', '.pk__side p.eyebrow'),
    Marked('plans_title', 'Title', 'h2.pk__title'),
    TextBefore('plans_lead', 'Intro', 'p.pk__lead'),
    Text('plans_vat', 'VAT note', 'span.pk__vat'),
    PlanCards(),
]

other = [
    Eyebrow('other_label', 'Label', 'p.osx__tab'),
    Marked('other_title', 'Title', 'h2.osx__title', words='mw'),
    Text('other_lead', 'Intro', 'p.osx__lead', area=True),
    OtherSolutions(),
]

SECTIONS = [
    ('hero', 'section.mj', hero),
    ('plans', 'section.pk', plans),
    ('other', 'section.osx', other),
]
