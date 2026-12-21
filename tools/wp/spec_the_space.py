"""The space (EN /the-space/ · PT /pt/o-espaco/) — template page-the-space.php."""
import hashlib
import re
from engine import *
from spec_shared import *
import engine as E

TEMPLATE = ('the-space', 'The space')


class LangSuffix(Custom):
    """An attribute value that carries the page language (unique SVG ids per language: fv-m-en / fv-m-pt)."""

    def __init__(self, sel, attr, fmt):
        super().__init__('__ls_' + hashlib.md5((sel + attr).encode()).hexdigest()[:6], '', sel)
        self.attr, self.fmt = attr, fmt

    def _el(self, n):
        return n.select(self.sel)[0]

    def region(self, n):
        return E.attr_span(n.src, self._el(n), self.attr)

    def covered(self, n):
        return []

    def cov_attrs(self, n):
        return [(self._el(n), self.attr)]

    def extra_ops(self, n, sc):
        return []

    def extract(self, n):
        return None

    def acf_field(self, path):
        return None

    def render(self, v, part=None, lang=None):
        return E.esca(self.fmt.replace('{lang}', lang or 'en'))

    def php(self, ref, part=None):
        return "<?php echo esc_attr( str_replace( '{lang}', resves_lang(), %s ) ); ?>" % E.php_str(self.fmt)


FZ_NAME = {'hl': 'fz__acc', 'hl_tag': 'span', 'lines': ['{}'], 'sep': ' ', 'words': None}


class FeatureSets(Custom):
    """Features: groups of six items placed around the drawing (positions + scene link are design data)."""

    def __init__(self, name='feature_groups', label='Features · groups (six features each)'):
        super().__init__(name, label, None)

    def acf_field(self, path):
        d = field_base(path, self.name, self.label, 'repeater',
                       'Shown one group at a time around the drawing. Keep six features per group.', 0)
        p = path + [self.name]
        q = p + ['items']
        d.update({'layout': 'block', 'button_label': 'Add group', 'min': 1, 'max': 0, 'sub_fields': [
            dict(field_base(p, 'items', 'Features', 'repeater', '', 0), layout='table', button_label='Add feature', min=6, max=6, sub_fields=[
                dict(field_base(q, 'icon', 'Drawing', 'select', 'Small drawing next to the name.', 0), choices={}, return_format='value', ui=1),
                dict(field_base(q, 'name', 'Name', 'text', 'Markup: *coloured word*.', 1)),
                dict(field_base(q, 'text', 'Text', 'text', '', 0)),
                dict(field_base(q, 'position', 'Position (design)', 'text', 'CSS position on the drawing, e.g. --x:20%;--y:20%. Leave as it is.', 0)),
                dict(field_base(q, 'scene', 'Linked part of the drawing (design)', 'text', 'First group only: laptop, chair, lockers, table, printer, coffee.', 0)),
            ]),
        ]})
        return d

    def region(self, n):
        s = n.select('ul.fz__set')
        return s[0].s, s[-1].e

    def covered(self, n):
        return n.select('ul.fz__set') + n.select('p.fz__count')

    def extra_ops(self, n, sc):
        c = n.one('p.fz__count')
        return [(c.se, c.es, Out('custom', sc, self.name, obj=self, part='count'))]

    def extract(self, n):
        out = []
        for ul in n.select('ul.fz__set'):
            items = []
            for li in ul.elements():
                st = re.sub(r';?--n:\d+$', '', li.get('style', ''))
                items.append({'icon': E.icon_key(li.one('span.fz__obj')), 'name': E.unmark(li.one('h3.fz__name'), FZ_NAME),
                              'text': E.clean_text(li.one('p.fz__txt').inner), 'position': st, 'scene': li.get('data-fz-from') or ''})
            out.append({'items': items})
        return out

    def render(self, v, part=None, lang=None):
        v = v or []
        if part == 'count':
            return '<b data-fz-n>01</b> / %02d' % len(v)
        sets = []
        for g, grp in enumerate(v):
            lis = []
            for k, it in enumerate(grp.get('items') or []):
                fr = ' data-fz-from="%s"' % E.esca(it['scene']) if it.get('scene') else ''
                lis.append('<li class="fz__it" style="%s;--n:%d"%s><span class="fz__obj">%s</span><h3 class="fz__name">%s</h3><p class="fz__txt">%s</p></li>' % (
                    E.esca(it.get('position', '')), k, fr, E.ICONS.get(it.get('icon'), ''), E.marked_to_html(it.get('name', ''), FZ_NAME), E.esc(it.get('text'))))
            sets.append('<ul class="fz__set%s" data-fz-set="%d">%s</ul>' % (' is-on' if g == 0 else '', g, ''.join(lis)))
        return '\n'.join(sets)

    def php(self, ref, part=None):
        if part == 'count':
            return "<b data-fz-n>01</b> / <?php echo esc_html( sprintf( '%%02d', count( resves_rows( %s ) ) ) ); ?>" % ref
        return ("<?php foreach ( array_values( resves_rows( %s ) ) as $g => $grp ) : ?>"
                "<ul class=\"fz__set<?php echo 0 === $g ? ' is-on' : ''; ?>\" data-fz-set=\"<?php echo (int) $g; ?>\">"
                "<?php foreach ( array_values( resves_rows( $grp['items'] ?? array() ) ) as $k => $it ) : ?>"
                "<li class=\"fz__it\" style=\"<?php echo esc_attr( ( $it['position'] ?? '' ) . ';--n:' . $k ); ?>\""
                "<?php if ( ! empty( $it['scene'] ) ) { echo ' data-fz-from=\"' . esc_attr( $it['scene'] ) . '\"'; } ?>>"
                "<span class=\"fz__obj\"><?php echo resves_icon( $it['icon'] ?? '' ); ?></span>"
                "<h3 class=\"fz__name\"><?php echo resves_marked( $it['name'] ?? '', array( 'hl' => 'fz__acc' ) ); ?></h3>"
                "<p class=\"fz__txt\"><?php echo esc_html( $it['text'] ?? '' ); ?></p></li>"
                "<?php endforeach; ?></ul>\n<?php endforeach; ?>") % ref


hero = [
    LangSuffix('.fh__art > svg', 'aria-labelledby', 'fh-art-{lang}'),
    LangSuffix('.fh__art > svg > title', 'id', 'fh-art-{lang}'),
    Text('hero_drawing_alt', 'Drawing · description (screen readers)', '.fh__art > svg > title'),
    Eyebrow('hero_label', 'Label', 'p.fh__kicker'),
    Marked('hero_title', 'Title', 'h1.fh__title', hl='fh__acc', words='mw',
           lines=['<span class="fh__l1">{}</span>', '<span class="fh__l2">{}</span>'],
           help='“Everything _you need,_ | _on_ *two floors*”'),
    Text('hero_subtitle_bold', 'Text · first sentence (bold)', 'p.fh__sub > b'),
    Text('hero_subtitle', 'Text · second sentence', 'p.fh__sub > span'),
    Link('hero_cta', 'Button (opens the visit form)', '.fh__actions a.btn--primary', text='.btn__t'),
    TextBefore('hero_more', 'Link · label', 'a.fh__more'),
    Url('hero_more_url', 'Link · page', 'a.fh__more', attr='href'),
]

statement = [
    File('statement_video', 'Background video (MP4)', 'video.fv__vid source', attr='src'),
    File('statement_poster', 'Video poster', 'video.fv__vid', attr='poster', image=True),
    LangSuffix('mask', 'id', 'fv-m-{lang}'),
    LangSuffix('rect.fv__paper', 'mask', 'url(#fv-m-{lang})'),
    Eyebrow('statement_label', 'Label', 'p.fv__label'),
    Html('statement_text', 'Text (<em> = highlighted words)', 'p.fv__text'),
]

floors = [
    Eyebrow('floors_label', 'Label', '.wk__head p.eyebrow'),
    Marked('floors_title', 'Title', 'h2.wk__title', words='mw'),
    Html('floors_lead', 'Intro', '.wk__head p.hm-lead'),
    Rep('floors', 'Floors', 'article.wk__card', [
        Tpl(None, '--k:{i}', attr='style'),
        Url('url', 'Card link (page)', 'a.wk__link', attr='href'),
        Img('image', 'Photo', 'img'),
        TextAfter('play', 'Video hint', 'span.wk__play'),
        File('video', 'Video on hover (MP4)', 'video.wk__vid source', attr='src'),
        Icon('icon', 'Icon', 'svg.wk__ic'),
        Text('name', 'Name', 'h3.wk__name'),
        Rep('chips', 'Tags', 'ul.wk__chips > li', [Text('tag', 'Tag', None)]),
        TextBefore('text', 'Text', 'p.wk__text'),
        Text('cta', 'Link label', 'span.wk__cta'),
    ]),
]

features = [
    LangSuffix('svg.fz__scene', 'aria-labelledby', 'fzs-t-{lang}'),
    LangSuffix('svg.fz__scene > title', 'id', 'fzs-t-{lang}'),
    Text('features_drawing_alt', 'Drawing · description (screen readers)', 'svg.fz__scene > title'),
    Eyebrow('features_label', 'Label', '.fz__head p.eyebrow'),
    Marked('features_title', 'Title', 'h2.fz__h2', words='mw'),
    Text('features_lead', 'Intro', '.fz__head p.hm-lead', area=True),
    FeatureSets(),
]

SECTIONS = [
    ('hero', 'section.fh', hero),
    ('statement', 'section.fv', statement),
    ('floors', 'section.wk', floors),
    ('features', 'section.fz', features),
]
