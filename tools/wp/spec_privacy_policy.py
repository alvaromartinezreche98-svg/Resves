"""Privacy policy (EN /privacy-policy/ · PT /pt/politica-de-privacidade/)."""
from engine import *
from spec_shared import *
import engine as E

TEMPLATE = ('privacy-policy', 'Privacy policy')


class SectionBody(Custom):
    """Everything in a policy section after its heading (paragraphs, lists): rich text."""
    acf = 'textarea'

    def __init__(self, name='body', label='Text'):
        super().__init__(name, label, None)

    def acf_field(self, path):
        d = field_base(path, self.name, self.label, 'textarea', 'HTML: <p>, <h3>, <ul><li>, <a>. (Kept as written: no automatic paragraphs or curly quotes, so the text stays exactly as designed.)', 0)
        d.update(rows=12, new_lines='')
        return d

    def _h2(self, n):
        return n.one('h2')

    def region(self, n):
        return self._h2(n).e, n.es

    def covered(self, n):
        h2 = self._h2(n)
        kids = n.children
        return [c for c in kids if c.tag and c.s >= h2.e]

    def extra_ops(self, n, sc):
        return []

    def extract(self, n):
        h2 = self._h2(n)
        return re.sub(r'\s+', ' ', n.src[h2.e:n.es]).strip()

    def render(self, v, part=None, lang=None):
        return v or ''

    def php(self, ref, part=None):
        return '<?php echo wp_kses_post( %s ); ?>' % ref


import re

hero = [
    Eyebrow('label', 'Label', '.lg__hero p.eyebrow'),
    Marked('title', 'Title', 'h1.lg__title', words='mw'),
    Html('lead', 'Intro', 'p.lg__lead'),
    Rep('meta', 'Key facts', 'ul.lg__meta > li', [Text('label', 'Label', 'b'), Html('text', 'Text', 'span')]),
]

body = [
    Tpl('.lg__count', '<b data-lg-count>01</b> / {#sections|02}', html=True),
    Rep('sections', 'Sections', 'nav.lg__toc ol > li', [
        Tpl('a', '#s{i1}', attr='href'),
        Tpl('a > span', '{i02}'),
        TextAfter('title', 'Title', 'a'),
    ], same=True),
    Rep('sections', 'Sections', 'section.lg__sec', [
        Tpl(None, 's{i1}', attr='id'),
        Tpl(None, 's{i1}-h', attr='aria-labelledby'),
        Icon('icon', 'Icon', 'span.lg__ic'),
        Tpl('p.lg__num', '{i02}'),
        Tpl('h2', 's{i1}-h', attr='id'),
        Text('title', 'Title', 'h2'),
        SectionBody(),
    ]),
]

SECTIONS = [('hero', 'header.lg__hero', hero), ('body', 'div.lg__body', body)]
