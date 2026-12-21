"""About (EN /about/ · PT /pt/sobre-nos/) — template page-about.php.

Custom bindings here need these PHP helpers (inc/render.php):
  resves_word_delay( $i )            min(620, round(58 * i^0.82))  — same as motion.py
  resves_mw( $text, $start )         words → <span class="mw"><span class="mw__i" style="--wd:…ms">w</span></span>
  resves_lt_mw( $text, $start )      letters → <span class="lt" style="--i:k"><span class="mw">…</span></span>
"""
import html as H
import re

from engine import *
from spec_shared import *
import engine as E

TEMPLATE = ('about', 'About')
E.TSTRINGS.update({'of': 'de'})

esc, esca = E.esc, E.esca


def img_value(n):
    return E.extract(Img('x', 'x'), n, None)


def mw(text, start=0):
    out = []
    for i, w in enumerate(text.split()):
        out.append('<span class="mw"><span class="mw__i" style="--wd:%dms">%s</span></span>' % (E.word_delay(start + i), esc(w)))
    return ' '.join(out)


def lt_mw(text, start=0):
    out = []
    for i, ch in enumerate(text):
        out.append('<span class="lt" style="--i:%d"><span class="mw"><span class="mw__i" style="--wd:%dms">%s</span></span></span>' % (i, E.word_delay(start + i), esc(ch)))
    return ''.join(out)


def sub(path, name, label, typ, **kw):
    d = field_base(path, name, label, typ)
    d.update(kw)
    return d


IMG = dict(return_format='array', preview_size='medium', library='all')


class Base(Custom):
    def covered(self, n):
        return []

    def extra_ops(self, n, sc):
        return []


# ------------------------------------------------------------------ hero photo slider
class AboutSlides(Base):
    """Hero photos + the numbered segments (one per photo) and the 01 / 05 counter."""

    def __init__(self):
        super().__init__('hero_slides', 'Hero · photos')

    def acf_field(self, path):
        d = field_base(path, self.name, self.label, 'repeater', 'Photos of the space, in order. Short name = label of its button.')
        p = path + [self.name]
        d.update(layout='block', button_label='Add photo', min=1, max=8, sub_fields=[
            sub(p, 'image', 'Photo', 'image', required=1, **IMG),
            sub(p, 'image_alt', 'Photo · alt text', 'text'),
            sub(p, 'label', 'Short name (e.g. Lounge)', 'text', required=1)])
        return d

    def region(self, n):
        f = n.select('.ahs__slides > figure')
        return f[0].s, f[-1].e

    def covered(self, n):
        return n.select('.ahs__slides > figure') + n.select('ol.ahs__segs > li') + [n.one('.ahs__of')]

    def extra_ops(self, n, sc):
        of, segs = n.one('.ahs__of'), n.one('ol.ahs__segs')
        return [(of.se, of.es, Out('custom', sc, self.name, obj=self, part='of')),
                (segs.se, segs.es, Out('custom', sc, self.name, obj=self, part='segs'))]

    def extract(self, n):
        segs = n.select('ol.ahs__segs button')
        out = []
        for f, b in zip(n.select('.ahs__slides > figure'), segs):
            im = f.one('img')
            out.append({'image': img_value(im), 'image_alt': H.unescape(im.get('alt', '')),
                        'label': re.sub(r'\s*\(\d+ / \d+\)$', '', H.unescape(b.get('aria-label', '')))})
        return out

    def render(self, v, part=None, lang=None):
        v = v or []
        n = len(v)
        if part == 'of':
            return '/ %02d' % n
        if part == 'segs':
            return ''.join('<li><button class="ahs__seg%s" type="button" data-k="%d" aria-label="%s (%d / %d)"%s><i></i></button></li>' % (
                ' is-on' if i == 0 else '', i, esca(s['label']), i + 1, n, ' aria-current="true"' if i == 0 else '') for i, s in enumerate(v))
        out = []
        for i, s in enumerate(v):
            im = s['image'] or {}
            out.append('<figure class="ahs__slide%s" data-k="%d"><img src="%s" srcset="%s" sizes="(min-width: 1440px) 1380px, 96vw" width="%s" height="%s" alt="%s"%s decoding="async"></figure>' % (
                ' is-on' if i == 0 else '', i, esca(im.get('file')), esca(im.get('file')), esca(im.get('width')), esca(im.get('height')),
                esca(s['image_alt']), '' if i == 0 else ' loading="lazy"'))
        return '\n'.join(out)

    def php(self, ref, part=None):
        if part == 'of':
            return "<?php echo esc_html( sprintf( '/ %%02d', count( resves_rows( %s ) ) ) ); ?>" % ref
        if part == 'segs':
            return ("<?php $s_all = resves_rows( %s ); $s_n = count( $s_all ); foreach ( $s_all as $s_i => $s ) : ?>"
                    "<li><button class=\"ahs__seg<?php echo 0 === $s_i ? ' is-on' : ''; ?>\" type=\"button\" data-k=\"<?php echo (int) $s_i; ?>\" "
                    "aria-label=\"<?php echo esc_attr( sprintf( '%%s (%%d / %%d)', $s['label'] ?? '', $s_i + 1, $s_n ) ); ?>\"<?php echo 0 === $s_i ? ' aria-current=\"true\"' : ''; ?>><i></i></button></li>"
                    "<?php endforeach; ?>") % ref
        return ("<?php foreach ( resves_rows( %s ) as $s_i => $s ) : $s_img = $s['image'] ?? ''; ?>\n"
                "<figure class=\"ahs__slide<?php echo 0 === $s_i ? ' is-on' : ''; ?>\" data-k=\"<?php echo (int) $s_i; ?>\">"
                "<img src=\"<?php echo esc_url( resves_img_attr( $s_img, 'src', '/img/slide-1600.webp' ) ); ?>\" "
                "srcset=\"<?php echo esc_attr( resves_img_attr( $s_img, 'srcset', '/img/slide-800.webp 800w, /img/slide-1600.webp 1600w' ) ); ?>\" "
                "sizes=\"(min-width: 1440px) 1380px, 96vw\" width=\"<?php echo esc_attr( resves_img_attr( $s_img, 'width', '1600' ) ); ?>\" "
                "height=\"<?php echo esc_attr( resves_img_attr( $s_img, 'height', '1067' ) ); ?>\" alt=\"<?php echo esc_attr( resves_img_alt( $s_img, $s['image_alt'] ?? '' ) ); ?>\""
                "<?php echo 0 === $s_i ? '' : ' loading=\"lazy\"'; ?> decoding=\"async\"></figure>\n"
                "<?php endforeach; ?>") % ref


# ------------------------------------------------------------------ "Natural light … COMMUNITY" title with the photo in the letters
class SpaceTitle(Base):
    def __init__(self):
        super().__init__('space_title', 'Title (words + the big word filled with a photo)')

    def acf_field(self, path):
        d = field_base(path, self.name, self.label, 'group')
        p = path + [self.name]
        d.update(layout='block', sub_fields=[
            sub(p, 'text', 'Words before the big word', 'text', required=1),
            sub(p, 'word', 'Big word (letters, as shown, e.g. COMMUNITY)', 'text', required=1),
            sub(p, 'image', 'Photo inside the big word', 'image', **IMG)])
        return d

    def region(self, n):
        h = n.one('h2.ax__title')
        return h.se, h.es

    def covered(self, n):
        return n.one('h2.ax__title').elements()

    def extract(self, n):
        h = n.one('h2.ax__title')
        pre, word = h.one('.ax__pre'), h.one('.ax__word')
        url = re.search(r'url\(([^)]*)\)', word.get('style', '')).group(1)
        return {'text': E.clean_text(pre.text_content()), 'word': E.clean_text(word.text_content()).replace(' ', ''),
                'image': {'file': url, 'width': None, 'height': None}}

    def render(self, v, part=None, lang=None):
        v = v or {}
        words = (v.get('text') or '').split()
        return '<span class="ax__pre" aria-hidden="true">%s</span>\n        <span class="ax__word" aria-hidden="true" data-ax-word style="--img:url(%s)">%s</span>' % (
            mw(v.get('text') or ''), esca((v.get('image') or {}).get('file')), lt_mw(v.get('word') or '', len(words)))

    def php(self, ref, part=None):
        return ("<?php $t = (array) %s; $t_words = preg_split( '/\\s+/u', trim( (string) ( $t['text'] ?? '' ) ), -1, PREG_SPLIT_NO_EMPTY ); ?>"
                "<span class=\"ax__pre\" aria-hidden=\"true\"><?php echo resves_mw( $t['text'] ?? '', 0 ); ?></span>\n        "
                "<span class=\"ax__word\" aria-hidden=\"true\" data-ax-word style=\"--img:url(<?php echo esc_url( resves_img_attr( $t['image'] ?? '', 'src', '/img/word-1600.webp' ) ); ?>)\">"
                "<?php echo resves_lt_mw( $t['word'] ?? '', count( $t_words ) ); ?></span>") % ref


# ------------------------------------------------------------------ numbers (2019 · 4.9 ★ · 84 · 4)
class Stats(Base):
    def __init__(self):
        super().__init__('space_numbers', 'Numbers')

    def acf_field(self, path):
        d = field_base(path, self.name, self.label, 'repeater')
        p = path + [self.name]
        d.update(layout='table', button_label='Add number', min=0, max=6, sub_fields=[
            sub(p, 'icon', 'Icon', 'select', choices={}, return_format='value', ui=1),
            sub(p, 'value', 'Number (counts up)', 'text', required=1),
            sub(p, 'decimals', 'Decimals', 'number', default_value=0),
            sub(p, 'label', 'Label', 'text'),
            sub(p, 'stars', 'Show 5 stars', 'true_false', ui=1)])
        return d

    def region(self, n):
        ul = n.one('ul.ax__stats')
        return ul.se, ul.es

    def covered(self, n):
        return n.select('ul.ax__stats > li')

    def extract(self, n):
        out = []
        for li in n.select('ul.ax__stats > li'):
            num = li.one('.ax__n')
            out.append({'icon': E.icon_key(li.one('.ax__ic')), 'value': E.clean_text(num.inner), 'decimals': num.get('data-dec'),
                        'label': E.clean_text(li.one('.ax__l').inner), 'stars': bool(li.one('.ax__stars'))})
        self._stars = n.one('.ax__stars').inner if n.one('.ax__stars') else ''
        return out

    def render(self, v, part=None, lang=None):
        out = []
        for i, s in enumerate(v or []):
            out.append('<li class="ax__stat" style="--k:%d"><span class="ax__ic ax__ic--v2" aria-hidden="true">%s</span><span class="ax__n anum__n" data-count="%s" data-dec="%s">%s</span><span class="ax__l">%s</span>%s</li>' % (
                i, E.ICONS.get(s['icon'], ''), esca(s['value']), esca(s['decimals']), esc(s['value']), esc(s['label']),
                ('<span class="ax__stars" aria-hidden="true">%s</span>' % self._stars) if s['stars'] else ''))
        return ''.join(out)

    def php(self, ref, part=None):
        stars = E.php_str(self._stars)
        return ("<?php foreach ( resves_rows( %s ) as $s_i => $s ) : ?>"
                "<li class=\"ax__stat\" style=\"--k:<?php echo (int) $s_i; ?>\"><span class=\"ax__ic ax__ic--v2\" aria-hidden=\"true\"><?php echo resves_icon( $s['icon'] ?? '' ); ?></span>"
                "<span class=\"ax__n anum__n\" data-count=\"<?php echo esc_attr( $s['value'] ?? '' ); ?>\" data-dec=\"<?php echo esc_attr( $s['decimals'] ?? 0 ); ?>\"><?php echo esc_html( $s['value'] ?? '' ); ?></span>"
                "<span class=\"ax__l\"><?php echo esc_html( $s['label'] ?? '' ); ?></span>"
                "<?php if ( ! empty( $s['stars'] ) ) : ?><span class=\"ax__stars\" aria-hidden=\"true\"><?php echo %s; // phpcs:ignore -- static SVG ?></span><?php endif; ?></li>"
                "<?php endforeach; ?>") % (ref, stars)


# ------------------------------------------------------------------ What we offer cards (Light · Work · People)
class Panels(Base):
    def __init__(self):
        super().__init__('panels', 'What we offer · cards')

    def acf_field(self, path):
        d = field_base(path, self.name, self.label, 'repeater')
        p = path + [self.name]
        d.update(layout='block', button_label='Add card', min=0, max=6, sub_fields=[
            sub(p, 'icon', 'Icon', 'select', choices={}, return_format='value', ui=1),
            sub(p, 'title', 'Title (one word, letters as shown, e.g. LIGHT)', 'text', required=1),
            sub(p, 'title_label', 'Title for screen readers (e.g. Light)', 'text'),
            sub(p, 'text', 'Text', 'textarea', rows=3, new_lines=''),
            sub(p, 'items', 'List', 'repeater', layout='table', button_label='Add', sub_fields=[sub(p + ['items'], 'item', 'Item', 'text')]),
            sub(p, 'note', 'Closing line (optional)', 'text'),
            sub(p, 'scene', 'Drawing', 'select', choices={}, return_format='value', ui=1),
            sub(p, 'image', 'Photo', 'image', **IMG),
            sub(p, 'image_alt', 'Photo · alt text', 'text')])
        return d

    def region(self, n):
        a = n.select('article.apn__card')
        return a[0].s, a[-1].e

    def covered(self, n):
        return n.select('article.apn__card')

    def extract(self, n):
        out = []
        for a in n.select('article.apn__card'):
            im = a.one('figure.apn__pic img')
            note = a.one('p.apn__note')
            out.append({'icon': E.icon_key(a.one('.apn__ic')),
                        'label': E.clean_text(E.text_node(a.one('p.apn__count'), 'last').text).lstrip('/ 0123456789·').strip(),
                        'title': E.clean_text(a.one('h3').text_content()).replace(' ', ''),
                        'title_label': H.unescape(a.one('h3').get('aria-label', '')),
                        'text': E.clean_text(a.one('p.apn__tag').inner),
                        'items': [{'item': E.clean_text(li.inner)} for li in a.select('ul.apn__list > li')],
                        'note': E.clean_text(note.inner) if note else '',
                        'scene': E.icon_key(a.one('span.apn__scene')),
                        'image': img_value(im), 'image_alt': H.unescape(im.get('alt', ''))})
        return out

    def render(self, v, part=None, lang=None):
        v = v or []
        n = len(v)
        out = []
        for i, c in enumerate(v):
            im = c['image'] or {}
            note = c.get('note')
            k = 4
            parts = [
                '<article class="apn__card apn__card--%d" style="--k:%d" aria-labelledby="apn-%d">' % (i, i, i),
                '<div class="apn__copy">',
                '<div data-m="text" data-m-k="0" class="apn__head"><span class="apn__ic apn__ic--fz" data-ic="%s" aria-hidden="true">%s</span><p class="label apn__count"><span>%02d</span> / %02d · %s</p></div>' % (
                    esca(__import__('re').sub(r'~\d+$', '', c['icon'] or '')), E.ICONS.get(c['icon'], ''), i + 1, n, esc(c['label'])),
                '<h3 data-m="heading" data-m-k="1" id="apn-%d" class="apn__title" aria-label="%s" data-m-words><span aria-hidden="true">%s</span></h3>' % (
                    i, esca(c['title_label']), lt_mw(c['title'])),
                '<p data-m="text" data-m-k="2" class="apn__tag">%s</p>' % esc(c['text']),
                '<ul data-m="stagger" data-m-k="3" class="apn__list">%s</ul>%s' % (
                    ''.join('<li>%s</li>' % esc(x['item']) for x in c['items']),
                    ('<p data-m="text" data-m-k="4" class="apn__note" data-acf="values_close">%s</p>' % esc(note)) if note else ''),
                '<span data-m="text" data-m-k="%d" class="apn__ic--fz apn__scene" aria-hidden="true">%s</span>' % (5 if note else 4, E.ICONS.get(c['scene'], '')),
                '</div>',
                '<figure data-m="image" class="apn__pic"><img src="%s" srcset="%s" sizes="(min-width: 900px) 45vw, 100vw" width="%s" height="%s" alt="%s" loading="lazy" decoding="async"><span class="apn__big" aria-hidden="true">%02d</span></figure>' % (
                    esca(im.get('file')), esca(im.get('file')), esca(im.get('width')), esca(im.get('height')), esca(c['image_alt']), i + 1),
                '</article>']
            out.append('\n'.join(parts))
        return '\n'.join(out)

    def php(self, ref, part=None):
        return ("<?php $c_all = resves_rows( %s ); $c_n = count( $c_all ); foreach ( $c_all as $c_i => $c ) : $c_img = $c['image'] ?? ''; $c_note = trim( (string) ( $c['note'] ?? '' ) ); ?>\n"
                "<article class=\"apn__card apn__card--<?php echo (int) $c_i; ?>\" style=\"--k:<?php echo (int) $c_i; ?>\" aria-labelledby=\"apn-<?php echo (int) $c_i; ?>\">\n"
                "<div class=\"apn__copy\">\n"
                "<div data-m=\"text\" data-m-k=\"0\" class=\"apn__head\"><span class=\"apn__ic apn__ic--fz\" data-ic=\"<?php echo esc_attr( preg_replace( '/~\\\\d+$/', '', (string) ( $c['icon'] ?? '' ) ) ); ?>\" aria-hidden=\"true\"><?php echo resves_icon( $c['icon'] ?? '' ); ?></span>"
                "<p class=\"label apn__count\"><span><?php echo esc_html( sprintf( '%%02d', $c_i + 1 ) ); ?></span> / <?php echo esc_html( sprintf( '%%02d', $c_n ) ); ?> · <?php echo esc_html( $f['panels_label'] ?? '' ); ?></p></div>\n"
                "<h3 data-m=\"heading\" data-m-k=\"1\" id=\"apn-<?php echo (int) $c_i; ?>\" class=\"apn__title\" aria-label=\"<?php echo esc_attr( $c['title_label'] ?? '' ); ?>\" data-m-words><span aria-hidden=\"true\"><?php echo resves_lt_mw( $c['title'] ?? '', 0 ); ?></span></h3>\n"
                "<p data-m=\"text\" data-m-k=\"2\" class=\"apn__tag\"><?php echo esc_html( $c['text'] ?? '' ); ?></p>\n"
                "<ul data-m=\"stagger\" data-m-k=\"3\" class=\"apn__list\"><?php foreach ( resves_rows( $c['items'] ?? array() ) as $c_it ) : ?><li><?php echo esc_html( $c_it['item'] ?? '' ); ?></li><?php endforeach; ?></ul>"
                "<?php if ( '' !== $c_note ) : ?><p data-m=\"text\" data-m-k=\"4\" class=\"apn__note\" data-acf=\"values_close\"><?php echo esc_html( $c_note ); ?></p><?php endif; ?>\n"
                "<span data-m=\"text\" data-m-k=\"<?php echo '' !== $c_note ? 5 : 4; ?>\" class=\"apn__ic--fz apn__scene\" aria-hidden=\"true\"><?php echo resves_icon( $c['scene'] ?? '' ); ?></span>\n"
                "</div>\n"
                "<figure data-m=\"image\" class=\"apn__pic\"><img src=\"<?php echo esc_url( resves_img_attr( $c_img, 'src', '/img/card-1600.webp' ) ); ?>\" "
                "srcset=\"<?php echo esc_attr( resves_img_attr( $c_img, 'srcset', '/img/card-800.webp 800w, /img/card-1600.webp 1600w' ) ); ?>\" sizes=\"(min-width: 900px) 45vw, 100vw\" "
                "width=\"<?php echo esc_attr( resves_img_attr( $c_img, 'width', '1600' ) ); ?>\" height=\"<?php echo esc_attr( resves_img_attr( $c_img, 'height', '1067' ) ); ?>\" "
                "alt=\"<?php echo esc_attr( resves_img_alt( $c_img, $c['image_alt'] ?? '' ) ); ?>\" loading=\"lazy\" decoding=\"async\">"
                "<span class=\"apn__big\" aria-hidden=\"true\"><?php echo esc_html( sprintf( '%%02d', $c_i + 1 ) ); ?></span></figure>\n"
                "</article>\n"
                "<?php endforeach; ?>") % ref


class PanelsLabel(Base):
    """The '· What we offer' tail of the card counters (same on every card): a page field."""

    def __init__(self):
        super().__init__('panels_label', 'What we offer · label after the card number')

    def acf_field(self, path):
        return field_base(path, self.name, self.label, 'text')

    def region(self, n):
        return n.s, n.s          # nothing in the markup of its own: Panels prints it

    def extract(self, n):
        t = E.text_node(n.one('p.apn__count'), 'last').text
        return E.clean_text(t).lstrip('/ 0123456789·').strip()

    def render(self, v, part=None, lang=None):
        return ''

    def php(self, ref, part=None):
        return ''




# ------------------------------------------------------------------ reviews carousel bits
class QuotedText(Base):
    """Review text shown inside curly quotes “…” (the quotes are design, not content)."""

    def __init__(self, name, label, sel):
        super().__init__(name, label, sel)

    def acf_field(self, path):
        return dict(field_base(path, self.name, self.label, 'textarea'), rows=4, new_lines='')

    def region(self, n):
        p = n.one(self.sel)
        return p.se, p.es

    def covered(self, n):
        return [n.one(self.sel)]

    def extract(self, n):
        return E.clean_text(n.one(self.sel).inner).strip('“”"')

    def render(self, v, part=None, lang=None):
        return '“%s”' % esc(v)

    def php(self, ref, part=None):
        return "“<?php echo esc_html( %s ); ?>”" % ref


class ReviewCount(Base):
    """<b data-tm-count>01</b> / 03 — total from Site settings → reviews."""

    def __init__(self, sel):
        super().__init__('__tm_count', '', sel)

    def acf_field(self, path):
        return None

    def region(self, n):
        p = n.one(self.sel)
        return p.se, p.es

    def covered(self, n):
        return [n.one(self.sel)]

    def extract(self, n):
        return None

    def render(self, v, part=None, lang=None):
        return '<b data-tm-count>01</b> / %02d' % len(E.OPTS[lang or 'en'].get('reviews') or [])

    def php(self, ref, part=None):
        return "<b data-tm-count>01</b> / <?php echo esc_html( sprintf( '%02d', count( resves_rows( resves_opt( 'reviews' ) ) ) ) ); ?>"


REVIEW_FIELDS_TC = [
    Tpl(None, '{i1} {t:of} {n}', attr='aria-label'),
    QuotedText('text', 'Review', 'blockquote > p'),
    LangAttr('blockquote'),
    Tpl('span.tc__avatar', '{name|initials}'),
    Text('name', 'Name', '.tc__who > b'),
]

# ------------------------------------------------------------------ sections
hero = [
    AboutSlides(),
    Text('hero_kicker', 'Small line above the title', 'p.ahs__kicker'),
    Text('hero_title_label', 'Title for screen readers', 'h1.ahs__title', attr='aria-label'),
    Marked('hero_title', 'Title', 'h1.ahs__title', hl='ahs__acc'),
    Text('hero_subtitle', 'Subtitle', 'p.ahs__sub'),
    Link('hero_cta', 'Button 1 (opens the visit form)', '.ahs__actions a.btn--primary', text='.btn__t'),
    Link('hero_cta_2', 'Button 2', '.ahs__actions a.ahs__ghost', text='.btn__t'),
]

intro = [
    Eyebrow('intro_label', 'Label', 'p.aw3__lab'),
    Marked('intro_title', 'Title', 'h2.aw3__title',
           lines=['<span class="aw3__t1">{}</span>', '<span class="aw3__t2">{}</span>'], help='“Independent, | *locally owned.*”'),
    Text('intro_lead', 'Intro', 'p.aw3__lead', area=True),
    Img('intro_image', 'Photo', 'figure.aw__pic img'),
    Text('intro_sub', 'Purpose · label', 'p.aw3__sub'),
    Text('intro_text', 'Purpose · text', 'p.aw3__text', area=True),
    Rep('intro_values', 'Values', 'ul.aw3__vals > li', [
        Tpl('i', '{i02}'),
        TextAfter('text', 'Value', None),
    ]),
    Link('intro_cta', 'Button (opens the visit form)', '.aw3__acts a.btn--primary', text='.btn__t'),
    Link('intro_more', 'Link', '.aw3__acts a.aw3__more'),
]

space = [
    Eyebrow('space_label', 'Label', 'p.ax__lab'),
    Text('space_title_label', 'Title for screen readers', 'h2.ax__title', attr='aria-label'),
    SpaceTitle(),
    Text('space_lead', 'Intro', 'p.ax__lead', area=True),
    Stats(),
]

values = [PanelsLabel(), Panels()]

community = [
    Eyebrow('community_label', 'Label', 'p.eyebrow'),
    Text('community_title_1', 'Title · line 1 · before the photo', 'h2.tm__title .sx__l1 > span', node='first'),
    Img('community_title_image', 'Title · small photo', 'span.tm__slot img', alt=False),
    Text('community_title_2', 'Title · line 1 · after the photo', 'h2.tm__title .sx__l1 > span', node='last'),
    Marked('community_title_3', 'Title · line 2', 'h2.tm__title .sx__l2 > span'),
    Html('community_text', 'Text', '.tm__intro'),
    Opt(Text('rating', 'Google rating', 'p.tm__rating > b')),
    Text('reviews_title', 'Reviews · title', 'h3.tm__label'),
    Opt(Rep('reviews', 'Google reviews', 'figure.tc', REVIEW_FIELDS_TC)),
    ReviewCount('p.tm__count'),
]

ROW1 = '.lgs__mq:not(.lgs__mq--rev) ul.lgs__set'
ROW2 = '.lgs__mq--rev ul.lgs__set'
partners = [
    Eyebrow('partners_label', 'Label', 'p.eyebrow'),
    Marked('partners_title', 'Title', 'h2.lgs__title', words='mw'),
    Opt(Rep('partner_logos_1', 'Partner logos · row 1', ROW1 + ':not([aria-hidden]) > li', [Img('image', 'Logo', 'img')])),
    Opt(Rep('partner_logos_1', '', ROW1 + '[aria-hidden] > li', [Img('image', 'Logo', 'img', alt=False)], same=True)),
    Opt(Rep('partner_logos_2', 'Partner logos · row 2', ROW2 + ':not([aria-hidden]) > li', [Img('image', 'Logo', 'img')])),
    Opt(Rep('partner_logos_2', '', ROW2 + '[aria-hidden] > li', [Img('image', 'Logo', 'img', alt=False)], same=True)),
]

SECTIONS = [
    ('hero', 'section#top', hero),
    ('intro', 'section#intro', intro),
    ('space', 'section#the-space', space),
    ('values', 'section#values', values),
    ('community', 'section#community', community),
    ('partners', 'section#partners', partners),
]
