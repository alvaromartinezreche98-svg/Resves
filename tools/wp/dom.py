"""Tiny HTML DOM with source offsets + a CSS selector subset (no bs4 here).

parse(html) -> Node(root). Every element keeps s (start of '<tag'), se (end of start tag), es (start of '</tag>'),
e (end). Void / self-closed elements have es == e == se. Text nodes are Node(tag=None, text=...).
Selectors: tag, .class, #id, [attr], [attr=val], [attr^=val], [attr*=val], :nth-of-type(n), :first-child,
:not(simple), descendant ' ', child '>', list ','.
"""
import re
from html.parser import HTMLParser

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
RAW = {'script', 'style'}


class Node:
    __slots__ = ('tag', 'attrs', 'children', 'parent', 's', 'se', 'es', 'e', 'text', 'src')

    def __init__(self, tag, attrs=None, parent=None, s=0, src=''):
        self.tag, self.attrs, self.parent, self.s, self.src = tag, dict(attrs or {}), parent, s, src
        self.children, self.se, self.es, self.e, self.text = [], s, s, s, ''

    # -- reading
    @property
    def classes(self):
        return (self.attrs.get('class') or '').split()

    def get(self, k, d=None):
        return self.attrs.get(k, d)

    @property
    def outer(self):
        return self.src[self.s:self.e]

    @property
    def inner(self):
        return self.src[self.se:self.es]

    def elements(self):
        return [c for c in self.children if c.tag]

    def iter(self):
        for c in self.children:
            if c.tag:
                yield c
                yield from c.iter()

    def texts(self):
        for c in self.children:
            if c.tag is None:
                yield c
            elif c.tag not in RAW:
                yield from c.texts()

    def text_content(self):
        return ''.join(t.text for t in self.texts())

    def select(self, sel):
        return select(self, sel)

    def one(self, sel):
        r = select(self, sel)
        return r[0] if r else None

    def __repr__(self):
        if self.tag is None:
            return 'Text(%r)' % self.text[:40]
        return '<%s %s>' % (self.tag, ' '.join('%s=%r' % kv for kv in list(self.attrs.items())[:3]))


class _P(HTMLParser):
    def __init__(self, src):
        super().__init__(convert_charrefs=False)
        self.src = src
        self.lines = [0]
        for m in re.finditer('\n', src):
            self.lines.append(m.end())
        self.root = Node('#root', src=src)
        self.root.se, self.root.es, self.root.e = 0, len(src), len(src)
        self.cur = self.root

    def off(self):
        ln, col = self.getpos()
        return self.lines[ln - 1] + col

    def handle_starttag(self, tag, attrs):
        s = self.off()
        raw = self.get_starttag_text()
        n = Node(tag, [(k, v if v is not None else '') for k, v in attrs], self.cur, s, self.src)
        n.se = s + len(raw)
        n.es = n.e = n.se
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        s = self.off()
        raw = self.get_starttag_text()
        n = Node(tag, [(k, v if v is not None else '') for k, v in attrs], self.cur, s, self.src)
        n.se = n.es = n.e = s + len(raw)
        self.cur.children.append(n)

    def handle_endtag(self, tag):
        s = self.off()
        end = self.src.index('>', s) + 1
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is self.root:
            return  # stray end tag
        m = self.cur
        while m is not n:  # implicitly closed (e.g. <p> / <li>)
            m.es = m.e = s
            m = m.parent
        n.es, n.e = s, end
        self.cur = n.parent

    def _text(self, data):
        s = self.off()
        t = Node(None, parent=self.cur, s=s, src=self.src)
        t.e = s + len(data)
        t.text = data
        self.cur.children.append(t)

    def handle_data(self, data):
        self._text(data)

    def handle_entityref(self, name):
        self._text('&%s;' % name)

    def handle_charref(self, name):
        self._text('&#%s;' % name)

    def handle_comment(self, data):
        pass


def parse(src):
    p = _P(src)
    p.feed(src)
    p.close()
    # merge adjacent text nodes (entity refs split them)
    for n in [p.root, *p.root.iter()]:
        out = []
        for c in n.children:
            if c.tag is None and out and out[-1].tag is None and out[-1].e == c.s:
                out[-1].text += c.text
                out[-1].e = c.e
            else:
                out.append(c)
        n.children = out
    return p.root


# ---------------------------------------------------------------- selectors
_SIMPLE = re.compile(r'''
    (?P<tag>[a-zA-Z][\w-]*|\*)
  | \#(?P<id>[\w-]+)
  | \.(?P<cls>[\w-]+)
  | \[(?P<an>[\w-]+)(?:(?P<op>[\^\*\$]?=)(?P<q>["']?)(?P<av>.*?)(?P=q))?\]
  | :nth-of-type\((?P<nth>\d+)\)
  | :nth-child\((?P<nthc>\d+)\)
  | :(?P<fc>first-child|last-child|first-of-type)
  | :not\((?P<neg>[^()]*)\)
''', re.X)


def _compound(text):
    tests, pos = [], 0
    while pos < len(text):
        m = _SIMPLE.match(text, pos)
        if not m:
            raise ValueError('bad selector %r at %r' % (text, text[pos:]))
        pos = m.end()
        g = m.groupdict()
        if g['tag'] and g['tag'] != '*':
            t = g['tag'].lower(); tests.append(lambda n, t=t: n.tag == t)
        elif g['id']:
            v = g['id']; tests.append(lambda n, v=v: n.get('id') == v)
        elif g['cls']:
            v = g['cls']; tests.append(lambda n, v=v: v in n.classes)
        elif g['an']:
            a, op, v = g['an'], g['op'], g['av']
            if not op:
                tests.append(lambda n, a=a: a in n.attrs)
            elif op == '=':
                tests.append(lambda n, a=a, v=v: n.get(a) == v)
            elif op == '^=':
                tests.append(lambda n, a=a, v=v: (n.get(a) or '').startswith(v))
            elif op == '$=':
                tests.append(lambda n, a=a, v=v: (n.get(a) or '').endswith(v))
            else:
                tests.append(lambda n, a=a, v=v: v in (n.get(a) or ''))
        elif g['nth']:
            k = int(g['nth'])
            tests.append(lambda n, k=k: [s for s in n.parent.elements() if s.tag == n.tag].index(n) + 1 == k)
        elif g['nthc']:
            k = int(g['nthc'])
            tests.append(lambda n, k=k: n.parent.elements().index(n) + 1 == k)
        elif g['fc']:
            f = g['fc']
            if f == 'first-child':
                tests.append(lambda n: n.parent.elements()[0] is n)
            elif f == 'last-child':
                tests.append(lambda n: n.parent.elements()[-1] is n)
            else:
                tests.append(lambda n: [s for s in n.parent.elements() if s.tag == n.tag][0] is n)
        elif g['neg'] is not None:
            sub = _compound(g['neg'])
            tests.append(lambda n, sub=sub: not sub(n))
    return lambda n: all(t(n) for t in tests)


def _parse_sel(sel):
    toks = re.findall(r'\s*(>)\s*|\s+|([^\s>]+(?:\([^)]*\))?[^\s>]*)', sel.strip())
    parts, comb = [], ' '
    for c, comp in re.findall(r'\s*(>|\s)\s*|([^\s>]+)', sel.strip()):
        if comp:
            parts.append((comb, _compound(comp)))
            comb = ' '
        elif c:
            comb = '>' if c == '>' else (comb if comb == '>' else ' ')
    return parts


def _match(n, parts, scope):
    comb, test = parts[-1]
    if not test(n):
        return False
    if len(parts) == 1:
        return True
    rest = parts[:-1]
    p = n.parent
    if comb == '>':
        return p is not None and p is not scope.parent and _within(p, scope) and _match(p, rest, scope)
    while p is not None and _within(p, scope):
        if _match(p, rest, scope):
            return True
        p = p.parent
    return False


def _within(n, scope):
    while n is not None:
        if n is scope:
            return True
        n = n.parent
    return False


def select(scope, sel):
    out, seen = [], set()
    for one in _split_list(sel):
        parts = _parse_sel(one)
        for n in scope.iter():
            if id(n) not in seen and _match_scoped(n, parts, scope):
                seen.add(id(n)); out.append(n)
    out.sort(key=lambda n: n.s)
    return out


def _match_scoped(n, parts, scope):
    # the scope itself may satisfy ancestor parts (like :scope), descendants must be below it
    return _match(n, parts, scope)


def _split_list(sel):
    depth, cur, out = 0, '', []
    for ch in sel:
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        if ch == ',' and depth == 0:
            out.append(cur); cur = ''
        else:
            cur += ch
    out.append(cur)
    return [s.strip() for s in out if s.strip()]
