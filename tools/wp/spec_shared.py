"""Bindings shared by several pages."""
import html as H
import re

from engine import *
import engine as E


def Eyebrow(name, label, sel, **kw):
    """p.eyebrow > span.eyebrow__title"""
    return Text(name, label, sel + ' .eyebrow__title', **kw)


def TextAfter(name, label, sel, **kw):
    """Text that follows a decorative element (dot, icon): the last text node."""
    kw.pop('skip_first', None)
    return Text(name, label, sel, node='last', **kw)


def TextBefore(name, label, sel, **kw):
    """Text that precedes a decorative element (icon, arrow): the first text node."""
    return Text(name, label, sel, node='first', **kw)


def OptTpl(sel, fmt, **kw):
    return Opt(Tpl(sel, fmt, **kw))


SX_LINES = ['<span class="sx__l1"><span>{}</span></span>', '<span class="sx__l2"><span>{}</span></span>']


class LangAttr(Custom):
    """Content written in one language (Google reviews: English) gets lang="en" on pages in another language."""

    def __init__(self, sel, lang='en'):
        super().__init__('__lang_%s' % lang, '', sel)
        self.lang = lang

    def region(self, n):
        el = n.select(self.sel)[0]
        end = el.se - 1
        return end, end

    def covered(self, n):
        return []

    def cov_attrs(self, n):
        return [(n.select(self.sel)[0], 'lang')]

    def extra_ops(self, n, sc):
        return []

    def extract(self, n):
        return None

    def render(self, v, part=None, lang=None):
        return ''          # replaced per language in render_lang

    def php(self, ref, part=None):
        return "<?php if ( '%s' !== resves_lang() ) { echo ' lang=\"%s\"'; } ?>" % (self.lang, self.lang)

    def acf_field(self, path):
        return None


REVIEW_FIELDS_RV2 = [
    Text('text', 'Review', 'blockquote > p', area=True),
    TextAfter('name', 'Name', 'p.rv2__g-who'),
    Tpl('span.rv2__av', '{name|initials}'),
]


class HeroSlides(Custom):
    """Hero film: video clips played one after another (the first loads at once, the rest on demand) + progress bars."""
    acf = 'repeater'

    def __init__(self, name='hero_slides', label='Hero film · clips'):
        super().__init__(name, label, None)

    def acf_field(self, path):
        d = field_base(path, self.name, self.label, 'repeater',
                       'Short silent clips, played in order as one film (first clip loads first). MP4, ~1280 px wide; '
                       'small = 640 px for phones. Poster = the first frame (WebP).', 0)
        p = path + [self.name]
        d.update({'layout': 'block', 'button_label': 'Add clip', 'min': 1, 'max': 6, 'sub_fields': [
            dict(field_base(p, 'video', 'Video (MP4)', 'file', '', 1), return_format='url', mime_types='mp4'),
            dict(field_base(p, 'video_small', 'Video for phones (MP4, 640 px)', 'file', '', 0), return_format='url', mime_types='mp4'),
            dict(field_base(p, 'poster', 'Poster (first frame)', 'image', '', 1), return_format='url', preview_size='medium'),
            dict(field_base(p, 'duration', 'Seconds on screen', 'number', 'How long the clip stays before the next one.', 0), step=0.1, default_value=4),
            dict(field_base(p, 'length', 'Seconds of video used', 'number', '', 0), step=0.1, default_value=3.5),
            dict(field_base(p, 'rate', 'Playback speed', 'number', '1 = normal, 0.85 = a touch slower.', 0), step=0.05, default_value=0.85),
        ]})
        return d

    def region(self, n):
        hs = n.select('.sf-hero__media > .hs')
        return hs[0].s, hs[-1].e

    def covered(self, n):
        return n.select('.sf-hero__media > .hs') + n.select('.hs-bars')

    def extra_ops(self, n, sc):
        bars = n.one('.hs-bars')
        return [(bars.se, bars.es, Out('custom', sc, self.name, obj=self, part='bars'))]

    def extract(self, n):
        out = []
        for hs in n.select('.sf-hero__media > .hs'):
            v = hs.one('video')
            out.append({'video': v.get('data-src-mp4'), 'video_small': v.get('data-src-sm'),
                        'poster': v.get('poster') or v.get('data-poster'), 'duration': hs.get('data-duration'),
                        'length': v.get('data-len'), 'rate': v.get('data-rate')})
        return out

    def render(self, v, part=None, lang=None):
        v = v or []
        if part == 'bars':
            return ''.join('<i data-hs-bar><b></b></i>' for _ in v)
        out = []
        for i, s in enumerate(v):
            a = E.esca
            if i == 0:
                out.append('<div class="hs hs--video is-on" data-hs data-duration="%s"><video autoplay data-rate="%s" data-len="%s" data-start="0" muted playsinline preload="auto" aria-hidden="true" tabindex="-1" poster="%s" data-src-mp4="%s" data-src-sm="%s"><source src="%s" type="video/mp4" media="(max-width: 759px)"><source src="%s" type="video/mp4"></video></div>' % (
                    a(s['duration']), a(s['rate']), a(s['length']), a(s['poster']), a(s['video']), a(s['video_small']), a(s['video_small']), a(s['video'])))
            else:
                out.append('<div class="hs hs--video" data-hs data-duration="%s"><video data-rate="%s" data-len="%s" data-start="0" muted playsinline preload="none" aria-hidden="true" tabindex="-1" data-poster="%s" data-src-mp4="%s" data-src-sm="%s"></video></div>' % (
                    a(s['duration']), a(s['rate']), a(s['length']), a(s['poster']), a(s['video']), a(s['video_small'])))
        return '\n'.join(out)

    def php(self, ref, part=None):
        if part == 'bars':
            return '<?php resves_hero_bars( %s ); ?>' % ref
        return '<?php resves_hero_slides( %s ); ?>' % ref


def contact_ways(sel='ul.fu__foot'):
    """WhatsApp · Call · Email list (Contact, quote section, dialogs): numbers from Site settings."""
    li = sel + ' > li:nth-child(%d) > a'
    return [
        Opt(Text('whatsapp', 'WhatsApp number (digits only, with country code)', li % 1, attr='href', prefix='https://wa.me/')),
        Opt(Tpl(li % 2, 'tel:{phone|tel}', attr='href')),
        Opt(Text('phone', 'Phone (as shown)', li % 2 + ' > span:not(.fu__chi)', node='last')),
        Opt(Text('email', 'Email', li % 3 + ' > span:not(.fu__chi)', node='last')),
        Opt(Tpl(li % 3, 'mailto:{email}', attr='href')),
    ]


class LangSwitch(Custom):
    """EN | PT links to this page in each language (Polylang translations)."""

    def __init__(self, sel='nav.lang'):
        super().__init__('__langswitch', '', sel)

    def region(self, n):
        el = n.one(self.sel)
        return el.se, el.es

    def covered(self, n):
        return n.one(self.sel).elements()

    def extra_ops(self, n, sc):
        return []

    def extract(self, n):
        return None

    def acf_field(self, path):
        return None

    def render(self, v, part=None, lang=None):
        en, pt = E.PAGES[E.CURRENT['page']]
        if lang == 'en':
            return '<a href="%s" lang="en" aria-current="true">EN</a><a href="%s" lang="pt-PT" hreflang="pt-PT">PT</a>' % (en, pt)
        return '<a href="%s" lang="en" hreflang="en">EN</a><a href="%s" lang="pt-PT" aria-current="true">PT</a>' % (en, pt)

    def php(self, ref, part=None):
        return '<?php resves_lang_switch(); ?>'
