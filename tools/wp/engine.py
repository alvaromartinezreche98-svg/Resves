"""Resvés → WordPress: binding engine.

A page section is described by a spec (list of bindings: which element holds which ACF field). From the staged EN and PT
HTML (the finished site) the engine builds, per section:
  • an IR (literal markup + outputs + loops) → emitted as a PHP template part;
  • the field values in EN and PT (seed content for the importer);
  • the ACF field definitions (Local JSON);
  • translatable UI strings (EN → PT) for everything that differs between the languages but is not editable content.
Then it proves the template: rendering the IR with the EN values must give the EN section again, and with the PT values
+ PT strings the PT section (compared on a canonical DOM: whitespace collapsed, entities decoded, media by file stem).
Every PHP helper the templates call has a Python twin here (render_*); keep them in step with inc/render.php.
"""
import html as H
import json
import re

import dom

# ------------------------------------------------------------------ site map (EN / PT paths → page key)
PAGES = {
    'home': ('/', '/pt/'),
    'private-offices': ('/private-offices/', '/pt/escritorios-privados/'),
    'the-space': ('/the-space/', '/pt/o-espaco/'),
    'membership': ('/membership/', '/pt/planos/'),
    'about': ('/about/', '/pt/sobre-nos/'),
    'contact': ('/contact/', '/pt/contacto/'),
    'privacy-policy': ('/privacy-policy/', '/pt/politica-de-privacidade/'),
    'thank-you-quote': ('/thank-you/quote/', '/pt/obrigado/proposta/'),
    'thank-you-visit': ('/thank-you/visit/', '/pt/obrigado/visita/'),
    'blog': ('/blog/', '/pt/blog/'),
}
PATH2KEY = {}
for _k, (_en, _pt) in PAGES.items():
    PATH2KEY[_en] = _k
    PATH2KEY[_pt] = _k
LANGS = ('en', 'pt')
ASSET_PREFIXES = ('/img/', '/assets/', '/fonts/', '/design-system/')
MEDIA_ATTRS = {'src', 'srcset', 'data-src', 'data-srcset', 'poster', 'data-poster', 'data-src-mp4', 'data-src-sm'}


class SpecError(Exception):
    pass


# ------------------------------------------------------------------ bindings
class B:
    acf = 'text'

    def __init__(self, name, label, sel=None, help='', required=0, **kw):
        self.name, self.label, self.sel, self.help, self.required = name, label, sel, help, required
        self.kw = kw

    def acf_field(self, path):
        d = field_base(path, self.name, self.label, self.acf, self.help, self.required)
        d.update(self.acf_extra())
        return d

    def acf_extra(self):
        return {}


class Text(B):
    """Plain text of an element (inline tags not allowed: use Html or Marked). attr= → an attribute value instead."""

    def __init__(self, name, label, sel=None, attr=None, area=False, node=None, prefix='', **kw):
        super().__init__(name, label, sel, **kw)
        self.attr, self.area, self.node, self.prefix = attr, area, node, prefix
        if area:
            self.acf = 'textarea'

    def acf_extra(self):
        return {'rows': 3, 'new_lines': ''} if self.area else {}


class Url(Text):
    acf = 'url'


class Html(B):
    """Inner HTML with a few inline tags (b, strong, em, br, a, small, mark, span.tbc). WYSIWYG-light field."""
    acf = 'textarea'

    def acf_extra(self):
        return {'rows': 3, 'new_lines': '',
                'instructions': (self.help + ' ' if self.help else '') + 'Inline HTML allowed: <b>, <em>, <br>, <a>.'}


class Marked(B):
    """Heading-like text with a tiny markup: *highlight*  _small aside_  |  (next line).
    hl: class of the highlight span; lines: wrapper per line ('{}' = content); words: None | 'mw' | 'w' | 'sw' | 'lt'."""

    def __init__(self, name, label, sel=None, hl='tw-hl', lines=None, sep=' ', words=None, hl_tag='span', em_last=False, **kw):
        super().__init__(name, label, sel, **kw)
        self.opts = {'hl': hl, 'hl_tag': hl_tag, 'lines': lines or ['{}'], 'sep': sep, 'words': words, 'em_last': em_last}

    def acf_extra(self):
        tip = 'Markup: *highlighted words*, _smaller words_'
        if len(self.opts['lines']) > 1:
            tip += ', | starts line %s' % ' / '.join(str(i + 2) for i in range(len(self.opts['lines']) - 1))
        return {'instructions': (self.help + ' · ' if self.help else '') + tip + '.'}


class Img(B):
    """An <img> (sel → the img). Stores an image (media library) + per-language alt text field <name>_alt.
    alt=False keeps the alt attribute as it is (decorative copies)."""
    acf = 'image'

    def __init__(self, name, label, sel=None, alt=True, keep_size=False, **kw):
        super().__init__(name, label, sel, **kw)
        self.alt, self.keep_size = alt, keep_size

    def acf_field(self, path):
        d = field_base(path, self.name, self.label, 'image', self.help, self.required)
        d.update({'return_format': 'array', 'preview_size': 'medium', 'library': 'all', 'mime_types': 'webp,jpg,jpeg,png,svg'})
        return d


class File(B):
    """A media file URL held in an attribute (video src, poster …): ACF file/image field, URL output."""

    def __init__(self, name, label, sel=None, attr='src', image=False, **kw):
        super().__init__(name, label, sel, **kw)
        self.attr, self.image = attr, image
        self.acf = 'image' if image else 'file'

    def acf_extra(self):
        return {'return_format': 'url', 'library': 'all'}


class Link(B):
    """An <a>: href → ACF link field (url + title). text= selector of the label inside the link (None = whole text)."""
    acf = 'link'

    def __init__(self, name, label, sel=None, text=None, **kw):
        super().__init__(name, label, sel, **kw)
        self.text = text

    def acf_extra(self):
        return {'return_format': 'array'}


class Rep(B):
    """Repeater: sel → every item (siblings). fields relative to an item."""
    acf = 'repeater'

    def __init__(self, name, label, sel, fields, idx=None, **kw):
        super().__init__(name, label, sel, **kw)
        self.fields = fields
        self.idx = idx or []          # [(attr, fmt)] index-dependent attributes, fmt uses {i} {n} {i1} {i02}

    def acf_field(self, path):
        d = field_base(path, self.name, self.label, 'repeater', self.help, self.required)
        d.update({'layout': 'block', 'button_label': 'Add', 'min': 0, 'max': 0,
                  'sub_fields': [acf_of(f, path + [self.name]) for f in self.fields]})
        d['sub_fields'] = [x for xs in d['sub_fields'] for x in xs]
        return d


class Tpl(B):
    """Computed text (no field): fmt with {field}, {field|plain}, {field|slug}, {i} {i1} {n} {i02} {n02}, {#rep} (count).
    attr= → into that attribute; html=True → fmt is raw markup around escaped values; else replaces the inner text."""

    def __init__(self, sel, fmt, attr=None, html=False, when=None):
        super().__init__('', '', sel)
        self.fmt, self.attr, self.html, self.when = fmt, attr, html, when


class Icon(B):
    """Icon picked from the theme's icon library: sel → the wrapper; its inner SVG(s) (and data-ic) come from the key."""
    acf = 'select'

    def acf_extra(self):
        return {'choices': {}, 'return_format': 'value', 'ui': 1}


class Flag(B):
    """True/false field shown as a class token on an element (sel). same=True reuses a field defined before."""
    acf = 'true_false'

    def __init__(self, name, label, sel, cls, **kw):
        super().__init__(name, label, sel, **kw)
        self.cls = cls

    def acf_extra(self):
        return {'ui': 1, 'default_value': 0}


class Arg(B):
    """Per-page value passed by the page template (get_header/get_template_part args).
    values: {page_key: value}; default for the others. attr → attribute value; whole=True → attribute only when set."""

    def __init__(self, sel, name, attr=None, values=None, default='', whole=False, translate=False):
        super().__init__(name, '', sel)
        self.attr, self.values, self.default, self.whole, self.translate = attr, values or {}, default, whole, translate


class Custom(B):
    """Hand-made binding: subclass with bind(en_ctx, pt_ctx) → [(s, e, Out('custom', ...))], extract(node) → value,
    render(value) → html (Python twin) and php(ref) → PHP. acf_field(path) as usual."""


class Opt:
    """Use a Site settings field (options, per language) here instead of a page field."""

    def __init__(self, binding):
        self.b = binding


class Static:
    """Mark an element as design-only (no field, no string), e.g. decorative text."""

    def __init__(self, sel):
        self.sel = sel


def acf_of(b, path):
    if isinstance(b, (Static, Opt, Tpl, Arg)) or b.kw.get('same'):
        return []
    out = [b.acf_field(path)]
    if out[0] is None:
        return []
    if isinstance(b, Img) and b.alt:
        out.append(field_base(path, b.name + '_alt', b.label + ' · alt text', 'text',
                              'Describes the photo for screen readers and Google. Empty = the media library alt text.', 0))
    if isinstance(b, Link) and False:
        pass
    return out


def field_base(path, name, label, typ, help='', required=0):
    import hashlib
    return {'key': 'field_' + hashlib.md5('/'.join(path + [name]).encode()).hexdigest()[:13], 'label': label,
            'name': name, 'type': typ, 'instructions': help, 'required': required}


# ------------------------------------------------------------------ IR
class Lit:
    __slots__ = ('s',)

    def __init__(self, s):
        self.s = s


class Out:
    """kind: text attr url html marked str page asset img file link_url link_text idx"""
    __slots__ = ('kind', 'scope', 'name', 'opts')

    def __init__(self, kind, scope=None, name=None, **opts):
        self.kind, self.scope, self.name, self.opts = kind, scope, name, opts


class Loop:
    __slots__ = ('scope', 'name', 'body', 'var', 'depth', 'sep')

    def __init__(self, scope, name, body, depth, sep=''):
        self.scope, self.name, self.body, self.depth, self.sep = scope, name, body, depth, sep


# ------------------------------------------------------------------ helpers (Python twins of inc/render.php)
def esc(s):
    return H.escape(str(s or ''), quote=False)


def esca(s):
    return H.escape(str(s or ''), quote=True)


def clean_text(s):
    return re.sub(r'\s+', ' ', H.unescape(s)).strip()


def word_delay(i):
    return min(620, round(58 * i ** 0.82))


def marked_to_html(value, o):
    """*hl* _aside_ | lines → html (escaped). Mirrors resves_marked()."""
    lines = (value or '').split('|')
    tmpl = o['lines']
    out = []
    for k, line in enumerate(lines):
        h = esc(line.strip())
        h = re.sub(r'\*(.+?)\*', lambda m: '<%s class="%s">%s</%s>' % (o['hl_tag'], o['hl'], m.group(1), o['hl_tag']), h)
        h = re.sub(r'(?<![\w])_(.+?)_(?![\w])', r'<small class="heading-aside">\1</small>', h)
        if o.get('em_last') and k == len(lines) - 1:
            h = re.sub(r'(<small class="heading-aside">[^<]*</small> <%s class="%s">[^<]*</%s>)$' % (o['hl_tag'], o['hl'], o['hl_tag']), r'<em>\1</em>', h)
        t = tmpl[k] if k < len(tmpl) else tmpl[-1]
        out.append(t.replace('{}', h))
    return o['sep'].join(out)


TOKEN = re.compile(r'(<[^>]+>)')
VOID = dom.VOID
ACCENT = re.compile(r'class="[^"]*\b(tw-hl|uh__mark|mk)\b')


def split_words(h, mode, start=0):
    """Wrap every text word: mode mw (motion.py split_heading), w (--w), sw (--wi), lt (letters --i).
    mw with fewer than two words stays unsplit (motion.py: one word, the block reveal is enough)."""
    if not mode:
        return h
    if mode == 'mw' and start == 0:
        out = _split(h, mode, start)
        return out if out.count('class="mw__i"') >= 2 else h
    return _split(h, mode, start)


def _split(h, mode, start=0):
    if not mode:
        return h
    out, stack, i = [], [], start
    for part in TOKEN.split(h):
        if not part:
            continue
        if part.startswith('<'):
            nm = re.match(r'</?\s*([a-zA-Z0-9]+)', part)
            nm = nm.group(1).lower() if nm else ''
            if part.startswith('</'):
                if stack:
                    stack.pop()
            elif not part.endswith('/>') and nm not in VOID:
                stack.append((bool(ACCENT.search(part)) or nm in ('em', 'mark'), 'visually-hidden' in part or nm in ('svg', 'script')))
            out.append(part)
            continue
        if any(s for _, s in stack):
            out.append(part)
            continue
        acc = any(a for a, _ in stack)
        for w in re.split(r'(\s+)', part):
            if not w:
                continue
            if w.isspace():
                out.append(w)
                continue
            if mode == 'mw':
                out.append('<span class="%s"><span class="mw__i" style="--wd:%dms">%s</span></span>' % ('mw mw--acc' if acc else 'mw', word_delay(i), w))
            elif mode == 'w':
                out.append('<span class="w" style="--w:%d">%s</span>' % (i, w))
            elif mode == 'sw':
                out.append('<span class="sw" style="--wi:%d">%s</span>' % (i, w))
            elif mode == 'lt':
                for ch in H.unescape(w):
                    out.append('<span class="lt" style="--i:%d">%s</span>' % (i, esc(ch)))
                    i += 1
                continue
            i += 1
    return ''.join(out)


def render_marked(value, o):
    return split_words(marked_to_html(value, o), o['words'])


def unmark(node, o):
    """Inverse of render_marked: element → markup string."""
    lines = o['lines']
    if lines != ['{}']:
        # top-level children that are line wrappers, in order
        cls = [re.search(r'class="([^"]+)"', t).group(1).split()[0] if 'class="' in t else None for t in lines]
        kids = [c for c in node.elements() if c.classes and c.classes[0] in cls]
        if not kids:
            raise SpecError('Marked %s: line wrappers %s not found' % (node, cls))
        parts = []
        for c, t in zip(kids, lines):
            inner = c
            depth = t.count('<') // 2 - 1         # nested wrappers inside the line template
            for _ in range(depth):
                el = inner.elements()
                if len(el) != 1 or not el[0].tag:
                    break
                # descend only through pure wrappers (no own text)
                if any(x.tag is None and x.text.strip() for x in inner.children):
                    break
                inner = el[0]
            parts.append(_unmark_inline(inner, o))
        return ' | '.join(parts)
    return _unmark_inline(node, o)


def _unmark_inline(n, o):
    out = []
    for c in n.children:
        if c.tag is None:
            out.append(H.unescape(c.text))
        elif c.classes and c.classes[0] in ('mw', 'w', 'sw', 'lt', 'mw__i'):
            out.append(_unmark_inline(c, o))
        elif c.tag == 'small' and 'heading-aside' in c.classes:
            out.append('_' + clean_text(_unmark_inline(c, o)) + '_')
        elif c.tag == 'em' and not c.attrs:
            out.append(_unmark_inline(c, o))
        elif o['hl'] in c.classes:
            out.append('*' + clean_text(_unmark_inline(c, o).replace('*', '')) + '*')
        else:
            raise SpecError('Marked: unexpected <%s class=%s> in %s' % (c.tag, c.get('class'), n))
    s = ''.join(out)
    # lt mode joins letters without spaces: fine; collapse whitespace
    return re.sub(r'\s+', ' ', s).strip()


# ------------------------------------------------------------------ canonical DOM for comparisons
def media_stem(v):
    v = v.split(',')[0].strip().split(' ')[0]
    v = re.sub(r'\?.*$', '', v)
    base = v.rsplit('/', 1)[-1]
    base = re.sub(r'\.(webp|jpe?g|png|mp4|svg)$', '', base)
    return re.sub(r'-(\d{3,4})$', '', base)


def canon(src):
    root = dom.parse(src) if isinstance(src, str) else src
    out = []

    def walk(n):
        for c in n.children:
            if c.tag is None:
                t = re.sub(r'\s+', ' ', H.unescape(c.text))
                if out and out[-1] == ' ' and t.startswith(' '):
                    t = t[1:]
                if t:
                    out.append(t)
                continue
            a = []
            for k in sorted(c.attrs):
                v = c.attrs[k]
                if k in MEDIA_ATTRS:
                    v = media_stem(v)
                elif k == 'style':
                    v = re.sub(r'url\(([^)]*)\)', lambda m: 'url(' + media_stem(m.group(1)) + ')', v)
                    v = re.sub(r'\s+', '', v)
                else:
                    v = re.sub(r'\s+', ' ', H.unescape(v)).strip()
                a.append('%s=%s' % (k, v))
            out.append('<%s %s>' % (c.tag, ' '.join(a)))
            if c.tag in dom.RAW:
                out.append(re.sub(r'\s+', ' ', ''.join(x.text for x in c.children)).strip())
            else:
                walk(c)
            out.append('</%s>' % c.tag)

    walk(root)
    s = ''.join(out)
    s = re.sub(r' ?(</?(?:div|section|header|footer|ul|ol|li|p|h[1-6]|article|nav|main|figure|dialog|form|fieldset|svg|path|g|picture|video|source|figcaption|blockquote|details|summary|label|select|option|textarea|button|input|aside|table|tr|td|th|tbody|thead)\b[^>]*>) ?', r'\1', s)
    return s


def first_diff(a, b, ctx=90):
    i = 0
    n = min(len(a), len(b))
    while i < n and a[i] == b[i]:
        i += 1
    return i, a[max(0, i - ctx):i + ctx], b[max(0, i - ctx):i + ctx]


# ------------------------------------------------------------------ generation
def attr_span(src, node, attr):
    """(start, end) of an attribute value inside the node's start tag (value only, without quotes)."""
    tag = src[node.s:node.se]
    m = re.search(r'\s%s\s*=\s*("([^"]*)"|\'([^\']*)\'|([^\s>]+))' % re.escape(attr), tag)
    if not m:
        return None
    g = 2 if m.group(2) is not None else 3 if m.group(3) is not None else 4
    return node.s + m.start(g), node.s + m.end(g)


CURRENT = {'page': 'home'}     # page being rendered (aria-current, language switch, args)


class Ctx:
    def __init__(self, page, section, strings, report, chrome=False):
        self.page, self.section, self.strings, self.report, self.chrome = page, section, strings, report, chrome


def build(spec_fields, en, pt, ctx, scope='f', depth=0, path=()):
    """→ (ir list, values_en, values_pt). en/pt are parallel nodes (section root or repeater item)."""
    src = en.src
    ops = []                 # (s, e, IRnode)
    covered = set()          # ids of EN nodes whose content is bound
    cov_attr = set()         # (id(node), attr)
    vals = {'en': {}, 'pt': {}}

    def one(node, sel, b):
        r = node.select(sel) if sel else [node]
        if len(r) != 1:
            raise SpecError('%s/%s: %s → %d matches for %r' % (ctx.page, ctx.section, b.name if b else '', len(r), sel))
        return r[0]

    for b0 in spec_fields:
        if isinstance(b0, Static):
            for x in en.select(b0.sel):
                covered.add(id(x))
            continue
        sc = scope
        b = b0
        if isinstance(b0, Opt):
            b, sc = b0.b, 'o'
        if isinstance(b, Rep):
            e1 = p1 = None
        elif isinstance(b, Custom):
            e1 = p1 = None
        else:
            e1 = one(en, b.sel, b)
            p1 = one(pt, b.sel, b)
        kind_ops, ve, vp = bind_one(b, sc, en, pt, ctx, depth, path, covered, cov_attr)
        ops += kind_ops
        if isinstance(b, (Tpl, Arg)) or b.kw.get('same'):
            continue
        tgt = vals['en'] if sc != 'o' else vals['en'].setdefault('__opt__', {})
        tgt[b.name] = ve
        tgtp = vals['pt'] if sc != 'o' else vals['pt'].setdefault('__opt__', {})
        tgtp[b.name] = vp
        if isinstance(b, Img) and b.alt:
            tgt[b.name + '_alt'] = H.unescape(e1.get('alt', ''))
            tgtp[b.name + '_alt'] = H.unescape(p1.get('alt', ''))
    if depth == 0:
        merge_opts('en', vals['en'].get('__opt__'), '%s/%s' % (ctx.page, ctx.section))
        merge_opts('pt', vals['pt'].get('__opt__'), '%s/%s' % (ctx.page, ctx.section))
    # auto pass: strings, internal links, assets
    auto(en, pt, ctx, covered, cov_attr, ops)
    ops.sort(key=lambda o: (o[0], -o[1]))
    # check overlaps
    last = en.s
    ir = []
    pos = en.s
    for s, e, node in ops:
        if s < pos:
            raise SpecError('%s/%s: overlapping bindings at %d (%s)' % (ctx.page, ctx.section, s, src[s:s + 80]))
        if s > pos:
            ir.append(Lit(src[pos:s]))
        ir.append(node)
        pos = e
    if pos < en.e:
        ir.append(Lit(src[pos:en.e]))
    return ir, vals['en'], vals['pt']


def bind_one(b, sc, en, pt, ctx, depth, path, covered, cov_attr):
    src = en.src
    sel = b.sel
    if isinstance(b, Rep):
        ei, pi = en.select(sel), pt.select(sel)
        if not ei:
            raise SpecError('%s/%s: repeater %s: no items for %r' % (ctx.page, ctx.section, b.name, sel))
        par = ei[0].parent
        if any(x.parent is not par for x in ei):
            raise SpecError('%s/%s: repeater %s items are not siblings' % (ctx.page, ctx.section, b.name))
        for x in ei:
            covered.add(id(x))
            cov_attr.add((id(x), '*'))
        body, _, _ = build(b.fields, ei[0], pi[0], ctx, scope='i%d' % (depth + 1), depth=depth + 1, path=path + (b.name,))
        # index-dependent attributes on the item root
        body = apply_idx(body, ei[0], b.idx, depth + 1)
        sep = src[ei[0].e:ei[1].s] if len(ei) > 1 else ''
        if sep.strip():
            raise SpecError('%s/%s: repeater %s: text between items %r' % (ctx.page, ctx.section, b.name, sep[:40]))
        loop = Loop(sc, b.name, body, depth + 1, sep)
        ve = [extract_item(b.fields, x, ctx) for x in ei]
        vp = [extract_item(b.fields, x, ctx) for x in pi]
        return [(ei[0].s, ei[-1].e, loop)], ve, vp
    e1 = (en.select(sel)[0] if sel else en) if not isinstance(b, Custom) else en
    p1 = (pt.select(sel)[0] if sel else pt) if not isinstance(b, Custom) else pt
    ops = []
    if isinstance(b, (Text, Url)) and b.attr:
        sp = attr_span(src, e1, b.attr)
        cov_attr.add((id(e1), b.attr))
        ops.append((sp[0], sp[1], Out('url' if isinstance(b, Url) else 'attr', sc, b.name, prefix=b.prefix)))
    elif isinstance(b, File):
        sp = attr_span(src, e1, b.attr)
        cov_attr.add((id(e1), b.attr))
        ops.append((sp[0], sp[1], Out('file', sc, b.name)))
    elif isinstance(b, Text) and b.node:
        t = text_node(e1, b.node)
        lead = len(t.text) - len(t.text.lstrip())
        trail = len(t.text) - len(t.text.rstrip())
        covered.add(id(t))
        ops.append((t.s + lead, t.e - trail, Out('text', sc, b.name, prefix=b.prefix)))
    elif isinstance(b, Text):
        if e1.elements():
            raise SpecError('%s/%s: Text %s has inner tags (%s) — use Html/Marked' % (ctx.page, ctx.section, b.name, e1.inner[:80]))
        covered.add(id(e1))
        ops.append((e1.se, e1.es, Out('text', sc, b.name, prefix=b.prefix)))
    elif isinstance(b, Html):
        covered.add(id(e1))
        ops.append((e1.se, e1.es, Out('html', sc, b.name)))
    elif isinstance(b, Marked):
        covered.add(id(e1))
        ops.append((e1.se, e1.es, Out('marked', sc, b.name, o=b.opts)))
        if b.opts['words'] == 'mw' and ('data-m-words' in e1.attrs or 'data-m-words' in p1.attrs):
            m = re.search(r'\sdata-m-words(="[^"]*")?', src[e1.s:e1.se])
            if m:
                sp = (e1.s + m.start(), e1.s + m.end())
            else:
                end = e1.se - 1
                sp = (end, end)
            cov_attr.add((id(e1), 'data-m-words'))
            ops.append((sp[0], sp[1], Out('mwattr', sc, b.name, o=b.opts)))
    elif isinstance(b, Img):
        if e1.tag != 'img':
            raise SpecError('%s/%s: Img %s → <%s>' % (ctx.page, ctx.section, b.name, e1.tag))
        for a in list(e1.attrs):
            if a in MEDIA_ATTRS or (a in ('width', 'height') and not b.keep_size) or (a == 'alt' and b.alt):
                sp = attr_span(src, e1, a)
                cov_attr.add((id(e1), a))
                if sp:
                    ops.append((sp[0], sp[1], Out('img', sc, b.name, part=a, orig=e1.get(a))))
    elif isinstance(b, Link):
        sp = attr_span(src, e1, 'href')
        cov_attr.add((id(e1), 'href'))
        ops.append((sp[0], sp[1], Out('link_url', sc, b.name)))
        t = e1.select(b.text)[0] if b.text else e1
        if t.elements():
            raise SpecError('%s/%s: Link %s label has tags' % (ctx.page, ctx.section, b.name))
        covered.add(id(t))
        ops.append((t.se, t.es, Out('link_text', sc, b.name)))
    elif isinstance(b, Arg):
        if b.whole:
            m = re.search(r'\s%s(\s*=\s*("[^"]*"|\'[^\']*\'|[^\s>]+))?' % re.escape(b.attr), src[e1.s:e1.se])
            if m:
                sp = (e1.s + m.start(), e1.s + m.end())
            else:
                end = e1.se - 1
                sp = (end, end)
            ops.append((sp[0], sp[1], Out('arg', None, b.name, values=b.values, default=b.default, whole=b.attr, translate=b.translate)))
        elif b.attr:
            sp = attr_span(src, e1, b.attr)
            ops.append((sp[0], sp[1], Out('arg', None, b.name, values=b.values, default=b.default, translate=b.translate)))
        else:
            t = text_node(e1, 'first')
            lead = len(t.text) - len(t.text.lstrip()); trail = len(t.text) - len(t.text.rstrip())
            covered.add(id(t))
            ops.append((t.s + lead, t.e - trail, Out('arg', None, b.name, values=b.values, default=b.default, translate=b.translate)))
        if b.attr:
            cov_attr.add((id(e1), b.attr))
        return ops, None, None
    elif isinstance(b, Flag):
        sp = attr_span(src, e1, 'class')
        cov_attr.add((id(e1), 'class'))
        base = ' '.join(c for c in e1.classes if c != b.cls)
        ops.append((sp[0], sp[1], Out('flag', sc, b.name, base=base, cls=b.cls)))
        return ops, b.cls in e1.classes, b.cls in p1.classes
    elif isinstance(b, Custom):
        rng = b.region(en)
        for x in b.covered(en):
            covered.add(id(x))
            cov_attr.add((id(x), '*'))
        for x, a in getattr(b, 'cov_attrs', lambda n: [])(en):
            cov_attr.add((id(x), a))
        ops.append((rng[0], rng[1], Out('custom', sc, b.name, obj=b)))
        for extra in b.extra_ops(en, sc):
            ops.append(extra)
        return ops, b.extract(en), b.extract(pt)
    elif isinstance(b, Tpl) and b.when:
        m = re.search(r'\s%s(\s*=\s*("[^"]*"|\'[^\']*\'|[^\s>]+))?' % re.escape(b.attr), src[e1.s:e1.se])
        if m:
            sp = (e1.s + m.start(), e1.s + m.end())
        else:
            end = e1.se - (2 if src[e1.se - 2:e1.se] == '/>' else 1)
            sp = (end, end)
        cov_attr.add((id(e1), b.attr))
        ops.append((sp[0], sp[1], Out('tpl', sc, None, fmt=b.fmt, attr=True, whole=b.attr, when=b.when, depth=depth)))
        return ops, None, None
    elif isinstance(b, Tpl):
        if b.attr:
            sp = attr_span(src, e1, b.attr)
            if not sp:
                raise SpecError('%s/%s: Tpl attr %s missing on %s' % (ctx.page, ctx.section, b.attr, e1))
            cov_attr.add((id(e1), b.attr))
            ops.append((sp[0], sp[1], Out('tpl', sc, None, fmt=b.fmt, attr=True, depth=depth)))
        else:
            if e1.elements() and not b.html:
                raise SpecError('%s/%s: Tpl on %s with inner tags — use html=True' % (ctx.page, ctx.section, e1))
            covered.add(id(e1))
            ops.append((e1.se, e1.es, Out('tpl', sc, None, fmt=b.fmt, html=b.html, depth=depth)))
        return ops, None, None
    elif isinstance(b, Icon):
        covered.add(id(e1))
        if 'data-ic' in e1.attrs:
            sp = attr_span(src, e1, 'data-ic')
            cov_attr.add((id(e1), 'data-ic'))
            ops.append((sp[0], sp[1], Out('icon_key', sc, b.name)))
        ops.append((e1.se, e1.es, Out('icon', sc, b.name)))
    else:
        raise SpecError('unknown binding %r' % b)
    return ops, extract(b, e1, ctx), extract(b, p1, ctx)


def apply_idx(body, item, idx, depth):
    """Replace index-dependent attribute values on the item root with idx outputs."""
    if not idx:
        return body
    src = item.src
    first = body[0]
    if not isinstance(first, Lit):
        raise SpecError('idx: item does not start with literal markup')
    tag_end = item.se - item.s
    head = first.s[:tag_end]
    rest = first.s[tag_end:]
    parts = []
    pos = 0
    for attr, fmt in idx:
        if fmt is None:      # remove attribute / class token handled in fmt
            continue
        m = re.search(r'\s%s="([^"]*)"' % re.escape(attr), head)
        if not m:
            # attribute present only on some items → emitted from fmt alone
            ins = head.rfind('>')
            parts.append(Lit(head[pos:ins]))
            parts.append(Out('idx', name=None, attr=attr, fmt=fmt, depth=depth, whole=True))
            pos = ins
            continue
        parts.append(Lit(head[pos:m.start(1)]))
        parts.append(Out('idx', fmt=fmt, depth=depth))
        pos = m.end(1)
    parts.append(Lit(head[pos:] + rest))
    return parts + body[1:]


def extract(b, n, ctx):
    if isinstance(b, (Text, Url)) and getattr(b, 'attr', None):
        v = H.unescape(n.get(b.attr, ''))
        return v[len(b.prefix):] if b.prefix and v.startswith(b.prefix) else v
    if isinstance(b, File):
        return n.get(b.attr, '')
    if isinstance(b, Text) and b.node:
        v = clean_text(text_node(n, b.node).text)
        return v[len(b.prefix.strip()):].strip() if b.prefix and v.startswith(b.prefix.strip()) else v
    if isinstance(b, Text) and b.prefix:
        v = clean_text(n.inner)
        return v[len(b.prefix.strip()):].strip() if v.startswith(b.prefix.strip()) else v
    if isinstance(b, Text):
        return clean_text(n.inner) if not b.area else H.unescape(re.sub(r'[ \t]+', ' ', n.inner)).strip()
    if isinstance(b, Html):
        return re.sub(r'\s+', ' ', n.inner).strip()
    if isinstance(b, Marked):
        return unmark(n, b.opts)
    if isinstance(b, Img):
        srcs = [n.get(a) for a in ('src', 'data-src') if n.get(a)]
        sets = [n.get(a) for a in ('srcset', 'data-srcset') if n.get(a)]
        cands = []
        for s in sets:
            for part in s.split(','):
                u, *w = part.strip().split(' ')
                cands.append((int(w[0][:-1]) if w and w[0].endswith('w') else 0, u))
        for s in srcs:
            cands.append((int(n.get('width') or 0), s))
        cands.sort()
        return {'file': cands[-1][1] if cands else '', 'width': n.get('width'), 'height': n.get('height')}
    if isinstance(b, Icon):
        return icon_key(n)
    if isinstance(b, Flag):
        return b.cls in n.classes
    if isinstance(b, Link):
        t = n.select(b.text)[0] if b.text else n
        return {'url': n.get('href', ''), 'title': clean_text(t.inner), 'target': n.get('target', '')}
    raise SpecError(b)


def text_node(n, which):
    ts = [c for c in n.children if c.tag is None and c.text.strip()]
    if not ts:
        raise SpecError('no text node in %s' % n)
    return ts[0] if which == 'first' else ts[-1]


ICONS = {}


def icon_key(n):
    import hashlib
    inner = re.sub(r'\s+', ' ', n.inner).strip()
    k = n.get('data-ic') or ('ic-' + hashlib.md5(inner.encode()).hexdigest()[:6])
    base, j = k, 2
    while k in ICONS and ICONS[k] != inner:
        k = '%s~%d' % (base, j); j += 1
    ICONS[k] = inner
    return k


def extract_item(fields, item, ctx):
    d = {}
    for b0 in fields:
        if isinstance(b0, (Static, Tpl, Arg)):
            continue
        b = b0.b if isinstance(b0, Opt) else b0
        if isinstance(b, Rep):
            d[b.name] = [extract_item(b.fields, x, ctx) for x in item.select(b.sel)]
            continue
        if isinstance(b, Custom):
            d[b.name] = b.extract(item)
            continue
        r = item.select(b.sel) if b.sel else [item]
        if not r:
            d[b.name] = None
            continue
        if b.kw.get('same'):
            continue
        d[b.name] = extract(b, r[0], ctx)
        if isinstance(b, Img) and b.alt:
            d[b.name + '_alt'] = H.unescape(r[0].get('alt', ''))
    return d


SKIP_AUTO_TAGS = {'script', 'style', 'svg'}


def auto(en, pt, ctx, covered, cov_attr, ops, path='', loopitems=None):
    """Parallel walk outside the bound parts: UI strings, internal links, assets."""
    src = en.src

    def walk(a, b, p):
        if (id(a), '*') in cov_attr:
            return
        if a.tag in ('script', 'style'):
            return
        # attributes
        for k, v in a.attrs.items():
            if (id(a), k) in cov_attr:
                continue
            vb = b.attrs.get(k)
            sp = None
            if k in ('href', 'action') and v:
                key, frag = page_key(v)
                if key:
                    kb, fb = page_key(vb or '')
                    if kb != key or fb != frag:
                        raise SpecError('%s/%s %s: link EN %s vs PT %s' % (ctx.page, ctx.section, p, v, vb))
                    sp = attr_span(src, a, k)
                    ops.append((sp[0], sp[1], Out('page', name=key, frag=frag)))
                    if ctx.chrome and a.tag == 'a' and key != 'home' and not frag and in_nav(a):
                        if a.get('aria-current'):
                            raise SpecError('chrome source page has aria-current on %s' % v)
                        end = a.se - 1
                        ops.append((end, end, Out('cur', name=key)))
                    continue
            if v.startswith(ASSET_PREFIXES) or (k in MEDIA_ATTRS and v.startswith('/')) or (k == 'srcset' and '/img/' in v) or (k == 'href' and v.startswith('/img/')):
                sp = attr_span(src, a, k)
                ops.append((sp[0], sp[1], Out('asset_attr', value=v)))
                continue
            if k == 'style' and 'url(/' in v:
                sp = attr_span(src, a, k)
                ops.append((sp[0], sp[1], Out('asset_style', value=v)))
                if H.unescape(v) != H.unescape(vb or ''):
                    raise SpecError('%s/%s %s: style differs EN/PT' % (ctx.page, ctx.section, p))
                continue
            if vb is None or H.unescape(v) != H.unescape(vb):
                if k in ('lang', 'hreflang'):
                    sp = attr_span(src, a, k)
                    ops.append((sp[0], sp[1], Out('langattr', value=v, pt=vb)))
                    continue
                if vb is None or k in ('id', 'class', 'style', 'data-t', 'aria-labelledby', 'mask'):
                    raise SpecError('%s/%s %s: attribute %s differs EN %r / PT %r — bind it' % (ctx.page, ctx.section, p, k, v[:60], (vb or '')[:60]))
                sp = attr_span(src, a, k)
                key = learn(ctx, H.unescape(v), H.unescape(vb))
                ctx.report.setdefault('strings', []).append((ctx.page, ctx.section, k, H.unescape(v)))
                ops.append((sp[0], sp[1], Out('str', value=H.unescape(v), key=key, attr=True)))
        for k in b.attrs:
            if k not in a.attrs and (id(a), k) not in cov_attr:
                raise SpecError('%s/%s %s: attribute %s only in PT (%r) — bind it' % (ctx.page, ctx.section, p, k, b.attrs[k]))
        if a.tag in SKIP_AUTO_TAGS or id(a) in covered:
            return
        ca, cb = a.children, b.children
        ea, eb = [c for c in ca if c.tag], [c for c in cb if c.tag]
        if [(c.tag) for c in ea] != [(c.tag) for c in eb]:
            raise SpecError('%s/%s %s: structure differs EN/PT (%s | %s) — bind this part' % (
                ctx.page, ctx.section, p, ' '.join(c.tag + '.' + '.'.join(c.classes[:1]) for c in ea)[:200],
                ' '.join(c.tag + '.' + '.'.join(c.classes[:1]) for c in eb)[:200]))
        ta = [c for c in ca if c.tag is None and c.text.strip()]
        tb = [c for c in cb if c.tag is None and c.text.strip()]
        if len(ta) != len(tb):
            raise SpecError('%s/%s %s: text runs differ EN/PT (%r | %r)' % (ctx.page, ctx.section, p, [t.text.strip()[:30] for t in ta], [t.text.strip()[:30] for t in tb]))
        for x, y in zip(ta, tb):
            if id(x) in covered:
                continue
            tx, ty = clean_text(x.text), clean_text(y.text)
            if tx != ty:
                lead = len(x.text) - len(x.text.lstrip())
                trail = len(x.text) - len(x.text.rstrip())
                key = learn(ctx, tx, ty)
                ctx.report.setdefault('strings', []).append((ctx.page, ctx.section, 'text', tx))
                ops.append((x.s + lead, x.e - trail, Out('str', value=tx, key=key)))
            else:
                ctx.report.setdefault('literal', []).append((ctx.page, ctx.section, p, tx))
        for x, y in zip(ea, eb):
            walk(x, y, p + '>' + x.tag + ('.' + x.classes[0] if x.classes else ''))

    walk(en, pt, path or en.tag)


def learn(ctx, en, pt):
    """EN → PT; when the same EN already has another PT, keep this one under a context key 'context\x04EN'."""
    if ctx.strings.get(en, pt) == pt:
        ctx.strings[en] = pt
        return en
    key = '%s/%s\x04%s' % (ctx.page, ctx.section, en)
    ctx.strings[key] = pt
    return key


def in_nav(n):
    p = n.parent
    while p is not None:
        if (p.tag == 'nav' and 'lang' not in p.classes) or 'fe__links' in p.classes:
            return True
        p = p.parent
    return False


TSTRINGS = {}                    # Tpl {t:…} translations (EN → PT), filled by the specs
OPTS = {'en': {}, 'pt': {}}      # Site settings values, merged from every part that shows them
CONFLICTS = []


def merge_opts(lang, d, where):
    for k, v in (d or {}).items():
        if k in OPTS[lang] and OPTS[lang][k] != v and v not in (None, '', []):
            CONFLICTS.append((lang, k, where, str(OPTS[lang][k])[:80], str(v)[:80]))
            continue
        if v not in (None, '', []) or k not in OPTS[lang]:
            OPTS[lang][k] = v


def page_key(href):
    if not href:
        return None, ''
    m = re.match(r'^(https://resvescowork\.pt)?(/[^#?]*)?([#?].*)?$', href)
    if not m or not m.group(2):
        return None, ''
    p = m.group(2)
    if not p.endswith('/'):
        p += '/'
    return PATH2KEY.get(p), (m.group(3) or '')


# ------------------------------------------------------------------ render (Python twin of the PHP)
def render(ir, data, lang, strings, stack=None, idx=None):
    out = []
    stack = stack or {'_lang': lang}
    for n in ir:
        if isinstance(n, Lit):
            out.append(n.s)
        elif isinstance(n, Loop):
            items = val(n, data, stack) or []
            cnt = len(items)
            for i, it in enumerate(items):
                st = dict(stack)
                st['i%d' % n.depth] = it
                st['_i%d' % n.depth] = (i, cnt)
                out.append(render(n.body, data, lang, strings, st))
                if i < cnt - 1:
                    out.append(n.sep)
        else:
            out.append(render_out(n, data, lang, strings, stack))
    return ''.join(out)


def val(n, data, stack):
    if n.scope == 'f':
        return data.get(n.name)
    if n.scope == 'o':
        return OPTS[stack.get('_lang', 'en')].get(n.name)
    return (stack.get(n.scope) or {}).get(n.name)


def plain(v):
    return re.sub(r'\s+', ' ', re.sub(r'[*_|]', ' ', v or '')).strip()


def initials(v):
    return ''.join(w[0] for w in plain(v).split()[:2]).upper()


def slug(v):
    return re.sub(r'[^a-z0-9]+', '-', plain(v).lower()).strip('-')


def tpl_value(fmt, n, data, stack, html_mode):
    d = n.opts['depth']
    item = stack.get('i%d' % d) if d else None
    scope = item if item is not None else (data if n.scope != 'o' else OPTS[stack.get('_lang', 'en')])

    def sub(m):
        k = m.group(1)
        if k.startswith('t:'):
            v = k[2:] if stack.get('_lang', 'en') == 'en' else TSTRINGS.get(k[2:], k[2:])
        elif k in ('i', 'i1', 'n', 'i02', 'n02'):
            i, cnt = stack['_i%d' % d]
            v = fmt_idx('{%s}' % k, i, cnt)
        elif k.startswith('#'):
            nm, _, f = k[1:].partition('|')
            v = len(scope.get(nm) or [])
            v = '%02d' % v if f == '02' else str(v)
        else:
            name, _, f = k.partition('|')
            v = scope.get(name) or ''
            if isinstance(v, dict):
                v = v.get('title', '')
            v = plain(v) if f == 'plain' else slug(v) if f == 'slug' else initials(v) if f == 'initials' else re.sub(r'[^\d+]', '', v) if f == 'tel' else v
        return esc(v) if html_mode else v
    v = re.sub(r'\{(t:[^}]+|[#\w|]+)\}', sub, fmt)
    return v if html_mode else (esca(v) if n.opts.get('attr') else esc(v))


def fmt_idx(fmt, i, cnt):
    return fmt.format(i=i, i1=i + 1, n=cnt, i02='%02d' % (i + 1), n02='%02d' % cnt)


def render_out(n, data, lang, strings, stack):
    k = n.kind
    if k == 'idx':
        i, cnt = stack['_i%d' % n.opts['depth']]
        v = fmt_idx(n.opts['fmt'], i, cnt)
        if n.opts.get('whole'):
            return (' %s="%s"' % (n.opts['attr'], esca(v))) if v else ''
        return esca(v)
    if k == 'page':
        return PAGES[n.name][0 if lang == 'en' else 1] + n.opts.get('frag', '')
    if k == 'cur':
        return ' aria-current="page"' if CURRENT['page'] == n.name else ''
    if k == 'arg':
        v = n.opts['values'].get(CURRENT['page'], n.opts['default'])
        if v and n.opts.get('translate') and lang != 'en':
            v = strings.get(v, TSTRINGS.get(v, v))
        if n.opts.get('whole'):
            return (' %s="%s"' % (n.opts['whole'], esca(v))) if v else ''
        return esca(v)
    if k == 'asset_attr' or k == 'asset_style':
        return n.opts['value']
    if k == 'langattr':
        return n.opts['value'] if lang == 'en' else n.opts['pt']
    if k == 'str':
        v = n.opts['value'] if lang == 'en' else strings.get(n.opts.get('key') or n.opts['value'], n.opts['value'])
        return esca(v) if n.opts.get('attr') else esc(v)
    if k == 'tpl':
        if n.opts.get('when'):
            i, cnt = stack['_i%d' % n.opts['depth']]
            if not eval(n.opts['when'], {}, {'i': i, 'n': cnt}):
                return ''
            v = tpl_value(n.opts['fmt'], n, data, stack, False)
            return ' %s="%s"' % (n.opts['whole'], v) if v else ' ' + n.opts['whole']
        v = tpl_value(n.opts['fmt'], n, data, stack, n.opts.get('html'))
        return v
    v = val(n, data, stack)
    if k == 'flag':
        return esca(n.opts['base'] + (' ' + n.opts['cls'] if v else ''))
    if k == 'custom':
        return n.opts['obj'].render(v, n.opts.get('part'), lang) if getattr(n.opts['obj'], 'lang', None) is None else ('' if lang == n.opts['obj'].lang else ' lang="%s"' % n.opts['obj'].lang)
    if k == 'icon':
        return ICONS.get(v, '')
    if k == 'icon_key':
        return esca(re.sub(r'~\d+$', '', v or ''))
    if k == 'text':
        return esc((n.opts.get('prefix') or '') + (v or ''))
    if k in ('attr', 'url'):
        return esca((n.opts.get('prefix') or '') + (v or ''))
    if k == 'html':
        return v or ''
    if k == 'marked':
        return render_marked(v or '', n.opts['o'])
    if k == 'mwattr':
        return ' data-m-words' if 'class="mw__i"' in render_marked(v or '', n.opts['o']) else ''
    if k == 'file':
        return esca(v)
    if k == 'img':
        part = n.opts['part']
        img = v or {}
        if part == 'alt':
            # alt lives in <name>_alt next to the image
            alt = (stack.get(n.scope) if n.scope.startswith('i') else (data if n.scope == 'f' else OPTS[stack.get('_lang', 'en')])) or {}
            return esca(alt.get(n.name + '_alt', ''))
        if part in ('width', 'height'):
            return esca(img.get(part) or n.opts['orig'])
        return esca(img.get('file') or '')     # src/srcset: compared by file stem only
    if k == 'link_url':
        return esca((v or {}).get('url', ''))
    if k == 'link_text':
        return esc((v or {}).get('title', ''))
    raise SpecError('render: ' + k)


# ------------------------------------------------------------------ PHP emission
def php_str(s):
    return "'" + str(s).replace('\\', '\\\\').replace("'", "\\'") + "'"


def php_ref(n):
    if n.scope == 'f':
        return "( $f[%s] ?? '' )" % php_str(n.name)
    if n.scope == 'o':
        return "resves_opt( %s )" % php_str(n.name)
    return "( $it%s[%s] ?? '' )" % (n.scope[1:], php_str(n.name))


def php_container(n):
    if n.scope == 'f':
        return '$f'
    if n.scope == 'o':
        return None
    return '$it' + n.scope[1:]


def php_marked_opts(o):
    parts = ["'hl' => %s" % php_str(o['hl'])]
    if o['hl_tag'] != 'span':
        parts.append("'hl_tag' => %s" % php_str(o['hl_tag']))
    if o['lines'] != ['{}']:
        parts.append("'lines' => array( %s )" % ', '.join(php_str(x) for x in o['lines']))
    if o['sep'] != ' ':
        parts.append("'sep' => %s" % php_str(o['sep']))
    if o['words']:
        parts.append("'words' => %s" % php_str(o['words']))
    if o.get('em_last'):
        parts.append("'em_last' => true")
    return 'array( ' + ', '.join(parts) + ' )'


def emit_php(ir, indent=''):
    out = []
    for n in ir:
        if isinstance(n, Lit):
            out.append(re.sub(r'<!--(?!\[).*?-->\n?[ \t]*', '', n.s, flags=re.S))
        elif isinstance(n, Loop):
            src = "resves_rows( resves_opt( %s ) )" % php_str(n.name) if n.scope == 'o' else (
                "resves_rows( $f[%s] ?? array() )" % php_str(n.name) if n.scope == 'f' else
                "resves_rows( $it%s[%s] ?? array() )" % (n.scope[1:], php_str(n.name)))
            d = n.depth
            out.append('<?php $n%d = count( %s ); foreach ( %s as $i%d => $it%d ) : ?>' % (d, src, src, d, d))
            out.append(emit_php(n.body))
            out.append(n.sep + '<?php endforeach; ?>' if n.sep else '<?php endforeach; ?>')
        else:
            out.append(php_out(n))
    return ''.join(out)


def php_out(n):
    k = n.kind
    if k == 'idx':
        d = n.opts['depth']
        expr = php_fmt(n.opts['fmt'], d)
        if n.opts.get('whole'):
            return '<?php $v = %s; if ( \'\' !== $v ) { echo \' %s="\' . esc_attr( $v ) . \'"\'; } ?>' % (expr, n.opts['attr'])
        return '<?php echo esc_attr( %s ); ?>' % expr
    if k == 'cur':
        return "<?php resves_current_attr( %s ); ?>" % php_str(n.name)
    if k == 'arg':
        d = php_str(n.opts['default'] or '')
        e = "( $args[%s] ?? %s )" % (php_str(n.name), d)
        if n.opts.get('translate'):
            e = 'resves_t( %s )' % e
        if n.opts.get('whole'):
            return "<?php $v = %s; if ( '' !== $v ) { echo ' %s=\"' . esc_attr( $v ) . '\"'; } ?>" % (e, n.opts['whole'])
        return '<?php echo esc_attr( %s ); ?>' % e
    if k == 'page':
        frag = n.opts.get('frag', '')
        return '<?php echo esc_url( resves_url( %s )%s ); ?>' % (php_str(n.name), (' . ' + php_str(frag)) if frag else '')
    if k == 'asset_attr':
        v = n.opts['value']
        if ',' in v:   # srcset
            return '<?php echo esc_attr( resves_srcset( %s ) ); ?>' % php_str(v)
        return '<?php echo esc_url( resves_asset( %s ) ); ?>' % php_str(v)
    if k == 'asset_style':
        return '<?php echo esc_attr( resves_style_urls( %s ) ); ?>' % php_str(n.opts['value'])
    if k == 'langattr':
        return "<?php echo esc_attr( 'en' === resves_lang() ? %s : %s ); ?>" % (php_str(n.opts['value']), php_str(n.opts['pt']))
    if k == 'str':
        fn = 'esc_attr' if n.opts.get('attr') else 'esc_html'
        key = n.opts.get('key') or n.opts['value']
        if key != n.opts['value']:
            return '<?php echo %s( resves_t( %s, %s ) ); ?>' % (fn, php_str(n.opts['value']), php_str(key.split('\x04')[0]))
        return '<?php echo %s( resves_t( %s ) ); ?>' % (fn, php_str(n.opts['value']))
    if k == 'tpl':
        return php_tpl(n)
    r = php_ref(n)
    if k == 'flag':
        return "<?php echo esc_attr( %s . ( %s ? ' %s' : '' ) ); ?>" % (php_str(n.opts['base']), r, n.opts['cls'])
    if k == 'custom':
        return n.opts['obj'].php(r, n.opts.get('part'))
    if k == 'icon':
        return '<?php echo resves_icon( %s ); ?>' % r
    if k == 'icon_key':
        return "<?php echo esc_attr( preg_replace( '/~\\d+$/', '', (string) %s ) ); ?>" % r
    if k == 'text':
        if n.opts.get('prefix'):
            return '<?php echo esc_html( %s . %s ); ?>' % (php_str(n.opts['prefix']), r)
        return '<?php echo esc_html( %s ); ?>' % r
    pre = (php_str(n.opts['prefix']) + ' . ') if n.opts.get('prefix') else ''
    if k == 'attr':
        return '<?php echo esc_attr( %s%s ); ?>' % (pre, r)
    if k == 'url':
        return '<?php echo esc_url( %s%s ); ?>' % (pre, r)
    if k == 'file':
        return '<?php echo esc_url( resves_file_url( %s ) ); ?>' % r
    if k == 'html':
        return '<?php echo wp_kses( %s, resves_inline_tags() ); ?>' % r
    if k == 'marked':
        return '<?php echo resves_marked( %s, %s ); ?>' % (r, php_marked_opts(n.opts['o']))
    if k == 'mwattr':
        return "<?php if ( false !== strpos( resves_marked( %s, %s ), 'mw__i' ) ) { echo ' data-m-words'; } ?>" % (r, php_marked_opts(n.opts['o']))
    if k == 'img':
        part = n.opts['part']
        if part == 'alt':
            c = php_container(n)
            alt_ref = ("( %s[%s] ?? '' )" % (c, php_str(n.name + '_alt'))) if c else 'resves_opt( %s )' % php_str(n.name + '_alt')
            return '<?php echo esc_attr( resves_img_alt( %s, %s ) ); ?>' % (r, alt_ref)
        return '<?php echo esc_attr( resves_img_attr( %s, %s, %s ) ); ?>' % (r, php_str(part), php_str(n.opts['orig']))
    if k == 'link_url':
        return "<?php echo esc_url( resves_link( %s, 'url' ) ); ?>" % r
    if k == 'link_text':
        return "<?php echo esc_html( resves_link( %s, 'title' ) ); ?>" % r
    raise SpecError(k)


def php_tpl(n):
    d = n.opts['depth']
    if n.opts.get('when'):
        cond = re.sub(r'\bi\b', '$i%d' % d, re.sub(r'\bn\b', '$n%d' % d, n.opts['when']))
        fmt = n.opts['fmt']
        if not fmt:
            return "<?php if ( %s ) { echo ' %s'; } ?>" % (cond, n.opts['whole'])
        inner = php_tpl(Out('tpl', n.scope, None, fmt=fmt, attr=True, depth=d))
        return "<?php if ( %s ) : ?> %s=\"%s\"<?php endif; ?>" % (cond, n.opts['whole'], inner)
    cont = ('$it%d' % d) if d else ('$f' if n.scope != 'o' else None)
    html_mode = n.opts.get('html')
    parts = []
    for p in re.split(r'(\{t:[^}]+\}|\{[#\w|]+\})', n.opts['fmt']):
        if not p:
            continue
        m = re.match(r'\{(t:[^}]+|[#\w|]+)\}$', p)
        if not m:
            parts.append(php_str(p) if not html_mode else ('RAW', p))
            continue
        k = m.group(1)
        if k.startswith('t:'):
            e = 'resves_t( %s )' % php_str(k[2:])
        elif k in ('i', 'i1', 'n', 'i02', 'n02'):
            e = php_fmt('{%s}' % k, d)
        elif k.startswith('#'):
            nm, _, f = k[1:].partition('|')
            e = 'count( resves_rows( %s ) )' % (("resves_rows( %s[%s] ?? array() )" % (cont, php_str(nm))) if cont else 'resves_rows( resves_opt( %s ) )' % php_str(nm))
            if f == '02':
                e = "sprintf( '%%02d', %s )" % e
        else:
            name, _, f = k.partition('|')
            ref = ("( %s[%s] ?? '' )" % (cont, php_str(name))) if cont else 'resves_opt( %s )' % php_str(name)
            e = 'resves_plain( %s )' % ref if f == 'plain' else 'sanitize_title( resves_plain( %s ) )' % ref if f == 'slug' else 'resves_initials( %s )' % ref if f == 'initials' else "preg_replace( '/[^\\d+]/', '', %s )" % ref if f == 'tel' else 'resves_plain_link( %s )' % ref
        parts.append(e)
    if html_mode:
        out = []
        for p in parts:
            out.append(p[1] if isinstance(p, tuple) else '<?php echo esc_html( %s ); ?>' % p)
        return ''.join(out)
    expr = ' . '.join(parts) if parts else "''"
    return '<?php echo %s( %s ); ?>' % ('esc_attr' if n.opts.get('attr') else 'esc_html', expr)


def php_fmt(fmt, d):
    """'{i02} / {n02}' → PHP expression using $i<d> and $n<d>."""
    parts = re.split(r'(\{\w+\})', fmt)
    ex = []
    for p in parts:
        if not p:
            continue
        m = re.match(r'\{(\w+)\}$', p)
        if not m:
            ex.append(php_str(p))
            continue
        k = m.group(1)
        ex.append({'i': '$i%d' % d, 'i1': '( $i%d + 1 )' % d, 'n': '$n%d' % d,
                   'i02': "sprintf( '%%02d', $i%d + 1 )" % d, 'n02': "sprintf( '%%02d', $n%d )" % d}[k])
    return ' . '.join(ex) if ex else "''"
